"""Local control previews, never formal credit."""
from collections import defaultdict
def make_controls(data,load,tasks):
    source=load(data/"WORLD1_CONTROL_RESERVES_0293.json")
    groups=defaultdict(list)
    for e in source["entries"]:
        assert e["assessmentEnabled"] is False
        groups[e["task"]].append(e)
    result={}
    for tid in ("003.06-T01","004.06-T01","006.06-T01","009.07-T01","010.06-T01"):
        variants=[]
        for e in groups[tid]:
            assert e["type"]=="quiz" and e["mode"]=="retention"
            items=e["payload"]["items"];c=e["criteria"]
            assert len(items)==c["total"] and 0<c["minCorrect"]<=len(items)
            assert c["firstAnswersImmutable"] and c["eachComponentAtLeastOneCorrect"]
            assert set(c["requiredComponents"])=={i["component"] for i in items}
            assert len({i["id"] for i in items})==len(items)
            assert all(len(i["choices"])>=2 and len(set(i["choices"]))==len(i["choices"]) and 0<=i["correct"]<len(i["choices"]) for i in items)
            variants.append({"id":e["id"],"items":items,"minCorrect":c["minCorrect"],"required":c["requiredComponents"]})
        assert len(variants)==2
        result[tid]={"kind":"quiz","variants":variants}
    review={r["id"]:r for r in source["review"]}
    for tid in ("003.06-T02","005.06-T02"):
        entries=groups[tid]
        assert all(e["type"]=="sequence" and e["mode"]=="independent" and review[e["id"]]["decision"]=="candidate_no_match_in_checked_scope" and not review[e["id"]]["peerMatches"] for e in entries)
        def pattern(e):
            ns=e["payload"]["notes"]
            assert ns and all(type(n) is int and 36<=n<=96 for n in ns)
            return {"notes":ns,"source":e["id"]}
        if tid=="003.06-T02":
            a=[e for e in entries if not e["criteria"].get("ascendingBC")]
            b=[e for e in entries if e["criteria"].get("ascendingBC")]
            assert len(a)==len(b)==2
            assert all(any(x%12==11 and y==x+1 for x,y in zip(e["payload"]["notes"],e["payload"]["notes"][1:])) for e in b)
            pairs=list(zip(a,b));policy="octave_shift";display="letters"
        else:
            assert len(entries)==2
            pairs=[(e,) for e in entries];policy="exact";display="russian"
        result[tid]={"kind":"midi","policy":policy,"display":display,"variants":[{"id":"+".join(e["id"] for e in pair),"patterns":[pattern(e) for e in pair]} for pair in pairs]}
    assert len(result)==7 and all(t in tasks and "control" in tasks[t]["mode"] for t in result)
    return result,groups
