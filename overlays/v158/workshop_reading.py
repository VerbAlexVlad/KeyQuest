"""Structured score preview and transposition without showing the target answer."""
import copy
def make_reading(bank,source,group_frame,groups):
    def q(prompt,right,*wrong):
        return {"prompt":prompt,"choices":[str(right),*(str(x) for x in wrong)],"correct":0}
    def score(fs,bpm=50,control=False,**kw):
        if not fs or any(f is None for f in fs):return None
        return dict(kind="score",frames=fs,bpm=bpm,control=control,scope="Работа с нотной записью, высотами, ритмом и физическими удержаниями. Без независимого зачёта.",**kw)
    def preview(fs,questions,control=False):
        if not fs or any(f is None for f in fs) or len(fs)!=len(questions):return None
        for f,qs in zip(fs,questions):f["questions"]=qs
        return {"kind":"reading","frames":fs,"control":control,"scope":"Прочитай саму нотную запись и ответь. Звучание и готовые ответы до окончания не показываются."}
    def part(refs,tid,p):
        return group_frame({"id":tid,"parts":{"RH":refs[0],"LH":refs[1]},"studentParts":["RH","LH"]},p,True)
    def synthetic(tid,bars,meter,partname="solo"):
        steps={"C":0,"D":2,"E":4,"F":5,"G":7,"A":9,"B":11}
        import re
        cursor=0;measures=[];attacks=[]
        for bar in bars:
            out=[]
            for name,d in bar:
                ns=[];names=[]
                if name!="R":
                    m=re.fullmatch(r"([A-G])([#b]?)([0-8])",name)
                    if not m:return None
                    l,s,o=m.groups();n=(int(o)+1)*12+steps[l]+{"":0,"#":1,"b":-1}[s]
                    ns=[n];names=[name];attacks.append({"at":cursor,"duration":d,"midi":ns})
                out.append({"at":cursor,"duration":d,"midi":ns,"names":names});cursor+=d
            measures.append(out)
        bank[tid]={"id":tid,"source":{"kind":"code"},"mode":"timed","meter":meter,"totalTicks":cursor,"attacks":attacks,"measures":measures}
        return source(tid,{"meter":meter},True,partname)
    def duplicate(f,count):
        f=copy.deepcopy(f);total=f["totalTicks"];notes=f["notes"];f["notes"]=[dict(n,at=n["at"]+i*total) for i in range(count) for n in notes]
        for s in f["staves"]:
            bars=s["bars"];s["bars"]=[dict(b,events=[dict(e,at=e["at"]+i*total) for e in b["events"]]) for i in range(count) for b in bars]
        f["totalTicks"]*=count
        return f
    def adapt(t):
        p=t.get("payload") or {};tid=t["id"];control="control" in t["mode"];refs=p.get("scoreRefs",[])
        if tid in ("049.04-T01","050.04-T01"):
            fs=[]
            for pair in p["variantPairs"]:
                a=source(pair["prompt"],{"meter":[4,4]},True);b=source(pair["answer"],{"meter":[4,4]},True)
                if not a or not b:return None
                if [(n["pitch"]+pair["semitones"],n["at"],n["duration"]) for n in a["notes"]]!=[(n["pitch"],n["at"],n["duration"]) for n in b["notes"]]:return None
                b["staves"]=a["staves"];b["instruction"]="Перенеси показанную мелодию в "+("Соль мажор" if pair["semitones"]==7 else "Фа мажор")+". Сохрани ритм. Готовая запись скрыта."
                fs.append(b)
            return score(fs,50,True,chooseOne=True)
        if tid in ("019B.01-T02","019B.02-T02","019B.03-T02"):
            bs={
              "019B.01-T02":[[("C4",480),("D4",480)],[("E4",960)]],
              "019B.02-T02":[[("C4",960)],[("D4",480),("E4",480)],[("F4",480),("G4",480)],[("C4",960)]],
              "019B.03-T02":[[("E4",480),("D4",480)],[("C4",960)],[("G4",960)]]
            }[tid]
            order=p["playOrder"];f=synthetic(tid+"-expanded",[bs[i-1] for i in order],[2,4])
            if not f:return None
            f["instruction"]="Развёрнутый порядок тактов: "+", ".join(map(str,order))+". Реприза повторяет участок, не добавляет паузу."
            f["countIn"]=2
            return score([f],50,control,demoOnly=tid=="019B.01-T02")
        if tid in ("019C.01-T01","019C.03-T02"):
            f=source(p.get("scoreRef",refs[0]),{"meter":[3,4]},True)
            if not f:return None
            f["countIn"]=2;f["instruction"]="Вступи на третью долю после двух щелчков. Следующая нота — первая доля полного такта."
            f["demoCountIn"]=True
            return score([f],50,control,demoOnly=tid=="019C.01-T01")
        if tid=="020.03-T02":
            f=synthetic(tid,[[("C4",960)]],[2,4])
            if not f:return None
            st=f["staves"][0]["bars"][0];e=st["events"][0];st["events"]=[dict(e,ticks=480),dict(e,at=480,ticks=480,tie=True)]
            f["unmetered"]=True;f["instruction"]="Один раз нажми До и удерживай две четвертные доли. Лига соединяет одинаковые ноты."
            return score([f],50,True)
        if tid=="017.05-T02":
            fs=[]
            for i,r in enumerate(refs):
                repeats=p.get("repeatCellByRef",{}).get(r,1)
                if repeats>1:
                    s=bank.get(r)
                    if not s or s.get("issues"):return None
                    bar=[]
                    for _ in range(repeats):
                        for b in s["measures"]:
                            for n in b:
                                if len(n["names"])>1:return None
                                bar.append((n["names"][0] if n["names"] else "R",n["duration"]))
                    f=synthetic(r+"-complete",[bar],p["meters"][i])
                    if f:f["instruction"]="Повтори ритмическую ячейку "+str(repeats)+" раза в одном такте."
                else:f=source(r,{"meter":p["meters"][i]},True)
                if not f:return None
                fs.append(f)
            return score(fs,50,True)
        if tid in ("073B.4-T01","080.2-T01"):
            fs=[]
            for i,r in enumerate(p["externalRefs"]):
                hand="RH" if i%2==0 else "LH"
                a=source(r,{},True,hand);s=bank[r]
                if not a:return None
                rev=[(n["names"][0],n["duration"]) for b in s["measures"] for n in b][::-1]
                b=synthetic(r+"-down",[rev[:4],rev[4:]],[4,4],hand)
                if not b:return None
                a["instruction"]=("Правая" if hand=="RH" else "Левая")+" рука, вверх."
                b["instruction"]=("Правая" if hand=="RH" else "Левая")+" рука, вниз."
                fs.extend([a,b])
            return score(fs,45,True,choiceSets=[[0,1,2,3],[4,5,6,7]] if tid=="080.2-T01" else [])
        if tid in ("074.5-T01","080.2-T02","079B.5-T02","080.4-T02","120B.2-T02"):
            if tid in ("074.5-T01","080.2-T02"):
                fs=[group_frame(groups[g],p,True) for g in p["groups"]]
            else:fs=[part(refs,tid,p)]
            if any(f is None for f in fs):return None
            for f in fs:f["pairReport"]=True
            return score(fs,45,control,chooseOne=tid=="080.2-T02")
        if tid in ("091.2-T01","095B.1-T01","095B.4-T01"):
            if tid=="095B.4-T01":
                fs=[group_frame(groups[g],p,True) for g in p["groups"]]
                if any(f is None for f in fs):return None
                questions=[]
                for f in fs:
                    rh={n["at"] for n in f["notes"] if n["part"]=="RH"};lh={n["at"] for n in f["notes"] if n["part"]=="LH"}
                    questions.append([q("Сколько общих начал нот в двух партиях?",len(rh&lh),len(rh&lh)+1,len(rh&lh)+2)])
                return preview(fs,questions,True)
            f=part(refs,tid,p)
            if tid=="091.2-T01":
                return preview([f],[[q("Какой размер?", "3/4","4/4","2/4"),q("Знак при ключе?","F#","Bb","Нет"),q("Где пауза?","Такт 2, доля 3","Такт 1, доля 2","Такт 3, доля 1"),q("Первые высоты обеих партий?","G4 и G3","C4 и C3","G4 и D3")]])
            return preview([f],[[q("На какой доле второго такта бас До?","3","1","2"),q("Сколько одновременных начал?","3","2","4")]])
        if tid in ("091.4-T01","092.3-T01","092.4-T01","094.4-T01","099A.4-T01","099B.4-T01","100.2-T01","100.4-T02","098A.2-T01","098B.2-T01","099A.3-T01","099B.3-T01","101.4-T01","102.3-T01","103A.2-T01","103B.2-T01"):
            # Questions refer to the displayed source, never to an unrelated theory fact.
            fs=[source(r,p,True) for r in refs if r not in p.get("revealOnly",[])]
            qs={
              "091.4-T01":[[q("Размер?","4/4","3/4","2/4"),q("Первая нота?","E4","F4","G4"),q("Ключевые знаки?","Нет","Bb","F#"),q("Пауза?","Такт 2, доля 3","Такт 2, доля 2","Такт 1, доля 4")],[q("Размер?","2/4","3/4","4/4"),q("Первая нота?","F4","E4","G4"),q("Знак при ключе?","Bb","F#","Нет"),q("Пауза?","Такт 2, доля 2","Такт 1, доля 2","Такт 3, доля 1")]],
              "092.3-T01":[[q("Что в конце третьего такта вместо половинной?","Две четверти","Две восьмые","Целая")]],
              "092.4-T01":[[q("Как начинаются первые два такта?","Соседние ступени","Терции","Октавы")],[q("Как начинаются первые два такта?","Терции","Соседние ступени","Октавы")]],
              "094.4-T01":[[q("Какие четыре ноты открывают первый такт?","Шестнадцатые","Четверти","Восьмые"),q("На какой половине первой доли второго такта начинается Ре?","На «и»","На «раз»","На второй доле")],[q("Какой размер?","6/8","3/4","4/4"),q("Что после Фа во втором такте?","Восьмая пауза","Четвертная пауза","Лига")]],
              "099A.4-T01":[[q("Есть ли натуральная Соль наряду с Соль-диезом?","Да","Нет")],[q("Какая Соль встречается?","Только Соль-диез","Только Соль","Обе")]],
              "099B.4-T01":[[q("Какие ноты пониженного направления во втором такте?","G# и F#","G и F","G# и F")],[q("Какие ноты идут вниз в третьем такте?","G, F, E","G#, F#, E","G, F#, E")]],
              "100.2-T01":[[q("Знаки при ключе?","F#, C#","Bb, Eb","Нет"),q("Размер?","4/4","3/4","6/8"),q("Где пауза?","Такт 2, доля 4","Такт 1, доля 3","Такт 3, доля 4")],[q("Знаки при ключе?","Bb, Eb","F#, C#","Нет"),q("Размер?","4/4","3/4","6/8"),q("Где пауза?","Такт 2, доля 4","Такт 1, доля 3","Такт 3, доля 4")]],
              "100.4-T02":[[q("Такт с повышенными VI и VII?","1","2","3"),q("Такт с натуральными VI и VII?","3","1","2")],[q("Такт с повышенными VI и VII?","3","1","2"),q("Такт с натуральными VI и VII?","2","1","3")]],
              "098A.2-T01":[[q("Какая Фа в первом такте?","F4","F#4"),q("Какая Фа после тактовой черты?","F#4","F4")]],
              "098B.2-T01":[[q("Какая Ми открывает второй такт?","E4","Eb4"),q("Что нужно для возвращения Ми-бемоля в том же такте?","Бемоль","Диез","Лига")]],
              "099A.3-T01":[[q("В каком такте впервые появляется натуральная Соль?","2","1","3")]],
              "099B.3-T01":[[q("В каком такте повышены и VI, и VII ступени?","3","1","2")]],
              "101.4-T01":[[q("В каких тактах одинаковый ритм?","1 и 2","1 и 3","2 и 3")]],
              "102.3-T01":[[q("Какие такты имеют одинаковое начало?","1 и 3","1 и 2","2 и 4")]],
              "103A.2-T01":[[q("Какая высота заменена?","D4","C4","E4"),q("На какую?","G4","F4","A4")]],
              "103B.2-T01":[[q("В каком такте точно сохранены два целых тона?","3","1","2")]]
            }[tid]
            if tid=="103A.2-T01" and len(fs)==2:
                if any(f is None for f in fs):return None
                a=fs[0];b=fs[1]
                a["staves"]+=b["staves"];fs=[a]
            return preview(fs,qs,control)
        return None
    return adapt
