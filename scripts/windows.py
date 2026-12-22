"""Windows bootstrap. Run with py -3.12 scripts/windows.py [ai|import|lite]."""

from contextlib import closing
import os, sys, shutil, json, time, sqlite3, subprocess as sp, urllib.request, urllib.error, webbrowser, socket, tempfile, ctypes
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def require_free():
    for port in (3000, 8000):
        with socket.socket() as s:
            if s.connect_ex(("127.0.0.1", port)) == 0:
                raise RuntimeError(
                    f"Port {port} in use. Stop the old UI and API with Ctrl+C first."
                )


def import_data(old, dest):
    if old.is_symlink() or (old/"store.db").is_symlink():raise ValueError("Use the original directory.")
    old = old.resolve()
    if not (old / "store.db").is_file():
        raise ValueError("Choose the old AegisAI folder containing private/store.db.")
    if dest.exists():
        raise ValueError(
            "Destination private folder exists. Import only into a fresh installation."
        )
    if dest.resolve().is_relative_to(old):
        raise ValueError("Choose a different installation.")
    with tempfile.TemporaryDirectory(dir=dest.parent) as temp:
        stage = Path(temp) / "copy"
        stage.mkdir()
        with closing(sqlite3.connect(
            (old / "store.db").as_uri() + "?mode=ro", uri=True
        )) as source, closing(sqlite3.connect(stage / "store.db")) as target, target:
            source.backup(target)
            if (
                target.execute("pragma integrity_check").fetchone()[0] != "ok"
                or target.execute("pragma user_version").fetchone()[0] not in (1,2,3)
            ):
                raise ValueError("Expected a healthy local AegisAI database.")
            tables={r[0] for r in target.execute("select name from sqlite_master where type='table'")}
            if "jobs" in tables and target.execute("select 1 from jobs where payload is not null limit 1").fetchone():
                raise ValueError("Finish or cancel active jobs before copying.")
            target.execute("delete from sessions")
            if "recovery_codes" in tables:target.execute("delete from recovery_codes")
            for (key,) in target.execute("select id from docs"):
                if len(key) != 24 or any(c not in "0123456789abcdef" for c in key):
                    raise ValueError("Invalid file reference")
                file = old / key
                if file.is_symlink() or not file.is_file():
                    raise ValueError("Source file missing")
                shutil.copy2(file, stage / key)
        stage.rename(dest)


def ready(url, proc, seconds):
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    for _ in range(seconds * 2):
        if proc.poll() is not None:
            raise RuntimeError("Service stopped. Check the output above.")
        try:
            with opener.open(url, timeout=2) as r:
                if r.status == 200:
                    return
        except OSError:
            pass
        time.sleep(0.5)
    raise RuntimeError("Service did not start in time.")


def ram():
    if os.name != "nt":
        return None

    class Stats(ctypes.Structure):
        _fields_ = [("length", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [
            (k, ctypes.c_ulonglong)
            for k in ["total", "avail", "page", "free", "virtual", "unused", "ext"]
        ]

    m = Stats()
    m.length = ctypes.sizeof(m)
    if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)):
        return m.avail / 1024**3


def ollama_ready():
    opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        with opener.open("http://127.0.0.1:11434/api/version",timeout=2) as response:
            return response.status == 200
    except OSError:
        return False


def ensure_server(exe, managed):
    if ollama_ready():
        return
    print("Starting local Ollama server...", flush=True)
    proc=sp.Popen([exe, "serve"])
    managed.append(proc)
    for _ in range(60):
        if ollama_ready():
            return
        time.sleep(.5)
    raise RuntimeError("Ollama did not become ready on 127.0.0.1:11434. Open Ollama and retry.")


def local_request(route, payload=None):
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request("http://127.0.0.1:11434/api/" + route, data=data,
                                 headers={"Content-Type": "application/json"})
    with opener.open(req, timeout=90 if data else 5) as response:
        return json.load(response)


