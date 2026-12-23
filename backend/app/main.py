import os, re, time, json, hashlib, secrets, threading, collections
from pathlib import Path
from fastapi import (
    FastAPI,
    HTTPException,
    Request,
    Response,
    UploadFile,
    File,
    Form,
    Depends,
)
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from argon2 import PasswordHasher
from . import storage, cloud
from .storage import run
from .generation import providers, THREADS, CTX, BATCH, LIMIT
from .analysis import compare, topics
from .ingestion import chunks, ocr_data
from . import jobs
from .corpus import sample
from .retrieval import ask, index, public, dense, MODES, ROOT

cloud.validate()
base = Path(os.getenv("DATA_DIR", "private"))
base.mkdir(mode=0o700, exist_ok=True)
engine = storage.connect(base)
app = FastAPI(title="AegisAI", version="4.1", lifespan=jobs.lifespan)
ph = PasswordHasher()


def uid():
    return secrets.token_hex(12)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def allrows(c, s, *args):
    return [dict(r) for r in run(c, s, *args).mappings()]


def one(c, s, *args):
    x = allrows(c, s, *args)
    return x[0] if x else None


def check(ok, msg="Access denied", code=403):
    if not ok:
        raise HTTPException(code, msg)


def db():
    with engine.begin() as c:
        yield c


with engine.begin() as c:
    if storage.postgres(c):
        storage.initialize(c)
    else:
        for t in [
            "users(id primary key,email unique,name,password)",
            "spaces(id primary key,name,demo,impact)",
            "members(w,u,role,primary key(w,u))",
            "sessions(token primary key,u,w,expires)",
            "docs(id primary key,w,title,kind,filename,version,digest,rows,created,encoder,unique(w,digest))",
            "findings(id primary key,w,ref,target,detail,status,note,override,reviewer,created,unique(w,ref,target,id))",
            "events(w,actor,action,created,ms)",
            "assignments(w,finding,u,primary key(w,finding))",
            "approvals(w,digest,actor,created,primary key(w,digest))",
            "chats(id primary key,w,u,result,created)",
        ]:
            run(c, "create table if not exists " + t)
        jobs.init(c)
        version = run(c, "pragma user_version").scalar()
        if version > 3:
            raise RuntimeError("Unsupported database version")
        run(
            c,
            "create table if not exists decisions(w,finding,actor,status,note,score,created)",
        )
        if version < 2:
            run(
                c,
                "insert into decisions select w,id,reviewer,status,note,coalesce(override,score),NULL from (select *,json_extract(detail,'$.score') score from findings) where reviewer<>''",
            )
    run(c,"create table if not exists restricted_docs(w text,doc text,primary key(w,doc))")
    run(c,"create table if not exists recovery_codes(u text primary key,digest text,expires double precision)")
    if not storage.postgres(c):
        run(c,"pragma user_version=3")
    else:
        run(c,"insert into schema_releases(version) values(2) on conflict do nothing")
hits = collections.defaultdict(collections.deque)


@app.middleware("http")
async def guard(req: Request, next):
    if req.url.path != "/health" and not cloud.allowed(req):
        return Response(status_code=403)
    if req.method != "GET" and req.headers.get("x-aegis") != "1":
        return Response(status_code=403)
    if int(req.headers.get("content-length", "0") or 0) > 9 * 1024**2:
        return Response(status_code=413)
    if req.url.path == "/health":
        return await next(req)
    key = (req.client.host if req.client else "", req.url.path.startswith(("/api/auth","/api/account")))
    now = time.time()
    bucket = hits[key]
    while bucket and bucket[0] < now - 60:
        bucket.popleft()
    if len(bucket) >= (20 if key[1] else 300):
        return Response(status_code=429)
    bucket.append(now)
    res = await next(req)
    res.headers.update(
        {
            "X-Content-Type-Options": "nosniff",
            "Cache-Control": "no-store",
            "Referrer-Policy": "no-referrer",
            "X-Frame-Options": "SAMEORIGIN",
        }
    )
    return res


def who(req: Request, c=Depends(db)):
    a = one(
        c,
        "select u,w,role,email,users.name,spaces.name as space,demo,impact from sessions join members using(u,w) join spaces on spaces.id=w join users on users.id=u where token=? and expires>?",
        sha(req.cookies.get("aegis", "").encode()),
        time.time(),
    )
    check(a, "Sign in required", 401)
    return a


