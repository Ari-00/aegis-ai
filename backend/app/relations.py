"""Traverse assessed clause pairs within the already authorized document scope."""
import re
from .analysis import patterns, topics

def paths(rows, q, edges, k):
    by_id={r["id"]:r for r in rows}
    query=" ".join(q.lower().split())
    requested={topics[i] for i,p in enumerate(patterns) if re.search(p,query)}
    if not requested:
        return [],[]
    def named(r):
        title=r["title"].casefold()
        key=title.split()[0] if title.split() else ""
        return title in query or (len(key)>3 and key not in {"vendor","internal","security","data","policy","service","agreement","contract"} and re.search(r"\b"+re.escape(key)+r"\b",query))
    candidates=[]
    for edge in edges:
        if edge["category"] not in requested:continue
        left=by_id.get(edge["a"])
        right=by_id.get(edge["b"])
        if not left or not right or left["doc"]!=edge["ref"] or right["doc"]!=edge["target"]:continue
        candidates.append((bool(named(right)),bool(named(left)),left,right,edge))
    if any(c[0] for c in candidates):
        candidates=[c for c in candidates if c[0]]
    if any(c[1] for c in candidates):
        candidates=[c for c in candidates if c[1]]
    hits={}
    trace=[]
    for _,__,left,right,e in candidates:
        if len(set(hits)|{left["id"],right["id"]})>k:continue
        for row in [left,right]:
            hits[row["id"]]={key:val for key,val in row.items() if key!="vector"}
        if len(trace)<k:
            trace.append(dict(category=e["category"],ref=left["title"],target=right["title"],classification=e["classification"],finding=e["id"]))
    return list(hits.values()),trace
