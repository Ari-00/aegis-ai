import os, re, time, json, threading
from functools import lru_cache
from typing import TypedDict
import numpy as np
from rank_bm25 import BM25Okapi
from langgraph.graph import StateGraph, START, END
from .generation import generate, BATCH
from .analysis import topic
from .intervals import compare_intervals, POLICY
from .corpus import topics
from . import cloud
from pathlib import Path

ROOT = Path(os.getenv("MODEL_DIR", "models"))
MODES = ["Vector", "Keyword", "Hybrid", "Reranked", "Corrective", "Agentic", "Graph"]


def terms(s):
    return re.findall(r"[a-z0-9]+", s.lower())


@lru_cache
def load(name):
    from tokenizers import Tokenizer
    import onnxruntime as rt

    p = ROOT / name
    tok = Tokenizer.from_file(str(p / "tokenizer.json"))
    tok.enable_padding()
    tok.enable_truncation(max_length=256)
    opts = rt.SessionOptions()
    opts.intra_op_num_threads = 2
    return tok, rt.InferenceSession(str(next(p.glob("*.onnx"))), opts)


def predict(name, items):
    tok, session = load(name)
    enc = tok.encode_batch(items)
    inputs = {
        k: np.array([getattr(t, v) for t in enc], dtype=np.int64)
        for k, v in [
            ("input_ids", "ids"),
            ("attention_mask", "attention_mask"),
            ("token_type_ids", "type_ids"),
        ]
    }
    return session.run(None, inputs)[0]


def dense():
    return (ROOT / "bge/model.onnx").exists()


def embed(texts):
    if cloud.enabled():
        return cloud.embed(texts)
    if not dense():
        from sklearn.feature_extraction.text import HashingVectorizer

        return (
            HashingVectorizer(n_features=384, ngram_range=(1, 2))
            .transform(texts)
            .toarray()
        )
    out = np.vstack(
        [
            predict("bge", texts[i : i + BATCH])[:, 0, :]
            for i in range(0, len(texts), BATCH)
        ]
    )
    return out / np.linalg.norm(out, axis=1, keepdims=True).clip(1e-9)


def index(rows):
    if not rows:
        return
    for r, v in zip(rows, embed([r["title"] + " " + r["text"] for r in rows])):
        r["vector"] = v.tolist()


def public(r):
    return {k: v for k, v in r.items() if k != "vector"}


def query_vector(q):
    return embed(["Represent this sentence for searching relevant passages: " + q if dense() or cloud.enabled() else q])[0]


def retrieve(rows, q, mode, k, query_embedding=None):
    if not rows:
        return []
    # Resolve explicit numbered identifiers before scoring individual terms.
    if mode == "Keyword":
        for key,num in re.findall(r"\b(section|schedule|division|clause|article|appendix)\s+(\d+)\b(?!\.\d)", q, re.I):
            pattern = re.compile(r"\b"+key+r"\s+"+num+r"\b(?!\.\d)",re.I)
            subset=[r for r in rows if pattern.search(r["text"]) or pattern.search(r["title"])]
            if subset:
                rows=subset
    docs = [r["title"] + " " + r["text"] for r in rows]
    order = lambda a: np.argsort(-a, kind="stable")
    if mode != "Keyword":
        vec = (
            np.array([r["vector"] for r in rows])
            @ (query_vector(q) if query_embedding is None else query_embedding)
        )
    if mode != "Vector":
        bm = BM25Okapi([terms(s) for s in docs]).get_scores(terms(q))
    if mode == "Vector":
        scores = vec
    elif mode == "Keyword":
        scores = bm
    else:
        scores = sum(1 / (60 + np.argsort(order(a)) + 1) for a in [vec, bm])
        if mode == "Graph":
            t = topic(q)
            if t is not None:
                scores += np.array(
                    [0.008 if topic(r["text"]) == t else 0 for r in rows]
                )
    ids = order(scores)[: max(10, k)]
    if mode in ["Reranked", "Corrective", "Agentic"]:
        if not cloud.enabled() and (ROOT / "rerank/model_quantized.onnx").exists():
            cross = predict("rerank", [(q, docs[i]) for i in ids]).ravel()
        else:
            cross = np.array([len(set(terms(q)) & set(terms(docs[i]))) for i in ids])
        scores = scores.astype(float)
        scores[ids] = cross
        ids = ids[order(cross)]
    return [
        dict(public(rows[i]), rankScore=round(float(scores[i]), 5)) for i in ids[:k]
    ]


class State(TypedDict, total=False):
    rows: list
    q: str
    mode: str
    k: int
    hits: list
    attempts: list
    model: str
    tokens: int
    requested: int
    edges: list
    trace: list
    steps: list


