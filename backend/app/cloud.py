"""Opt-in hosted services. No provider credentials are sent to the browser."""
import json
import os
import re
import secrets

import httpx
import numpy as np
from fastapi import HTTPException

EMBEDDER = "@cf/baai/bge-small-en-v1.5"
MODEL = "@cf/meta/llama-3.1-8b-instruct"


def enabled():
    return os.getenv("AEGIS_CLOUD") == "1"


def validate():
    if not enabled():
        return
    for key in ("CF_API_TOKEN", "SUPABASE_SECRET_KEY", "AEGIS_DATABASE_URL"):
        if not os.getenv(key):
            raise RuntimeError(f"Missing {key}")
    if not re.fullmatch(r"[a-fA-F0-9]{32}", os.getenv("CF_ACCOUNT_ID", "")):
        raise RuntimeError("Check CF_ACCOUNT_ID")
    if not re.fullmatch(r"https://[a-z0-9-]+\.supabase\.co", os.getenv("SUPABASE_URL", "")):
        raise RuntimeError("Use the HTTPS project URL without a trailing slash")
    if not re.fullmatch(r"[a-zA-Z0-9_-]{32,128}", os.getenv("AEGIS_PROXY_KEY", "")):
        raise RuntimeError("Set a random AEGIS_PROXY_KEY of at least 32 characters")
    if not os.environ["AEGIS_DATABASE_URL"].startswith("postgresql+psycopg://"):
        raise RuntimeError("Cloud mode requires PostgreSQL")


def allowed(request):
    return not enabled() or secrets.compare_digest(
        request.headers.get("x-aegis-proxy", "").encode(), os.environ["AEGIS_PROXY_KEY"].encode()
    )


def run_ai(model, payload):
    account = os.environ["CF_ACCOUNT_ID"]
    response = httpx.post(
        f"https://api.cloudflare.com/client/v4/accounts/{account}/ai/run/{model}",
        headers={"Authorization": "Bearer " + os.environ["CF_API_TOKEN"]},
        json=payload, timeout=45, trust_env=False,
    )
    if response.status_code == 429:
        raise RuntimeError("AI quota reached")
    body = response.raise_for_status().json()
    if not isinstance(body, dict) or not body.get("success") or not isinstance(body.get("result"), dict):
        raise ValueError("Invalid Workers AI response")
    return body["result"]


def embed(texts):
    blocks = []
    try:
        for start in range(0, len(texts), 16):
            batch = texts[start:start + 16]
            data = run_ai(EMBEDDER, {"text": batch})["data"]
            matrix = np.asarray(data, dtype=np.float32)
            if matrix.shape != (len(batch), 384) or not np.isfinite(matrix).all():
                raise ValueError("Invalid embedding shape or values")
            norms = np.linalg.norm(matrix, axis=1, keepdims=True)
            if (norms == 0).any():
                raise ValueError("Empty embedding")
            blocks.append(matrix / norms)
        return np.vstack(blocks)
    except (ValueError, TypeError, KeyError, RuntimeError, httpx.HTTPError) as exc:
        raise HTTPException(503, "Cloudflare embeddings unavailable. Check the token and quota, then retry.") from exc


def draft(system, data, schema, limit):
    result = run_ai(MODEL, {
        "messages": [{"role": "system", "content": system}, {"role": "user", "content": data}],
        "response_format": {"type": "json_schema", "json_schema": schema},
        "max_tokens": limit, "temperature": 0,
    })
    answer = result["response"]
    usage = result.get("usage") or {}
    tokens = int(usage.get("total_tokens", 0)) if isinstance(usage, dict) else 0
    return (json.dumps(answer) if isinstance(answer, dict) else answer), tokens


def original(method, workspace, doc, data=None):
    # Keys come from an authorized database row, never a client-supplied path.
    if not all(re.fullmatch("[0-9a-f]{24}", value) for value in (workspace, doc)):
        raise ValueError("Invalid document key")
    root = os.environ["SUPABASE_URL"] + "/storage/v1/object/"
    key = os.environ["SUPABASE_SECRET_KEY"]
    headers = {"apikey": key, "Content-Type": "application/octet-stream"}
    if not key.startswith("sb_secret_"):
        headers["Authorization"] = "Bearer " + key
    path = f"{workspace}/{doc}"
    suffix = "authenticated/" if method == "GET" else ""
    url = root + suffix + "aegis-files"
    options = {"content": data}
    if method == "DELETE":
        headers["Content-Type"] = "application/json"
        options = {"json": {"prefixes": [path]}}
    else:
        url += "/" + path
    try:
        response = httpx.request(method, url, headers=headers, timeout=30, trust_env=False, **options)
        return response.raise_for_status().content
    except httpx.HTTPError as exc:
        raise HTTPException(503, "Private file storage unavailable. Check the bucket and server key.") from exc
