"""Explicit construction, MIDI and virtual-panel activities; no hardware/mastery inference."""
import math
def make_extra(data,load):
    bank={s["id"]:s for s in load(data/"NOTE_BANK.json")["bank"]}
    label={"w":"𝅝 Целая","h":"𝅗𝅥 Половинная","q":"♩ Четверть","e":"♪ Восьмая","s":"𝅘𝅥𝅯 Шестнадцатая","de":"Восьмая с точкой","dq":"Четверть с точкой","Rw":"Целая пауза","Rh":"Половинная пауза","Rq":"Четвертная пауза","Re":"Восьмая пауза","Rs":"Шестнадцатая пауза"}
    ticks={"w":1920,"h":960,"q":480,"e":240,"s":120,"de":360,"dq":720,"Rw":1920,"Rh":960,"Rq":480,"Re":240,"Rs":120}
    def names(ns):return isinstance(ns,list) and 0<len(ns)<=40 and all(type(n) is int and 36<=n<=96 for n in ns)
    def frame(prompt,options,target=None,total=None,weights=None,events=None):
        d={"prompt":prompt,"options":[{"value":v,"label":label.get(v,v)} for v in options]}
        if target is not None:d["target"]=target
        if total is not None:d["total"]=total
        if weights is not None:d["weights"]=weights
        if events is not None:d["events"]=events
        return d
    def builder(frames,control=False,scope="Составь последовательность из карточек. Проверяются только явно заданные технические условия."):
        return {"kind":"builder","frames":frames,"control":control,"scope":scope}
    def midi_card(ns,prompt="Сыграй указанную последовательность.",chord=False,**kw):
        return dict(notes=ns,prompt=prompt,chord=chord,classes=False,**kw)
    def cards(cs,control=False,minimum=None,required=None,ordered=True,scope=None):
        if not cs or any(not names(c["notes"]) for c in cs):return None
        return {"kind":"cards","cards":cs,"minimum":minimum if type(minimum) is int and 1<=minimum<=len(cs) else len(cs),"required":required or [],"toneMinimum":0,"ordered":ordered,"control":control,"scope":scope or "MIDI-практика: высоты, порядок и одновременность. Не оцениваются аппликатура, аппаратные режимы или независимое освоение."}
    def q(prompt,right,*wrong):
        return {"prompt":prompt,"choices":[str(right),*(str(w) for w in wrong)],"correct":0}
    def quiz(items,control=False):
        return {"kind":"quiz","items":items,"minimum":len(items),"control":control,"scope":"Вопросы по конкретной теме; не автоматическая проверка аппаратного управления."}
    hardware={
      "026A.03-T01":["Выбери режим F1 на инструменте по его руководству.","Проверь, что дисплей подтверждает режим.","Послушай C, F, G, C в области сопровождения.","Останови ритм и отключи ACCOMP."],
      "026A.04-T02":["Проверь AcompOut в настройках инструмента.","Отключи отправку автоматического сопровождения.","Останови аппаратный фон перед MIDI-проверкой."],
      "026B.03-T02":["В режиме CC сравни C2 и C2+D2.","Отметь, как изменился фон.","Верни режим F1."],
      "028A.04-T02":["Найди настройку громкости сопровождения AccompVol.","Отрегулируй её так, чтобы слышать свою мелодию."],
      "028B.04-T02":["Попробуй аппаратный вариант упражнения, только если режим уже настроен.","Отдельно отметь, слышна ли мелодия поверх фона.","Останови сопровождение."],
      "029B.01-T02":["Включи синхронное ожидание старта по руководству инструмента.","Проверь индикатор ожидания.","Запусти фон первой командой.","Останови фон."],
      "029B.02-T02":["Послушай вступление.","Попробуй сменить NORMAL/VARIATION.","Останови фон и верни обычный режим."],
      "029B.03-T02":["Настрой комфортный баланс мелодии и фона.","Заверши сопровождение.","Верни обычный режим игры."],
      "029B.04-T02":["Проверь старт, смену варианта и завершение на своём инструменте.","Отметь, какие действия удалось выполнить.","Верни обычный режим игры."],
      "111.1-T01":["Сравни свободное исполнение и исполнение по нотам.","Отметь, какой режим хочешь использовать для репетиции.","Не путай свободную импровизацию с точным чтением."],
    }
    def make(t):
        p=t.get("payload") or {};tid=t["id"];mode=t["mode"];control="control" in mode or "candidate" in mode
        if tid in hardware:
            return {"kind":"checklist","items":hardware[tid],"control":False,"scope":"Добровольная ручная самопроверка. Приложение не определяет аппаратный режим, звучание или выполнение действий на панели."}
        if tid in ("004.03-T01","026A.01-T02"):
            return {"kind":"diagnostic","notes":p["notes"],"pedal":False,"control":False,"scope":"Показ фактических MIDI-номеров. Транспозиция автоматически не компенсируется; это диагностика связи, а не оценка ученика."}
        if tid=="067.3-T01":
            return {"kind":"diagnostic","notes":[p["note"]],"pedal":True,"pairs":p["pairs"],"control":False,"scope":"Физическая педаль: три цикла CC64 и отпускание ноты независимо от педали. События не измеряют акустическое затухание."}
        if tid in ("014.02-T01","015.02-T01","013.04-T01"):
            meter=p["meter"];total=meter[0]*1920//meter[1];patterns=p["patterns"];options=list(dict.fromkeys([v for a in patterns for v in a]+["q","h","w","Rq","Rh","Rw"]))
            fs=[]
            for a in patterns:
                if sum(ticks[v] for v in a)!=total:return None
                fs.append(frame("Собери "+str(meter[0])+"/"+str(meter[1])+": "+" + ".join(label[v] for v in a),options,a,total,ticks))
            return builder(fs)
        if tid in ("045B.03-T01","045B.04-T02","048.02-T01"):
            return builder([frame("Построй формулу "+("натурального минора" if tid.startswith("048.") else "мажорной гаммы")+". 1 = полутон, 2 = тон.",["1","2"],[str(x) for x in p["answer"]])],control)
        if tid=="073A.1-T02":
            return builder([frame("Введи четыре номера пальцев вокруг перехода "+hand+".",list("12345"),list(map(str,a))) for hand,a in zip(["правой руки","левой руки"],p["answers"])])
        if tid=="077A.4-T01":
            return builder([frame("Собери четыре доли: четыре шестнадцатых, четверть, четверть, две восьмые.",["s","q","e","h"],["s"]*4+["q","q","e","e"],1920,ticks)])
        if tid=="077B.4-T03":
            return builder([frame("Составь свой полный такт 4/4. Подбирай длительности до четырёх четвертей.",p["allowed"],total=p["totalTicks"],weights=ticks)])
        if tid in ("105A.2-T01","105A.4-T01"):
            target=p["answer"];voicings={"C":[48,52,55],"F":[41,45,48],"G":[43,47,50]}
            ev=[{"midi":n,"atMs":i*2400,"durationMs":2200,"velocity":65} for i,ch in enumerate(target) for n in voicings[ch]]
            return builder([frame("Послушай 12 тактов блюза. Заполни карту аккордами, по одному на такт.",["C","F","G"],target,events=ev)],control,"Звуковой пример и самостоятельная карта из двенадцати тактов. Это фиксированная учебная гармония, не оценка художественного вкуса.")
        if tid=="107.4-T01":
            return builder([frame("Составь трёхчастную форму, каждый раздел занимает два такта.",["A","B"],p["answer"])],control)
        if tid=="026B.02-T01":
            return cards([midi_card(c["keys"],"В учебной схеме CC подай команду "+c["symbol"]+".",len(c["keys"])>1) for c in p["commands"]],scope="Симулятор команд CC: проверяются клавиши команды, не звучание и не построение реального аккорда.")
        if mode in ("form_builder","form_control","project_plan") and p.get("form"):
            target=[x["type"]+" · "+str(x["bars"])+" такта" for x in p["form"]]
            items=[frame("Собери форму пьесы. Вставка заменяет такт, отсчёт не входит в пьесу.",list(dict.fromkeys(target+["A · 2 такта","Ending · 4 такта"])),target)]
            if p.get("reserve"):
                target=[x["type"]+" · "+str(x["bars"])+" такта" for x in p["reserve"]]
                items.append(frame("Собери короткую форму без вступления.",list(dict.fromkeys(target+["Intro · 2 такта","B · 4 такта"])),target))
            return builder(items,control)
        if tid=="029A.03-T01":
            return {"kind":"form","bars":["A"]*4+["B"]*4,"request":3,"fill":4,"control":False,"scope":"Пошаговая учебная модель формы. Команда Fill должна быть подана в третьем такте и заменить четвёртый; это не управление панелью реального инструмента."}
        if tid=="029B.01-T01":
            return {"kind":"form","bars":["Остановлен","Ожидание","Играет","Остановлен"],"states":True,"control":False,"scope":"Учебная модель состояний синхронного старта и остановки."}
        if tid=="029B.02-T01":
            return quiz([q("Играет NORMAL. Нажат NORMAL/FILL-IN. Что произойдёт?","Вставка NORMAL","Переключение VARIATION","Остановка"),q("Играет VARIATION. Нажат VARIATION/FILL-IN.","Вставка VARIATION","Переключение NORMAL","Остановка"),q("Из NORMAL нажата VARIATION.","Переход к VARIATION","Остаётся NORMAL","Остановка"),q("Из VARIATION нажата NORMAL.","Переход к NORMAL","Остаётся VARIATION","Остановка")])
        if tid=="029B.04-T01":
            return builder([frame("Составь учебный порядок действий для формы Intro–A–Fill–B–Ending.",["Подготовка","Intro","A","Fill","B","Ending"],["Подготовка","Intro","A","Fill","B","Ending"])])
        if tid in ("042.02-T01","043.02-T01"):
            return cards([midi_card([n],"Сыграй "+s+".") for s,n in p["cards"]],ordered=False)
        if tid=="020.02-T01":
            pool=p["coverage"];ns=pool+[pool[i%len(pool)] for i in range(p["total"]-len(pool))]
            return cards([midi_card([n],"Прочитай ноту и сыграй.",clef="treble",component=str(n)) for n in ns],True,p["minCorrect"],list(map(str,pool)),False)
        if tid=="008.03-T01":
            ns=p["allowedNotes"]*3
            return cards([midi_card([n],"Прочитай ноту и сыграй.",clef="treble") for n in ns],False,ordered=False)
        if tid=="028B.03-T01":
            return cards([midi_card([n],"Найди указанную клавишу.",showNotes=True,startPitch=n) for n in p["notes"]])
        if tid in ("031.01-T02","032A.02-T01","033.01-T02","033.02-T01","075.1-T01","004.01-T02"):
            ns=p.get("sequence")
            if tid=="075.1-T01":ns=[p["note"],p["note"]]
            if tid=="004.01-T02":ns=[60,72,60]
            return cards([midi_card(ns,showNotes=True,policy="octave_shift" if tid=="004.01-T02" else "exact")]) if names(ns) else None
        if tid in ("033.03-T03","038.02-T01","038.04-T03"):
            cs=[]
            for n in p["sequences"]:
                chord=isinstance(n[0],list);ns=n[0] if chord else n
                cs.append(midi_card(ns,"Сыграй одновременно." if chord else "Сыграй по очереди.",chord,showNotes=True))
            return cards(cs,control)
        if mode in ("free_read","physical_practice","physical_control_candidate","midi_practice","midi_control_candidate","sequence","free_sequence","chord","chord_optional","pair_optional","chord_practice","chord_control") and not p.get("scoreRefs") and not p.get("partGroupRefs") and not tid.startswith(("001.","002.")):
            if any(p.get(k) for k in ("bpm","bpmRange","attackBeats","holdBeats","relativeHoldTarget","tempo","series","patternFromTask","dynamicPatternFrom","firstNoteGiven","response","background","backgroundNotes","backgroundNote","internalBackground","playPromptInternally","hideAnswerDuringControl","degrees","relativeSteps","pitchClasses","variantPairs","hideAnswer","externalRefs","derivedLH","optionalBass","holdCommon")):return None
            if mode=="chord" and p.get("alternatives"):return None
            cs=[]
            if p.get("sets") and mode in ("chord","chord_optional","chord_control"):
                if not all(names(n) for n in p["sets"]):return None
                symbols=p.get("symbols",[])
                for i,n in enumerate(p["sets"]):
                    sym=symbols[i] if i<len(symbols) else None
                    cs.append(midi_card(n,"Сыграй "+sym+"." if sym else "Сыграй звуки вместе.",True,showNotes=not bool(sym)))
            elif p.get("pairs"):
                if not all(names(n) for n in p["pairs"]):return None
                simultaneous=mode in ("physical_practice","physical_control_candidate","pair_optional") and not p.get("separate")
                for n in p["pairs"]:cs.append(midi_card(n,"Сыграй вместе." if simultaneous else "Сыграй по очереди.",simultaneous,showNotes=True))
            else:
                ns=p.get("sequences") or ([p["sequence"]] if p.get("sequence") else [p["notes"]] if p.get("notes") else [])
                if not ns or not all(names(n) for n in ns):return None
                if control and mode not in ("physical_control_candidate","chord_control"):return None
                if p.get("octavePolicy") not in (None,"absolute","whole_sequence_shift"):return None
                for n in ns:
                    clef=p.get("clef","treble")
                    notation=mode=="free_read" or tid=="020.02-T02"
                    if notation and any(v%12 not in (0,2,4,5,7,9,11) for v in n):return None
                    cs.append(midi_card(n,"Прочитай ноты на стане." if notation else "Сыграй последовательность, по одному звуку.",showNotes=not notation,staffSequence=notation,clef=clef,policy="octave_shift" if p.get("octavePolicy")=="whole_sequence_shift" else "exact"))
                if type(p.get("repetitions")) is int and 1<=p["repetitions"]<=4:cs*=p["repetitions"]
            return cards(cs,control,p.get("minCorrect"))
        return None
    return make
