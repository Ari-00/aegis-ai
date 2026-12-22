import io, os, tempfile, pytest, fitz, uuid
from docx import Document
from fastapi.testclient import TestClient

tmp = tempfile.TemporaryDirectory()
os.environ["DATA_DIR"] = tmp.name
from backend.app.main import app, engine


from backend.app.analysis import classify, compare
from backend.app.ingestion import chunks
from backend.app.retrieval import ask, index, MODES


@pytest.fixture(scope="session", autouse=True)
def close_test_database():
    yield
    engine.dispose()
    tmp.cleanup()


def client():
    return TestClient(app, headers={"x-aegis": "1"}, client=(uuid.uuid4().hex, 50000))


def setup():
    c = client()
    p = {"email": uuid.uuid4().hex + "@example.org", "password": uuid.uuid4().hex}
    assert c.post("/api/auth/register", json=p).is_success
    return c, p


def upload(c, name, text):
    r = c.post("/api/upload", files={"file": (name, text)})
    assert r.is_success, r.text
    return r.json()["id"]


def state(c):
    return c.get("/api/state").json()


def do(c, key, **kw):
    return c.post("/api/do/" + key, json=kw)


def test_auth():
    c, p = setup()
    assert c.post("/api/auth/logout", json={}).is_success
    assert c.get("/api/state").status_code == 401
    assert c.post("/api/auth/login", json=p).is_success
    assert state(c)["user"]["email"] == p["email"]


def test_guard():
    assert TestClient(app).post("/api/auth/logout", json={}).status_code == 403


def test_roles_and_isolation():
    c, _ = setup()
    b, p = setup()
    w = state(c)["user"]["w"]
    i = upload(c, "a.txt", "Backup every 48 hours")
    assert not state(b)["docs"]
    assert do(b, "switch", id=w).status_code == 403
    assert b.get("/api/file/" + i).status_code == 404
    assert b.post("/api/ask", json={"q": "backup", "ids": [i]}).status_code == 403
    assert do(c, "invite", value=p["email"], extra="Reviewer").is_success
    assert do(b, "switch", id=w).is_success
    assert b.get("/api/file/" + i).is_success
    assert do(b, "delete", id=i).status_code == 403
    assert do(c, "invite", value=p["email"], extra="Remove").is_success
    assert b.get("/api/state").status_code == 401


def test_workflow():
    c, _ = setup()
    a = upload(
        c,
        "Standard.md",
        "Customer records must be erased within 30 days after termination.",
    )
    b = upload(
        c,
        "Target.txt",
        "Customer records may be retained for 180 days after termination.",
    )
    assert do(c, "analyze", id=a, value=b).json()["message"].startswith("1")
    f = state(c)["findings"][0]
    assert f["score"] == 25 and "150 days" in f["reason"]
    assert do(
        c, "review", id=f["id"], value="Approved", extra="Confirmed", number=10
    ).is_success
    assert state(c)["findings"][0]["override"] == 10
    assert do(c, "reindex", id=a).is_success
    assert (
        c.post(
            "/api/ask", json={"q": "retained for 180 days", "mode": "Keyword"}
        ).json()["hits"][0]["doc"]
        == b
    )
    assert do(c, "delete", id=b).is_success
    assert not state(c)["findings"] and not state(c)["chats"]
    assert do(c, "new", value="Clean").is_success and not state(c)["docs"]


def test_version():
    c, _ = setup()
    upload(c, "a.txt", "A first version")
    upload(c, "a.txt", "A second version")
    assert state(c)["docs"][0]["version"] == 2
    assert (
        c.post(
            "/api/upload", files={"file": ("copy.md", "A first version")}
        ).status_code
        == 409
    )


@pytest.mark.parametrize(
    "name,data",
    [
        ("bad.pdf", b"broken"),
        ("x.exe", b"test"),
        ("a.md", b""),
        ("x.docx", b"broken"),
        ("a.txt", b"\x00"),
    ],
)
def test_invalid(name, data):
    with pytest.raises(Exception):
        chunks(data, name, name, "1")


