import pytest
from backend.app.intervals import compare_intervals
from backend.app.retrieval import retrieve

def evidence(a,b):
    return [dict(id=str(i),doc=str(i),title=name,text=text) for i,(name,text) in enumerate([
        ("Internal Security Standard",a),("Sample DPA",b)])]

@pytest.mark.parametrize("topic,template,unit", [
 ("backup","Complete a backup every {}.","day"),
 ("backups","Backups must be taken every {}.","week"),
 ("incident reporting","Report security incidents within {} of discovery.","hour"),
 ("retention","Customer records may be retained for up to {} after termination.","day"),
 ("service restoration","Restore service within {} of outage.","week"),
 ("profile deletion","Delete user profiles within {} of request.","day"),
])
def test_unit_conversion(topic,template,unit):
    rows=evidence(template.format("1 "+unit),template.format("36 hours"))
    res,warning=compare_intervals(topic+" against internal standard",rows[::-1],rows,4)
    assert not warning and res["items"][0]["source"]==2
    assert res["items"][1]["delta"]==36-{"week":168,"day":24,"hour":1}[unit]

@pytest.mark.parametrize("problem",["duplicate","missing","exception","negated","clauses","zero"])
def test_refuse_ambiguous(problem):
    a="Complete a backup every 24 hours."
    r=evidence(a,a)
    if problem=="duplicate": r.append(dict(r[0],doc="duplicate",id="other"))
    if problem=="missing": r.pop(0)
    if problem=="exception": r[1]["text"]+=" Unless a waiver applies."
    if problem=="negated": r[1]["text"]="Do not "+a
    if problem=="clauses": r.append(dict(r[1],id="other"))
    if problem=="zero": r[1]["text"]="Complete a backup every 0 days."
    out,notice=compare_intervals("backup against the internal standard",r,r,4)
    assert not out and notice

def test_numbered_scope():
    rows=evidence("Section 11 payment", "Section 1 payment")
    assert [r["doc"] for r in retrieve(rows,"section 1 payment","Keyword",3)]==["1"]