def grounded(q, hits):
    """A title alone must never qualify a passage as an answer."""
    if not hits:
        return []
    stop = set(
        "what which where who when why is are the a an do does must be about can and for with how long of to in after within please tell me our policy data under if applies terms apply their find my much may it will should this that".split()
    )
    synonyms = {
        "kept": "retain",
        "keep": "retain",
        "retention": "retain",
        "retained": "retain",
        "erased": "retain",
        "incident": "incident",
        "incidents": "incident",
        "breach": "incident",
        "notification": "report",
        "notify": "report",
        "reporting": "report",
        "approval": "approval",
        "geography": "residency",
        "region": "residency",
        "mfa": "multi",
        "secrecy": "confidentiality",
        "inspection": "audit",
        "recovery": "restore",
        "restoration": "restore",
        "deletion": "delete",
        "cadence": "every",
        "backups": "backup",
        "subcontractor": "subcontractors",
    }

    def norm(text):
        return {synonyms.get(t, t) for t in terms(text) if t not in stop}

    titles = {r["title"] for r in hits}
    subject = norm(q) - set().union(*(norm(t) for t in titles))
    if not subject:
        subject = norm(q)
    # Generic actors alone cannot support a question about a specific obligation.
    if subject & {"audit","residency","confidentiality","retain","backup","incident","subcontractors"}:
        subject -= {"customer","customers","vendor","vendors","company","contract"}
    explicit = [t for t in titles if t.lower() in q.lower()]
    return [
        r
        for r in hits
        if (not explicit or r["title"] in explicit or "internal standard" in q.lower())
        and subject & norm(r["text"].split(" • ")[-1])
    ]


def search(s):
    q = " ".join(s["q"].split())
    if s["attempts"]:
        q = re.sub("kept|keep|erase", "retention", q, flags=re.I)
        q = re.sub("notify|breach", "incident reporting", q, flags=re.I)
        if len(s["attempts"]) == 2:
            q = " ".join(terms(q)[:6])
    if s["mode"]=="Graph" and s.get("edges") and s["k"]>=2:
        from .relations import paths
        hits,trace=paths(s["rows"],q,s["edges"],s["k"])
        if hits:
            return dict(hits=hits,trace=trace,attempts=[q],steps=s["steps"]+["Match policy category","Traverse assessment links"])
    partitions = {}
    if s["mode"] == "Agentic":
        for r in s["rows"]:
            name = r["title"].lower()
            tokens = terms(name)
            if name and (
                name in q.lower()
                or (len(tokens) > 2 and (tokens[0] + " " + tokens[-1]) in q.lower())
            ):
                partitions.setdefault(r["doc"], []).append(r)
    if s["mode"] == "Agentic":
        exact_docs = set(partitions)
        hints = {t for t in terms(q) if len(t) > 3} - {
            "data",
            "vendor",
            "policy",
            "contract",
            "security",
            "internal",
            "customer",
            "master",
            "service",
            "access",
            "agreement",
            "backup",
            "reference",
            "standard",
        }
        # A full title must not expand to every version from the same vendor.
        hints -= {terms(part[0]["title"])[0] for part in partitions.values() if terms(part[0]["title"])}
        for r in s["rows"]:
            title = terms(r["title"])
            if len(title) > 1 and title[0] in hints and r["doc"] not in exact_docs:
                partitions.setdefault(r["doc"], []).append(r)
    if partitions:
        from itertools import zip_longest

        buckets = []
        subject = q.lower()
        for part in partitions.values():
            subject = subject.replace(part[0]["title"].lower(), "")
        subject = subject.strip() or q
        from .analysis import patterns
        # Expand query terms only. Keep the source text and scoring rules intact.
        expanded=re.sub(r"\b(region|geography)\b",r"\1 data residency",subject)
        expanded=re.sub(r"\b(administrator|privileged) access\b",r"\1 access multi-factor authentication",expanded)
        facets=[re.compile(p,re.I) for p in patterns if re.search(p,expanded,re.I)]
        vector = query_vector(expanded)
        for group in list(partitions.values())[:s["k"]]:
            depth=max(12,s["k"]) if facets else s["k"]
            ranked=grounded(s["q"],retrieve(group,expanded,"Hybrid",depth,vector))
            # Give each requested topic a slot before adding repeated clauses.
            first=[]
            if facets:
                for facet in facets:
                    best=next((r for r in ranked if facet.search(r["text"].split(" • ")[-1])),None)
                    if best and best not in first:first.append(best)
            buckets.append((first+[r for r in ranked if r not in first])[:s["k"]])
        hits = [r for batch in zip_longest(*buckets) for r in batch if r][: s["k"]]
    else:
        hits = retrieve(s["rows"], q, s["mode"], s["k"])
    if not partitions:
        hits = grounded(s["q"], hits)
    if s["mode"] == "Agentic" or s["model"] != "Extractive":
        from .analysis import patterns

        matches = {
            i for i, pattern in enumerate(patterns) if re.search(pattern, s["q"], re.I)
        }
        if partitions and len(facets)>1:
            matches.update(i for i,p in enumerate(patterns) if re.search(p,expanded,re.I))
        if matches:
            hits = [
                r
                for r in hits
                if any(re.search(patterns[t], r["text"], re.I) for t in matches)
            ]
    return dict(
        hits=hits,
        requested=len(partitions),
        attempts=s["attempts"] + [q],
        steps=s["steps"]
        + (["Split named documents"] if partitions else [])
        + ["Retrieve", "Check relevance"],
    )


