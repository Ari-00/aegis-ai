import re
from pydantic import BaseModel
from .corpus import topics

patterns = [
    r"retain|retention|eras|delet.*terminat",
    r"incident|breach",
    r"subcontract|subprocess",
    r"audit",
    r"residenc|stored in",
    r"multi.factor|mfa",
    r"backup",
    r"confidential",
    r"restore service|service restoration",
    r"delet.*request",
]


def topic(s):
    for i, p in enumerate(patterns):
        if re.search(p, s, re.I):
            return i


def value(s, i):
    s = s.lower()
    if i in [2, 3, 5]:
        if re.search(r"need not|may not|optional|prohibited|not required", s):
            return False
        if re.search(r"must|may|required|shall", s):
            return True
    if i == 4:
        m = re.search(r"(?:limited to|stored in) ([a-z ]+)", s)
        return m[1].strip() if m else None
    m = re.findall(r"(\d+)\s*(hour|day|year|week|minute)s?\b", s)
    if len(m) == 1:
        return (
            int(m[0][0])
            * dict(hour=1, day=24, year=8760, week=168, minute=1 / 60)[m[0][1]]
        )


def classify(a, b, i):
    if not b:
        return "Missing requirement", "No matching clause located."
    if not a:
        return "Insufficient evidence", "Reference has no matching clause."
    x, y = value(a, i), value(b, i)
    if (
        x is None
        or y is None
        or re.search(r"except|unless|subject to|at least", a + b, re.I)
    ):
        return "Ambiguous", "Check the scope, exception or missing threshold."
    for p in [
        "terminat",
        "discovery",
        "request",
        "outage",
        "annually",
        "administrator",
        "profile",
        "customer (?:records|data)",
    ]:
        if bool(re.search(p, a, re.I)) != bool(re.search(p, b, re.I)):
            return "Ambiguous", "Scope or starting event differs."
    if i in [2, 3, 4, 5]:
        bad = x != y
        detail = f"Reference value {x}, target value {y}."
    else:
        bad = y < x if i == 7 else y > x
        unit, k = (
            ("years", 8760) if i == 7 else ("days", 24) if i in [0, 9] else ("hours", 1)
        )
        detail = f"Reference {x/k:g} {unit}, target {y/k:g} {unit}. Difference {abs(y-x)/k:g} {unit}."
    return ("Potential conflict" if bad else "Consistent"), detail


class Finding(BaseModel):
    category: str
    classification: str
    reason: str
    requirement: dict
    clause: dict | None
    likelihood: int
    impact: int
    score: int
    remediation: str


def compare(ref, target, category="", impact=0):
    for i, c in enumerate(topics):
        if category and category != c:
            continue
        a = [r for r in ref if topic(r["text"]) == i]
        b = [r for r in target if topic(r["text"]) == i]
        if not a:
            continue
        status, why = classify(a[0]["text"], b[0]["text"] if b else "", i)
        if len(a) > 1 or len(b) > 1:
            status, why = (
                "Ambiguous",
                "Multiple candidate clauses. Confirm the applicable version.",
            )
        l = {
            "Consistent": 1,
            "Potential conflict": 5,
            "Missing requirement": 3,
            "Ambiguous": 2,
        }[status]
        m = impact or [5, 5, 4, 3, 4, 5, 3, 2, 3, 3][i]
        yield Finding(
            category=c,
            classification=status,
            reason=why,
            requirement=a[0],
            clause=b[0] if b else None,
            likelihood=l,
            impact=m,
            score=l * m if l > 1 else 1,
            remediation={
                "Consistent": "Confirm scope before sign-off.",
                "Ambiguous": "Request a precise definition and applicable exceptions.",
                "Potential conflict": "Align the target with the cited requirement or document an approved exception.",
                "Missing requirement": "Check for equivalent wording before adding the reference clause.",
            }[status],
        ).model_dump()
