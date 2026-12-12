"""Explicit late-course practice routes, preserving the original task criteria.
Generated frames use authored bank data, never invented assessment credit.
"""
import copy
def make_final(data,load,bank,source,group_frame,groups):
    names=["C","C#","D","Eb","E","F","F#","G","Ab","A","Bb","B"]
    def frame(ref,meter=(4,4),part="solo"):
        return source(ref,{"meter":list(meter)},True,part)
    def synthetic(rid,attacks,total,meter=(4,4),part="solo"):
        bt=meter[0]*1920//meter[1];cursor=0;measures=[]
        if total%bt or not attacks:return None
        aa=sorted(attacks,key=lambda a:a["at"])
        for i in range(total//bt):
            bar=[];limit=(i+1)*bt
            def rests(until):
                nonlocal cursor
                while cursor<until:
                    d=next((x for x in (1920,1440,960,720,480,360,240,160,120) if x<=until-cursor),0)
                    if not d:return False
                    bar.append(dict(at=cursor,duration=d,midi=[],names=[]));cursor+=d
                return True
            for a in aa:
                if not i*bt<=a["at"]<limit:continue
                if a["at"]<cursor or a["at"]+a["duration"]>limit or not rests(a["at"]):return None
                ns=a["midi"]
                bar.append(dict(at=cursor,duration=a["duration"],midi=ns,names=[names[n%12]+str(n//12-1) for n in ns]));cursor+=a["duration"]
            if not rests(limit):return None
            measures.append(bar)
        bank[rid]=dict(id=rid,source={"kind":"code"},mode="timed",meter=list(meter),totalTicks=total,attacks=aa,measures=measures)
        return frame(rid,meter,part)
    def notes_frame(rid,ns,d=1920,meter=(4,4),part="solo"):
        return synthetic(rid,[dict(at=i*d,duration=d,midi=n if isinstance(n,list) else [n]) for i,n in enumerate(ns)],len(ns)*d,meter,part)
    def score(fs,bpm=50,control=False,**kw):
        if not fs or any(f is None for f in fs):return None
        return dict(kind="score",frames=fs,bpm=bpm,control=control,scope="Учебная нотная практика: MIDI-высоты, атаки, удержания и паузы. Не независимый зачёт или проверка аппликатуры.",**kw)
    def together(rh,lh,rid,student=("RH","LH"),background=()):
        if not rh or not lh or rh["totalTicks"]!=lh["totalTicks"] or rh["meter"]!=lh["meter"]:return None
        f=copy.deepcopy(rh);f["ref"]=rid
        parts=[rh,lh];f["staves"]=[s for a in parts for s in a["staves"]]
        ns=[n for a in parts for n in a["notes"]]
        f["notes"]=sorted([n for n in ns if n["part"] in student],key=lambda n:(n["at"],n["pitch"]))
        f["background"]=[n for n in ns if n["part"] in background]
        f["demo"]=ns;f["studentParts"]=list(student)
        ends={}
        for n in f["notes"]:
            if n["at"]<ends.get(n["pitch"],-1):return None
            ends[n["pitch"]]=n["at"]+n["duration"]
        return f
    def pair(refs,rid,meter=(4,4),student=("RH","LH"),background=()):
        return together(frame(refs[0],meter,"RH"),frame(refs[1],meter,"LH"),rid,student,background)
    def q(prompt,right,*wrong):
        return dict(prompt=prompt,choices=[str(right),*(str(x) for x in wrong)],correct=0)
    def read(f,qs,control=False):
        if not f:return None
        f["questions"]=qs
        return dict(kind="reading",frames=[f],control=control,scope="Прочитай саму нотную запись, затем ответь. Звуковая подсказка до ответа скрыта.")
    def quiz(qs,control=False):
        return dict(kind="quiz",items=qs,minimum=len(qs),control=control,scope="Учебные вопросы по указанной теме, без независимого зачёта.")
    def cards(cs,control=False,**kw):
        if not cs or any(not c.get("notes") for c in cs):return None
        return dict(kind="cards",cards=cs,minimum=len(cs),required=[],toneMinimum=0,control=control,ordered=True,scope="Практика с физическим MIDI-вводом: высоты, порядок, аккорды; без оценки пальцев или независимого зачёта.",**kw)
    def card(ns,prompt,**kw):
        return dict(notes=ns,prompt=prompt,chord=False,classes=False,**kw)
    def chord(ns,prompt,**kw):
        return dict(notes=ns,prompt=prompt,chord=True,**kw)
    def ev(n,a,d,v=70):
        return dict(midi=n,atMs=round(a),durationMs=max(1,round(d)),velocity=v)
    def audio(ref,bpm=60,velocity=70,shift=0):
        s=bank.get(ref)
        if not s or s.get("issues") or s.get("mode")!="timed":return []
        ms=lambda t:t*60000/(480*bpm)
        return [ev(n,ms(a["at"]+shift),ms(a["duration"])-15,velocity) for a in s.get("attacks",[]) for n in a["midi"]]
    def listen(items,scope,qs=()):
        if not items or not all(es and all(0<=e["atMs"]<=60000 and 0<e["durationMs"]<=10000 for e in es) for _,es in items):return None
        return dict(kind="listen",tracks=[dict(title=n,events=es) for n,es in items],questions=list(qs),scope=scope,control=False)
    def prog(syms):
        roots={"C":[48,52,55],"F":[41,45,48],"G":[43,47,50],"G7":[43,47,50,53],"Am":[45,48,52]}
        return [ev(n,i*4000,3950,45) for i,s in enumerate(syms) for n in roots[s]]
    def marks(f,**kw):
        if not f:return None
        events=[e for b in f["staves"][0]["bars"] for e in b["events"] if e["heads"] and not e["tie"]]
        for k,idx in kw.items():
            for i in idx:
                if 0<=i<len(events):events[i][k]=True
        return f
    def decorate(f,p):
        if not f:return None
        bars=f["staves"][0]["bars"];events=[e for b in bars for e in b["events"] if e["heads"] and not e["tie"]]
        for k,target in (("accentIndices","accent"),("staccatoIndices","staccato")):
            for i in p.get(k,[]):
                if i<len(events):events[i][target]=True
        for h in p.get("hairpins",[]):
            if h["start"]>=len(events) or h["end"]>=len(events):return None
            a,b=events[h["start"]],events[h["end"]]
            for bar in bars:
                es=bar["events"]
                if a in es and b in es:a["hairpin"]="grow" if h["direction"]==1 else "shrink";a["hairpinEnd"]=es.index(b)
        for i,pair in enumerate(p.get("dynamics",[])):
            if i<len(bars) and isinstance(pair,list) and len(pair)==2:
                es=[e for e in bars[i]["events"] if e["heads"]]
                if es:es[0]["dynamic"],es[-1]["dynamic"]=pair
        return f
    def adapt(t):
        tid=t["id"];p=t.get("payload") or {};refs=p.get("scoreRefs",[])
        if tid=="009.02-T01":
            f=notes_frame(tid+"-updown",[60,60],480,(2,4))
            if not f:return None
            es=f["staves"][0]["bars"][0]["events"];es[0]["stem"]="up";es[1]["stem"]="down"
            f["unmetered"]=True;f["instruction"]="Две одинаковые четверти: штиль вверх или вниз не меняет ни высоту, ни длительность. Каждый звук занимает одну долю."
            return score([f],50,demoOnly=True)
        if tid in ("036.02-T01","037.01-T01","037.04-T01","040.01-T02"):
            rr={"036.02-T01":["036.02-N001","036.02-N002"],"037.01-T01":["037.01-N002","037.01-N001"],"037.04-T01":["037.04-N002","037.04-N001"],"040.01-T02":["040.01-N002","040.01-N001"]}[tid]
            f=pair(rr,tid)
            qs={"036.02-T01":[q("На какой доле вступает нижняя партия?","3","1","2","4")],"037.01-T01":[q("На каких долях совпадают начала нот двух партий?","1 и 3","2 и 4","Только 1")],"037.04-T01":[q("В какой партии больше атак в первом такте?","Верхняя","Нижняя"),q("Во втором такте?","Нижняя","Верхняя")],"040.01-T02":[q("В каком такте впервые меняется бас?","2","1","3"),q("В каком такте нижняя партия отвечает верхней после её паузы?","3","1","4"),q("В каком такте обе партии завершаются долгим До?","4","2","3")]}[tid]
            return read(f,qs,"control" in t["mode"])
        if tid in ("040.02-T01","040.03-T01"):
            rh=frame("040.01-N002",part="RH");lh=frame("040.01-N001",part="LH")
            if not rh or not lh:return None
            a=bank["040.01-N001"]["attacks"][:-1]+[dict(at=5760,duration=1920,midi=[48,55])]
            b=synthetic("040.01-variant-B-local",a,7680,part="LH")
            fs=[]
            for i,l in enumerate((lh,b)):
                if not l:return None
                for st in (("RH",),("LH",),("RH","LH")) if tid=="040.02-T01" else (("RH","LH"),):
                    f=together(rh,l,tid+"-"+str(i)+"-"+str(len(fs)),st)
                    if not f:return None
                    f["instruction"]="Вариант "+("A" if i==0 else "B")+". "+("Обе партии." if len(st)==2 else ("Только правая партия." if st[0]=="RH" else "Только левая партия."))
                    f["staves"]=[s for s in f["staves"] if s["part"] in st];f["demo"]=f["notes"]
                    if len(st)==2:f["pairReport"]=True
                    if tid=="040.03-T01":f["minAttackRatio"]=.8
                    fs.append(f)
            return score(fs,45,tid=="040.03-T01",chooseOne=tid=="040.03-T01")
        if tid=="045B.04-T03":
            return score([frame(refs[0])],50)
        if tid=="056A.03-T01":
            fs=[]
            for i,(ns,b) in enumerate(zip(p["sequences"],p["backgroundNotes"])):
                f=notes_frame(tid+"-"+str(i),ns,960)
                if not f:return None
                f["background"]=[dict(pitch=b,at=0,duration=1920,part="back")]
                f["instruction"]="Сыграй разрешение на фоне опорного баса."
                fs.append(f)
            return score(fs,50)
        if tid=="056B.02-T02":
            return score([frame(p["derivedRef"])],40)
        if tid=="057A.03-T01":
            return cards([chord(a[0],"Сыграй "+sym+". Допустимые варианты удвоения указаны в критерии.",alternatives=a,classes=False) for sym,a in zip(("C/E","C/G"),p["alternatives"])])
        if tid=="057B.03-T03":
            f=pair(refs,tid,student=("LH",),background=("RH",))
            if f:f["instruction"]="Сыграй только бас левой рукой. Верхние аккорды воспроизводит приложение."
            return score([f],40)
        if tid=="059B.04-T02":
            rh=frame(refs[0],part="RH");lh=notes_frame(tid+"-bass",p["derivedLH"]["notes"],p["derivedLH"]["duration"],part="LH")
            f=together(rh,lh,tid)
            if f:f["instruction"]="Сыграй мелодию и упрощённый бас целыми нотами. Это отдельная облегчённая редакция."
            return score([f],40)
        if tid in ("060.01-T01","060.01-T02"):
            tracks=[]
            for i,syms in enumerate((["C","F"],["F","G"])):
                a=audio("060.01-N001")+audio("060.01-N002",shift=1920)+prog(syms)
                tracks.append(("A" if i==0 else "B",a))
            qs=[q("Какая гармония содержит все опорные звуки первой мелодии?","C","F"),q("Какая гармония содержит все опорные звуки второй мелодии?","F","G")] if tid.endswith("T02") else []
            return listen(tracks,"Сравни две мелодические фразы над двумя гармоническими вариантами. Оцениваем совпадение опорных звуков, а не личный вкус.",qs)
        if tid=="060.02-T01":
            opts=["C","F","G","Am"]
            return dict(kind="builder",frames=[dict(prompt="В До мажоре собери I–IV–V–I (тоника, субдоминанта, доминанта, тоника). Послушай мелодию.",options=[dict(value=n,label=n) for n in opts],target=p["answer"],events=audio(refs[0]))],control=False,scope="Учебная карта функций. Другие гармонизации не считаются ошибкой вне этого конкретного условия.")
        if tid=="060.03-T01":
            a=frame(refs[0],part="LH");b=frame(p["backgroundRef"],part="RH")
            f=together(b,a,tid,("LH",),("RH",))
            if f:f["minAttackRatio"]=p["minAttackRatio"];f["instruction"]="Сыграй только аккорды под внутреннюю мелодию. Фон не учитывается как твой MIDI-ввод."
            return score([f],45,True)
        if tid in ("062.2-T01","063.2-T01","064.2-T01","065.2-T01","066.2-T01"):
            fs=[decorate(frame(r),p) for r in refs]
            if any(f is None for f in fs):return None
            if tid=="063.2-T01":
                es=fs[1]["staves"][0]["bars"][0]["events"];es[0]["slurEnd"]=len(es)-1
                fs[0]["instruction"]="Лига продления соединяет два одинаковых звука в одно удержание."
                fs[1]["instruction"]="Дуга штриха соединяет разные звуки. Каждая нота имеет отдельную атаку."
            else:
                instructions={"062.2-T01":"Найди начало и конец каждой вилки. Первая просит усилить, вторая ослабить звук.","064.2-T01":"Точка справа увеличивает длительность; точка над или под головкой обозначает отделённый звук.","065.2-T01":"Найди акцент на Ми и вилку ослабления во втором такте.","066.2-T01":"Сравни ритм первых тактов. Проследи две фразы по два такта."}
                fs[0]["instruction"]=instructions[tid]
            return dict(score(fs,50,demoOnly=True),scope="Нотные обозначения и базовое звучание. Вилки, акценты и штрихи показаны на записи; демонстрация не моделирует их акустическое исполнение.")
        if tid=="066.1-T02":
            return read(frame("066.1-N001"),[q("В каком такте заканчивается первая фраза?","2","1","3","4"),q("Какая последняя нота?","C4","E4","G4")])
        if tid=="066.2-T02":
            return read(frame("066.2-N001"),[q("Что совпадает в первых двух тактах?","Ритм","Высоты","Все ноты"),q("Что меняется?","Высоты","Число долей","Размер"),q("После какого такта граница первой фразы?","2","1","3")])
        if tid=="067.1-T01":
            return listen([("A: короткое звучание",[ev(60,0,1000)]),("B: продолженное звучание",[ev(60,0,3000)])],"Условная иллюстрация действия сустейна: в B звук продолжается после физического отпускания клавиши. Это не запись реального затухания Casio.")
        if tid=="077B.1-T02":
            return read(frame("077B.1-N001"),[q("Длительности первых трёх звуков в шестнадцатых?","1, 1, 2","2, 1, 1","1, 2, 1"),q("Каковы длительности трёх звуков второй доли?","2, 1, 1","1, 1, 2","2, 2")])
        if tid=="079B.3-T02":
            return read(frame("079B.3-N001",(6,8)),[q("Сколько восьмых помещается в одном такте 6/8?","6","4","3"),q("Во втором такте?","2, 1, 3","3, 3","1, 1, 1, 1, 1, 1"),q("В третьем такте?","1, 1, 1, 1, 1, 1","3, 3","6"),q("В четвёртом такте?","6","3, 3","2, 1, 3")])
        if tid=="086B.3-T01":
            tracks=[]
            for i,g in enumerate(p["groups"]):
                rr=groups[g]["parts"]
                tracks.append(("A" if i==0 else "B",audio(rr["RH"])+audio(rr["LH"],velocity=48)))
            return listen(tracks,"Обе партии звучат вместе; все ноты белые, но опора лада различается.",[q("Тональный центр A?","До","Ля"),q("Тональный центр B?","Ля","До")])
        if tid=="087B.3-T01":
            rr=groups[p["groups"][0]]["parts"]
            return listen([("Обе партии",audio(rr["RH"])+audio(rr["LH"],velocity=48)),("Только бас",audio(rr["LH"]))],"Сначала послушай целое, затем выдели функцию баса.")
        if tid=="087A.2-T02":
            fs=[]
            a=load(data/"LESSON_081_090_TASK_MAP.json")["tasks"]
            src=next(x for x in a if x["id"]=="087A.2-T01")
            for c in src["payload"]["functionCards"]:
                for ns,what in ((c["intro"],"тонику"),(c["target"],{"T":"тонику","S":"субдоминанту","D":"доминанту"}[c["answer"]])):
                    fs.append(chord(ns,"Тональность "+c["key"]+": сыграй "+what+".",classes=False,showNotes=True))
            return cards(fs)
        if tid=="091.3-T02":
            rr=p["externalRefs"]
            fs=[pair(rr,tid+"-"+str(i),(3,4),st) for i,st in enumerate((("RH",),("LH",),("RH","LH")))]
            for f,st in zip(fs,(("RH",),("LH",),("RH","LH"))):
                if f:f["staves"]=[s for s in f["staves"] if s["part"] in st];f["demo"]=f["notes"]
            return score(fs,45)
        if tid=="105A.3-T02":
            return score([frame(p["externalRefs"][0],part="LH")],50)
        if tid=="105A.4-T02":
            bass=frame(p["externalRefs"][0],part="LH")
            if not bass:return None
            sets=[]
            for n in bass["notes"]:
                root=n["pitch"];sets.append([root,root+4,root+7])
            ch=notes_frame(tid+"-chords",sets,part="LH")
            if not ch:return None
            bass["instruction"]="Вариант A: басовые ноты. Сохрани двенадцатитактовую форму."
            ch["instruction"]="Вариант B: трезвучия. Следи за сменой гармонии."
            return score([bass,ch],45,True,chooseOne=True)
        if tid=="107.2-T02":
            fs=[]
            a=frame(p["externalRefs"][0])
            if not a:return None
            for r in refs:
                b=frame(r)
                if not b:return None
                f=copy.deepcopy(a);f["ref"]=tid+"-"+r
                f["notes"]=[];bars=[];cursor=0
                for part in (a,b,a):
                    f["notes"].extend(dict(n,at=n["at"]+cursor) for n in part["notes"])
                    bars.extend(dict(bar,events=[dict(e,at=e["at"]+cursor) for e in bar["events"]]) for bar in part["staves"][0]["bars"])
                    cursor+=part["totalTicks"]
                f["totalTicks"]=cursor;f["staves"][0]["bars"]=bars;f["instruction"]="Сыграй A, выбранную версию B, затем A."
                fs.append(f)
            return score(fs,45,False,chooseOne=True)
        if tid=="108B.1-T01":
            tracks=[]
            for i,g in enumerate(p["groups"]):
                rr=groups[g]["parts"];tracks.append(("A: целые басы" if i==0 else "B: разложенные аккорды",audio(rr["RH"])+audio(rr["LH"],velocity=48)))
            return listen(tracks,"Мелодия и гармония одинаковые. Сравни целые басы и подвижный аккомпанемент.")
        if tid=="113.1-T01":
            return quiz([q("Если начало пьесы получается, а шестой такт и переходы вызывают трудности, с чего начать занятие?","С шестого такта и переходов к нему","Сыграть начало ещё десять раз","Сразу ускорить темп")])
        if tid=="113.3-T01":
            fs=[frame(refs[i-1]) for i in p["order"]]
            if any(f is None for f in fs):return None
            for f in fs:f["instruction"]="Сохрани пульс при переходе к более длинному фрагменту."
            return score(fs,45)
        if tid=="116.2-T02":
            f=pair(refs,tid)
            if not f:return None
            f["expression"]=dict(balance=True,calibrate=True,minContrast=5,factor=.25)
            f["instruction"]="Выдели верхнюю мелодию. Сравни сопоставленные атаки партий; акустический баланс дополнительно оцени на слух."
            return score([f],45)
        if tid=="116.3-T01":
            a=audio(refs[0])
            if not a:return None
            b=[dict(e,durationMs=e["durationMs"]+1000) if e["atMs"]==0 else e for e in a]
            return listen([("A",a),("B",b)],"Условный пример перекрытия старого и нового аккордов. Не имитация точного затухания физического инструмента.",[q("Где старые звуки продолжают звучать после смены аккорда?","B","A")])
        if tid=="120B.4-T03":
            return cards([chord([52,55,60],"Сыграй C/E: Ми должен быть нижним звуком.",classes=True,bassClass=4),chord([47,50,55],"Сыграй G/B: Си должен быть нижним звуком.",classes=True,bassClass=11)],True)
        return None
    return adapt