def test_pdf():
    pdf = fitz.open()
    for line in ["Introduction", "Audit rights"]:
        pdf.new_page().insert_text((50, 50), line)
    assert chunks(pdf.tobytes(), "t.pdf", "t", "1")[1]["page"] == 2


def test_word():
    d = Document()
    d.add_paragraph("Audit rights")
    b = io.BytesIO()
    d.save(b)
    assert chunks(b.getvalue(), "a.docx", "a", "1")[0]["page"] is None


@pytest.mark.parametrize("mode", MODES)
def test_retrieve(mode):
    rows = chunks(
        b"Backup every 12 hours\nData retention is 30 days\nCustomer audit rights",
        "a.md",
        "a",
        "1",
    )
    index(rows)
    out = ask(rows, "backup every 12 hours", mode)
    assert out["hits"][0]["id"] == "1-1"
    assert all(r["text"] in out["answer"] for r in out["hits"])


def test_abstain():
    assert len(ask([], "where is it", "Corrective")["attempts"]) == 3


@pytest.mark.parametrize(
    "target,label",
    [
        ("48 hours", "Consistent"),
        ("3 days", "Potential conflict"),
        ("promptly", "Ambiguous"),
        ("", "Missing requirement"),
        ("24 hours unless waived", "Ambiguous"),
    ],
)
def test_units(target, label):
    assert classify("2 days", target, 1)[0] == label


def test_cache():
    c, _ = setup()
    id = upload(c, "rules.md", "Backup every 36 hours")

    def query(**args):
        return c.post(
            "/api/ask", json={"q": "Backup every 36 hours", "mode": "Keyword", **args}
        ).json()["cache"]

    assert query() == "Miss" and query() == "Exact"
    assert query(k=2) == "Miss"
    assert do(c, "new", value="Next").is_success
    assert query() == "Miss"


def test_demo():
    c = client()
    assert c.post("/api/auth/demo", json={}).is_success
    s = state(c)
    assert len(s["docs"]) == 20 and len(s["findings"]) == 190
    assert c.post("/api/tools/search", json={"value": "backup"}).json()["results"]
    assert c.post("/api/tools/findings", json={}).is_success


def test_vendor_alone_not_evidence():
    from backend.app.retrieval import grounded

    assert not grounded(
        "What is the meal allowance under Meridian?",
        [{"title": "Meridian", "text": "Meridian • Back up every day."}],
    )


def test_named_documents():
    rows = chunks(b"Backup every 12 hours", "one.md", "One Policy", "1") + chunks(
        b"Backup every 4 hours", "two.md", "Two Policy", "2"
    )
    index(rows)
    answer = ask(rows, "Compare backup in One Policy and Two Policy", "Agentic")
    assert {r["doc"] for r in answer["hits"]} == {"1", "2"}
    assert "Split named documents" in answer["steps"]


def test_history_roles_and_followup():
    c, _ = setup()
    first = upload(
        c,
        "Alpha.txt",
        "Complete a backup every 48 hours.\nThe customer may audit our operations annually.",
    )
    second = upload(c, "Other.txt", "Complete a backup every 12 hours.")
    r = c.post("/api/ask", json={"q": "How often is a backup made?", "ids": [first]})
    assert r.is_success
    parent = state(c)["chats"][0]["id"]
    data = {"q": "Explain that", "parent": parent}
    follow = c.post("/api/ask", json=data).json()
    assert follow["hits"] and {x["doc"] for x in follow["hits"]} == {first}
    assert c.post("/api/ask", json={**data, "ids": [second]}).status_code == 422
    other, _ = setup()
    assert other.post("/api/ask", json=data).status_code == 404
    do(c, "clear")
    assert c.post("/api/ask", json=data).status_code == 404


def test_decision_history():
    c, _ = setup()
    a = upload(
        c,
        "reference.txt",
        "Customer data must be deleted within 30 days after contract termination.",
    )
    b = upload(
        c,
        "vendor.txt",
        "Customer data may be retained for up to 180 days after contract termination.",
    )
    do(c, "analyze", id=a, value=b)
    f = state(c)["findings"][0]
    assert f["score"] == 25 and "150 days" in f["reason"]
    for d in ["Approved", "Needs clarification"]:
        assert do(c, "review", value=d, id=f["id"], extra="Evidence checked").is_success
    assert [x["status"] for x in state(c)["decisions"]] == [
        "Needs clarification",
        "Approved",
    ]
    do(c, "delete", id=a)
    assert not state(c)["decisions"]


