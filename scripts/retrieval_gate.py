"""Explicitly fail if neural models silently fall back to lexical scoring."""
from backend.app import retrieval as r
import numpy as np,json
from pathlib import Path
if not r.dense() or not (r.ROOT/"rerank/model_quantized.onnx").is_file():raise RuntimeError("Load both local models")
rows=[dict(doc="probe",title="Service",id=str(i),text=t) for i,t in enumerate([
    "Perform a backup every 12 hours.","Delete customer data within 20 days.","Passwords require twelve characters."])]
calls=[]
original=r.predict
def trace(name,items):
    calls.append(name)
    return original(name,items)
r.predict=trace
r.index(rows)
vectors=np.array([x["vector"] for x in rows])
assert vectors.shape==(3,384) and np.isfinite(vectors).all() and np.all(np.linalg.norm(vectors,axis=1)>0)
out={}
for mode in ("Vector","Hybrid","Reranked"):
    calls.clear()
    hit=r.retrieve(rows,"How frequently should we perform a backup?",mode,1)
    assert hit[0]["id"]=="0" and "bge" in calls
    if mode=="Reranked":assert "rerank" in calls
    out[mode]=dict(first=hit[0]["id"],models=list(calls))
Path("benchmarks/p0/retrieval.json").write_text(json.dumps(dict(dimensions=384,results=out),indent=2))