def log(c, a, act, start=None):
    run(
        c,
        "insert into events values(?,?,?,?,?)",
        a["w"],
        a["name"],
        act,
        time.time(),
        round((time.perf_counter() - start) * 1000, 2) if start else None,
    )


def allow(a, *roles):
    check(a["role"] in ("Admin", *roles))


def restricted(c,w):
    return {r[0] for r in run(c,"select doc from restricted_docs where w=?",w)}

def hidden(c,a):
    return set() if a["role"]=="Admin" else restricted(c,a["w"])

def permitted(c,a,*ids):
    check(not hidden(c,a).intersection(ids),"Document unavailable",404)

def chat_visible(item,denied):
    if not denied:return True
    # A query or comparison may mention selected documents outside its top hits.
    return "sourceIds" in item and not denied.intersection(item["sourceIds"])

def visible_findings(c,a):
    denied=hidden(c,a)
    return [f for f in findings(c,a["w"]) if not denied.intersection((f["ref"],f["target"]))]

def docs(c, w, denied=()):
    ds = allrows(c, "select * from docs where w=? order by created desc", w)
    ds=[d for d in ds if d["id"] not in denied]
    for d in ds:
        d["rows"] = json.loads(d["rows"])
    return ds


def getdoc(c, w, id):
    d = one(c, "select * from docs where w=? and id=?", w, id)
    check(d, "Document unavailable", 404)
    d["rows"] = json.loads(d["rows"])
    return d


def encoder():
    if cloud.enabled():
        return "Cloudflare BGE Small"
    return "BGE Small" if dense() else "Hashing"


def ingest(c, w, name, kind, data,prepared=None):
    if cloud.enabled():
        check(len(data) <= 4194304, "Cloud uploads are limited to 4 MB.", 413)
    digest = sha(data)
    check(
        not one(c, "select id from docs where w=? and digest=?", w, digest),
        "Duplicate document",
        409,
    )
    id = prepared[0] if prepared else uid()
    title = Path(name).stem
    if storage.postgres(c):
        run(c,"select pg_advisory_xact_lock(hashtextextended(?, 944))", w+title)
    version = one(
        c,
        "select coalesce(max(version),0)+1 v from docs where w=? and title=?",
        w,
        title,
    )["v"]
    try:
        rows = prepared[1] if prepared else chunks(data, name, title, id)
    except Exception:
        raise HTTPException(
            422, "Check the file format and OCR. Cloud limits are 25 PDF pages and 160 passages." if cloud.enabled() else "Unsupported, empty or unreadable document. Check OCR and size limits."
        )
    if not prepared:
        index(rows)
    run(
        c,
        "insert into docs values(?,?,?,?,?,?,?,?,?,?)",
        id,
        w,
        title,
        kind,
        name,
        version,
        digest,
        json.dumps(rows),
        time.time(),
        encoder(),
    )
    storage.update_vectors(c,w,id,rows)
    if cloud.enabled():
        cloud.original("POST", w, id, data)
    else:
        (base / id).write_bytes(data)
    return getdoc(c, w, id)


def assess(c, w, r, d, category="", impact=0):
    check(r["id"] != d["id"], "Choose different documents", 422)
    n = 0
    for f in compare([public(row) for row in r["rows"]], [public(row) for row in d["rows"]], category, impact):
        digest = sha((r["id"] + d["id"] + f["category"] + str(impact)).encode())[:16]
        n += run(
            c,
            "insert or ignore into findings values(?,?,?,?,?,?,?,?,?,?)",
            digest,
            w,
            r["id"],
            d["id"],
            json.dumps(f),
            "Matched" if f["classification"] == "Consistent" else "Pending review",
            "",
            None,
            "",
            time.time(),
        ).rowcount
    return n


def space(c, u, name, demo=False):
    w = uid()
    run(c, "insert into spaces values(?,?,?,0)", w, name, int(demo))
    run(c, "insert into members values(?,?,?)", w, u, "Admin")
    if demo:
        start = time.perf_counter()
        for i, (title, kind, lines) in enumerate(sample(4) if cloud.enabled() else sample()):
            d = ingest(c, w, title + ".txt", kind, "\n".join(lines).encode())
            if not i:
                r = d
            else:
                assess(c, w, r, d)
        log(
            c,
            dict(w=w, name="System"),
            "Indexed synthetic corpus and assessed contracts",
            start,
        )
    return w


