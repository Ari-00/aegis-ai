from backend.app.corpus import sample, topics
from backend.app.retrieval import *
from backend.app.analysis import classify
from backend.app.ingestion import chunks
import csv, sys, platform, math, statistics

out = Path("benchmarks/raw-results")
out.mkdir(exist_ok=True, parents=True)
n = int(sys.argv[1]) if len(sys.argv) > 1 else 20
corpus = list(sample(n))
rows = []
gold = []
queries = [
    "How long may customer records be kept after termination?",
    "What is the security incident reporting deadline?",
    "Do subcontractors need prior approval?",
    "Can customers audit operations annually?",
    "Where is data residency limited to?",
    "Is multi-factor authentication required for administrators?",
    "How often is a backup made?",
    "How many years does confidentiality survive?",
    "What is the deadline to restore service?",
    "When must user profiles be deleted on request?",
]
start = time.perf_counter()
with open("datasets/documents.jsonl", "w") as f:
    for i, (title, kind, lines) in enumerate(corpus):
        f.write(json.dumps(dict(id=i, title=title, kind=kind, lines=lines)) + "\n")
        group = chunks("\n".join(lines).encode(), title + ".txt", title, str(i))
        rows += group
        for r in group:
            text = r["text"].split(" • ")[-1]
            j = next(
                k
                for k, t in enumerate(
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
                )
                if text.startswith(t)
            )
            gold.append(
                dict(
                    q=title.split()[0] + ": " + queries[j],
                    id=r["id"],
                    answer=r["text"],
                    category=topics[j],
                    doc=i,
                )
            )
index(rows)
duration = time.perf_counter() - start
import random

random.Random(147).shuffle(gold)
size = 50 if n == 20 else 200
gold = gold[: int(size * 0.9)] + [
    dict(
        q="What is the " + x + "?",
        id=None,
        answer=None,
        category="Unanswerable",
        doc=None,
    )
    for x in [
        "cafeteria menu",
        "parking fee",
        "maternity allowance",
        "tax rate",
        "vacation entitlement",
        "holiday schedule",
        "president salary",
        "travel budget",
        "uniform color",
        "mileage cap",
        "pension age",
        "leave balance",
        "telephone number",
        "bank address",
        "stock price",
        "office postcode",
        "weather forecast",
        "lunch break",
        "relocation bonus",
        "shipping charge",
    ][: size // 10]
]
random.Random(42).shuffle(gold)
for i, goldrow in enumerate(gold):
    goldrow.update(
        split="test" if i % 5 == 0 else "validation" if i % 5 == 1 else "development",
        qid=i,
    )
Path("datasets/labels.json").write_text(json.dumps(gold, indent=2))
summary = dict(
    count=n,
    chunks=len(rows),
    seconds=duration,
    encoder="BGE" if dense() else "hash",
    system=platform.platform(),
    python=platform.python_version(),
    modes={},
    n=len(gold),
)


def save():
    (out / "summary.json").write_text(json.dumps(summary, indent=2))


for mode in MODES:
    records = []
    for g in gold:
        r = ask(rows, g["q"], mode, 5)
        ids = [x["id"] for x in r["hits"]]
        rank = ids.index(g["id"]) + 1 if g["id"] in ids else 0
        records.append(
            dict(
                **g,
                rank=rank,
                returned=ids,
                ms=r["ms"],
                attempts=len(r["attempts"]),
                verified=sum(
                    x["text"] == next(y["text"] for y in rows if y["id"] == x["id"])
                    for x in r["hits"]
                )
            )
        )
    (out / (mode + ".json")).write_text(json.dumps(records, indent=2))
    ans = [r for r in records if r["id"]]
    t = [r["ms"] for r in records]
    ranks = [r["rank"] for r in ans]
    metrics = dict(
        recall=sum(bool(i) for i in ranks) / len(ans),
        precision=sum(bool(i) for i in ranks) / (5 * len(ans)),
        mrr=sum(1 / i for i in ranks if i) / len(ans),
        ndcg=sum(1 / math.log2(i + 1) for i in ranks if i) / len(ans),
        top1=ranks.count(1) / len(ans),
        p50=float(np.percentile(t, 50)),
        p95=float(np.percentile(t, 95)),
        qps=len(t) * 1000 / sum(t),
        abstain=sum(not r["returned"] and not r["id"] for r in records),
        verified=sum(r["verified"] for r in records),
        quotes=sum(len(r["returned"]) for r in records),
        heldout=[r["rank"] for r in ans if r["split"] == "test"],
    )
    summary["modes"][mode] = metrics
    print(mode, metrics, flush=True)
    save()
cases = []
for i, (title, kind, lines) in enumerate(corpus[1:]):
    for j, base in enumerate(corpus[0][2]):
        clause = "" if j == 2 and i % 5 == 0 else lines[j - int(i % 5 == 0 and j > 2)]
        expected = (
            "Missing requirement"
            if not clause
            else (
                "Ambiguous"
                if "promptly" in clause or "Except" in clause
                else (
                    "Potential conflict"
                    if any(
                        t in clause
                        for t in [
                            ["60 days", "90 days", "180 days"],
                            ["72 hours"],
                            ["need not"],
                            ["may not"],
                            ["Germany"],
                            ["optional"],
                            ["48 hours"],
                            ["3 years"],
                            ["8 hours"],
                            ["30 days"],
                        ][j]
                    )
                    else "Consistent"
                )
            )
        )
        cases.append(
            dict(
                reference=base,
                target=clause,
                expected=expected,
                predicted=classify(base, clause, j)[0],
            )
        )
(out / "conflicts.json").write_text(json.dumps(cases, indent=2))
for label, a, b in [
    ("tp", True, True),
    ("fp", False, True),
    ("fn", True, False),
    ("tn", False, False),
]:
    summary[label] = sum(
        (x["expected"] == "Potential conflict") == a
        and (x["predicted"] == "Potential conflict") == b
        for x in cases
    )
summary["correct"] = sum(x["expected"] == x["predicted"] for x in cases)
summary["cases"] = len(cases)
save()
