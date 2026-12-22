import httpx, os, sys, time, tempfile, uuid, subprocess, asyncio, json
from scripts.mcp_client import demo
from pathlib import Path

with tempfile.TemporaryDirectory() as tmp:
    s = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "backend.app.main:app", "--no-access-log"],
        env={**os.environ, "DATA_DIR": tmp},
    )
    try:
        with httpx.Client(
            trust_env=False,
            base_url="http://127.0.0.1:8000/api/",
            headers={"x-aegis": "1"},
        ) as c:
            for i in range(90):
                try:
                    if c.get("state").status_code == 401:
                        break
                except Exception:
                    time.sleep(0.5)
            os.environ["AEGIS_EMAIL"] = "reader@example.org"
            os.environ["AEGIS_PASSWORD"] = uuid.uuid4().hex
            c.post(
                "auth/register",
                json=dict(
                    email=os.environ["AEGIS_EMAIL"],
                    password=os.environ["AEGIS_PASSWORD"],
                ),
            ).raise_for_status()
            c.post(
                "upload",
                files={"file": ("backup.txt", "Complete a backup every 24 hours.")},
            ).raise_for_status()
            result = asyncio.run(demo())
            assert result["results"][0]["text"] == "Complete a backup every 24 hours."
            Path("benchmarks/raw-results/mcp.json").write_text(json.dumps(result))
    finally:
        s.terminate()