class Credentials(BaseModel):
    email: str = Field(default="", max_length=180)
    password: str = Field(default="", max_length=160)
    name: str = Field(default="", max_length=60)
    code: str = Field(default="",max_length=100)

@app.post("/api/account/recovery-code")
def issue_code(p: Credentials,a=Depends(who),c=Depends(db)):
    user=one(c,"select password from users where id=?",a["u"])
    check(user and user["password"],"Persistent account required",403)
    try:
        ph.verify(user["password"],p.password)
    except Exception:
        raise HTTPException(401,"Invalid credentials")
    code=secrets.token_urlsafe(32)
    run(c,"insert into recovery_codes values(?,?,?) on conflict(u) do update set digest=excluded.digest,expires=excluded.expires",
        a["u"],sha(code.encode()),time.time()+30*86400)
    log(c,a,"Recovery code rotated")
    return {"code":code}


@app.post("/api/auth/{action}")
def auth(action: str, p: Credentials, res: Response, req: Request, c=Depends(db)):
    token = sha(req.cookies.get("aegis", "").encode())
    if action == "logout":
        run(c, "delete from sessions where token=?", token)
        res.delete_cookie("aegis")
        return {}
    email = p.email.lower().strip()
    check(action in ("demo","login","register","recover"),"Unknown account action",404)
    if action=="recover":
        check(len(p.password)>=10,"Use at least 10 characters",422)
        user=one(c,"select id from users where email=? and password is not null",email)
        check(user and run(c,"delete from recovery_codes where u=? and digest=? and expires>?",user["id"],sha(p.code.strip().encode()),time.time()).rowcount,"Invalid or expired code",401)
        u=user["id"]
        run(c,"update users set password=? where id=?",ph.hash(p.password),u)
        run(c,"delete from sessions where u=?",u)
        w=one(c,"select w from members where u=? and role='Admin' order by w",u)["w"]
        log(c,dict(w=w,name=email),"Password reset and sessions revoked")
    elif action == "demo":
        check(os.getenv("DEMO", "1") == "1", "Demo disabled", 401)
        u = uid()
        run(
            c,
            "insert into users values(?,?,?,?)",
            u,
            u + "@demo.invalid",
            "Sarah Chen",
            None,
        )
        w = space(c, u, "Demo Workspace", True)
    elif action == "register":
        check(os.getenv("REGISTER", "1") == "1")
        check(
            re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email) and len(p.password) >= 10,
            "Use a valid email and 10+ characters",
            422,
        )
        check(
            not one(c, "select id from users where email=?", email),
            "Account unavailable",
            409,
        )
        u = uid()
        run(
            c,
            "insert into users values(?,?,?,?)",
            u,
            email,
            p.name.strip() or email.split("@")[0],
            ph.hash(p.password),
        )
        w = space(c, u, "My Workspace")
    else:
        user = one(c, "select * from users where email=?", email)
        try:
            ph.verify(user["password"], p.password)
        except Exception:
            raise HTTPException(401, "Invalid credentials")
        u = user["id"]
        w = one(c, "select w from members where u=?", u)["w"]
    raw = secrets.token_urlsafe(32)
    run(c, "delete from sessions where token=? or expires<?", token, time.time())
    run(
        c,
        "insert into sessions values(?,?,?,?)",
        sha(raw.encode()),
        u,
        w,
        time.time() + 3600,
    )
    res.set_cookie(
        "aegis",
        raw,
        max_age=3600,
        httponly=True,
        samesite="strict",
        secure=cloud.enabled() or os.getenv("HTTPS") == "1",
    )
    return {"ok": True}


def findings(c, w):
    result=allrows(c, "select * from findings where w=? order by created desc", w)
    for item in result:
        detail=json.loads(item.pop("detail"))
        for key in ("requirement","clause"):
            if detail.get(key):
                detail[key]=public(detail[key])
        item.update(detail)
    return result


def report_state(c,w):
    rows=allrows(c,"select id,status,note,override,reviewer,created from findings where w=? order by id",w)
    change=one(c,"select max(created) as stamp from decisions where w=?",w)
    docs=allrows(c,"select id,digest from docs where w=? order by id",w)
    digest=sha(json.dumps([rows,change,docs],sort_keys=True).encode())
    outstanding=sum(r["status"] not in {"Approved","Rejected","Matched","Archived"} for r in rows)
    approved=one(c,"select actor,created from approvals where w=? and digest=?",w,digest)
    return dict(digest=digest,outstanding=outstanding,approval=approved,count=len(rows))


