"""Conservative bulk practice adapters for the whole methodology catalogue.
Only explicit source practice material. No reserve/control data, no mastery claim.
Existing specialized adapters take precedence.
"""
import re

PITCH_SCOPE="Проверяются высоты и порядок. Чтение нот, аппликатура, ритм и остальные условия исходного задания здесь не проверяются."
TIMED_SCOPE="Подготовительная игра по временной сетке. Проверяются высоты, атаки, удержания и паузы; не самостоятельное чтение с листа."
CHORD_SCOPE="Проверяются показанные сочетания и одновременность. Не самостоятельный выбор обращения или распознавание гармонии."
AUDIO_SCOPE="Звуковой пример указанного нотного материала; не самостоятельная проверка слуха или полного демонстрационного задания."
THEORY_SCOPE="Закрепление понятия по изученному материалу; не независимый контроль."
ECHO_SCOPE="Повтори услышанные высоты на инструменте. Ритм и самостоятельное чтение не оцениваются."

def question(prompt,correct,*wrong):
    choices=[correct,*wrong]
    assert len(choices)>=2 and len(set(choices))==len(choices)
    return {"prompt":prompt,"choices":choices,"correct":0}

def theory_cards():
    q=question
    return {
      "031.02-T01":[q("Какой номер у большого пальца левой руки?","1","5","3"),q("Какой номер у мизинца?","5","1","4"),q("Какой номер у среднего пальца?","3","2","4")],
      "032A.01-T02":[q("Меняет ли басовый ключ звучание уже выбранной клавиши?","Нет, он меняет адрес ноты на стане","Да, делает звук ниже")],
      "032A.02-T02":[q("На какой линии снизу стоят точки басового ключа по обе стороны?","На четвёртой","На второй","На пятой"),q("Какой звук обозначает эта линия?","Фа малой октавы (F3)","Фа первой октавы (F4)","Соль малой октавы (G3)")],
      "032B.02-T01":[q("Где находится Ре малой октавы в басовом ключе?","На линии","В промежутке"),q("Где находится Ми малой октавы?","В промежутке","На линии"),q("Где находится Фа малой октавы?","На линии","В промежутке")],
      "033.01-T01":[q("Какой ключ обычно записывают на нижнем стане фортепианной системы?","Басовый","Скрипичный")],
      "033.02-T02":[q("Центральное До в скрипичном и басовом ключах — разные клавиши?","Нет, одна клавиша C4","Да, две разные клавиши")],
      "033.03-T02":[q("Две ноты записаны вертикально в один момент в разных строках. Сколько звуков начинается одновременно?","Два","Один, затем другой")],
      "035.02-T01":[q("Половинная нота длится две доли. Сколько раз нажать клавишу?","Один раз","Два раза")],
      "038.01-T02":[q("Сколько имён от До до Соль включительно?","Пять","Четыре","Семь"),q("Какая пара образует квинту?","До–Соль","До–Ми","До–Фа")],
      "038.02-T02":[q("Как записывают две ноты, которые начинаются одновременно?","Вертикально","По очереди слева направо")],
      "041A.02-T02":[q("Где, кроме Ми–Фа, между белыми клавишами нет чёрной?","Си–До","До–Ре","Фа–Соль")],
      "041B.01-T02":[q("Сколько полутонов в одном целом тоне?","Два","Один","Три")],
      "042.01-T02":[q("На сколько полутонов диез повышает ноту?","На один","На два","На три")],
      "043.01-T02":[q("Что делает бемоль?","Понижает на полутон","Повышает на полутон","Удваивает длительность")],
      "043.02-T02":[q("Как называется чёрная клавиша между До и Ре, если идти от Ре вниз?","Ре-бемоль","Ре-диез","До-бемоль")],
      "044.01-T02":[q("Фа-диез повторяется в той же октаве того же такта без нового знака. Нужно сыграть обычную Фа?","Нет, Фа-диез","Да, обычную Фа")],
      "044.02-T02":[q("Как называется знак, отменяющий диез или бемоль?","Бекар","Лига","Реприза")],
      "045A.03-T02":[q("Как называется основной опорный звук тональности?","Тоника","Акцент","Тембр")],
      "045B.02-T02":[q("Какая ступень соответствует Фа в До мажоре?","IV","III","V")],
      "045B.03-T01":[q("Как устроена натуральная мажорная гамма? (Т = тон, П = полутон)","Т–Т–П–Т–Т–Т–П","Т–П–Т–Т–П–Т–Т","Т–Т–Т–П–Т–Т–П")],
      "046.01-T02":[q("Почему в Соль мажоре нужна Фа-диез?","Чтобы сохранить рисунок тонов и полутонов мажора","Чтобы сделать мелодию громче","Чтобы изменить размер")],
      "047.01-T02":[q("Какой знак нужен в Фа мажоре?","Один бемоль: Си-бемоль","Один диез: Фа-диез","Два бемоля")],
      "047.02-T02":[q("Ключевой бемоль на Си действует только в одной октаве?","Нет, во всех октавах, если нет отмены","Да, только в одной")],
      "048.02-T01":[q("Как устроен натуральный минор? (Т = тон, П = полутон)","Т–П–Т–Т–П–Т–Т","Т–Т–П–Т–Т–Т–П","Т–П–Т–П–Т–Т–Т")],
      "048.02-T03":[q("Между какими ступенями натурального минора второй полутон?","V–VI","IV–V","VI–VII")],
      "048.03-T02":[q("До мажор и ля минор — какие тональности?","Параллельные","Одноимённые"),q("До мажор и до минор — какие тональности?","Одноимённые","Параллельные")],
      "049.01-T02":[q("Что должно сохраниться при транспозиции всей мелодии?","Интервалы и ритм","Абсолютная высота каждой ноты","Только первая нота")],
      "051.01-T03":[q("Как называется интервал, звуки которого звучат одновременно?","Гармонический","Мелодический")],
      "051.02-T01":[q("Сколько имён включает До–Ре?","Два","Одно","Три"),q("До–Ми?","Три","Два","Четыре"),q("Ми–Соль?","Три","Два","Четыре"),q("Ре–Соль?","Четыре","Три","Пять")],
      "052A.01-T02":[q("Сколько полутонов в малой секунде?","Один","Два","Три"),q("А в большой секунде?","Два","Один","Три"),q("Ми–Фа — какая секунда?","Малая","Большая")],
      "052B.01-T02":[q("Сколько полутонов в большой терции?","Четыре","Три","Пять"),q("До–Ми-бемоль — какая терция?","Малая","Большая")],
      "053.01-T02":[q("Сколько полутонов в чистой приме?","0","1","12"),q("Сколько полутонов в чистой октаве?","12","8","7")],
      "053.02-T02":[q("До–Фа — какой интервал?","Чистая кварта","Чистая квинта","Большая терция"),q("До–Соль — какой интервал?","Чистая квинта","Чистая кварта","Малая секста")],
      "054A.01-T02":[q("Сколько полутонов в малой сексте?","8","9","6"),q("Сколько в большой?","9","8","10")],
      "054A.02-T03":[q("До–Си — какая септима?","Большая","Малая"),q("До–Си-бемоль — какая септима?","Малая","Большая")],
      "054B.02-T02":[q("Во что обращается большая терция?","В малую сексту","В большую сексту","В чистую кварту"),q("Во что обращается малая терция?","В большую сексту","В малую сексту","В чистую квинту"),q("Во что обращается чистая квинта?","В чистую кварту","В чистую октаву","В большую терцию")],
      "055A.02-T03":[q("Формула мажорного трезвучия в полутонах снизу вверх?","4 + 3","3 + 4","4 + 4")],
      "055B.02-T02":[q("Формула минорного трезвучия?","3 + 4","4 + 3","3 + 3"),q("Что нужно изменить в Ре–Фа–Ля для Ре мажора?","Фа на Фа-диез","Ля на Ля-бемоль","Ре на До")],
      "056A.02-T02":[q("Какие ступени образуют тоническое трезвучие?","I, III, V","I, II, III","II, IV, VI"),q("Куда обычно разрешается Си в До мажоре?","В До","В Соль","В Ре"),q("Куда часто движется Фа?","В Ми","В Ля","В Си")],
      "056B.01-T03":[q("Какие аккорды выполняют T, S, D в До мажоре?","C, F, G","F, G, C","G, C, F")],
      "056B.02-T03":[q("Какова функция G в До мажоре?","Доминанта","Субдоминанта","Тоника"),q("Какова функция F?","Субдоминанта","Доминанта","Тоника")],
      "057A.01-T02":[q("До–Ми–Соль — какое положение?","Основное","Первое обращение"),q("Ми–Соль–До — какое положение?","Первое обращение","Основное","Второе обращение")],
      "057A.02-T02":[q("Соль–До–Ми — какое обращение До мажора?","Второе","Первое","Основное положение")],
      "058.02-T03":[q("Куда обычно движется Си из G7 при разрешении в До мажор?","В До","В Ля"),q("Куда обычно движется Фа?","В Ми","В Соль")],
      "061A.2-T02":[q("Какой знак означает тихо?","p","f"),q("Какой означает громко?","f","p"),q("Меняет ли динамика имя ноты?","Нет","Да")],
      "061B.1-T02":[q("Расположи динамические знаки от самого тихого к самому громкому.","pp, p, mp, mf, f, ff","ff, f, mf, mp, p, pp","p, pp, mf, mp, ff, f")],
      "061B.2-T02":[q("Что означает mp?","Умеренно тихо","Очень громко","Очень тихо"),q("Что означает ff?","Очень громко","Умеренно тихо","Постепенно тише")],
      "062.2-T02":[q("Что обозначают линии, расходящиеся вправо?","Постепенно громче","Постепенно тише"),q("Что обозначают линии, сходящиеся вправо?","Постепенно тише","Постепенно громче")],
      "063.2-T02":[q("Две одинаковые ноты связаны лигой продления. Сколько нажатий?","Одно","Два"),q("Три разные ноты под дугой легато. Сколько нажатий?","Три","Одно")],
      "064.1-T02":[q("Что меняет стаккато при неизменном темпе?","Удержание и промежуток между звуками","Высоту каждой ноты","Размер такта")],
      "067.1-T02":[q("Что делает сустейн после отпускания клавиши?","Позволяет звуку продолжать затихать","Начинает ноту заново","Ускоряет метроном"),q("Делает ли сустейн ноту бесконечной?","Нет","Да")],
      "069.1-T02":[q("Чем можно изменить характер мелодии, не меняя нот?","Темпом, штрихами и динамикой","Только тональностью","Только октавой")],
      "077A.1-T02":[q("Сколько шестнадцатых в четверти?","4","2","8"),q("Сколько в половинной?","8","4","16"),q("Сколько в целой?","16","8","4")],
      "077B.2-T02":[q("Сколько шестнадцатых длится восьмая с точкой?","3","2","4")],
      "078A.3-T02":[q("Сколько нажатий нужно для двух одинаковых нот, связанных лигой продления?","Одно","Два")],
      "078B.1-T02":[q("Требует ли тактовая черта повторить нажатие связанной лигой ноты?","Нет","Да")],
      "079B.1-T02":[q("Сколько восьмых помещается в такте 6/8?","6","8","2"),q("Сколько обычно ощущается больших долей в 6/8?","2","6","4"),q("Чему равна большая доля?","Четверти с точкой","Четверти","Половинной")],
      "097.3-T01":[q("Параллельный минор Соль мажора?","Ми минор","Соль минор","Ля минор"),q("Параллельный минор Си-бемоль мажора?","Соль минор","Си-бемоль минор","Ре минор"),q("Параллельный минор Ре мажора?","Си минор","Ре минор","Ми минор")],
      "104.1-T02":[q("Какие две ноты До мажора пропущены в мажорной пентатонике До?","Фа и Си","До и Соль","Ре и Ля")],
      "105B.1-T02":[q("Какой дополнительный звук появляется в минорной блюзовой гамме До по сравнению с минорной пентатоникой?","Соль-бемоль","Си","Ми")],
      "109.1-T01":[q("Записывает ли MIDI сведения о нажатиях и отпусканиях клавиш?","Да","Нет")]
    }

