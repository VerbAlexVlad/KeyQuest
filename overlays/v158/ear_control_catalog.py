"""Fixed source control previews. No fresh-bank or skill-credit claim."""
from collections import Counter
def make_ear_controls(data,load,tasks):
    rules={r["taskId"]:r for r in load(data/"WORLD9_CONTROL_RULES.json")["controls"]}
    labels={"m2":"Малая секунда","M2":"Большая секунда","m3":"Малая терция","M3":"Большая терция","P4":"Чистая кварта","P5":"Чистая квинта","P8":"Октава","M7":"Большая септима","major":"Мажор","minor":"Минор","T":"Тоника","S":"Субдоминанта","D":"Доминанта"}
    distances={"m2":1,"M2":2,"m3":3,"M3":4,"P4":5,"P5":7,"M7":11,"P8":12}
    def events(ns,sim=False,offset=0):
        assert ns and all(type(n) is int and 36<=n<=96 for n in ns)
        return [{"midi":n,"atMs":offset+(0 if sim else i*500),"durationMs":900 if sim else 470,"velocity":70} for i,n in enumerate(ns)]
    def triad(ns,quality):
        pcs={n%12 for n in ns}
        return len(ns)==3 and any(pcs=={r,(r+(4 if quality=="major" else 3))%12,(r+7)%12} for r in pcs)
    def contour(a):return " · ".join({1:"Вверх",0:"Ровно",-1:"Вниз"}[n] for n in a)
    result={}
    for tid in ("081.4-T01","083.4-T02","084A.4-T01","084B.4-T01","086A.4-T01","086A.4-T02","087A.4-T01","090.4-T02"):
        t=tasks[tid];p=t["payload"];r=rules[tid];cards=[]
        assert r["kind"]=="classification" and not r.get("policyPending") and not r["weakClassRetest"]
        def add(ev,a,prompt,options,cls=""):
            assert a in options and len(options)==len(set(options))
            cards.append({"events":ev,"choices":options,"correct":options.index(a),"prompt":prompt,"class":cls})
        if "contours" in p:
            opts=[contour([a,b]) for a in (1,0,-1) for b in (1,0,-1)]
            for c,rule in zip(p["contours"],r["cards"]):
                ns=c["notes"];a=c["answer"]
                assert a==rule["answer"]==[(y>x)-(y<x) for x,y in zip(ns,ns[1:])]
                add(events(ns),contour(a),"Как меняется высота звуков?",opts)
        elif "changes" in p:
            for c,rule in zip(p["changes"],r["cards"]):
                a,b=c["A"],c["B"];diff=[i+1 for i,(x,y) in enumerate(zip(a,b)) if x!=y]
                assert len(a)==len(b)==4 and diff==([] if c["answer"]==0 else [c["answer"]]) and c["answer"]==rule["answer"]
                opts=["Нет изменений"]+["Звук "+str(i) for i in range(1,5)]
                add(events(a)+events(b,offset=3000),opts[c["answer"]],"Какой звук изменился во второй мелодии?",opts)
        elif "intervals" in p:
            opts=list(dict.fromkeys(labels[c["label"]] for c in p["intervals"]))
            for c,rule in zip(p["intervals"],r["cards"]):
                ns=c["notes"];a=c["label"]
                assert a==rule["answer"] and len(ns)==2 and abs(ns[1]-ns[0])==distances[a] and c["style"] in ("sequential","simultaneous")
                add(events(ns,c["style"]=="simultaneous"),labels[a],"Какой интервал прозвучал?",opts,a)
        elif "chords" in p:
            for c,rule in zip(p["chords"],r["cards"]):
                ns=c["notes"];a=c["quality"]
                assert a==rule["answer"] and a in ("major","minor") and triad(ns,a)
                add(events(ns,True),labels[a],"Мажорное или минорное трезвучие?",[labels["major"],labels["minor"]],a)
        else:
            for c,rule in zip(p["functionCards"],r["cards"]):
                a=c["answer"];root={"C":0,"G":7}[c["key"]];target=(root+{"T":0,"S":5,"D":7}[a])%12
                assert a==rule["answer"] and {n%12 for n in c["intro"]}=={root,(root+4)%12,(root+7)%12} and {n%12 for n in c["target"]}=={target,(target+4)%12,(target+7)%12}
                add(events(c["intro"],True)+events(c["target"],True,1500),labels[a],"Первый аккорд — тоника. Какую функцию выполняет второй?",[labels[k] for k in ("T","S","D")],a)
        assert len(cards)==len(r["cards"]) and p["minCorrect"]==r["minCorrect"]
        counts=Counter(c["class"] for c in cards)
        assert not r["minByClass"] or all(k and v>=r["minByClass"] for k,v in counts.items())
        result[tid]={"kind":"ear_choice","variants":[{"id":tid+"-fixed-ear-v1","cards":cards,"minimum":r["minCorrect"],"minByClass":r["minByClass"],"maxPlays":2}]}
    for tid in ("081.4-T02","082.4-T01","083.4-T01","084A.4-T02","084B.4-T02","085.4-T02","086B.4-T02","087B.4-T03"):
        p=tasks[tid]["payload"];r=rules[tid];cards=[]
        assert r["kind"]=="free_sequence" and not r.get("policyPending")
        if "sequences" in p:
            for ns,rule in zip(p["sequences"],r["cards"]):
                assert ns==rule["answer"] and p["firstNoteGiven"] is True
                cards.append({"events":events(ns),"notes":ns,"firstNoteGiven":True})
        else:
            for ns,bass,rule in zip(p["sets"],p["bassAnswers"],r["cards"]):
                assert min(ns)==bass and rule["answer"]==[bass]
                cards.append({"events":events(ns,True),"notes":[bass],"firstNoteGiven":False})
        assert len(cards)==len(r["cards"]) and p["minCorrect"]==r["minCorrect"]
        result[tid]={"kind":"ear_midi","variants":[{"id":tid+"-fixed-ear-v1","cards":cards,"minimum":r["minCorrect"],"minByClass":0,"maxPlays":2,"silenceMs":p.get("silenceMs",0)}]}
    assert len(result)==16
    import runpy
    runpy.run_path("overlays/v158/ear_reserve_catalog.py")["append_reserves"](data,load,tasks,result)
    return result
