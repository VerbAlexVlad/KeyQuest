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
    # Staff reading: pitch only, without names or keyboard hints.
    tid="008.06-T02"
    entries=groups[tid]
    assert len(entries)==2 and all(e["type"]=="sequence" and review[e["id"]]["decision"]=="candidate_no_match_in_checked_scope" for e in entries)
    assert all(len(e["payload"]["notes"])==5 and set(e["payload"]["notes"])<={60,62,64} for e in entries)
    result[tid]={"kind":"midi","policy":"exact","display":"staff","variants":[{"id":e["id"],"patterns":[{"notes":e["payload"]["notes"]}]} for e in entries]}
    # Timed candidates: keep the original attack and half-note requirements separate.
    for tid,ids,min_attacks,display,tempos in (
        ("006.06-T02",["006.06-R01","006.06-R02"],4,"names",[40,50,60]),
        ("009.07-T02",["009.07-R03","009.07-R04"],3,"staff",[40,50,60]),
        ("010.06-T02",["010.06-R01","010.06-R02","010.06-R05","010.06-R06"],5,"staff",[40,50,60])):
        variants=[]
        for e in groups[tid]:
            if e["id"] not in ids:continue
            assert e["type"]=="timed_sequence" and e["mode"]=="independent" and review[e["id"]]["decision"]=="candidate_no_match_in_checked_scope"
            p=e["payload"];attacks=p["attacks"];total=p["totalTicks"]
            assert p["ppq"]==480 and total in (1920,3840)
            assert all(len(a["midi"])==1 and a["midi"][0] in (60,62,64,65,67) and a["duration"] in (480,960) for a in attacks)
            assert [a["at"] for a in attacks]==[sum(b["duration"] for b in attacks[:i]) for i in range(len(attacks))]
            assert sum(a["duration"] for a in attacks)==total
            required=[i for i,a in enumerate(attacks) if a["duration"]==960]
            assert len(attacks)==(6 if tid=="010.06-T02" else min_attacks)
            assert len(required)==(2 if tid=="010.06-T02" else 1 if tid=="009.07-T02" else 0)
            variants.append({"id":e["id"],"notes":[{"pitch":a["midi"][0],"at":a["at"],"duration":a["duration"]} for a in attacks],"totalTicks":total,"requiredHolds":required,"minAttacks":min_attacks})
        assert len(variants)==len(ids)
        result[tid]={"kind":"timed","display":display,"tempos":tempos,"variants":variants}
    import runpy
    ear=runpy.run_path("overlays/v158/ear_control_catalog.py")["make_ear_controls"](data,load,tasks)
    assert not set(result)&set(ear)
    result.update(ear)
    written=runpy.run_path("overlays/v158/dictation_control_catalog.py")["make_dictation_controls"](data,load,tasks)
    assert not set(result)&set(written)
    result.update(written)
    assert len(result)==36 and all(t in tasks and "control" in tasks[t]["mode"] for t in result)
    return result,groups
