"""Fixed source dictation, score echo and two-part bass control previews."""
def make_dictation_controls(data,load,tasks):
    source=load(data/"WORLD9_EAR_DICTATION_PROFILES.json")
    scores={s["id"]:s for s in source["scoreProfiles"]}
    mixes={s["id"]:s for s in source["mixProfiles"]}
    rules={r["taskId"]:r for r in load(data/"WORLD9_CONTROL_RULES.json")["controls"]}
    result={}
    def audio(s,velocity=70):
        ms=lambda t:round(t*1000/s["pulseTicks"])
        out=[]
        for a in s["attacks"]:
            assert len(a["midi"])==1 and 36<=a["midi"][0]<=96
            start=ms(a["at"]);end=ms(a["at"]+a["duration"])
            out.append({"midi":a["midi"][0],"atMs":start,"durationMs":max(1,end-start-15),"velocity":velocity})
        return out
    def limit(p,i):
        return p.get("maxFullPlaysByRef",[p.get("maxFullPlays",2)]*len(p["scoreRefs"]))[i]
    for tid,kind in (("088A.4-T01","rhythm"),("088B.4-T01","rhythm"),("089A.4-T02","pitch"),("089B.4-T03","full"),("090.4-T01","full")):
        p=tasks[tid]["payload"];r=rules[tid];cards=[]
        assert not r.get("policyPending") and len(p["scoreRefs"])==r["minCorrect"]==len(r["cards"])
        for i,ref in enumerate(p["scoreRefs"]):
            s=scores[ref];rule=r["cards"][i]
            assert rule["ref"]==ref and s["assessmentEnabled"] is False
            key=rule["key"];clef=rule["clef"]
            assert key in ("C","G","F") and clef in ("treble","bass")
            total=s["totalTicks"];bar=s["barTicks"];pulse=s["pulseTicks"];cursor=0
            assert total%bar==0 and 0<total<=7680 and pulse in (480,720)
            ties={t["continuationAt"] for t in s["ties"]}
            cells=[]
            for n in s["notation"]:
                ns=n["midi"];d=n["duration"]
                assert n["at"]==cursor and len(ns)<=1 and d in (120,160,240,360,480,720,960,1440,1920) and cursor%bar+d<=bar
                assert not ns or 36<=ns[0]<=96
                tied=cursor in ties
                assert not tied or ns and cells and cells[-1]["pitch"]==ns[0]
                if kind=="pitch":assert len(ns)==1 and d==480 and not tied
                if kind!="rhythm" and ns:
                    natural=ns[0]-1 if key=="G" and ns[0]%12==6 else ns[0]+1 if key=="F" and ns[0]%12==10 else ns[0]
                    pos=natural//12*7+[0,2,4,5,7,9,11].index(natural%12)
                    bottom=25 if clef=="bass" else 37
                    assert bottom-3<=pos<=bottom+11
                cells.append({"pitch":ns[0] if ns else None,"ticks":d,"tie":tied});cursor+=d
            assert cursor==total
            ev=audio(s);offset=round(bar*1000/pulse) if kind!="pitch" else 0
            events=[{"midi":84,"atMs":round(t*1000/pulse),"durationMs":65,"velocity":48} for t in range(0,bar,pulse)] if offset else []
            events.extend(dict(e,atMs=e["atMs"]+offset) for e in ev)
            tail=max(0,offset+round(total*1000/pulse)-max(e["atMs"]+e["durationMs"] for e in events))
            cards.append({"events":events,"tail":tail,"cells":cells,"key":key,"clef":clef,"meter":s["meter"],"total":total,"bar":bar,"maxPlays":limit(p,i),"firstNoteGiven":bool(p.get("firstNoteGiven"))})
        result[tid]={"kind":"ear_dictation","dictationKind":kind,"variants":[{"id":tid+"-fixed-dictation-v1","cards":cards,"minimum":r["minCorrect"],"maxPlays":2}]}
    for tid in ("089A.4-T01","089B.4-T01","087B.4-T01","090.3-T01"):
        p=tasks[tid]["payload"];r=rules[tid];cards=[]
        assert r["kind"]=="free_sequence" and p["firstNoteGiven"]
        if tid in mixes:
            m=mixes[tid];assert m["playbackParts"]==["RH","LH"] and m["responseParts"]==["LH"] and not m["allowSolo"]
            lh=scores[m["parts"]["LH"]];rh=scores[m["parts"]["RH"]]
            assert p["responseRef"]==lh["id"] and lh["totalTicks"]==rh["totalTicks"] and lh["pulseTicks"]==rh["pulseTicks"]
            notes=lh["answerViews"]["pitchSequence"];assert notes==r["cards"][0]["answer"]
            ev=sorted(audio(lh,65)+audio(rh,75),key=lambda e:(e["atMs"],e["midi"]))
            assert len({(e["atMs"],e["midi"]) for e in ev})==len(ev)
            cards.append({"events":ev,"notes":notes,"firstNoteGiven":True,"bassMix":True,"maxPlays":2})
        else:
            for i,ref in enumerate(p["scoreRefs"]):
                s=scores[ref];notes=s["answerViews"]["pitchSequence"];assert notes==r["cards"][i]["answer"]
                cards.append({"events":audio(s),"notes":notes,"firstNoteGiven":True,"maxPlays":limit(p,i)})
        assert len(cards)==len(r["cards"])==r["minCorrect"]
        result[tid]={"kind":"ear_midi","variants":[{"id":tid+"-fixed-score-echo-v1","cards":cards,"minimum":r["minCorrect"],"minByClass":0,"maxPlays":2}]}
    assert len(result)==9
    return result