def test_unknown_model(monkeypatch):
    monkeypatch.delenv("GGUF", raising=False)
    monkeypatch.setenv("OLLAMA_MODEL", "example-cloud")
    c, _ = setup()
    assert state(c)["models"] == ["Extractive"]
    assert (
        c.post("/api/ask", json={"q": "what is due", "model": "Ollama"}).status_code
        == 422
    )


@pytest.mark.parametrize(
    "claim",
    [
        "Customer records may be retained for 180 days.",
        "Customer records may be retained for 30 hours.",
        "Customer records must be retained for 30 days.",
        "Customer records may not be retained for 30 days.",
        "Customer records may be retained for 30 days [9].",
    ],
)
def test_reject_claim(claim):
    from backend.app.generation import valid

    assert not valid(claim, "Customer records may be retained for 30 days.")


def test_safe_fallback(monkeypatch):
    from backend.app import generation as g

    monkeypatch.setenv("OLLAMA_MODEL", "qwen3:1.7b")
    monkeypatch.setattr(
        g,
        "infer",
        lambda *args: ('{"claims":[{"source":3,"text":"Backup every 12 hours"}]}', 24),
    )
    rows = chunks(b"Complete a backup every 12 hours.", "One.txt", "One", "1")
    index(rows)
    r = ask(rows, "backup", "Hybrid", 2, "Ollama")
    assert r["notice"] and not r["claims"] and r["answer"].endswith(rows[0]["text"])
    assert r["tokens"] == 24
    assert not ask(rows, "cafeteria menu", "Hybrid", 2, "Ollama")["tokens"]


def test_v1_import(tmp_path):
    from scripts.windows import import_data
    import sqlite3

    old = tmp_path / "v1"
    old.mkdir()
    dest = tmp_path / "copy"
    id = "a" * 24
    (old / id).write_text("fixture")
    with sqlite3.connect(old / "store.db") as db:
        db.executescript(
            "pragma user_version=1;create table docs(id);create table sessions(u);insert into sessions values(1);"
        )
        db.execute("insert into docs values(?)", (id,))
    import_data(old, dest)
    assert (dest / id).read_text() == "fixture"
    assert db.execute("select count(*) from sessions").fetchone()[0] == 1
    with sqlite3.connect(dest / "store.db") as new:
        assert new.execute("select count(*) from sessions").fetchone()[0] == 0
    with pytest.raises(ValueError):
        import_data(old, dest)


def test_backup_policy_comparison(monkeypatch):
    from backend.app import retrieval
    c = client()
    c.post("/api/auth/demo", json={}).raise_for_status()
    q = ("Compare the backup requirements of Northstar and Meridian. Identify "
         "compliance conflicts against the internal security standard, calculate "
         "the difference in hours, and provide supporting document citations.")
    args = dict(q=q, mode="Agentic", k=4)
    def run(**args):
        return c.post("/api/ask", json=args).raise_for_status().json()
    result = run(**args)
    assert len(result["hits"]) == 3
    assert "24 hours longer" in result["answer"]
    assert "0 hours difference" in result["answer"]
    assert run(**args)["cache"] == "Exact"
    ids = [h["doc"] for h in result["hits"] if h["title"] != "Internal Security Standard"]
    scoped = run(**args, ids=ids)
    assert len(scoped["hits"]) == 2 and "24 hours longer" not in scoped["answer"]
    monkeypatch.setenv("OLLAMA_MODEL", "qwen3:4b")
    monkeypatch.setattr(retrieval, "generate", lambda *a: ([dict(source=1,text="Draft")], 5, ""))
    args["q"] = q.replace("internal security", "internal\nsecurity")
    draft = run(**args, model="Ollama")
    assert draft["claims"] and "24 hours longer" in draft["notice"]
    assert "0 hours difference" in draft["answer"]

def await_job(c,key):
    import time
    for i in range(250):
        jobs=c.get("/api/jobs").json()
        job=next(j for j in jobs if j["id"]==key)
        if job["state"] in ("Ready","Failed","Cancelled"): return job
        time.sleep(.08)
    raise AssertionError("Job timed out")

