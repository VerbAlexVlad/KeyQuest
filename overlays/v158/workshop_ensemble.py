"""Source-backed ensemble exercises and virtual panel questions.
Local practice only: MIDI events cannot establish real hardware state or formal mastery.
"""
def make_ensemble(data,load,bank,source):
    profiles={x["id"]:x for x in load(data/"APPLIED_ENSEMBLE_PROFILES.json")["scores"]}
    names={0:"C",1:"C#",2:"D",3:"Eb",4:"E",5:"F",6:"F#",7:"G",8:"Ab",9:"A",10:"Bb",11:"B"}
    def frame(ref,start=1,end=None,part="solo",skip=None):
        s=profiles.get(ref)
        if not s:return None
        meter=s["meter"];bt=s["barTicks"];end=end or s["totalTicks"]//bt
        lo=(start-1)*bt;hi=end*bt
        if not 0<=lo<hi<=s["totalTicks"]:return None
        aa=[]
        for a in s["attacks"]:
            at=a["at"];d=a["duration"]
            if at+d<=lo or at>=hi:continue
            if at<lo or at+d>hi:return None
            if skip is not None and (at-lo)//bt+1==skip:continue
            aa.append(dict(a,at=at-lo))
        if not aa:return None
        total=hi-lo
        measures=[]
        # These profiles are non-overlapping attacks in a single role.
        # Reject instead of flattening a multi-voice source.
        cursor=0
        for b in range(total//bt):
            bar=[];limit=(b+1)*bt
            def rests(until):
                nonlocal cursor
                while cursor<until:
                    d=next((x for x in (1920,1440,960,720,480,360,240,160,120) if x<=until-cursor),0)
                    if not d:return False
                    bar.append(dict(at=cursor,duration=d,midi=[],names=[]));cursor+=d
                return True
            for a in aa:
                if not b*bt<=a["at"]<limit:continue
                if a["at"]<cursor or a["at"]+a["duration"]>limit or not rests(a["at"]):return None
                ns=a["midi"]
                bar.append(dict(at=cursor,duration=a["duration"],midi=ns,names=[names[n%12]+str(n//12-1) for n in ns]))
                cursor+=a["duration"]
            if not rests(limit):return None
            measures.append(bar)
        rid=ref+"-local-"+str(start)+"-"+str(end)+("-skip"+str(skip) if skip else "")
        bank[rid]=dict(id=rid,source={"kind":"code"},mode="timed",meter=meter,totalTicks=total,attacks=aa,measures=measures)
        return source(rid,{"meter":meter},True,part)
    def score(fs,bpm,control=False,**kw):
        if not fs or any(f is None for f in fs):return None
        return dict(kind="score",frames=fs,bpm=bpm,control=control,scope="Учебная MIDI-диагностика по нотам: высоты, атаки, удержания и паузы. Не подтверждает физическую аппликатуру, аппаратные режимы или независимое освоение.",**kw)
    def q(prompt,right,*wrong):
        return dict(prompt=prompt,choices=[str(right),*(str(x) for x in wrong)],correct=0)
    questions={
        "024.01-T02":[q("Какая дорожка обычно задаёт мелодию?","Мелодия","Бас","Ударные"),q("Какая дорожка создаёт низкую опору гармонии?","Бас","Мелодия","Метроном"),q("Какая дорожка задаёт аккорды?","Гармония","Бас","Ударные"),q("Какая дорожка задаёт ритмический рисунок?","Ударные","Гармония","Мелодия"),q("Если отключить только бас, что произойдёт с темпом других дорожек?","Останется прежним","Удвоится","Остановится")],
        "026A.01-T01":[q("В показанном режиме разделения на WK-240 какая зона управляет гармонией?","Левая","Правая","Обе одинаково"),q("Какая зона предназначена для мелодии?","Правая","Левая","Только чёрные клавиши"),q("Одинакова ли точка разделения на всех инструментах?","Нет","Да","Всегда До первой октавы")],
        "026A.04-T01":[q("Приложение само воспроизводит бас. Кто сыграл его?","Приложение","Ученик","Оба"),q("Что должно учитываться при проверке игры ученика?","Его собственные MIDI-события","Все звуки фона","Только громкость")],
        "026B.01-T01":[q("Если одна клавиша запускает автоаккомпанемент, доказано ли физическое трезвучие?","Нет","Да","Только в мажоре"),q("Что нужно для проверки обычного трезвучия?","Три нужные высоты, нажатые вместе","Одна команда аккомпанемента","Любые три клавиши")],
        "026B.03-T01":[q("В обычном режиме три нужные клавиши нажаты вместе. Что проверяем?","Физический аккорд","Команду фона","Громкость"),q("В режиме CC одна клавиша запустила гармонию. Что это?","Команда сопровождения","Три сыгранные ноты","Арпеджио"),q("Внутренний фон приложения звучит без MIDI-ввода. Что можно зачесть?","Ничего за игру ученика","Все ноты","Только бас"),q("Ученик нажал три клавиши и одновременно играет фон. Что проверяем?","Только MIDI-ввод ученика","Сумму всех звуков","Тембр фона")],
        "029B.03-T01":[q("Как называется параметр темпа?","TEMPO","AccompVol","ENDING"),q("Какой параметр меняет громкость сопровождения?","AccompVol","TEMPO","SYNCHRO"),q("Какая команда связана с завершением сопровождения?","SYNCHRO/ENDING","TEMPO","AccompVol")],
        "055B.03-T03":[q("Какой набор содержит две малые терции?","3 + 3 полутона","3 + 4 полутона","4 + 3 полутона"),q("Какой набор содержит две большие терции?","4 + 4 полутона","3 + 4 полутона","4 + 3 полутона")]
    }
    def backing(symbols,style="A",start=0):
        voicings={"C":[48,52,55],"F":[41,45,48],"G":[43,47,50]}
        ns=[]
        for i,sym in enumerate(symbols):
            if sym not in voicings:return []
            ch=voicings[sym];at=start+i*1920
            if style=="A":
                ns.extend(dict(pitch=n,at=at,duration=1860,part="back",velocity=48) for n in ch)
            else:
                ns.extend(dict(pitch=ch[j%3],at=at+j*480,duration=430,part="back",velocity=55) for j in range(4))
        return ns
    def track(f,bpm,back=(),melodyVelocity=75):
        ms=lambda t:round(t*60000/(480*bpm))
        return [dict(midi=n["pitch"],atMs=ms(n["at"]),durationMs=max(1,ms(n["duration"])-15),velocity=n.get("velocity",melodyVelocity)) for n in f["notes"]+list(back)]
    def listen(items,scope,qs=()):
        if not items or not all(es and all(0<=e["atMs"]<=60000 and 0<e["durationMs"]<=10000 for e in es) for _,es in items):return None
        return dict(kind="listen",tracks=[dict(title=n,events=es) for n,es in items],questions=list(qs),scope=scope,control=False)
    def attach(f,symbols,style="A"):
        if not f or f["totalTicks"]!=len(symbols)*1920:return None
        f["background"]=backing(symbols,style)
        f["instruction"]="Сыграй только нотную партию. Аккомпанемент звучит в приложении и не засчитывается как твоя игра."
        return f
    def intro_end(f,ending=0):
        if not f:return None
        offset=3840
        for n in f["notes"]:n["at"]+=offset
        for s in f["staves"]:
            for b in s["bars"]:
                for e in b["events"]:e["at"]+=offset
            silent=lambda at:dict(ticks=1920,events=[dict(at=at,ticks=1920,heads=[],notation="Rw",tie=False)])
            s["bars"]=[silent(0),silent(1920)]+s["bars"]+[silent(f["totalTicks"]+offset+i*1920) for i in range(ending)]
        for n in f.get("background",[]):n["at"]+=offset
        f["background"]=backing(["C","G"])+f.get("background",[])+backing(["G","C"][:ending],start=f["totalTicks"]+offset)
        f["totalTicks"]+=offset+ending*1920;f["countIn"]=4
        f["instruction"]="Четыре щелчка отсчёта, два такта вступления без игры. Вступи после Intro."+(" Последние два такта Ending только слушай." if ending else "")
        return f
    def adapt(t):
        tid=t["id"];p=t.get("payload") or {}
        if tid in questions:
            qs=questions[tid]
            return dict(kind="quiz",items=qs,minimum=len(qs),control=False,scope="Учебные вопросы по конкретной теме. Аппаратное управление и независимое освоение не оцениваются.")
        if tid in ("027.01-T02","027.03-T01","027.03-T02","028B.03-T03"):
            f=frame(p["score"],part="LH")
            if not f:return None
            if tid=="028B.03-T03":f["instruction"]="Сыграй только одиночный бас. Это упрощение, не зачёт трезвучий."
            return score([f],p.get("bpm",45))
        if tid=="027.02-T02":
            f=frame(p["score"],part="LH")
            if not f:return None
            f["instruction"]="Удерживай аккорды от 75 до 100% длительности. Отпускай клавиши перед новой атакой. Общий отчёт показывает также стандартный допуск удержаний."
            f["holdRange"]=[.75,1.0]
            return score([f],45)
        if tid=="027.04-T01":
            f=frame(p["score"],part="LH",skip=p["skipBar"])
            if not f:return None
            f["instruction"]="В учебной попытке намеренно пропусти второй такт. Сохрани пульс и вступи на первой доле третьего такта."
            return score([f],50)
        if tid=="028A.01-T02":
            return score([frame(p["score"],*p["bars"],part="RH")],50)
        if tid=="024.04-T01":
            f=frame(p["score"],part="RH")
            if not f:return None
            return listen([("A: аккорды целиком",track(f,60,backing(["C","F","G","C"]))),("B: разложенные аккорды",track(f,60,backing(["C","F","G","C"],"B")))],"Два фортепианных рисунка: меняется фактура сопровождения, а не гармония или темп.",[q("Изменился темп?","Нет","Да"),q("Изменилась мелодия?","Нет","Да")])
        if tid=="027.01-T01":
            f=frame("027.01-R",part="LH")
            if not f:return None
            base=backing(["C","F"])
            early=[dict(n,at=n["at"]-480,duration=1380) if n["at"]==1920 else dict(n,duration=1380) for n in base]
            return listen([("A",track(f,60,base)),("B",track(f,60,early))],"Щелчки долей и басовые сигналы оставлены на исходной сетке. Сравни смену аккорда на границе такта со слишком ранней сменой.",[q("В каком варианте второй аккорд входит вместе с началом второго такта?","A","B")])
        if tid=="027.04-T02":
            f=frame(p["score"],part="LH")
            if not f:return None
            f["instruction"]="Четыре аккорда, включая две смены внутри второго такта. Сыграй без лишних нот."
            return score([f],45,True)
        if tid=="028A.01-T01":
            f=frame(p["score"],part="RH")
            if not f:return None
            a=backing(["C","F","G","C"]);b=[dict(n,velocity=90) for n in a]
            return listen([("A",track(f,55,a)),("B",track(f,55,b,melodyVelocity=55))],"Сравни относительную громкость мелодии и фона. Реальный акустический баланс оценивается на слух, а не по MIDI.",[q("Где мелодия звучит более отчётливо?","A","B")])
        if tid=="028A.02-T01":
            fs=[]
            for a,b in p["fragments"]:
                f=frame(p["score"],a,b,part="RH")
                fs.append(attach(f,["C","F","G","C"][a-1:b]))
            return score(fs,45)
        if tid=="028A.03-T01":
            fs=[attach(frame(p["score"],part="RH"),["C","F","G","C"],s) for s in ("A","B")]
            for f,s in zip(fs,("A","B")):
                if f:f["ref"]+="-"+s;f["instruction"]+=" Рисунок "+s+"."
            return score(fs,50)
        if tid=="028A.04-T01":
            fs=[attach(frame(r,part="RH"),p["harmony"]) for r in (p["score"],p["reserve"])]
            for f in fs:
                if f:f["minAttackRatio"]=p["minTimedRatio"]
            return score(fs,45,True,chooseOne=True)
        if tid=="029A.01-T01":
            return score([intro_end(attach(frame(p["score"],part="RH"),["C","F","G","C"]))],55)
        if tid=="029A.03-T02":
            f=attach(frame(p["score"],part="RH"),["C","F","G","C"]*2)
            if not f:return None
            f["background"]=[n for n in f["background"] if not 5760<=n["at"]<7680]+backing(["C"],"B",5760)
            for i in range(8):
                for j in range(8 if i>=4 or i==3 else 4):
                    f["background"].append(dict(pitch=36,at=i*1920+j*(240 if i>=3 else 480),duration=90,part="back",sound=("snare" if i==3 else ("kick" if j%4==0 else "closed_hihat" if i>=4 and j%2 else "snare")),velocity=65))
            f["fillBar"]=4
            f["instruction"]="Восемь тактов A–Fill–B: четвёртый такт заменён вставкой, пятый начинает B. Играй мелодию; нажатие команды Fill проверяется отдельно."
            return score([f],55)
        if tid=="029A.04-T02":
            f=intro_end(attach(frame("029A.03-RH",part="RH"),["C","F","G","C"]*2),2)
            if not f:return None
            f["ref"]+="-adapted-intro-ending"
            f["instruction"]="Учебная редакция предыдущей мелодии: два такта Intro, восемь тактов игры, два Ending без нажатий. Вставка заменяет четвёртый такт A."
            f["background"]=[n for n in f["background"] if not 9600<=n["at"]<11520]+backing(["C"],"B",9600)
            return score([f],55)
        if tid=="030.03-T01":
            fs=[intro_end(attach(frame(r,part="RH"),p["harmony"]),2) for r in (p["score"],p["reserve"])]
            for f in fs:
                if f:f["minAttackRatio"]=p["minTimedRatio"]
            return score(fs,45,True,chooseOne=True)
        return None
    return adapt
