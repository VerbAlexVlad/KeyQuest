"""Explicit learner practice adapters; no independent controls or fabricated answer banks."""
from pathlib import Path
import runpy
def make_ear(data,load):
    profiles=load(data/"WORLD9_EAR_DICTATION_PROFILES.json")
    scores={p["id"]:p for p in profiles["scoreProfiles"] if p.get("assessmentEnabled") is False}
    theory=runpy.run_path("overlays/v158/theory_cards.py")["build_theory"]()
    def valid(notes):
        return isinstance(notes,list) and 1<=len(notes)<=32 and all(type(n) is int and 36<=n<=96 for n in notes)
    def events(notes,sim=False,ms=500):
        return [{"midi":n,"atMs":0 if sim else i*ms,"durationMs":ms-30 if not sim else 1000,"velocity":70} for i,n in enumerate(notes)]
    labels={"m2":"Малая секунда","M2":"Большая секунда","m3":"Малая терция","M3":"Большая терция","P4":"Чистая кварта","P5":"Чистая квинта","P8":"Октава","m6":"Малая секста","M6":"Большая секста","m7":"Малая септима","M7":"Большая септима","major":"Мажор","minor":"Минор","insufficient_context":"Недостаточно данных","T":"Тоника","S":"Субдоминанта","D":"Доминанта"}
    distances={"m2":1,"M2":2,"m3":3,"M3":4,"P4":5,"P5":7,"P8":12,"m6":8,"M6":9,"m7":10,"M7":11}
    def items(cards,prompt):
        options=list(dict.fromkeys(c["answer"] for c in cards))
        if len(options)<2:return None
        return {"items":[{"events":c["events"],"prompt":prompt,"choices":options,"correct":options.index(c["answer"])} for c in cards]}
    def ear(t):
        p=t.get("payload") or {};mode=t["mode"];tid=t["id"]
        if mode not in ("listen_practice","function_listen","bass_listen") or not tid.startswith(("081.","082.","083.","084","085.","086","087")):return None
        cards=[]
        if p.get("contours"):
            for c in p["contours"]:
                n=c["notes"];a=c["answer"]
                if not valid(n) or a!=[(b>x)-(b<x) for x,b in zip(n,n[1:])]:return None
                cards.append({"events":events(n),"answer":" · ".join({1:"Вверх",0:"Ровно",-1:"Вниз"}[v] for v in a)})
            return items(cards,"Как изменяется высота от звука к звуку?")
        if p.get("intervals"):
            for c in p["intervals"]:
                n=c["notes"];label=c["label"]
                if not valid(n) or len(n)!=2 or distances.get(label)!=abs(n[1]-n[0]):return None
                cards.append({"events":events(n,c.get("style")=="simultaneous"),"answer":labels[label]})
            return items(cards,"Какой интервал прозвучал?")
        if p.get("chords"):
            for c in p["chords"]:
                n=c["notes"];quality=c["quality"]
                if not valid(n) or quality not in ("major","minor"):return None
                pcs={x%12 for x in n}
                if not any(pcs=={r,(r+(4 if quality=="major" else 3))%12,(r+7)%12} for r in pcs):return None
                cards.append({"events":events(n,True),"answer":labels[quality]})
            return items(cards,"Мажорное или минорное трезвучие?")
        if p.get("functionCards"):
            for c in p["functionCards"]:
                if not valid(c["intro"]) or not valid(c["target"]) or c["answer"] not in ("T","S","D"):return None
                cards.append({"events":events(c["intro"],True)+[dict(e,atMs=e["atMs"]+1500) for e in events(c["target"],True)],"answer":labels[c["answer"]]})
            return items(cards,"Сначала звучит тоника. Какую функцию выполняет второй аккорд?")
        if p.get("changes"):
            for c in p["changes"]:
                a,b=c["A"],c["B"]
                if not valid(a) or not valid(b) or len(a)!=len(b):return None
                dif=[i+1 for i,(x,y) in enumerate(zip(a,b)) if x!=y]
                if dif not in ([],[c["answer"]]) or (not dif and c["answer"]!=0):return None
                cards.append({"events":events(a)+[dict(e,atMs=e["atMs"]+len(a)*500+1000) for e in events(b)],"answer":"Нет изменений" if not dif else "Звук "+str(dif[0])})
            return items(cards,"Какой звук изменился во второй мелодии?")
        if tid=="084B.3-T01" or tid=="086B.2-T01":
            seq=p["sequences"];ans=p["answers"]
            if len(seq)!=len(ans) or not all(valid(n) and a in labels for n,a in zip(seq,ans)):return None
            if tid=="084B.3-T01" and any(distances.get(a)!=abs(n[1]-n[0]) for n,a in zip(seq,ans)):return None
            cards=[{"events":events(n),"answer":labels[a]} for n,a in zip(seq,ans)]
            return items(cards,"Какой интервал образуют первые два звука?" if tid=="084B.3-T01" else "Какой лад слышен?")
        if tid=="087B.2-T01":
            names={48:"До",52:"Ми",55:"Соль"}
            for n,b in zip(p["sets"],p["bassAnswers"]):
                if not valid(n) or min(n)!=b or b not in names:return None
                cards.append({"events":events(n,True),"answer":names[b]})
            return items(cards,"Как называется самый низкий звук?")
        return None
    def echo(t):
        p=t.get("payload") or {}
        if t["mode"] not in ("echo_free","interval_echo","bass_echo") or not t["id"].startswith("08"):return None
        if p.get("sets"):return None
        seq=p.get("sequences")
        if not seq:
            refs=p.get("scoreRefs",[])
            if not refs or not all(r in scores for r in refs):return None
            seq=[]
            for r in refs:
                aa=scores[r]["attacks"]
                if not all(len(a["midi"])==1 for a in aa):return None
                seq.append([a["midi"][0] for a in aa])
        if not seq or not all(valid(n) for n in seq):return None
        return {"patterns":seq,"firstNoteGiven":bool(p.get("firstNoteGiven"))}
    def dictation(t):
        mode=t["mode"];p=t.get("payload") or {}
        if mode not in ("rhythm_dictation_practice","pitch_dictation_practice","full_dictation_practice"):return None
        kind={"rhythm_dictation_practice":"rhythm","pitch_dictation_practice":"pitch","full_dictation_practice":"full"}[mode]
        refs=p.get("scoreRefs",[])
        if not refs or not all(r in scores for r in refs):return None
        frames=[]
        for i,r in enumerate(refs):
            s=scores[r]
            if s.get("ties"):return None  # tied notation needs its own editor
            bar=s["barTicks"];total=s["totalTicks"];pulse=s["pulseTicks"]
            if total%bar or not 1<=total<=7680:return None
            cells=[];cursor=0
            key=p.get("key",p.get("keys",["C"]*len(refs))[i] if "keys" in p else "C")
            if key not in ("C","G","F"):return None
            clef=p.get("clef","treble")
            if clef not in ("treble","bass"):return None
            for n in s["notation"]:
                a=n["midi"];d=n["duration"]
                if n["at"]!=cursor or d not in (120,160,240,360,480,720,960,1440,1920) or cursor%bar+d>bar or len(a)>1:return None
                if kind=="pitch" and (d!=480 or len(a)!=1):return None
                if a and not valid(a):return None
                if a and kind!="rhythm":
                    pc=a[0]%12
                    allowed={0,2,4,5,7,9,11}
                    if key=="G":allowed=(allowed-{5})|{6}
                    if key=="F":allowed=(allowed-{11})|{10}
                    if pc not in allowed:return None
                    natural=pc-1 if key=="G" and pc==6 else pc+1 if key=="F" and pc==10 else pc
                    pos=a[0]//12*7+[0,2,4,5,7,9,11].index(natural)
                    bottom=37 if clef=="treble" else 25
                    if not bottom-3<=pos<=bottom+11:return None
                cells.append({"pitch":a[0] if a else None,"ticks":d});cursor+=d
            if cursor!=total or not cells:return None
            frames.append({"cells":cells,"bar":bar,"total":total,"pulse":pulse,"meter":s["meter"],"key":key,"clef":clef,"firstNoteGiven":bool(p.get("firstNoteGiven"))})
        return {"kind":kind,"frames":frames}
    def demo(t):
        p=t.get("payload") or {};tid=t["id"];mode=t["mode"]
        if tid.startswith(("001.","002.")) or mode not in ("demo","demonstration","audio_demo","interval_demo","chord_demo","notation_demo","pair_demo","staff_demo","rhythm_demo"):return None
        frames=[]
        def add(notes,sim=False,label="",ms=500):
            if not valid(notes):return False
            frames.append({"events":events(notes,sim,ms),"label":label,"tail":0})
            return True
        # These are sound examples, not replacement for the visual/fingering components.
        if tid in ("003.01-T01","004.01-T01","031.01-T01","036.01-T01","039.01-T01","041A.01-T01","072B.1-T01","073A.1-T01","074.1-T01","076.1-T01","081.1-T01","084A.1-T01","085.1-T01","085.2-T01","086A.1-T01","096A.1-T01","096B.1-T01"):
            if p.get("intervals"):
                for c in p["intervals"]:
                    n=c["notes"];label=labels.get(c["label"],"")
                    if not label or len(n)!=2 or distances.get(c["label"])!=abs(n[1]-n[0]):return None
                    styles=p.get("presentations",[c.get("style","sequential")])
                    for style in styles:
                        if not add(n,style=="simultaneous",label+" · "+("вместе" if style=="simultaneous" else "по очереди")):return None
            elif p.get("chords"):
                for c in p["chords"]:
                    for style in p.get("presentations",["simultaneous"]):
                        if not add(c["notes"],style=="simultaneous",labels[c["quality"]]+" · "+("вместе" if style=="simultaneous" else "по очереди")):return None
            elif p.get("contours"):
                for c in p["contours"]:
                    if not add(c["notes"],False," · ".join({1:"Вверх",0:"Ровно",-1:"Вниз"}[v] for v in c["answer"])):return None
            else:
                seq=p.get("sequences")
                if not seq and p.get("sequence"):seq=[p["sequence"]]
                if not seq and p.get("notes"):
                    n=p["notes"];seq=n if isinstance(n[0],list) else [n]
                for n in seq or []:
                    if not add(n):return None
                    if p.get("reverseBoth") and not add(n[::-1]):return None
                for n in p.get("sets",[])+p.get("pairs",[]):
                    if not add(n,True,"Одновременное звучание"):return None
        elif tid in ("077A.1-T01","079A.1-T01"):
            bpm=p.get("bpm",60)
            for group in p.get("durationGroups",[]):
                cursor=0;aa=[]
                for ticks in group:
                    at=round(cursor*60000/(480*bpm));cursor+=ticks
                    end=round(cursor*60000/(480*bpm))
                    aa.append({"midi":p.get("note",60),"atMs":at,"durationMs":max(1,end-at-20),"velocity":70})
                if aa:frames.append({"events":aa,"label":"Звуковой пример длительностей","tail":20})
        elif tid=="061B.1-T01":
            for sign,v in zip(p["signs"],p["velocity"]):
                frames.append({"events":[{"midi":p["note"],"atMs":0,"durationMs":650,"velocity":v}],"label":sign,"tail":0})
        elif tid=="088B.1-T01":
            for i,r in enumerate(p["scoreRefs"]):
                s=scores.get(r)
                if not s:return None
                ms=lambda ticks:round(ticks*60000/(p["bpm"]*p["pulseTicksByRef"][i]))
                aa=[]
                for a in s["attacks"]:
                    for n in a["midi"]:aa.append({"midi":n,"atMs":ms(a["at"]),"durationMs":max(1,ms(a["at"]+a["duration"])-ms(a["at"])-20),"velocity":70})
                if not aa:return None
                frames.append({"events":aa,"label":str(s["meter"][0])+"/"+str(s["meter"][1]),"tail":max(0,ms(s["totalTicks"])-max(a["atMs"]+a["durationMs"] for a in aa))})
        return {"frames":frames} if frames else None
    def adapt(t):
        if t["id"] in theory and t["mode"]=="guided_quiz":return "theory_drill",{"items":theory[t["id"]]}
        for k,fn in [("ear_drill",ear),("echo_drill",echo),("dictation_drill",dictation),("audio_example",demo)]:
            v=fn(t)
            if v:return k,v
        return None
    return adapt
