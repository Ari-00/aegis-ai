"""Additional stress set. Measure evidence retrieval, not reasoning ability."""

import json, time, random
from pathlib import Path
from backend.app.corpus import sample
from backend.app.ingestion import chunks
from backend.app.retrieval import index, ask

import os

out = Path(os.getenv("BENCH_DIR", "benchmarks/stress"))
out.mkdir(exist_ok=True)
rows = []
lookup = {}
names = []
for i, (title, kind, lines) in enumerate(sample(100)):
    names.append(title)
    group = chunks("\n".join(lines).encode(), title + ".txt", title, str(i))
    for j, t in enumerate(
        [
            "Customer",
            "Report",
            "Subcontractors",
            "The customer",
            "Data residency",
            "Multi-factor",
            "Complete",
            "Confidentiality",
            "Restore",
            "Delete",
        ]
    ):
        lookup[i, j] = next(
            (r for r in group if r["text"].split(" • ")[-1].startswith(t)), None
        )
    rows += group
(out / "corpus.json").write_text(json.dumps(rows))
questions = []


def add(kind, q, refs):
    questions.append(
        dict(
            kind=kind,
            q=q,
            expected=[lookup[x]["id"] for x in refs],
            references=[lookup[x]["text"] for x in refs],
        )
    )


rng = random.Random(247)
for i in range(1, 41):
    j = [0, 1, 3, 4, 5, 6, 7, 8, 9][i % 9]
    add(
        "factual",
        names[i]
        + " — "
        + [
            "post-termination record retention",
            "incident notification deadline",
            "",
            "customer inspection rights",
            "permitted data geography",
            "MFA for privileged accounts",
            "backup cadence",
            "secrecy term",
            "recovery time",
            "user profile deletion deadline",
        ][j]
        + "?",
        [(i, j)],
    )
for i in range(1, 31):
    add(
        "multi-document",
        f"Compare the backup cadence in {names[i]} and {names[i+1]}.",
        [(i, 6), (i + 1, 6)],
    )
for i in range(1, 26):
    add(
        "numeric",
        f"How many days apart are retention limits in {names[i]} and the internal standard?",
        [(i, 0), (0, 0)],
    )
for i in [i for i in range(1, 100) if "30 days" not in lookup[i, 0]["text"]][:25]:
    add(
        "conflict",
        f"Is {names[i]} consistent with the internal standard on retained records?",
        [(i, 0), (0, 0)],
    )
for i in range(1, 100, 5):
    add("missing", f"Does {names[i]} require written approval for subcontractors?", [])
for i in range(1, 21):
    add(
        "multi-hop",
        f"For {names[i]}, find the region and the rule governing administrator access.",
        [(i, 4), (i, 5)],
    )
for i in range(1, 21):
    add("unanswerable", f"What is the meal allowance under {names[i]}?", [])
for i in range(2, 100, 5):
    add(
        "ambiguous", f"What remedy applies if the terms of {names[i]} are breached?", []
    )
rng.shuffle(questions)
for i, x in enumerate(questions):
    x.update(
        id=i,
        split="test" if i % 5 == 0 else "validation" if i % 5 == 1 else "development",
    )
(out / "labels.json").write_text(json.dumps(questions, indent=2))
index(rows)
import sys

for mode in sys.argv[1:] or ["Hybrid", "Reranked", "Agentic"]:
    records = []
    for x in questions:
        result = ask(rows, x["q"], mode, 5)
        ids = [r["id"] for r in result["hits"]]
        records.append(
            dict(
                **x,
                returned=ids,
                ms=result["ms"],
                hits=len(set(ids) & set(x["expected"])),
            )
        )
    (out / (mode + ".json")).write_text(json.dumps(records, indent=2))
    print(
        mode,
        len(questions),
        len(rows),
        sum(r["hits"] for r in records),
        sum(len(r["expected"]) for r in records),
        flush=True,
    )
