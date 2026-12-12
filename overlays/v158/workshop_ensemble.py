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
        return None
    return adapt
