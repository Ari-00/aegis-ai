"""Use only on an empty, disposable test cluster with shared temporary DATA_DIR."""
import json, os, subprocess, sys, time, uuid
from pathlib import Path
from fastapi.testclient import TestClient
assert os.environ.get("AEGIS_TEST_DATABASE_URL")==os.environ["AEGIS_DATABASE_URL"]
assert os.environ["DATA_DIR"] and os.environ["AEGIS_WORKERS"]=="external"
from backend.app import main as m
with m.engine.begin() as c:
    assert not m.run(c,"select count(*) from users").scalar()
    versions=[m.run(c,sql).scalar() for sql in ("show server_version","select extversion from pg_extension where extname='vector'")]
def register():
    client=TestClient(m.app,headers={"x-aegis":"1"})
    client.post("/api/auth/register",json={"email":uuid.uuid4().hex+"@example.org","password":uuid.uuid4().hex}).raise_for_status()
    return client
client=register()
def state():
    return client.get("/api/state").raise_for_status().json()
def wait(n):
    for _ in range(120):
        rows=client.get("/api/jobs").raise_for_status().json()
        assert not any(j["state"]=="Failed" for j in rows),rows
        if len(rows)==n and all(j["state"]=="Ready" for j in rows):return
        time.sleep(.4)
    raise TimeoutError(rows)
for i in range(8):
    client.post("/api/jobs/upload",files={"file":(f"Sample{i}.txt",f"Complete a backup every {24+i} hours.")}).raise_for_status()
assert not state()["docs"]
workers=[]
try:
    for _ in range(2):
        workers.append(subprocess.Popen([sys.executable,"-m","backend.worker"]))
    wait(8)
    docs=sorted(state()["docs"],key=lambda d:d["title"])
    assert len(docs)==8
    ids=[d["id"] for d in docs]
    for _ in range(2):
        client.post("/api/jobs/batch",json={"reference":ids[0],"targets":ids[1:]}).raise_for_status()
    wait(10)
    assert len(state()["findings"])==7
    q=dict(q="How often must we complete a backup?",mode="Vector",ids=[ids[3]])
    r=client.post("/api/ask",json=q).raise_for_status().json()
    assert "Scoped pgvector candidates" in r["steps"] and [h["doc"] for h in r["hits"]]==[ids[3]]
    other=register()
    assert other.post("/api/ask",json=q).status_code==403
    assert other.get("/api/jobs").json()==[]
    assert all(p.poll() is None for p in workers)
    with m.engine.begin() as c:
        assert m.run(c,"select count(*) from passages").scalar()==8
        assert not m.run(c,"select count(*) from jobs where payload is not null").scalar()
        assert m.run(c,"select count(*) from events where action='Indexed background document'").scalar()==8
        m.run(c,"delete from docs where id=?",ids[0])
        assert m.run(c,"select count(*) from passages").scalar()==7
    print(json.dumps(dict(postgres=versions[0],pgvector=versions[1],workers=2,uploads=8,overlapping_batches=2,unique_checks=7,scoped_vector=True,cascade=True,isolated=True)))
finally:
    for p in workers:p.terminate()
    for p in workers:p.wait(timeout=30)
