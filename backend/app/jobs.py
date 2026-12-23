"""Durable, single-process work queue for a local AegisAI installation."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import asynccontextmanager
import json, time, os
from pathlib import Path
from fastapi import Depends, File, Form, UploadFile, HTTPException
from pydantic import BaseModel, Field

pool = ThreadPoolExecutor(max_workers=1, thread_name_prefix="aegis-local")

def external():
    return os.getenv("AEGIS_WORKERS")=="external" and bool(os.getenv("AEGIS_DATABASE_URL"))

def mode():
    return "External workers" if external() else "Local worker"

def init(c):
    c.exec_driver_sql("""create table if not exists jobs(
        id text primary key,w text,u text,label text,state text,done integer,total integer,
        created real,detail text,payload blob,kind text)""")
    c.exec_driver_sql("create index if not exists jobs_scope on jobs(w,u,created)")

@asynccontextmanager
async def lifespan(app):
    from . import main as m
    with m.engine.begin() as c:
        ids=m.allrows(c,"select id from jobs where payload is not null order by created")
    for item in ([] if external() else ids):
        pool.submit(process,item["id"])
    yield

def actor(c, job):
    from . import main as m
    a=m.one(c,"select u,w,role,users.name as name,impact from members join users on u=users.id join spaces on w=spaces.id where w=? and u=?",job["w"],job["u"])
    m.check(a,"Membership changed",403)
    m.allow(a,"Analyst")
    return a

def progress(c, key, state, done, message="", final=False):
    from . import main as m
    if not m.run(c,"update jobs set state=?,done=?,detail=?,payload=case when ? then null else payload end where id=? and payload is not null",
                 state,done,message,final,key).rowcount:
        raise InterruptedError

def process(key):
    from . import main as m
    doc_id=None
    try:
        with m.engine.begin() as c:
            job=m.one(c,"select * from jobs where id=? and payload is not null",key)
            if not job:return
            actor(c, job)
            batch=job["kind"]=="Batch"
            progress(c,key,"Comparing" if batch else "Extracting",job["done"])
        if batch:
            work=json.loads(job["payload"])
            for i,target in enumerate(work["targets"]):
                if i<job["done"]:continue
                with m.engine.begin() as c:
                    a=actor(c,job)
                    w=a["w"]
                    progress(c,key,"Comparing",i)
                    m.permitted(c,a,work["reference"],target)
                    ref=m.getdoc(c,w,work["reference"])
                    other=m.getdoc(c,w,target)
                    n=m.assess(c,w,ref,other,work["category"],work["impact"])
                    m.log(c,a,f"Batch compared {target} · {n} new check{'' if n == 1 else 's'}")
                    progress(c,key,"Comparing",i+1)
            with m.engine.begin() as c:
                progress(c,key,"Ready",job["total"],"Existing decisions preserved",True)
            return
        doc_id=m.uid()
        rows=m.chunks(job["payload"],job["label"],Path(job["label"]).stem,doc_id)
        with m.engine.begin() as c:
            progress(c,key,"Indexing",1)
        m.index(rows)
        with m.engine.begin() as c:
            a=actor(c,job)
            progress(c,key,"Ready",2,"1 passage indexed" if len(rows)==1 else f"{len(rows)} passages indexed",True)
            m.ingest(c,a["w"],job["label"],job["kind"],job["payload"],prepared=(doc_id,rows))
            m.log(c,a,"Indexed background document")
        doc_id=None
    except InterruptedError:
        return
    except Exception as err:
        detail=err.detail if isinstance(err,HTTPException) else "Unable to process. Check the file, document access and OCR configuration."
        with m.engine.begin() as c:
            m.run(c,"update jobs set state='Failed',detail=?,payload=null where id=? and payload is not null",detail,key)
    finally:
        if doc_id:
            (m.base/doc_id).unlink(missing_ok=True)

class Batch(BaseModel):
    reference: str
    targets: list[str]=Field(min_length=1,max_length=100)
    category: str=""

def register(app):
    from . import main as m
    def enqueue(a,label,kind,total,data):
        key=m.uid()
        with m.engine.begin() as c:
            m.run(c,"begin immediate")
            actor(c,a)
            count=m.one(c,"select count(*) n from jobs where w=? and payload is not null",a["w"])["n"]
            m.check(count<12,"Queue is full. Retry when another job finishes.",429)
            m.run(c,"insert into jobs values(?,?,?,?,?,?,?,?,?,?,?)",key,a["w"],a["u"],label,"Queued",0,total,time.time(),"",data,kind)
            m.run(c, "delete from jobs where w=? and u=? and payload is null and id not in (select id from jobs where w=? and u=? order by created desc limit 100)", a["w"],a["u"],a["w"],a["u"])
            m.log(c,a,"Queued "+kind)
        if not external():pool.submit(process,key)
        return {"id":key}

    @app.get("/api/jobs")
    def jobs(a=Depends(m.who),c=Depends(m.db)):
        return m.allrows(c,"select id,label,state,done,total,created,detail,kind from jobs where w=? and u=? order by (payload is not null) desc,created desc limit 20",a["w"],a["u"])

    @app.post("/api/jobs/upload",status_code=202)
    def upload(file: UploadFile=File(),kind:str=Form("Contract"),a=Depends(m.who)):
        m.allow(a,"Analyst")
        name=Path(file.filename or "").name
        m.check(kind in ["Policy","Contract","DPA","SLA","Agreement","Regulation"] and 0<len(name)<200,"Invalid metadata",422)
        data=file.file.read(8388609)
        if m.cloud.enabled():
            m.check(len(data) <= 4194304, "Cloud uploads are limited to 4 MB.", 413)
        m.check(0<len(data)<=8388608,"Choose a nonempty file up to 8 MB.",422)
        return enqueue(a,name,kind,2,data)

    @app.post("/api/jobs/batch",status_code=202)
    def batch(p:Batch,a=Depends(m.who),c=Depends(m.db)):
        m.allow(a,"Analyst")
        ids={r["id"] for r in m.allrows(c,"select id from docs where w=?",a["w"])}
        targets=list(dict.fromkeys(p.targets))
        m.permitted(c,a,p.reference,*targets)
        m.check(p.reference in ids and p.reference not in targets and set(targets)<=ids,"Check selected documents.",422)
        m.check(not p.category or p.category in m.topics,"Invalid category",422)
        data=json.dumps(dict(reference=p.reference,targets=targets,category=p.category,impact=a["impact"])).encode()
        return enqueue(a,"Policy review · "+(p.category or "All categories"),"Batch",len(targets),data)

    @app.post("/api/jobs/{key}/cancel")
    def cancel(key:str,a=Depends(m.who),c=Depends(m.db)):
        m.check(m.run(c,"update jobs set state='Cancelled',payload=null,detail='Completed steps retained' where id=? and u=? and w=? and payload is not null",key,a["u"],a["w"]).rowcount,"Active job unavailable",404)
        m.log(c,a,"Cancelled background job")
        return {"id":key}
