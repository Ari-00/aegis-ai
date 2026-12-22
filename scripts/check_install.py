"""Local end-to-end application API check using temporary synthetic data only."""
import os, sys, tempfile, json, time
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
os.chdir(root)
os.environ.pop("AEGIS_DATABASE_URL",None)
os.environ.pop("AEGIS_WORKERS",None)
os.environ.update(OPENBLAS_NUM_THREADS="1", TOKENIZERS_PARALLELISM="false")
question=("Compare the backup requirements of Northstar and Meridian. Identify compliance conflicts "
          "against the internal security standard, calculate the difference in hours, and provide supporting document citations.")

def run():
    from fastapi.testclient import TestClient
    from backend.app.main import app, engine
    report={"release":"4.1","synthetic":True,"platform":sys.platform,"model":os.getenv("OLLAMA_MODEL","Extractive")}
    try:
        with TestClient(app,headers={"x-aegis":"1"}) as client:
            client.post("/api/auth/demo", json={}).raise_for_status()
            def check(model,q=question):
                start=time.perf_counter()
                r=client.post("/api/ask",json=dict(q=q,k=4,mode="Agentic",model=model)).raise_for_status().json()
                result={k:r.get(k) for k in ["cache","modelName","vramMiB","tokens","timing","kind","warning","comparison","answer"]}
                result["sources"]=[[h["title"],h["section"]] for h in r["hits"]]
                result["claim_sources"]=[x["source"] for x in r.get("claims",[])]
                result["wall_ms"]=round((time.perf_counter()-start)*1000)
                return result
            base=report["extractive"]=check("Extractive")
            items=(base.get("comparison") or {}).get("items",[])
            report["interval_check"]=sorted((r["title"],r["hours"],r["delta"]) for r in items)==[
                ("Internal Security Standard",24,0),("Meridian Data Processing Addendum",24,0),("Northstar Master Agreement",48,24)]
            expected=[["Internal Security Standard",7],["Meridian Data Processing Addendum",7],["Northstar Master Agreement",6]]
            report["citation_check"]=sorted(base["sources"])==expected
            report["cache_check"]=check("Extractive")["cache"]=="Exact"
            report["abstention_check"]=check("Extractive","What is the company's employee salary structure?")["kind"]=="No evidence"
            if os.getenv("OLLAMA_MODEL"):
                draft=report["local"]=check("Ollama")
                report["fresh_draft"]=bool(draft["cache"]=="Miss" and draft["tokens"] and draft["kind"]=="Generated draft")
                report["draft_sources"]=sorted(draft["sources"])==expected and set(draft["claim_sources"])=={1,2,3}
                report["draft_intervals"]=bool(report["interval_check"] and draft["comparison"]==base["comparison"])
                report["draft_abstains"]=check("Ollama","What is the company's employee salary structure?")["kind"]=="No evidence"
                if os.getenv("AEGIS_DEVICE")=="auto":report["vram_observed"]=(draft.get("vramMiB") or 0)>0
            return report
    finally:
        engine.dispose()

if __name__=="__main__":
    with tempfile.TemporaryDirectory() as tmp:
        os.environ["DATA_DIR"]=tmp
        report=run()
    path=root/"private"/"synthetic-check.json"
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(report,indent=2),encoding="utf8")
    print("Synthetic check results saved in",path)
    for key,value in report.items():
        if type(value) is bool and key!="synthetic": print(key, "PASS" if value else "NOT CONFIRMED")
    if not all(v for v in report.values() if type(v) is bool):sys.exit(1)
