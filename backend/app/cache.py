"""Reuse only verified passages from this user's live, authorized corpus."""

import json, re, time
import numpy as np
from .retrieval import embed, terms


def fingerprint(q):
    # Only permit wording changes from a small equivalence list.
    s = re.sub(r"\b(please|kindly)\b", "", q.lower())
    s = re.sub(r"\b(retain|keep)\b", "retain", s)
    return terms(s)


def cached(previous, p, scope, rows):
    texts = {r["id"]: r["text"] for r in rows}
    for old in previous:
        if (
            old.get("scope") != scope
            or time.time() - old.get("origin", 0) > 600
            or not old.get("hits")
        ):
            continue
        if any(texts.get(r["id"]) != r["text"] for r in old["hits"]):
            continue
        if old["q"] == p.q:
            return old, "Exact"
        if fingerprint(old["q"]) == fingerprint(p.q) and not re.search(
            r"[^\w\s?.,]", p.q + old["q"]
        ):
            x, y = embed([old["q"], p.q])
            if float(x @ y) >= 0.94:
                return old, "Semantic"
    return None, "Miss"