def route(s):
    return (
        "search"
        if not s["hits"]
        and s["mode"] in ["Corrective", "Agentic"]
        and len(s["attempts"]) < 3
        else "verify"
    )


def verify(s):
    hits = s["hits"]
    tokens = 0

    allowed = {(r["id"], r["text"]) for r in s["rows"]}
    return dict(
        hits=[r for r in hits if (r["id"], r["text"]) in allowed],
        tokens=tokens,
        steps=s["steps"] + ["Select evidence", "Verify citations"],
    )


g = StateGraph(State)
g.add_node("search", search)
g.add_node("verify", verify)
g.add_edge(START, "search")
g.add_conditional_edges("search", route, {"search": "search", "verify": "verify"})
g.add_edge("verify", END)
flow = g.compile()


def ask(rows, q, mode="Reranked", k=4, model="Extractive", context="", edges=None, evidence_rows=None):
    start = time.perf_counter()
    lookup = q
    if (
        context
        and re.search(
            r"\b(it|that|this|they|those|same|them|these|more|explain|why|what about)\b",
            q,
            re.I,
        )
        and topic(q) is None
    ):
        lookup = context[:160] + " " + q
    s = flow.invoke(
        dict(
            rows=rows,
            q=lookup,
            mode=mode,
            k=k,
            attempts=[],
            edges=edges or [],
            steps=["Scope sources"],
            model=model,
        )
    )
    retrieved = time.perf_counter()
    s["q"] = q
    claims = []
    notice = ""
    if s["hits"] and model != "Extractive":
        claims, s["tokens"], notice = generate(
            (
                "Previous question: " + context[:160] + " Current question: "
                if context
                else ""
            )
            + q,
            s["hits"],
            model,
        )
        s["steps"] += ["Draft with Cloudflare" if cloud.enabled() else "Draft local answer", "Check source references"]
    generated = time.perf_counter()
    allow_cache = not notice
    fallback = notice
    comparison, warning = compare_intervals(q, s["hits"], evidence_rows if evidence_rows is not None else rows, k)
    if POLICY.search(q) and s.get("requested",0) > k:
        comparison = None
        warning = f"Top {k} cannot cover all {s['requested']} sources. Raise Top or narrow the selection."
    elif comparison and s.get("requested",0)>len(comparison["items"]):
        comparison = None
        warning = "Some named sources have no matching clause. Review the available evidence."
    summary = ""
    if comparison:
        s["steps"].append("Calculate interval differences")
        summary = comparison["label"] + ". " + " ".join(
            f"[{i['source']}] {i['title']} · {i['duration']} · {i['verdict']}."
            for i in comparison["items"])
    caution = " ".join(x for x in [warning,fallback] if x)
    notice = " ".join(x for x in [summary,caution] if x)
    return {
        "trace":s.get("trace",[]),
        "comparison":comparison,
        "warning":caution,
        "timing":dict(retrieval=round((retrieved-start)*1000,1),
                      draft=round((generated-retrieved)*1000,1),
                      comparison=round((time.perf_counter()-generated)*1000,1)),
        "claims": claims,
        "notice": notice,
        "allow_cache": allow_cache,
        "kind": (
            "Generated draft"
            if claims
            else "No evidence" if not s["hits"] else "Source excerpts"
        ),
        **{
            key: s[key]
            for key in ["q", "hits", "mode", "tokens", "model", "steps", "attempts"]
        },
        "ms": round((time.perf_counter() - start) * 1000, 2),
        "answer": (notice + "\n" if notice else "") + ("\n".join(f"[{c['source']}] {c['text']}" for c in claims)
        or "\n".join(f"[{i+1}] " + r["text"] for i, r in enumerate(s["hits"]))
        or "Insufficient evidence in the selected documents."),
    }