def check_model(name):
    cpu=name=="qwen3:1.7b"
    print("Testing local inference and checking model placement...", flush=True)
    try:
        result = local_request("generate", dict(model=name, prompt="Reply with OK.",
            stream=False, think=False, keep_alive="2m",
            options=dict(num_ctx=2048 if cpu else 4096,num_predict=12,num_thread=4 if cpu else 6,temperature=0,**({"num_gpu":0} if cpu else {}))))
        if not result.get("done") or not str(result.get("response") or "").strip():
            raise ValueError("Empty model response")
    except (OSError, ValueError, AttributeError, TypeError) as err:
        print("Local model test failed.", err, "Starting in Extractive mode. Restart to retry.")
        return False
    print("Local model responded.")
    if cpu:return True
    try:
        for item in local_request("ps")["models"]:
            if name in (item.get("name"), item.get("model")):
                memory = item.get("size_vram")
                if type(memory) is int and memory >= 0:
                    print(f"Model allocation in GPU memory: {memory / 1048576:.1f} MiB"
                          if memory else "No GPU memory allocated to this model. Check NVIDIA drivers.")
                    return True
    except (OSError, KeyError, ValueError, AttributeError, TypeError):
        pass
    print("GPU allocation unknown. Check ollama ps after asking a question.")
    return True