def test_scan_to_background_index():
    c,_=setup()
    pdf=fitz.open()
    page=pdf.new_page()
    page.insert_text((55,140),"Complete a backup every 24 hours.",fontsize=19)
    scan=fitz.open()
    out=scan.new_page()
    out.insert_image(out.rect,stream=page.get_pixmap(matrix=fitz.Matrix(2,2)).tobytes("png"))
    assert not out.get_text().strip()
    data=scan.tobytes()
    def submit():
        return c.post('/api/jobs/upload',files={'file':('Scan.pdf',data)}).raise_for_status().json()["id"]
    assert await_job(c,submit())["state"]=="Ready"
    row=state(c)["docs"][0]["rows"][0]
    assert row["page"]==1 and row["ocr"] and "every 24 hours" in row["text"]
    assert await_job(c,submit())["state"]=="Failed"
    assert len(state(c)["docs"])==1

def test_batch_and_scoped_graph():
    c,_=setup()
    ref=upload(c,"Internal Security Standard.txt","Complete a backup every 24 hours.")
    target=upload(c,"Aurora Contract.txt","Complete a backup every 48 hours.")
    other=upload(c,"Cloud Agreement.txt","Complete a backup every 36 hours.")
    args=dict(reference=ref,targets=[target,other])
    def batch():
        key=c.post('/api/jobs/batch',json=args).raise_for_status().json()["id"]
        j=await_job(c,key)
        assert j["state"]=="Ready" and j["done"]==2
    batch()
    batch()
    assert len(state(c)["findings"])==2
    assert all("vector" not in finding[key] for finding in state(c)["findings"] for key in ("clause","requirement"))
    def query(ids):
        return c.post('/api/ask',json=dict(q="Compare Aurora backup against internal standard",mode="Graph",ids=ids)).raise_for_status().json()
    result=query([])
    assert result["trace"][0]["target"]=="Aurora Contract"
    assert {r["doc"] for r in result["hits"]}=={ref,target}
    assert not query([target])["trace"]
    stranger,_=setup()
    assert stranger.get('/api/jobs').json()==[]
    assert stranger.post('/api/jobs/batch',json=args).status_code==422

def test_job_cancel_and_recovery(monkeypatch):
    from backend.app import jobs
    c,_=setup()
    monkeypatch.setattr(jobs.pool,"submit",lambda *args:None)
    def submit():
        return c.post('/api/jobs/upload',files={'file':('File.txt',b'Example clause')}).json()["id"]
    key=submit()
    stranger,_=setup()
    assert stranger.post('/api/jobs/'+key+'/cancel').status_code==404
    assert c.post('/api/jobs/'+key+'/cancel').is_success
    jobs.process(key)
    assert not state(c)["docs"]
    key=submit()
    jobs.process(key)
    jobs.process(key)
    assert len(state(c)["docs"])==1

def test_readonly_scoped_tools():
    c,_=setup()
    other,_=setup()
    ref=upload(c,"Source.txt","Complete a backup every 24 hours.")
    dest=upload(c,"Recipient.txt","Complete a backup every 48 hours.")
    def tool(name,client=c,**data):
        return client.post("/api/tools/"+name,json=data)
    assert tool("metadata",id=ref).json()["results"][0]["passages"]==1
    assert tool("metadata",other,id=ref).status_code==404
    assert tool("clause",id=ref,value="2").status_code==404
    clause=tool("clause",id=ref,value="1").json()["results"][0]
    assert "vector" not in clause and "24 hours" in clause["text"]
    assert tool("preview",id=ref,value=dest).json()["results"][0]["classification"]=="Potential conflict"
    assert not state(c)["findings"]
    do(c,"analyze",id=ref,value=dest).raise_for_status()
    key=state(c)["findings"][0]["id"]
    assert tool("decision",id=key).json()["results"][0]["status"]=="Pending review"
    assert tool("decision",other,id=key).status_code==404
    assert tool("summary").json()["results"][0]["total"]==1