def make_bulk(data,load):
    bank={x["id"]:x for x in load(data/"NOTE_BANK.json")["bank"]}
    theory=theory_cards()
    direct_modes={"physical_practice","midi_practice","sequence","free_sequence","free_practice","sequence_optional","interval_play","scale_practice"}
    timed_modes={"physical_practice","midi_practice","timed_practice","rhythm_practice","timed_chord","timed_chord_practice","scale_practice","free_read","timed_optional","part_practice"}
    demo_modes={"demo","demonstration","audio_demo","interval_demo","chord_demo","pair_demo","staff_demo","rhythm_demo","notation_demo"}
    reserved=re.compile(r"control|reserve|candidate|assessment|fallback|diagnostic|calibration")
    def valid(seq):
        return isinstance(seq,list) and 1<=len(seq)<=32 and all(type(n) is int and 36<=n<=96 for n in seq)
    def patterns(seq,policy="exact",labels=None,no_stretch=False):
        if not isinstance(seq,list) or not seq or len(seq)>32 or not all(valid(n) for n in seq):return None
        return {"patterns":[dict({"notes":n},**({"label":labels[i]} if labels else {})) for i,n in enumerate(seq)],"policy":policy,"noStretch":no_stretch}
    def explicit(t):
        p=t.get("payload") or {};mode=t["mode"]
        if mode not in direct_modes or p.get("scoreRefs") or p.get("partGroupRefs") or p.get("pedal") not in (None,"off"):return None
        # These fields require another evaluator; don't transform answer keys into guided targets.
        if any(p.get(x) for x in ("background","backgroundNote","backgroundNotes","backgroundParts","playPromptInternally","attackBeats","holdBeats","relativeSteps","pitchClasses","firstNoteGiven","internalAudio","dynamicPatternFrom","studentParts","pedalOn")):return None
        if p.get("free") is False or p.get("bpm") or p.get("bpmRange") or p.get("tempo") or p.get("octavePolicy") not in (None,"absolute","whole_sequence_shift"):return None
        seq=p.get("sequences")
        if not seq:
            a=p.get("sequence",p.get("notes"))
            if valid(a):seq=[a]
        if not seq and p.get("pairs") and (p.get("separate") or "endpoints_only" in (p.get("phases") or []) or mode=="midi_practice" and p.get("free") and not p.get("syncMs") and not p.get("syncMsProposal")):
            seq=p["pairs"]
        # Explicit spelled note card -> physical-key rehearsal, not proof of spelling.
        cards=p.get("cards")
        if not seq and isinstance(cards,list) and cards and all(isinstance(a,list) and len(a)==2 and isinstance(a[0],str) and re.fullmatch(r"[A-G][#b]?[0-8]",a[0]) and valid([a[1]]) for a in cards):
            pcs={"C":0,"D":2,"E":4,"F":5,"G":7,"A":9,"B":11}
            if not all((int(a[0][-1])+1)*12+pcs[a[0][0]]+({"#":1,"b":-1}.get(a[0][1:-1],0))==a[1] for a in cards):return None
            return patterns([[a[1]] for a in cards],labels=[a[0] for a in cards])
        reps=p.get("repetitions",1)
        if type(reps) is not int or not 1<=reps<=4 or not isinstance(seq,list):return None
        return patterns(seq*reps,"octave_shift" if p.get("octavePolicy")=="whole_sequence_shift" else "exact",no_stretch=bool(p.get("noStretch")))
    def simultaneous(t):
        p=t.get("payload") or {}
        if t["mode"] not in ("chord_play","chord_practice","chord_optional","pair_optional","chord") or p.get("scoreRefs") or p.get("partGroupRefs") or p.get("group") or p.get("backgroundParts") or p.get("pedal") not in (None,"off") or p.get("bpm") or p.get("bpmRange"):return None
        sets=p.get("sets")
        if not isinstance(sets,list) or not sets or not all(valid(s) and 2<=len(s)<=8 and len(set(s))==len(s) for s in sets):return None
        sync=p.get("syncMs",p.get("syncMsProposal",180))
        if type(sync) is not int or not 1<=sync<=500:return None
        return {"sets":sets,"syncMs":sync}
    def source_scores(t):
        p=t.get("payload") or {}
        refs=p.get("scoreRefs")
        if not isinstance(refs,list) or not refs or len(refs)>12 or not all(isinstance(r,str) and r in bank for r in refs):return None
        result=[bank[r] for r in refs]
        # Never use a future/independent example or answer revealed later.
        if p.get("revealOnly") or p.get("reserve") or any(s.get("screen")!=t["screen"] or s.get("issues") or s.get("roleHint")=="Контроль" or s.get("source",{}).get("kind")!="code" for s in result):return None
        return result
    def tempo(p):
        bpm=p.get("bpm",p.get("bpmRange",p.get("tempo",50)))
        if isinstance(bpm,list):bpm=bpm[0] if bpm else None
        return bpm if type(bpm) is int and 30<=bpm<=100 else 50
    def frame(s,p):
        if s.get("mode")!="timed":return None
        total=s.get("totalTicks");meter=s.get("meter") or p.get("meter")
        pulse=p.get("pulseTicks",720 if meter==[6,8] else 480)
        if type(total) is not int or not 1<=total<=38400 or type(pulse) is not int or pulse not in (480,720):return None
        notes=[];ends={}
        for a in s.get("attacks",[]):
            ns=a.get("midi");start=a.get("at");duration=a.get("duration")
            if not valid(ns) or len(set(ns))!=len(ns) or type(start) is not int or type(duration) is not int or start<0 or duration<=0 or start+duration>total:return None
            for n in ns:notes.append({"pitch":n,"at":start,"duration":duration})
        notes.sort(key=lambda n:(n["at"],n["pitch"]))
        if not 1<=len(notes)<=192:return None
        for n in notes:
            if n["at"]<ends.get(n["pitch"],-1):return None
            ends[n["pitch"]]=n["at"]+n["duration"]
        if total*60000/pulse/30>180000 or total*60000/pulse/tempo(p)>120000:return None
        return {"ref":s["id"],"notes":notes,"totalTicks":total,"pulseTicks":pulse,"pickup":False}
    def score_practice(t):
        p=t.get("payload") or {};mode=t["mode"]
        if mode not in timed_modes or p.get("pedal") not in (None,"off") or p.get("holdCommon"):return None
        # Don't flatten coupled hands or play background as the student's part.
        if any(p.get(x) for x in ("partGroupRefs","partGroupRef","group","studentParts","backgroundParts","background","internalBackground","playbackRefs","studentRefs","internalAudio","playPromptInternally","backgroundNote","backgroundNotes","dynamicPatternFrom","pedalOn","fragmentRefsOnly","noAccuracyCredit","intentionalSkipTicks","derivedLH","externalRefs","revealOnly")):return None
        ss=source_scores(t)
        if not ss:return None
        if mode=="part_practice" and not (p.get("studentPartSeparate") or p.get("phases") in (["RH_only","LH_only"],["LH_only","RH_only"])):return None
        # Each frame is deliberately a separate guided example. Require explicit separation for multi-part data.
        if any(s.get("partHint") for s in ss) and len(ss)>1 and mode!="part_practice":return None
        if all(s.get("mode")=="free" for s in ss):
            seq=[]
            for s in ss:
                measures=s.get("measures",[])
                if not isinstance(measures,list) or not measures or not all(isinstance(bar,list) for bar in measures):return None
                a=[n for bar in measures for n in bar]
                if not a or not all(isinstance(n,dict) and isinstance(n.get("midi"),list) and len(n["midi"])==1 for n in a):return None
                seq.append([n["midi"][0] for n in a])
            v=patterns(seq)
            return ("pitch_drill",v,PITCH_SCOPE) if v else None
        frames=[frame(s,p) for s in ss]
        if any(f is None for f in frames):return None
        if mode=="free_read":
            seq=[]
            for f in frames:
                if len({a["at"] for a in f["notes"]})!=len(f["notes"]):return None
                seq.append([a["pitch"] for a in f["notes"]])
            v=patterns(seq)
            return ("pitch_drill",v,PITCH_SCOPE) if v else None
        return "timed_drill",{"frames":frames,"bpm":tempo(p)},TIMED_SCOPE
    def sound(t):
        p=t.get("payload") or {}
        if t["mode"] not in demo_modes:return None
        # Avoid pretending neutral playback demonstrates specific timbres, dynamics, accompaniment, etc.
        if any(p.get(k) for k in ("voices","voice","velocity","velocityPairs","velocityCurves","dynamics","holdRatios","holdBeats","overlapDemoBeats","accentTicks","harmony","bass","partGroupRef","partGroupRefs","playbackRefs","drumRefs","styles","skipTick","delayBeats","answer","answers","contrasts","equalEighthDuration","pulseTicksByRef","background","backgroundNote","backgroundNotes")):return None
        frames=[]
        def add(seq,sim=False):
            if not valid(seq):return False
            frames.append({"events":[{"midi":n,"atMs":0 if sim else i*500,"durationMs":900 if sim else 470,"velocity":70} for i,n in enumerate(seq)],"label":"Пример нот","tail":30})
            return True
        if p.get("scoreRefs"):
            ss=source_scores(t)
            if not ss:return None
            for s in ss:
                f=frame(s,p)
                if f is None:return None
                ms=lambda ticks:round(ticks*60000/(tempo(p)*f["pulseTicks"]))
                events=[{"midi":n["pitch"],"atMs":ms(n["at"]),"durationMs":max(1,ms(n["at"]+n["duration"])-ms(n["at"])),"velocity":70} for n in f["notes"]]
                if not events or any(e["atMs"]>60000 or e["durationMs"]>10000 for e in events):return None
                frames.append({"events":events,"label":"Нотный пример","tail":max(0,ms(f["totalTicks"])-max(e["atMs"]+e["durationMs"] for e in events))})
        else:
            seq=p.get("sequences")
            if not seq and valid(p.get("sequence",p.get("notes"))):seq=[p.get("sequence",p.get("notes"))]
            for a in seq or []:
                if not add(a):return None
            for a in (p.get("sets") or []):
                if not add(a,True):return None
        return {"frames":frames} if frames else None
    def echo(t):
        p=t.get("payload") or {}
        if t["mode"]!="guided_listening" or p.get("response")!="midi_echo" or p.get("contentPending"):return None
        seq=p.get("sequences")
        if not isinstance(seq,list) or not seq or not all(valid(s) for s in seq):return None
        return {"patterns":seq,"firstNoteGiven":bool(p.get("firstNoteGiven"))}
    def adapt(t):
        if t.get("assessmentEnabled") is not False or t["id"].startswith("001.") or reserved.search(t["mode"]):return None
        tid=t["id"];mode=t["mode"]
        if tid in theory and mode in ("quiz","guided_quiz","spelling_quiz","construction_practice"):
            return "theory_drill",{"items":theory[tid]},THEORY_SCOPE
        v=explicit(t)
        if v:return "pitch_drill",v,PITCH_SCOPE
        v=simultaneous(t)
        if v:return "chord_drill",v,CHORD_SCOPE
        v=score_practice(t)
        if v:return v
        v=echo(t)
        if v:return "echo_drill",v,ECHO_SCOPE
        v=sound(t)
        if v:return "audio_example",v,AUDIO_SCOPE
        return None
    return adapt