@app.get("/api/state")
def state(a=Depends(who), c=Depends(db)):
    w = a["w"]
    denied=hidden(c,a)
    ds = docs(c, w, denied)
    for d in ds:
        d["rows"] = [public(r) for r in d["rows"]]
    private=restricted(c,w)
    for d in ds:d["restricted"]=d["id"] in private
    fs = visible_findings(c,a)
    visible={f["id"] for f in fs}
    assigned={r["finding"]:r for r in allrows(c,"select finding,u,name from assignments join users on users.id=assignments.u where w=?",w)}
    for f in fs:
        f["assignee"]=assigned.get(f["id"])
    return dict(
        report=report_state(c,w) if not denied else dict(restricted=True,approval=None,count=len(fs),digest="",outstanding=sum(f["status"] in ("Pending review","Needs clarification") for f in fs)),
        user=a,
        spaces=allrows(
            c, "select id,name from spaces join members on w=id where u=?", a["u"]
        ),
        docs=ds,
        findings=fs,
        topics=topics,
        modes=MODES,
        encoder=encoder(),
        models=providers(),
        runtime=dict(
            cloud=cloud.enabled(),
            cloudModel=cloud.MODEL if cloud.enabled() else None,
            database="PostgreSQL · pgvector" if storage.postgres(c) else "SQLite",
            worker=jobs.mode(),
            ocr=bool(ocr_data()),
            automatic=os.getenv("AEGIS_DEVICE")=="auto",
            threads=THREADS,
            context=CTX,
            batch=BATCH,
            limit=LIMIT,
            ollama=os.getenv("OLLAMA_MODEL") if "Ollama" in providers() else None,
        ),
        decisions=[r for r in allrows(
            c, "select *,lag(status) over (partition by finding order by created,rowid) as previous from decisions where w=? order by created desc,rowid desc", w
        ) if r["finding"] in visible],
        chats=[
            dict(id=r["id"], **json.loads(r["result"]))
            for r in allrows(
                c,
                "select * from chats where w=? and u=? order by created desc limit 50",
                w,
                a["u"],
            ) if chat_visible(json.loads(r["result"]),denied)
        ],
        events=[] if denied else allrows(
            c, "select * from events where w=? order by created desc limit 150", w
        ),
        members=(
            allrows(c, "select u,name,role from members join users on u=id where w=?", w)
            if a["role"] == "Admin"
            else []
        ),
    )


@app.post("/api/upload")
def upload(
    file: UploadFile = File(),
    kind: str = Form("Contract"),
    private: bool = Form(False),
    a=Depends(who),
    c=Depends(db),
):
    allow(a, "Analyst")
    start = time.perf_counter()
    check(
        kind in ["Policy", "Contract", "DPA", "SLA", "Agreement", "Regulation"]
        and 0 < len(file.filename or "") < 200,
        "Invalid metadata",
        422,
    )
    if private:allow(a)
    d = ingest(c, a["w"], Path(file.filename).name, kind, file.file.read(8388609))
    if private:run(c,"insert into restricted_docs values(?,?)",a["w"],d["id"])
    log(c, a, "Indexed document", start)
    return {"id": d["id"]}


@app.get("/api/file/{id}")
def file(id: str, a=Depends(who), c=Depends(db)):
    permitted(c,a,id)
    d = getdoc(c, a["w"], id)
    if cloud.enabled():
        from urllib.parse import quote
        pdf = d["filename"].lower().endswith(".pdf")
        disposition = "inline" if pdf else "attachment"
        return Response(cloud.original("GET", a["w"], d["id"]),
            media_type="application/pdf" if pdf else "application/octet-stream",
            headers={"Content-Disposition": disposition + "; filename*=UTF-8''" + quote(d["filename"], safe="")})
    return FileResponse(
        base / id,
        filename=d["filename"],
        content_disposition_type=(
            "inline" if d["filename"].lower().endswith(".pdf") else "attachment"
        ),
    )


class Action(BaseModel):
    id: str = Field("", max_length=100)
    value: str = Field("", max_length=500)
    extra: str = Field("", max_length=500)
    number: int = Field(0, ge=0, le=25)