def main(managed):
    os.chdir(ROOT)
    require_free()
    # Windows launchers always use the installed local store.
    for key in ("AEGIS_DATABASE_URL","AEGIS_WORKERS","GGUF","OLLAMA_MODEL","AEGIS_DEVICE"):
        os.environ.pop(key,None)
    action = sys.argv[1] if len(sys.argv) > 1 else "normal"
    if action == "import":
        old = Path(input("Enter the old folder containing private: ").strip().strip('"'))
        if (old/"AegisAI-RTX"/"private"/"store.db").is_file():old=old/"AegisAI-RTX"
        import_data(old / "private", ROOT / "private")
        print(
            "Data copied. Registered users can sign in again. Expired or temporary demos cannot be restored through login."
        )
        return
    os.environ.update(
        OPENBLAS_NUM_THREADS="1",
        NEXT_TELEMETRY_DISABLED="1",
        TOKENIZERS_PARALLELISM="false",
        PYTHONPATH=str(ROOT),
        DATA_DIR=str(ROOT / "private"),
        MODEL_DIR=str(ROOT / "models"),
        API_URL="http://127.0.0.1:8000",
    )
    py = ROOT / ".venv/Scripts/python.exe"
    npm = shutil.which("npm.cmd")
    node = shutil.which("node.exe")
    if not npm or not node:
        raise RuntimeError("Install Node.js 22 with npm.")
    config = ROOT / ".venv/ai-model"
    if action in ("ai","rtx"):
        exe = shutil.which("ollama.exe")
        if not exe:
            raise RuntimeError(
                "Install and open Ollama for Windows from https://ollama.com/download/windows then retry."
            )
        name = "qwen3:4b" if action=="rtx" else "qwen3:1.7b"
        os.environ["OLLAMA_HOST"]="127.0.0.1:11434"
        ensure_server(exe, managed)
        print("Checking local model",name,"and downloading it if missing.")
        if sp.run([exe, "show", name], stdout=sp.DEVNULL).returncode:
            sp.check_call([exe, "pull", name])
    print("[1/4] Checking Python and local AI settings", flush=True)
    if not py.exists():
        sp.check_call([sys.executable, "-m", "venv", ".venv"])
    if action in ("ai","rtx"):
        config.write_text(name)
    if action == "lite":
        os.environ.pop("GGUF", None)
        os.environ.pop("OLLAMA_MODEL", None)
    elif config.exists() and config.read_text().strip() in ("qwen3:1.7b","qwen3:4b"):
        free = ram()
        if free is not None and free < 4:
            print(
                "Under 4 GiB currently available. Starting with extracts only. Close unused apps and restart to enable AI."
            )
            os.environ.pop("OLLAMA_MODEL", None)
            os.environ.pop("GGUF", None)
        else:
            selected=config.read_text().strip()
            os.environ["OLLAMA_MODEL"]=selected
            os.environ["AEGIS_DEVICE"]="auto" if selected=="qwen3:4b" else "cpu"
            if selected=="qwen3:1.7b":
                os.environ.update(AI_CONTEXT="2048",ANSWER_TOKENS="256",AI_THREADS="4",EMBED_BATCH="4")
                print("Qwen3 1.7B selected for CPU. One request at a time.")
            if selected=="qwen3:4b":
                os.environ.update(AI_CONTEXT="4096",ANSWER_TOKENS="256",AI_THREADS="6")
                print("Qwen3 4B ready for automatic device selection. AI Workspace will select Ollama after the startup test.")
    stamp = ROOT / ".venv/installed"
    if (
        not stamp.exists()
        or stamp.stat().st_mtime < Path("requirements.lock").stat().st_mtime
    ):
        sp.check_call([py, "-m", "pip", "install", "-r", "requirements.lock"])
        stamp.touch()
    print("[2/4] Checking embedding and reranking models", flush=True)
    if sp.run([py, "scripts/models.py"]).returncode:
        raise RuntimeError(
            "Model download failed. Check connectivity and free storage. Existing data was not reindexed."
        )
    print("[3/4] Preparing web interface", flush=True)
    web = ROOT / "frontend"
    if not (web / "node_modules/next").exists():
        sp.check_call([npm, "ci"], cwd=web)
    build = web / ".next/BUILD_ID"
    if not build.exists() or any(
        f.stat().st_mtime > build.stat().st_mtime
        for f in [
            web / "next.config.mjs",
            web / "package-lock.json",
            *list((web / "app").glob("*")),
        ]
    ):
        sp.check_call([npm, "run", "build"], cwd=web)
    print(
        "[4/4] Starting AegisAI. Keep this terminal open. Press Ctrl+C to stop both services.",
        flush=True,
    )
    if action in ("ai","rtx") and os.environ.get("OLLAMA_MODEL") and not check_model(name):
        os.environ.pop("OLLAMA_MODEL", None)
        os.environ.pop("AEGIS_DEVICE", None)
    check_stamp = ROOT / (".venv/p0-check-"+action)
    if action in ("ai","rtx","lite") and not check_stamp.exists() and (action=="lite" or os.getenv("OLLAMA_MODEL")):
        print("Checking evidence with a temporary synthetic workspace...", flush=True)
        if sp.run([py,"scripts/check_install.py"]).returncode == 0:
            check_stamp.touch()
        else:
            print("Automatic check incomplete. Continuing with app startup.")
    children = []
    try:
        children.append(
            sp.Popen(
                [
                    py,
                    "-m",
                    "uvicorn",
                    "backend.app.main:app",
                    "--no-access-log",
                    "--host",
                    "127.0.0.1",
                ]
            )
        )
        ready("http://127.0.0.1:8000/health", children[0], 90)
        children.append(
            sp.Popen(
                [node, "node_modules/next/dist/bin/next", "start", "-H", "127.0.0.1"],
                cwd=web,
            )
        )
        ready("http://127.0.0.1:3000/", children[1], 60)
        webbrowser.open("http://127.0.0.1:3000/")
        while all(c.poll() is None for c in children):
            time.sleep(1)
        raise RuntimeError("AegisAI service stopped unexpectedly. Check the output above.")
    finally:
        for c in reversed(children):
            if c.poll() is None:
                c.terminate()


if __name__ == "__main__":
    managed=[]
    try:
        main(managed)
    except KeyboardInterrupt:
        pass
    except Exception as e:
        print("Setup stopped.", str(e))
        sys.exit(1)

    finally:
        for process in managed:
            if process.poll() is None:
                process.terminate()