def test_auth_throttle_one_client():
    c=client()
    for _ in range(20):
        assert c.post("/api/auth/logout",json={}).status_code !=429
    assert c.post("/api/auth/logout",json={}).status_code==429
    assert client().post("/api/auth/logout",json={}).status_code!=429

def test_review_assignment_and_approval():
    c,_=setup()
    b,p=setup()
    w=state(c)["user"]["w"]
    do(c,"invite",value=p["email"],extra="Reviewer").raise_for_status()
    do(b,"switch",id=w).raise_for_status()
    r=upload(c,"Policy.txt","Complete a backup every 24 hours.")
    t=upload(c,"Supplier.txt","Complete a backup every 48 hours.")
    do(c,"analyze",id=r,value=t).raise_for_status()
    first=state(c)
    i=first["findings"][0]["id"]
    assert do(c,"approve-report",id=first["report"]["digest"]).status_code==409
    do(c,"assign",id=i,value=first["user"]["u"]).raise_for_status()
    assert do(b,"review",id=i,value="Approved",extra="Read").status_code==403
    do(c,"assign",id=i,value=state(b)["user"]["u"]).raise_for_status()
    do(b,"review",id=i,value="Rejected",extra="Contract exception").raise_for_status()
    assert do(c,"approve-report",id=first["report"]["digest"]).status_code==409
    do(c,"approve-report",id=state(c)["report"]["digest"]).raise_for_status()
    assert state(c)["report"]["approval"]
    do(b,"review",id=i,value="Needs clarification",extra="Request source").raise_for_status()
    assert not state(c)["report"]["approval"]
    assert state(c)["decisions"][0]["previous"]=="Rejected"

def test_vector_scope_and_storage():
    from backend.app import main as m
    c,_=setup()
    own=upload(c,"Service.txt","Complete a backup every 27 hours.")
    upload(c,"Other.txt","Complete a backup every 12 hours.")
    payload=dict(q="How often must we complete a backup?",mode="Vector",ids=[own])
    result=c.post("/api/ask",json=payload).raise_for_status().json()
    assert [h["doc"] for h in result["hits"]]==[own]
    pg=m.engine.dialect.name=="postgresql"
    assert ("Scoped pgvector candidates" in result["steps"])==pg
    assert state(c)["runtime"]["database"]==("PostgreSQL · pgvector" if pg else "SQLite")
    other,_=setup()
    assert other.post("/api/ask",json=payload).status_code==403

def test_agentic_two_subjects_one_contract():
    rows=chunks(b"Data residency is limited to Japan.\nMulti-factor authentication is required for administrator access.\nComplete a backup every 72 hours.","Forest.txt","Forest Supply Contract","forest")
    index(rows)
    result=ask(rows,"For Forest Supply Contract, find the region and the administrator access rule.","Agentic",2)
    assert len(result["hits"])==2
    assert any("Japan" in r["text"] for r in result["hits"])
    assert any("Multi-factor" in r["text"] for r in result["hits"])

def test_actor_alone_does_not_establish_inspection_rights():
    from backend.app.retrieval import grounded
    rows=[dict(title="Forest",text=t) for t in ("Customer data is retained for a year.","The customer may audit access logs.")]
    assert grounded("What customer inspection rights apply?",rows)==rows[1:]

def test_recovery_rotation_replay_and_session_reset():
    c,p=setup()
    def issue():
        return c.post("/api/account/recovery-code",json=p).raise_for_status().json()["code"]
    assert c.post("/api/account/recovery-code",json={"password":"wrong"}).status_code==401
    first,second=issue(),issue()
    assert first!=second and second not in c.get("/api/state").text
    b=client()
    new=dict(email=p["email"],password=uuid.uuid4().hex)
    assert b.post("/api/auth/recover",json=dict(**new,code=first)).status_code==401
    b.post("/api/auth/recover",json=dict(**new,code=second)).raise_for_status()
    assert c.get("/api/state").status_code==401
    assert c.post("/api/auth/recover",json=dict(**new,code=second)).status_code==401
    assert c.post("/api/auth/login",json=p).status_code==401
    c.post("/api/auth/login",json=new).raise_for_status()
    old=c.cookies["aegis"]
    c.post("/api/auth/login",json=new).raise_for_status()
    assert c.cookies["aegis"]!=old
    x=client()
    x.cookies.set("aegis",old)
    assert x.get("/api/state").status_code==401