@app.post("/api/do/{action}")
def execute(action: str, p: Action, req: Request, a=Depends(who), c=Depends(db)):
    w = a["w"]
    start = time.perf_counter()
    v = p.value.strip()
    if action in ["new", "switch"]:
        if action == "new":
            check(0 < len(v) < 50, "Enter a workspace name", 422)
            dest = space(c, a["u"], v)
        else:
            dest = p.id
        check(one(c, "select role from members where w=? and u=?", dest, a["u"]))
        run(
            c,
            "update sessions set w=? where token=?",
            dest,
            sha(req.cookies["aegis"].encode()),
        )
    elif action == "invite":
        allow(a)
        user = one(c, "select id from users where email=?", v.lower())
        check(
            user
            and user["id"] != a["u"]
            and p.extra in ["Analyst", "Reviewer", "Remove"],
            "Check account and role",
            422,
        )
        run(c, "delete from members where w=? and u=?", w, user["id"])
        if p.extra!="Reviewer":
            run(c,"delete from assignments where w=? and u=?",w,user["id"])
        if p.extra != "Remove":
            run(c, "insert into members values(?,?,?)", w, user["id"], p.extra)
    elif action=="access":
        allow(a)
        check(v in {"admin","workspace"},"Invalid audience",422)
        getdoc(c,w,p.id)
        if v=="admin":
            run(c,"insert or ignore into restricted_docs values(?,?)",w,p.id)
            run(c,"delete from assignments where w=? and finding in (select id from findings where w=? and (ref=? or target=?))",w,w,p.id,p.id)
        else:
            run(c,"delete from restricted_docs where w=? and doc=?",w,p.id)

        action="Document audience changed to "+v
    elif action == "impact":
        allow(a)
        check(p.number <= 5)
        run(c, "update spaces set impact=? where id=?", p.number, w)
    elif action == "analyze":
        allow(a, "Analyst")
        permitted(c,a,p.id,v)
        ref = getdoc(c, w, p.id)
        target = getdoc(c, w, v)
        n = assess(c, w, ref, target, p.extra, a["impact"])
        log(c, a, "Compared clauses", start)
        return dict(
            message=(
                f"{n} new check{'' if n == 1 else 's'}. Existing decisions retained."
                if n
                else "No new checks. Verify reference wording or open existing results."
            )
        )
    elif action=="approve-report":
        allow(a,"Reviewer")
        check(not hidden(c,a),"Full access required")
        snapshot=report_state(c,w)
        check(snapshot["digest"]==p.id,"Report changed. Refresh first.",409)
        check(snapshot["count"] and not snapshot["outstanding"],"Resolve outstanding findings first.",409)
        check(not snapshot["approval"],"Already approved",409)
        run(c,"insert into approvals values(?,?,?,?)",w,p.id,a["name"],time.time())
        action="Approved report "+p.id[:12]
    elif action=="assign":
        allow(a)
        check(one(c,"select id from findings where w=? and id=?",w,p.id),"Unknown finding",404)
        if v:
            check(one(c,"select role from members where w=? and u=? and role in ('Admin','Reviewer')",w,v),"Select a workspace reviewer",422)
            run(c,"insert or replace into assignments values(?,?,?)",w,p.id,v)
        else:
            run(c,"delete from assignments where w=? and finding=?",w,p.id)
        action="Assigned "+p.id+" to "+(v or "shared queue")
    elif action == "review":
        allow(a, "Reviewer")
        check(any(f["id"]==p.id for f in visible_findings(c,a)),"Finding unavailable",404)
        assignee=one(c,"select u from assignments where w=? and finding=?",w,p.id)
        check(not assignee or a["role"]=="Admin" or a["u"]==assignee["u"],"Assigned to another reviewer")

        check(
            v
            in [
                "Approved",
                "Rejected",
                "Needs clarification",
                "Archived",
                "Pending review",
            ]
            and p.extra.strip(),
            "A decision and note are required",
            422,
        )
        check(
            run(
                c,
                "update findings set status=?,note=?,override=?,reviewer=? where id=? and w=?",
                v,
                p.extra,
                p.number or None,
                a["name"],
                p.id,
                w,
            ).rowcount,
            "Finding unavailable",
            404,
        )
        run(
            c,
            "insert into decisions select w,id,reviewer,status,note,coalesce(override,json_extract(detail,'$.score')),? from findings where w=? and id=?",
            time.time(),
            w,
            p.id,
        )
        action = v + " · " + p.id
    elif action in ["delete", "reindex"]:
        permitted(c,a,p.id)
        d = getdoc(c, w, p.id)
        if action == "delete":
            allow(a)
            run(
                c,
                "delete from decisions where w=? and finding in (select id from findings where w=? and (ref=? or target=?))",
                w,
                w,
                p.id,
                p.id,
            )
            run(
                c,
                "delete from findings where w=? and (ref=? or target=?)",
                w,
                p.id,
                p.id,
            )
            run(c,"delete from assignments where w=? and finding not in (select id from findings where w=?)",w,w)
            run(c,"delete from restricted_docs where w=? and doc=?",w,p.id)
            run(c, "delete from docs where w=? and id=?", w, p.id)
            if cloud.enabled():
                cloud.original("DELETE", w, d["id"])
            else:
                (base / p.id).unlink(missing_ok=True)
        else:
            allow(a, "Analyst")
            index(d["rows"])
            storage.update_vectors(c,w,p.id,d["rows"])
            run(
                c,
                "update docs set rows=?,encoder=? where w=? and id=?",
                json.dumps(d["rows"]),
                encoder(),
                w,
                p.id,
            )
        run(c, "delete from chats where w=?", w)
    elif action == "clear":
        run(c, "delete from chats where w=? and u=?", w, a["u"])
    else:
        raise HTTPException(404)
    log(c, a, action, start)
    return {}


