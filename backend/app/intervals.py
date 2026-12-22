"""Conservative comparisons of explicit contract intervals against one named policy."""
import re

POLICY = re.compile(r"\binternal\s+(?:security\s+)?standard\b", re.I)
HOURS = r"([1-9]\d{0,5})\s+(hours?|days?|weeks?)"
RULES = [
    ("Backup frequency", r"\bbackups?\b|\bback up\b",
     r"(?:(?:complete|perform|run) (?:a )?backups?|backups? (?:must be (?:completed|performed|taken)|are required)|back up (?:customer )?data) (?:at least )?every "),
    ("Incident reporting", r"incident|breach",
     r"report security incidents within ", r" of discovery"),
    ("Data retention", r"retention|retain|kept",
     r"customer records may be retained for up to ", r" after termination"),
    ("Service restoration", r"restore service|service restoration",
     r"restore service within ", r" of outage"),
    ("Profile deletion", r"profile deletion|delete user profiles",
     r"delete user profiles within ", r" of request"),
]

def compare_intervals(q, hits, rows, k):
    rules = [r for r in RULES if re.search(r[1],q,re.I)]
    if not POLICY.search(q) or not rules:
        return None, ""
    if len(rules)!=1:
        return None, "Compare one requirement at a time to calculate a difference."
    label, pattern, prefix, *suffix = rules[0]
    refs = {r["doc"] for r in rows if POLICY.fullmatch(r["title"].strip())}
    if not refs:
        return None, "Internal standard missing from the selected sources. Include the policy to compare intervals."
    if len(refs)>1:
        return None, "Multiple internal standards found. Select one version to compare."
    ref=next(iter(refs))
    selected={h["doc"] for h in hits}
    candidates={}
    for r in rows:
        if r["doc"] in selected or r["doc"] == ref:
            text=r["text"].split(" • ")[-1].strip()
            if re.search(pattern,text,re.I):
                candidates.setdefault(r["doc"],[]).append((r,text))
    if ref not in selected or len(selected)<2:
        return None, "Comparison incomplete. Include the internal standard and vendor clauses and raise Top if needed."
    items=[]
    for doc in sorted(selected,key=lambda key:(key!=ref,key)):
        options=candidates.get(doc,[])
        if len(options)!=1:
            return None, "Missing or multiple matching clauses. Check the applicable version before comparing."
        row,text=options[0]
        m=re.fullmatch(prefix+HOURS+''.join(suffix)+r"\.?",text,re.I)
        pos=next((i for i,h in enumerate(hits,1) if h["id"]==row["id"]),None)
        if not m or not pos:
            return None, "The interval or its conditions need manual review. No automatic conclusion."
        hours=int(m[1])*dict(hour=1,day=24,week=168)[m[2].lower().rstrip('s')]
        items.append(dict(source=pos,title=row["title"],hours=hours))
    if len({i['title'].casefold() for i in items})!=len(items):
        return None, "Duplicate titles found. Select one version of each document."
    items[1:]=sorted(items[1:],key=lambda x:(-x['hours'],x['title']))
    for item in items:
        item["delta"]=item["hours"]-items[0]["hours"]
    unit="days" if all(i["hours"]%24==0 for i in items) and label in ("Data retention","Profile deletion") else "hours"
    scale=24 if unit=="days" else 1
    for i,item in enumerate(items):
        delta=item["delta"]//scale
        item["duration"]=f"{item['hours']//scale} {unit}"
        item["verdict"]=("Policy baseline" if not i else
                         f"Potential conflict · {delta} {unit} longer" if delta>0 else
                         f"{-delta} {unit} shorter" if delta<0 else f"Matches · 0 {unit} difference")
    return dict(label=label,items=items), ""
