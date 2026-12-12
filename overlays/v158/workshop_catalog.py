"""Common source-backed workshops for previously unconnected curriculum tasks.
Every workshop declares its limited evidence. No stars, independent credit or invented answers.
"""
import re, collections
def make_workshop(data,load):
    bank={s["id"]:s for s in load(data/"NOTE_BANK.json")["bank"]}
    groups={}
    for filename in ("PART_GROUPS","PART_GROUPS_EXTENSION"):
        groups.update({g["id"]:g for g in load(data/(filename+".json"))["tasks"]})
    profiles={}
    for filename,key in (("WORLD2_TIMELINE_PROFILES","profiles"),("WORLD5_COMPILED_NOTATION","profiles"),("WORLD7_EXPRESSION_PROFILES","scoreProfiles"),("WORLD8_TECHNIQUE_RHYTHM_PROFILES","scoreProfiles"),("WORLD9_EAR_DICTATION_PROFILES","scoreProfiles"),("WORLD10_READING_PROFILES","scoreProfiles"),("WORLD12_CONCERT_PROFILES","scoreProfiles")):
        profiles.update({s["id"]:s for s in load(data/(filename+".json"))[key] if s.get("assessmentEnabled") is False})
    sem={s["id"]:s.get("meterDecision") for s in load(data/"NOTE_METER_SEMANTIC_INDEX.json")["items"]}
    note_names={"C":0,"D":2,"E":4,"F":5,"G":7,"A":9,"B":11}
    control_modes={"physical_control_candidate","midi_control_candidate","timed_control","timed_chord_control","reading_control","two_part_control","part_reading_control","scale_control","pair_control","performance_control_candidate","timed_reserve_candidate"}
    timed_modes={"physical_practice","midi_practice","timed_practice","timed_chord","timed_chord_practice","part_practice","two_part","pair_practice","pair_optional","scale_practice","rhythm_practice","free_read","timed_optional","rehearsal","fragment_practice","project_part_practice","project_practice","project_free","project_trial","context_practice","tempo_practice","melody_practice","adapted_practice","two_part_adapted","timed_rhythm","timed_chords"}
    demo_modes={"demonstration","demo","audio_demo","notation_demo","staff_demo","rhythm_demo","pattern_demo","pair_demo","mix_demo","audio_compare","audio_layers","audio_balance","expression_compare","balance_compare","pedal_compare","recovery_demo"}
    def valid(ns):
        return isinstance(ns,list) and 1<=len(ns)<=8 and len(set(ns))==len(ns) and all(type(n) is int and 36<=n<=96 for n in ns)
    def bpm(p):
        n=p.get("bpm",p.get("bpmRange",p.get("suggestedBpm",p.get("tempo",50))))
        if isinstance(n,list):n=n[0] if n else 50
        return n if type(n) is int and 30<=n<=100 else 50
    def meter_for(s,p):
        for m in (profiles.get(s["id"],{}).get("meter"),s.get("meter"),p.get("meter"),sem.get(s["id"])):
            if isinstance(m,list) and len(m)==2 and all(type(x) is int for x in m) and m[0] in (2,3,4,6,9,12) and m[1] in (4,8):return m
        measures=s.get("measures",[])
        lengths=[sum(n.get("duration",0) for n in bar) for bar in measures]
        if lengths and len(set(lengths))==1 and lengths[0] in (960,1440,1920):return [lengths[0]//480,4]
        return None
    reviewed_inline={"113.3-N002","113.3-N003","009.06-N001","020.01-N001","019C.01-N002","019C.03-N001","010.02-N001","011A.05-N001","011B.05-N001","012.05-N001","013.05-N001","013.05-N002","014.04-N001","015.05-N001","016.06-N001","017.05-N001","017.05-N002","018A.04-N001","018B.04-N001","019A.04-N001","020.03-N001","020.03-N002","020.04-N001","020.04-N002"}
    def source(ref,p,allow_control,part="solo"):
        s=bank.get(ref)
        if not s or s.get("issues") or (s.get("source",{}).get("kind")!="code" and ref not in reviewed_inline) or not allow_control and s.get("roleHint")=="Контроль":return None
        if s.get("mode")!="timed":return None
        meter=meter_for(s,p)
        if not meter:return None
        pulse=720 if meter[1]==8 and meter[0] in (6,9,12) else 480
        bar_ticks=meter[0]*1920//meter[1];total=s.get("totalTicks")
        if type(total) is not int or not 1<=total<=38400 or total*60000/pulse/30>180000:return None
        profile=profiles.get(ref,{})
        if profile.get("totalTicks",total)!=total:return None # repeats and pickups with different executed form need a dedicated player
        attacks=profile.get("attacks",s.get("attacks",[]))
        notes=[];ends={}
        for a in attacks:
            ns=a.get("midi",[a.get("note")]);at=a.get("at");d=a.get("duration")
            if not valid(ns) or type(at) is not int or type(d) is not int or at<0 or d<=0 or at+d>total:return None
            for n in ns:
                notes.append({"pitch":n,"at":at,"duration":d,"part":part})
        notes.sort(key=lambda n:(n["at"],n["pitch"]))
        if not notes or len(notes)>192:return None
        for n in notes:
            if n["at"]<ends.get(n["pitch"],-1):return None
            ends[n["pitch"]]=n["at"]+n["duration"]
        # Use the authored spelling, including accidentals and ties. No invented meter for ambiguous fragments.
        measures=s.get("measures",[])
        if not measures:return None
        key=profile.get("key",p.get("key",s.get("keySignature")))
        if not isinstance(key,str):key=""
        signs=profile.get("keySigns",{})
        if not isinstance(signs,dict):signs={}
        clef=p.get("clef",s.get("clef"))
        if clef not in ("treble","bass"):clef="bass" if part=="LH" or max(n["pitch"] for n in notes)<60 else "treble"
        bars=[];cursor=0
        compiled={n["at"]:n for n in profile.get("notation",[]) if isinstance(n,dict) and "at" in n}
        for i,bar in enumerate(measures):
            if not isinstance(bar,list) or not bar:return None
            events=[];accidental_state={}
            for n in bar:
                ns=n.get("midi",[]);names=n.get("names",[]);d=n.get("duration");at=n.get("at")
                if not isinstance(ns,list) or len(ns)!=len(names) or (ns and not valid(ns)) or type(d) is not int or d not in (120,160,240,360,480,720,960,1440,1920) or at!=cursor:return None
                written=[]
                cp=compiled.get(at,{})
                for j,(value,name) in enumerate(zip(ns,names)):
                    m=re.fullmatch(r"([A-G])([#b]?)(-?\d+)",name)
                    if not m:return None
                    letter,acc,octave=m.groups()
                    if (int(octave)+1)*12+note_names[letter]+{"":0,"#":1,"b":-1}[acc]!=value:return None
                    pos=(int(octave)+1)*7+"CDEFGAB".index(letter)-(25 if clef=="bass" else 37)
                    base=signs.get(letter,"")
                    if base not in ("#","b"):base=""
                    previous=accidental_state.get((letter,octave),base)
                    sign=(acc or "n") if acc!=previous else ""
                    if n.get("tieFromPrevious"):sign=""
                    else:accidental_state[(letter,octave)]=acc
                    written.append({"position":pos,"sign":sign})
                ties=profile.get("ties",[])
                tie=bool(n.get("tieFromPrevious") or any(t.get("continuationAt")==at for t in ties if isinstance(t,dict)))
                # Derive a tie only if a compiled attack spans this same continuation.
                if ns and any(a["pitch"]==ns[0] and a["at"]<at<a["at"]+a["duration"] for a in notes):tie=True
                events.append({"at":at,"ticks":d,"notation":n.get("notation",""),"heads":written,"tie":tie});cursor+=d
            length=sum(n["ticks"] for n in events)
            if length!=bar_ticks and len(measures)>1 and i not in (0,len(measures)-1):return None
            bars.append({"events":events,"ticks":length})
        if cursor!=total:return None
        return {"ref":ref,"notes":notes,"totalTicks":total,"pulseTicks":pulse,"meter":meter,"barTicks":bar_ticks,"staves":[{"part":part,"clef":clef,"key":key,"keySigns":signs,"bars":bars}]}
    def group_frame(g,p,control):
        parts=g.get("parts",{})
        if not isinstance(parts,dict) or not parts or not all(isinstance(r,str) for r in parts.values()):return None
        students=g.get("studentParts",[])
        background=g.get("backgroundParts",g.get("playbackParts",[]))
        if not students and not control:students=list(parts) if g.get("mode") not in ("demo","score_preview","listening_practice") else []
        if not all(x in parts for x in students+background):return None
        if set(students)&set(background):return None
        fs=[source(r,p,control,k) for k,r in parts.items()]
        if any(f is None for f in fs):return None
        first=fs[0]
        if any(f["totalTicks"]!=first["totalTicks"] or f["meter"]!=first["meter"] for f in fs):return None
        notes=[n for f in fs for n in f["notes"] if n["part"] in students]
        back=[n for f in fs for n in f["notes"] if n["part"] in background]
        demo=[n for f in fs for n in f["notes"]]
        if not students:notes=[]
        if students and not notes:return None
        ends={}
        for n in sorted(notes,key=lambda x:(x["at"],x["pitch"])):
            if n["at"]<ends.get(n["pitch"],-1):return None
            ends[n["pitch"]]=n["at"]+n["duration"]
        return dict(first,ref=g["id"],notes=sorted(notes,key=lambda n:(n["at"],n["pitch"])),background=back,demo=demo,staves=[s for f in fs for s in f["staves"]],studentParts=students)
    def score(t):
        p=t.get("payload") or {};mode=t["mode"];control=mode in control_modes or mode in ("echo_timed_control","ear_timed_control","timed_chords_control","part_control","melody_control","rhythm_control");demo=mode in demo_modes;echo=mode in ("echo_timed","echo_timed_control","ear_timed_control")
        if not (control or demo or echo or mode in timed_modes or mode in ("part_reading_optional","boundary_practice","entry_practice","phrase_practice")):return None
        if echo and (p.get("studentScorePlaybackPending") or p.get("responseStage") or t["id"]=="120B.3-T02"):return None
        # These are hidden answers, transformation tasks, or require special hardware.
        if any(p.get(k) for k in ("variantPairs","hideAnswer","revealOnly","fragmentRefsOnly","playOrder","dynamicPatternFrom","holdCommon","externalRefs","derivedLH","intentionalSkipTicks","skipTick","noAccuracyCredit","voices","velocityPairs","velocityCurves","dynamics","pedalB","styles","drumRefs","harmony","bassByRef","optionalBass","internalBackground","backgroundNote","backgroundNotes","playPromptInternally")) or p.get("pedal") not in (None,"off"):return None
        if demo and any(p.get(k) for k in ("answer","answers","contrast","velocity","holdRatios","soundDecayIllustrative","accentTicks","accentTicksByRef","equalEighthDuration")):return None
        refs=p.get("scoreRefs",[])
        gr=p.get("partGroupRefs") or p.get("groups") or ([p["group"]] if isinstance(p.get("group"),str) else []) or ([p["partGroupRef"]] if isinstance(p.get("partGroupRef"),str) else [])
        if not gr and t["id"] in groups:gr=[t["id"]]
        if gr:
            if not isinstance(gr,list) or not all(isinstance(g,str) and g in groups for g in gr):return None
            fs=[group_frame(groups[g],p,control) for g in gr]
        else:
            if any(p.get(k) for k in ("background","backgroundParts","playbackRefs","studentRefs","studentParts","partGroupRef","group","groups","partGroupRefs","phases")):return None
            if not isinstance(refs,list) or not refs or len(refs)>12 or not all(isinstance(r,str) and r in bank for r in refs):return None
            if len(refs)>1 and any(bank[r].get("partHint") for r in refs):return None
            fs=[source(r,p,control) for r in refs]
        if not fs or any(f is None for f in fs):return None
        if not demo and any(not f["notes"] for f in fs):return None
        if demo:
            for f in fs:f["demo"]=f.get("demo",f["notes"])
        # Timing diagnostics are scoped to performed pitch/time/hold/rest only.
        return {"kind":"score","frames":fs,"control":control,"demoOnly":demo,"echo":echo,"maxPlays":p.get("maxFullPlays",2) if echo else 0,"chooseOne":bool(p.get("chooseOne") or mode=="reading_control"),"bpm":bpm(p),"scope":"Нотная схема и MIDI: высоты, атаки, удержания и паузы. Не оценка пальцев, выразительности, аппаратных настроек или независимого освоения."}
    def card_prompt(notes,clef=None,prompt=None,chord=False,classes=False,required=None):
        d={"notes":notes,"prompt":prompt or "Сыграй ноту, изображённую на стане.","chord":chord,"classes":classes}
        if clef:d["clef"]=clef
        if required is not None:d["component"]=required
        return d
    def cards(t):
        p=t.get("payload") or {};tid=t["id"];mode=t["mode"]
        if p.get("scoreRefs") or tid.startswith(("001.","002.")):return None
        cs=[];minimum=p.get("minCorrect");required=[]
        if tid in ("032A.04-T02","032B.04-T02","046.02-T02"):
            pool=p["pool"];count=p["count"];each=p.get("minEach",2)
            if not all(type(n) is int and 36<=n<=96 for n in pool) or count<len(pool)*each:return None
            ns=(pool*each)+[pool[i%len(pool)] for i in range(count-len(pool)*each)]
            cs=[card_prompt([n],p.get("clef","treble")) for n in ns]
        elif tid in ("033.04-T02","040.04-T02"):
            cs=[card_prompt([n],clef) for n,clef in p["cards"]]
        elif mode=="staff_control" and p.get("notes"):
            ns=p["notes"];clefs=p.get("clefs",[p.get("clef","treble")]*len(ns))
            if len(ns)!=len(clefs):return None
            required=[str(n) for n in p.get("requiredPitches",[])]
            cs=[card_prompt([n],clef,required=str(n)) for n,clef in zip(ns,clefs)]
        elif tid in ("042.04-T01","043.04-T01","050.02-T02"):
            cs=[card_prompt([n],prompt="Сыграй "+name+".") for name,n in p["cards"]]
        elif tid=="045B.04-T01":
            cs=[card_prompt([n],prompt="До мажор. Сыграй "+str(degree)+"-ю ступень в первой октаве.") for degree,n in zip(p["degrees"],p["notes"])]
        elif tid in ("041A.04-T01","041B.04-T01"):
            for i,(a,b) in enumerate(p["pairs"]):
                dist=abs(b-a);component="tone" if dist==2 else ""
                if tid=="041A.04-T01":
                    for j,inds in enumerate(p["mandatoryFamilies"]):
                        if i in inds:component="family"+str(j)
                cs.append(card_prompt([a,b],prompt="Начни с указанной ноты: "+str(a)+". Сделай "+("тон" if dist==2 else "полутон")+(" вверх." if b>a else " вниз."),required=component))
                cs[-1]["startPitch"]=a
            if tid=="041A.04-T01":required=["family0","family1"]
        elif tid in ("051.04-T01","053.04-T01","054A.03-T02","054B.04-T01"):
            names={0:"приму",1:"малую секунду",2:"большую секунду",3:"малую терцию",4:"большую терцию",5:"чистую кварту",7:"чистую квинту",9:"большую сексту",10:"малую септиму",12:"октаву"}
            for a,b in p["sequences"]:
                if abs(a-b) not in names:return None
                cs.append(card_prompt([a,b],prompt="От исходной клавиши сыграй "+names[abs(b-a)]+(" вниз." if b<a else " вверх.")))
                cs[-1]["startPitch"]=a
        elif tid in ("055B.04-T02","056B.04-T01","057A.04-T01","060.04-T02"):
            sets=p["sets"];symbols=p.get("symbols",["F","G","C","G","D","G"])
            if len(sets)!=len(symbols):return None
            for j,(ns,sym) in enumerate(zip(sets,symbols)):
                c=card_prompt(ns,prompt="Сыграй аккорд "+sym+". Отпусти все клавиши после аккорда.",chord=True,classes=tid!="057A.04-T01")
                if "/" in sym:c["bassClass"]=min(ns)%12
                cs.append(c)
        elif tid in ("104.4-T02","105B.4-T01"):
            prompts=["Построй до-мажорную пентатонику.","Построй ля-минорную пентатонику."] if tid=="104.4-T02" else ["Найди соль-бемоль первой октавы.","Сыграй фа, соль-бемоль, соль первой октавы."]
            cs=[card_prompt(ns,prompt=prompt) for ns,prompt in zip(p["sequences"],prompts)]
        else:return None
        if not cs or any(not isinstance(c["notes"],list) or not c["notes"] or any(type(n) is not int or not 36<=n<=96 for n in c["notes"]) for c in cs):return None
        return {"kind":"cards","cards":cs,"minimum":minimum if type(minimum) is int else len(cs),"required":required,"toneMinimum":p.get("minToneCorrect",0),"control":True,"scope":"Пробная серия MIDI-карточек. Проверяются клавиши и порядок либо одновременность; написание, аппликатура и независимость отдельно."}
    # Explicit, authored prompts for theory controls whose source provides the concepts but no runnable items.
    def q(prompt,right,*wrong):
        return {"prompt":prompt,"choices":[right,*wrong],"correct":0}
    theory={
      "014.04-T01":[q("Что показывает четвертная пауза?","Тишину на одну четверть","Играть тихо","Пропустить долю"),q("Что происходит с пульсом во время паузы?","Продолжается","Останавливается","Удваивается"),q("Половинная нота занимает сколько четвертей?","Две","Одну","Четыре")],
      "015.05-T01":[q("В размере 3/4 сколько четвертных долей?","Три","Четыре","Две"),q("Что обозначает нижняя цифра 4?","Единица доли — четверть","Четыре такта","Четыре ноты"),q("Как заполнить один такт 3/4?","Половинная + четверть","Целая","Две половинные"),q("Как ещё заполнить 3/4?","Три четверти","Две восьмые","Четыре четверти")],
      "016.06-T01":[q("Сколько восьмых в четверти?","Две","Четыре","Одна"),q("Сколько восьмых в половинной?","Четыре","Две","Три"),q("Как считать пару восьмых на первой доле?","Раз-и","Раз-два","И-два"),q("Что объединяет две восьмые на письме?","Ребро вместо отдельных флажков","Лига всегда","Знак паузы"),q("Ускоряется ли пульс при переходе к восьмым?","Нет","Да, вдвое","Да, на одну долю")],
      "017.05-T01":[q("Восьмая пауза занимает…","Половину четверти","Две четверти","Целый такт"),q("Если первая восьмая — пауза, когда начать вторую?","На «и»","На следующей целой доле","До первой доли"),q("Как заполнить 2/4?","Четверть и две восьмые","Две половинные","Три четверти")],
      "018A.04-T01":[q("Что делает точка после ноты?","Добавляет половину её длительности","Удваивает длительность","Обозначает паузу"),q("Половинная с точкой равна…","Трём четвертям","Четырём четвертям","Двум четвертям"),q("Сколько атак у одной половинной с точкой?","Одна","Две","Три")],
      "018B.04-T01":[q("Четверть с точкой — это…","Полторы четверти","Две четверти","Половина четверти"),q("Сколько восьмых занимает четверть с точкой?","Три","Две","Четыре"),q("Точка добавляет фиксированную секунду?","Нет, половину длительности","Да","Всегда две секунды")],
      "019A.04-T01":[q("Две одинаковые четверти под лигой продления — сколько атак?","Одна","Две","Ни одной"),q("Две одинаковые четверти без лиги — сколько атак?","Две","Одна","Три"),q("Лига продления соединяет…","Одинаковые высоты","Любые соседние ноты","Только паузы"),q("Как сыграть две связанные половинные?","Нажать один раз, удержать четыре доли","Нажать два раза","Сыграть одну долю")],
      "019B.03-T01":[q("Такты 1–2 повторяются, затем такт 3. Каков порядок?","1, 2, 1, 2, 3","1, 2, 3, 1","1, 1, 2, 3"),q("Реприза охватывает только такты 2 и 3. После 1 и перед 4 как играть?","1, 2, 3, 2, 3, 4","1, 2, 3, 1, 2, 3, 4","1, 2, 3, 4, 4")],
      "019C.03-T01":[q("Затакт одной четвертью в 3/4 начинается на…","Третьей доле","Первой доле полного такта","Второй доле"),q("Затакт одной четвертью в 4/4 начинается на…","Четвёртой доле","Первой доле","Второй доле"),q("Надо ли дописывать недостающие ноты в затакте?","Нет","Да, всегда","Только чёрные клавиши")],
      "020.05-T03":[q("Скрипичный ключ указывает положение…","Соль первой октавы","До большой октавы","Ля второй октавы"),q("Нижняя цифра 4 в размере означает…","Четверть","Четыре такта","Четыре звука"),q("Пауза означает…","Тишину с длительностью","Остановку времени","Произвольную задержку"),q("Две восьмые равны…","Четверти","Половинной","Целой"),q("Точка добавляет…","Половину исходной длительности","Одну секунду","Две доли всегда"),q("Лига продления одинаковых нот…","Объединяет удержание без новой атаки","Добавляет новую атаку","Укорачивает"),q("Реприза показывает…","Повтор участка","Новый ключ","Громкость"),q("Затакт — это…","Неполный такт перед первой сильной долей","Последняя нота песни","Любой полный такт")],
      "020.05-T04":[q("Повторяются такты 2–3 между 1 и 4. Порядок?","1,2,3,2,3,4","1,2,3,4,2","1,1,2,3,4"),q("Затакт из одной четверти в 3/4 начинают на…","Третьей доле","Первой доле","Второй доле")],
      "023.05-T02":[q("Кто играет бас в упражнении с внутренним фоном?","Приложение","Ученик обязательно","Метроном"),q("Что делать, если фон заглушает мелодию?","Уменьшить его громкость","Ускорить темп","Нажимать педаль постоянно")],
      "012.05-T01":[q("Что означает верхняя цифра размера 4/4?","Четыре доли","Четыре ноты","Четыре такта"),q("Нижняя цифра 4 означает…","Четверть","Четыре удара всегда","Целую"),q("Что помещается в 4/4?","Четыре четверти","Три четверти","Две целые"),q("Одна половинная в 4/4 занимает…","Половину такта","Весь такт","Два такта"),q("На какой доле обычно основной акцент?","Первой","Второй всегда","После такта")],
      "013.05-T01":[q("Как долго длится четвертная пауза?","Одну четверть","Две четверти","Не имеет длительности"),q("Половинная пауза равна…","Двум четвертям","Одной четверти","Трём четвертям"),q("Целая пауза в полном такте может означать…","Молчание весь такт","Один удар","Новую ноту"),q("Заполни 4/4.","Две половинные","Три четверти","Одна восьмая"),q("Заполни 2/4.","Четверть и четвертная пауза","Целая","Две половинные")],
      "043.04-T02":[q("Как написать пониженную Соль?","Gb","F#","G#"),q("Как написать повышенную Фа?","F#","Gb","F"),q("Как написать пониженную Си?","Bb","A#","B#"),q("Как написать повышенную До?","C#","Db","C")],
      "046.04-T03":[q("Какой знак у ключа в соль мажоре?","Фа-диез","Си-бемоль","До-диез"),q("На какие октавы действует ключевой знак?","На все","Только на первую","Только на басовую"),q("Что отменяет диез перед конкретной нотой?","Бекар","Лига","Реприза")],
      "056B.04-T02":[q("Тоника в До мажоре — аккорд…","C","F","G"),q("Субдоминанта в До мажоре…","F","G","Am"),q("Доминанта в До мажоре…","G","C","F"),q("Тоника в Соль мажоре…","G","C","D"),q("Доминанта в Соль мажоре…","D","F","C")],
      "061B.4-T02":[q("p означает…","Тихо","Громко","Ускорить"),q("f означает…","Громко","Тихо","Замедлить"),q("mf означает…","Умеренно громко","Очень тихо","Пауза"),q("mp означает…","Умеренно тихо","Очень громко","Повтор"),q("ff означает…","Очень громко","Очень тихо","Легато")],
      "064.4-T02":[q("Стаккато просит…","Короткие отделённые звуки","Непрерывное удержание","Только громкую игру"),q("Стаккато меняет число долей в такте?","Нет","Да","Только при 3/4"),q("Что происходит после раннего отпускания стаккато?","Остаётся промежуток до следующей атаки","Следующая доля исчезает","Надо нажать педаль")],
    }
    import runpy
    extra_theory=runpy.run_path("overlays/v158/workshop_theory.py")["make_theory"]()
    extra_ear=runpy.run_path("overlays/v158/workshop_ear.py")["make_ear"](data,load)
    extra=runpy.run_path("overlays/v158/workshop_extra.py")["make_extra"](data,load)
    finish_adapt=runpy.run_path("overlays/v158/workshop_finish.py")["make_finish"](bank)
    expression_adapt=runpy.run_path("overlays/v158/workshop_expression.py")["make_expression"](data,load,source,group_frame)
    reading_adapt=runpy.run_path("overlays/v158/workshop_reading.py")["make_reading"](bank,source,group_frame,groups)
    ensemble_adapt=runpy.run_path("overlays/v158/workshop_ensemble.py")["make_ensemble"](data,load,bank,source)
    advanced_adapt=runpy.run_path("overlays/v158/workshop_advanced.py")["make_advanced"](bank,source)
    final_adapt=runpy.run_path("overlays/v158/workshop_final.py")["make_final"](data,load,bank,source,group_frame,groups)
    interaction_adapt=runpy.run_path("overlays/v158/workshop_interaction.py")["make_interaction"](data,load,bank,source)
    sound_adapt=runpy.run_path("overlays/v158/workshop_sound.py")["make_sound"](data,load,bank,source)
    last_adapt=runpy.run_path("overlays/v158/workshop_last.py")["make_last"](data,load,bank,source,group_frame,groups)
    project=load(data/"WORLD12_CONCERT_PROFILES.json")
    for r in project["repertoireScores"]:
        bank[r["id"]]=dict(r,mode="timed",source={"kind":"code"})
    project_versions=[]
    for v in project["versions"]:
        f=group_frame({"id":v["id"],"parts":v["parts"],"studentParts":v["studentParts"]},{"key":v["key"],"meter":v["meter"]},True)
        if not f:continue
        titles={"A-full":"Дорога домой · две руки","A-single-bass":"Дорога домой · упрощённый бас","B-melody":"Танец фонарей · мелодия без сопровождения","D-solo":"Ода к радости · мелодия","D-bass":"Ода к радости · с басом"}
        project_versions.append({"id":v["id"],"title":titles[v["id"]],"frame":f,"bpm":v.get("suggestedBpm",[45,60])[0],"scoreVersion":v["scoreVersion"],"range":v["range"]})
    release_adapt=runpy.run_path("overlays/v158/workshop_release.py")["make_release"](data,load,bank,source,project_versions)
    project_modes={"111.2-T01":"select","111.3-T01":"trial","111.4-T01":"plan","111.4-T02":"trial","112.2-T02":"section","112.4-T02":"section","113.1-T02":"section","113.2-T03":"parts","113.4-T02":"section","113.5-T01":"section","114.3-T01":"section","114.4-T01":"section","114.5-T01":"section","114.5-T02":"plan","116.4-T02":"section","116.5-T01":"section","117.2-T01":"bookmark","117.3-T01":"take","117.4-T02":"take","119.4-T01":"report","120A.1-T01":"plan","120A.2-T01":"take","120A.3-T01":"report","120A.4-T01":"report","120B.5-T02":"next"}
    def adapt(t):
        if t.get("assessmentEnabled") is not False or t["id"].startswith("001."):return None
        if t["id"] in project_modes and project_versions:
            return {"kind":"project","versions":project_versions,"phase":project_modes[t["id"]],"control":False,"scope":"Концертная мастерская: выбор редакции, работа по тактам и локальные MIDI-отчёты. Не итоговая аттестация. Вариант B пока без фонового сопровождения; свободная пьеса C доступна в творческой мастерской."}
        if t["id"] in theory:
            items=theory[t["id"]]
            minimum=t.get("payload",{}).get("minCorrect",len(items))
            if type(minimum) is not int or not 1<=minimum<=len(items):minimum=len(items)
            return {"kind":"quiz","items":items,"minimum":minimum,"control":True,"scope":"Фиксированная теория по теме; не независимый банк и не проверка физического навыка."}
        v=extra_theory(t)
        if v:return v
        v=cards(t)
        if v:return v
        try:
            v=extra_ear(t)
        except (KeyError,TypeError,ValueError,IndexError) as e:
            print("AURAL_PAYLOAD_PENDING",t["id"],repr(e))
            v=None
        if v:return v
        try:v=reading_adapt(t)
        except (KeyError,TypeError,ValueError,IndexError) as e:
            print("READING_PAYLOAD_PENDING",t["id"],repr(e));v=None
        if v:return v
        v=ensemble_adapt(t)
        if v:return v
        v=advanced_adapt(t)
        if v:return v
        v=final_adapt(t)
        if v:return v
        v=interaction_adapt(t)
        if v:return v
        v=sound_adapt(t)
        if v:return v
        v=release_adapt(t)
        if v:return v
        v=last_adapt(t)
        if v:return v
        v=expression_adapt(t)
        if v:return v
        v=score(t)
        if v:return v
        v=extra(t)
        if v:return v
        try:return finish_adapt(t)
        except (KeyError,TypeError,ValueError,IndexError) as e:
            print("FINISH_PAYLOAD_PENDING",t["id"],repr(e))
            return None
    return adapt
