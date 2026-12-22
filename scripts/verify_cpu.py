"""Run a synthetic CPU-only regression on a local Qwen3-1.7B Q8 GGUF file."""
from pathlib import Path
import hashlib,json,os,tempfile,sys
os.environ.pop("AEGIS_DATABASE_URL",None)
os.environ.pop("AEGIS_WORKERS",None)
path=Path(sys.argv[1]).resolve()
with path.open('rb') as stream:
    if hashlib.file_digest(stream,'sha256').hexdigest()!='061b54daade076b5d3362dac252678d17da8c68f07560be70818cace6590cb1a':
        raise ValueError("Expected official Qwen3-1.7B-Q8_0.gguf")
os.environ.update(GGUF=str(path),AI_THREADS="4",AI_CONTEXT="2048",ANSWER_TOKENS="256")
from scripts.check_install import question
from fastapi.testclient import TestClient
with tempfile.TemporaryDirectory() as tmp:
    os.environ["DATA_DIR"]=tmp
    from backend.app.main import app,engine
    results=[]
    try:
        with TestClient(app,headers={"x-aegis":"1"}) as c:
            c.post("/api/auth/demo",json={}).raise_for_status()
            for q in [question,"How often must Cobalt complete a backup?","What is the company's employee salary structure?",question]:
                r=c.post("/api/ask",json=dict(q=q,k=4,mode="Agentic",model="Qwen Local")).raise_for_status().json()
                results.append({key:r.get(key) for key in ("q","cache","ms","tokens","kind","answer","warning","comparison","claims","hits")})
                print(r["kind"],r["cache"],r["ms"],r["warning"],flush=True)
                Path("benchmarks/p0/cpu.json").write_text(json.dumps(results,indent=2))
    finally:engine.dispose()
    assert results[0]["kind"]=="Generated draft" and results[0]["tokens"]>0
    assert sorted((i["hours"],i["delta"]) for i in results[0]["comparison"]["items"])==[(24,0),(24,0),(48,24)]
    assert results[2]["kind"]=="No evidence" and not results[2]["hits"]
    assert results[3]["cache"]=="Exact"