class Question(BaseModel):
    q: str = Field(min_length=2, max_length=450)
    ids: list[str] = Field(default_factory=list, max_length=150)
    mode: str = "Reranked"
    model: str = "Extractive"
    parent: str = Field(default="", max_length=64)
    k: int = Field(default=4, ge=1, le=10)


@app.post("/api/ask")
def research(p: Question, a=Depends(who), c=Depends(db)):
    start = time.perf_counter()
    w = a["w"]
    denied=hidden(c,a)
    ds = docs(c, w, denied)
    check(set(p.ids) <= {d["id"] for d in ds})
    check(
        p.mode in MODES and p.model in providers(),
        "Unknown mode",
        422,
    )
    question = p.q.strip()
    check(len(question) > 1, "Ask a question", 422)
    context = ""
    if p.parent:
        prior = one(
            c,
            "select result from chats where id=? and u=? and w=?",
            p.parent,
            a["u"],
            w,
        )
        check(prior, "Previous question unavailable", 404)
        original = json.loads(prior["result"])
        check(chat_visible(original,denied),"Previous question unavailable",404)
        refs = {h["doc"] for h in original["hits"]}
        check(
            refs and refs <= {d["id"] for d in ds}, "Original sources unavailable", 409
        )
        check(
            not p.ids or set(p.ids) == refs,
            "Clear follow-up before changing sources",
            422,
        )
        p.ids = sorted(refs)
        context = original["q"]
    selected = [d for d in ds if not p.ids or d["id"] in p.ids]
    check(
        all(d["encoder"] == encoder() for d in selected),
        "Encoder changed. Reindex selected documents.",
        409,
    )
    rows = [r for d in selected for r in d["rows"]]
    from .cache import cached

    edges=[]
    if p.mode=="Graph":
        selected_ids={d["id"] for d in selected}
        edges=[dict(id=f["id"],ref=f["ref"],target=f["target"],category=f["category"],
                    a=f["requirement"]["id"],b=f["clause"]["id"],classification=f["classification"])
               for f in findings(c,w) if f["ref"] in selected_ids and f["target"] in selected_ids and f.get("clause")]
    scope = sha(
        json.dumps(
            [
                "v4.1-topic-priority", edges,
                p.parent,
                CTX,
                LIMIT,
                a["role"],
                p.mode,
                p.model,
                p.k,
                os.getenv("GGUF"),
                os.getenv("OLLAMA_MODEL"),
                [(d["id"], d["digest"], d["encoder"]) for d in selected],
            ]
        ).encode()
    )
    prev = [
        json.loads(r["result"])
        for r in allrows(
            c,
            "select result from chats where w=? and u=? order by created desc limit 25",
            w,
            a["u"],
        )
    ]
    try:
        old, cache = cached([x for x in prev if chat_visible(x,denied) and x.get("allow_cache", not x.get("notice"))], p, scope, rows)
        if old and cache == "Semantic" and p.model != "Extractive":
            old, cache = None, "Miss"
        if old:
            out = {
                **old,
                "q": p.q,
                "tokens": 0,
                "timing": None,
                "attempts": [],
                "steps": ["Scope sources", "Check cache", "Verify citations"],
                "ms": round((time.perf_counter() - start) * 1000, 2),
            }
        else:
            evidence_rows=rows
            if storage.postgres(c) and p.mode=="Vector" and not context and rows:
                from .retrieval import query_vector
                candidates=storage.nearest(c,w,[d["id"] for d in selected],query_vector(question),max(12,p.k))
                if candidates:
                    allowed=set(candidates)
                    rows=[r for r in rows if r["id"] in allowed]
            out = ask(rows, question, p.mode, p.k, p.model, context, edges, evidence_rows)
            if storage.postgres(c) and p.mode=="Vector" and not context and rows:
                out["steps"].insert(1,"Scoped pgvector candidates")
            out.update(parent=p.parent, previous=context)
            out.update(scope=scope, origin=time.time())
        out["sourceIds"]=[d["id"] for d in selected]
        out["cache"] = cache
        if p.model == "Cloudflare":
            out["modelName"] = cloud.MODEL
        if p.model=="Ollama":
            out["modelName"]=os.environ["OLLAMA_MODEL"]
            out["vramMiB"]=None
            if not old and out.get("tokens",0):
                from .accelerator import current_vram
                out["vramMiB"]=current_vram()
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(
            503,
            "Inference failed or returned invalid evidence. Check the model configuration.",
        )
    check(
        one(
            c,
            "select role from members where u=? and w=? and role=?",
            a["u"],
            w,
            a["role"],
        )
    )
    check(denied==hidden(c,a),"Source permissions changed. Retry.",409)
    live = {d["id"] for d in allrows(c, "select id from docs where w=?", w)}
    check(
        all(r["doc"] in live for r in out["hits"]),
        "Evidence changed, please retry",
        409,
    )
    run(
        c,
        "insert into chats values(?,?,?,?,?)",
        uid(),
        w,
        a["u"],
        json.dumps(out),
        time.time(),
    )
    log(c, a, "Research · " + p.mode, start)
    return out


