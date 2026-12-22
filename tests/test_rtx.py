import pytest
from backend.app.accelerator import allocation, device_options,current_vram
from backend.app import generation as g
import httpx

def test_auto(monkeypatch):
    monkeypatch.setenv("AEGIS_DEVICE","auto")
    assert "num_gpu" not in device_options()
    monkeypatch.delenv("AEGIS_DEVICE")
    assert device_options()=={"num_gpu":0}

@pytest.mark.parametrize("vram,expected",[(0,0),(1048576,1.0),(-1,None),(None,None),("unknown",None)])
def test_memory(vram,expected):
    assert allocation([{"name":"other","size_vram":99999},{"model":"qwen3:4b","size_vram":vram}],"qwen3:4b")==expected

def test_no_model():
    assert allocation([],"qwen3:4b") is None

def test_http_down(monkeypatch):
    def down(*a,**kw):raise httpx.ConnectError("unavailable")
    monkeypatch.setattr(httpx,"get",down)
    assert current_vram() is None

def test_ollama_options(monkeypatch):
    monkeypatch.setenv("OLLAMA_MODEL","qwen3:4b")
    monkeypatch.setenv("AEGIS_DEVICE","auto")
    def record(url,**kw):
        assert url=="http://127.0.0.1:11434/api/generate"
        assert kw["json"]["model"]=="qwen3:4b"
        assert "num_gpu" not in kw["json"]["options"]
        assert kw["trust_env"] is False
        raise httpx.ConnectError("end request inspection")
    monkeypatch.setattr(httpx,"post",record)
    with pytest.raises(httpx.ConnectError):
        g.infer("Backup?",[{"title":"Test","text":"Backup every 12 hours"}],"Ollama")