def test_admin_only_upload():
    c,_=setup()
    b,p=setup()
    do(c,"invite",value=p["email"],extra="Analyst").raise_for_status()
    do(b,"switch",id=state(c)["user"]["w"]).raise_for_status()
    payload=dict(files={"file":("Private.txt","Restricted text for audit only.")},data={"private":"true"})
    assert b.post("/api/upload",**payload).status_code==403
    c.post("/api/upload",**payload).raise_for_status()
    assert state(c)["docs"][0]["restricted"] and not state(b)["docs"]

@pytest.mark.parametrize("role",["Analyst","Reviewer"])
def test_document_scope_across_surfaces(role):
    c,_=setup()
    b,p=setup()
    do(c,"invite",value=p["email"],extra=role).raise_for_status()
    do(b,"switch",id=state(c)["user"]["w"]).raise_for_status()
    r=upload(c,"Policy.txt","Complete a backup every 24 hours.")
    t=upload(c,"Indigo.txt","Complete a backup every 48 hours.")
    do(c,"analyze",id=r,value=t).raise_for_status()
    i=state(c)["findings"][0]["id"]
    do(c,"review",id=i,value="Rejected",extra="Indigo issue").raise_for_status()
    q=dict(q="How often must Indigo complete a backup?",ids=[t])
    b.post("/api/ask",json=q).raise_for_status()
    parent=state(b)["chats"][0]["id"]
    assert do(b,"access",id=t,value="admin").status_code==403
    do(c,"access",id=t,value="admin").raise_for_status()
    data=state(b)
    assert not data["findings"] and not data["chats"] and not data["decisions"]
    assert "Indigo" not in str(data) and data["report"]["count"]==0
    assert b.get("/api/file/"+t).status_code==404
    assert b.post("/api/ask",json=q).status_code==403
    assert b.post("/api/ask",json=dict(q="Why?",parent=parent)).status_code==404
    assert do(b,"analyze",id=r,value=t).status_code in (403,404)
    assert do(b,"review",id=i,value="Approved",extra="Attempt").status_code in (403,404)
    assert do(b,"approve-report",id=state(c)["report"]["digest"]).status_code==403
    assert b.post("/api/jobs/batch",json=dict(reference=r,targets=[t])).status_code in (403,404)
    for name,key in (("decision",i),("metadata",t),("clause",t),("preview",t)):
        assert b.post("/api/tools/"+name,json={"id":key}).status_code==404
    for name in ["findings","summary","search"]:
        assert b.post("/api/tools/"+name,json={"value":"Indigo"}).json()["results"]==[]
    do(c,"access",id=t,value="workspace").raise_for_status()
    assert b.get("/api/file/"+t).is_success and len(state(b)["findings"])==1

def test_title_is_attribution_not_proof():
    from backend.app.generation import supported_claim
    r=dict(title="Internal Security Standard",text="Complete a backup every 24 hours.")
    assert supported_claim("Internal Security Standard requires a backup every 24 hours.",r)
    assert not supported_claim("Internal Security Standard requires a backup every 48 hours.",r)
    assert not supported_claim("Internal Security Standard does not require a backup every 24 hours.",r)
    assert not supported_claim("Internal Security Standard permits a holiday every 24 hours.",r)
    assert not supported_claim("Internal Security Standard deletes every 24 hours.",r)

def test_own_title_allowed_and_cross_contract_blocked(monkeypatch):
    from backend.app import generation as g
    import json
    monkeypatch.setenv("OLLAMA_MODEL","qwen3:1.7b")
    rows=[dict(title=name,text="Complete a backup every 24 hours.") for name in ("Internal Security Standard","Forest Supply Agreement")]
    for name,allowed in [("Internal Security Standard",True),("Forest Supply Agreement",False)]:
        text=name+" requires a backup every 24 hours."
        monkeypatch.setattr(g,"infer",lambda *args:(json.dumps(dict(claims=[dict(source=1,text=text)])),40))
        assert bool(g.generate("Backup?",rows,"Ollama")[0])==allowed