@app.post("/api/tools/{name}")
def tools(name: str, p: Action, a=Depends(who), c=Depends(db)):
    from .retrieval import retrieve

    w = a["w"]
    check(name in ["search","findings","metadata","clause","preview","decision","summary"])
    if name in ("metadata","clause","preview"):
        permitted(c,a,p.id)
        d=getdoc(c,w,p.id)
        if name=="metadata":
            result=[dict(id=d["id"],title=d["title"],kind=d["kind"],version=d["version"],passages=len(d["rows"]))]
        elif name=="clause":
            result=[public(r) for r in d["rows"] if str(r["section"])==p.value]
            check(result,"Clause unavailable",404)
        else:
            check(p.id!=p.value and (not p.extra or p.extra in topics),"Invalid preview",422)
            permitted(c,a,p.value)
            target=getdoc(c,w,p.value)
            result=list(compare([public(r) for r in d["rows"]],[public(r) for r in target["rows"]],p.extra,a["impact"]))
    elif name=="decision":
        result=[{k:f[k] for k in ("id","status","reviewer")} for f in visible_findings(c,a) if f["id"]==p.id]
        check(result,"Assessment unavailable",404)
    elif name=="summary":
        counts=collections.Counter((f["classification"],f["status"]) for f in visible_findings(c,a))
        result=[dict(classification=k[0],status=k[1],total=n) for k,n in counts.items()]
    elif name == "search":
        check(2 <= len(p.value) <= 200)
        result = retrieve(
            [r for d in docs(c,w,hidden(c,a)) for r in d["rows"]], p.value, "Keyword", 3
        )
        result = [
            r
            for r in result
            if set(p.value.lower().split()) & set(r["text"].lower().split())
        ]
    else:
        result=[{k:f[k] for k in ("id","status","reviewer")} for f in visible_findings(c,a)[:20]]
    log(c, a, "MCP · " + name)
    return {"results": result}


@app.get("/health")
def health():
    return {"service": "AegisAI", "version": "4.1"}


jobs.register(app)
