"""Offline provider contract tests. All HTTP calls use synthetic data."""
import json
import uuid

import httpx
import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient

from backend.app import cloud, generation, retrieval


@pytest.fixture
def hosted(monkeypatch):
    monkeypatch.setenv("AEGIS_CLOUD", "1")
    monkeypatch.setenv("AEGIS_PROXY_KEY", "x" * 40)
    monkeypatch.setenv("CF_ACCOUNT_ID", "a" * 32)
    monkeypatch.setenv("CF_API_TOKEN", "fake")
    monkeypatch.setenv("SUPABASE_URL", "https://example.supabase.co")
    monkeypatch.setenv("SUPABASE_SECRET_KEY", "sb_secret_test")
    monkeypatch.setattr(cloud.httpx, "post", lambda *a, **kw: pytest.fail("unexpected AI request"))
    monkeypatch.setattr(cloud.httpx, "request", lambda *a, **kw: pytest.fail("unexpected storage request"))


def test_cloud_config(hosted, monkeypatch):
    monkeypatch.setenv("AEGIS_DATABASE_URL", "postgresql+psycopg://example")
    cloud.validate()
    monkeypatch.delenv("CF_API_TOKEN")
    with pytest.raises(RuntimeError, match="CF_API_TOKEN"):
        cloud.validate()


def test_vectors(hosted, monkeypatch):
    sizes = []
    def query(model, payload):
        sizes.append(len(payload["text"]))
        return {"data": [[2] * 384 for _ in payload["text"]]}
    monkeypatch.setattr(cloud, "run_ai", query)
    vectors = retrieval.embed(["fiction"] * 17)
    assert sizes == [16, 1] and vectors.shape == (17, 384)
    assert float(vectors[0] @ vectors[0]) == pytest.approx(1)
    monkeypatch.setattr(cloud, "run_ai", lambda *a: {"data": [[0] * 384]})
    with pytest.raises(HTTPException) as error:
        retrieval.embed(["fiction"])
    assert error.value.status_code == 503


@pytest.mark.parametrize("as_string", [True, False])
def test_generation(hosted, monkeypatch, as_string):
    evidence = "Complete a backup every 24 hours."
    claims = {"claims": [{"source": 1, "text": evidence}]}
    def request(url, **kw):
        assert url.endswith("/ai/run/" + cloud.MODEL)
        assert kw["json"]["response_format"]["type"] == "json_schema"
        result = {"response": json.dumps(claims) if as_string else claims, "usage": {"total_tokens": 50}}
        return httpx.Response(200, json={"success": True, "result": result}, request=httpx.Request("POST", url))
    monkeypatch.setattr(cloud.httpx, "post", request)
    rows = [{"text": evidence, "title": "Policy"}]
    assert generation.generate("Backup frequency?", rows, "Cloudflare") == (claims["claims"], 50, "")
    claims["claims"][0]["text"] = "Complete a backup every 72 hours."
    assert not generation.generate("Backup frequency?", rows, "Cloudflare")[0]
    monkeypatch.setattr(cloud.httpx, "post", lambda *a, **kw: httpx.Response(429))
    assert "Cloudflare unavailable" in generation.generate("Backup?", rows, "Cloudflare")[2]


def test_private_objects(hosted, monkeypatch):
    calls = []
    def request(method, url, **kw):
        calls.append((method, url, kw))
        assert kw["headers"]["apikey"] == "sb_secret_test"
        return httpx.Response(200, content=b"fixture", request=httpx.Request(method, url))
    monkeypatch.setattr(cloud.httpx, "request", request)
    keys = ("a"*24, "b"*24)
    cloud.original("POST", *keys, b"fixture")
    assert cloud.original("GET", *keys) == b"fixture"
    cloud.original("DELETE", *keys)
    assert calls[0][2]["content"] == b"fixture"
    assert "/object/authenticated/aegis-files/" in calls[1][1]
    assert calls[2][2]["json"] == {"prefixes": ["/".join(keys)]}


def test_cloud_workspace(monkeypatch, request):
    # Import the already isolated test database before selecting hosted providers.
    from backend.app.main import app
    request.getfixturevalue("hosted")
    objects = {}
    def original(method, w, doc, data=None):
        if method == "POST":
            objects[w, doc] = data
        elif method == "GET":
            return objects[w, doc]
        else:
            objects.pop((w, doc))
    monkeypatch.setattr(cloud, "original", original)
    monkeypatch.setattr(cloud, "run_ai", lambda m, p: {"data": [[1]*384 for _ in p["text"]]})
    client = TestClient(app, base_url="https://aegis.test", client=(uuid.uuid4().hex, 443))
    assert client.get("/health").status_code == 200
    assert client.get("/api/state").status_code == 403
    client.headers.update({"x-aegis-proxy": "x"*40, "x-aegis": "1"})
    account = {"email": uuid.uuid4().hex + "@example.org", "password": uuid.uuid4().hex}
    response = client.post("/api/auth/register", json=account)
    assert "secure" in response.headers["set-cookie"].lower()
    assert client.get("/api/state").json()["models"] == ["Extractive", "Cloudflare"]
    assert client.post("/api/jobs/upload", files={"file": ("big.txt", b"a"*4194305)}).status_code == 413
    data = b"Complete a backup every 24 hours."
    doc = client.post("/api/upload", files={"file": ("policy.txt", data)}).json()["id"]
    assert client.get("/api/file/" + doc).content == data
    def ai(model, payload):
        if model == cloud.EMBEDDER:
            return {"data": [[1]*384 for _ in payload["text"]]}
        return {"response": {"claims": [{"source": 1, "text": data.decode()}]}}
    monkeypatch.setattr(cloud, "run_ai", ai)
    question = {"q": "How often is a backup required?", "model": "Cloudflare", "mode": "Hybrid"}
    answer = client.post("/api/ask", json=question).raise_for_status().json()
    assert answer["kind"] == "Generated draft" and answer["hits"][0]["doc"] == doc
    client.post("/api/auth/logout", json={}).raise_for_status()
    client.post("/api/auth/login", json=account).raise_for_status()
    assert client.get("/api/file/" + doc).content == data
    assert client.post("/api/do/delete", json={"id": doc}).is_success
    assert not objects
