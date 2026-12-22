from scripts import windows
import pytest

def test_reuse_running_ollama(monkeypatch):
    monkeypatch.setattr(windows,'ollama_ready',lambda:True)
    children=[]
    windows.ensure_server('unused',children)
    assert not children

def test_start_local_service(monkeypatch):
    health=iter([False,False,True])
    monkeypatch.setattr(windows,'ollama_ready',lambda:next(health))
    monkeypatch.setattr(windows.time,'sleep',lambda t:None)
    monkeypatch.setattr(windows.sp,'Popen',lambda args:args)
    children=[]
    windows.ensure_server('ollama.exe',children)
    assert children==[['ollama.exe','serve']]

def test_server_timeout(monkeypatch):
    monkeypatch.setattr(windows,'ollama_ready',lambda:False)
    monkeypatch.setattr(windows.time,'sleep',lambda t:None)
    monkeypatch.setattr(windows.sp,'Popen',lambda args:args)
    with pytest.raises(RuntimeError,match='Ollama did not become ready'):
        windows.ensure_server('ollama.exe',[])

def test_cpu_probe_without_gpu(monkeypatch):
    def probe(route,payload):
        assert route=="generate"
        assert payload["options"]["num_gpu"]==0
        assert payload["options"]["num_ctx"]==2048
        assert payload["options"]["num_thread"]==4
        return dict(done=True,response="OK")
    monkeypatch.setattr(windows,"local_request",probe)
    assert windows.check_model("qwen3:1.7b")

@pytest.mark.parametrize("version",[2,3])
def test_staged_upgrade_and_block_active(tmp_path,version):
    import sqlite3
    from contextlib import closing
    src=tmp_path/"previous"
    src.mkdir()
    dest=tmp_path/"new"
    key="b"*24
    (src/key).write_text("synthetic")
    with closing(sqlite3.connect(src/"store.db")) as db,db:
        db.executescript(f"""pragma user_version={version};
          create table docs(id);create table sessions(u);create table jobs(payload);
          create table recovery_codes(digest);create table restricted_docs(doc);
          insert into sessions values('old');insert into jobs values('in progress');
          insert into recovery_codes values('old');""")
        db.execute("insert into docs values(?)",(key,))
        db.execute("insert into restricted_docs values(?)",(key,))
    with pytest.raises(ValueError,match="active jobs"):windows.import_data(src,dest)
    assert not dest.exists()
    with closing(sqlite3.connect(src/"store.db")) as db,db:db.execute("update jobs set payload=null")
    original=(src/"store.db").read_bytes()
    windows.import_data(src,dest)
    assert original==(src/"store.db").read_bytes()
    assert (dest/key).read_text()=="synthetic"
    with closing(sqlite3.connect(dest/"store.db")) as db:
        assert not db.execute("select * from sessions").fetchall()
        assert not db.execute("select * from recovery_codes").fetchall()
        assert db.execute("select doc from restricted_docs").fetchone()==(key,)
