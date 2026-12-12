"""Audio and MIDI activities based on the authored World 3 schedules.
Synthesized samples are illustrative; acoustic matching and independent credit remain unverified.
"""
import copy
def make_sound(data,load,bank,source):
    audio_data=load(data/"WORLD3_AUDIO_CANDIDATES.json")
    patterns={p["id"]:p for p in audio_data["drumPatterns"]}
    ensemble={s["id"]:s for s in load(data/"APPLIED_ENSEMBLE_PROFILES.json")["scores"]}
    def event(n,a,d,v=70,**kw):
        return dict(midi=n,atMs=round(a),durationMs=max(1,round(d)),velocity=v,**kw)
    def q(prompt,right,*wrong):
        return dict(prompt=prompt,choices=[str(right),*(str(x) for x in wrong)],correct=0)
    def listening(tracks,scope,qs=()):
        if not tracks or not all(es and all(0<=e["atMs"]<=60000 and 0<e["durationMs"]<=10000 for e in es) for _,es in tracks):return None
        return dict(kind="listen",tracks=[dict(title=n,events=es) for n,es in tracks],questions=list(qs),scope=scope,control=False)
    def aural(cards,minimum,control=False):
        if not cards or any(not c.get("events") for c in cards):return None
        return dict(kind="aural",cards=cards,minimum=minimum,minByClass=0,requiredComponents=[],control=control,scope="Слуховое сравнение синтезированных примеров. Не аттестация или калибровка акустической громкости.")
    def ask(events,prompt,right,*wrong):
        return dict(q(prompt,right,*wrong),events=events)
    def sound_score(ref,voice="piano",bpm=60,velocity=75):
        s=bank.get(ref) or ensemble.get(ref)
        if not s:return []
        ms=lambda t:t*60000/(480*bpm)
        return [event(n,ms(a["at"]),ms(a["duration"])-20,velocity,voice=voice) for a in s.get("attacks",[]) for n in a["midi"]]
    def drums(ref,bars=2,start=0):
        s=patterns[ref];out=[]
        for i in range(bars):
            for e in s["events"]:
                a=start+i*s["totalTicks"]+e["at"]
                out.append(dict(pitch=36,at=a,duration=min(100,s["totalTicks"]-e["at"]),part="back",sound=e["sound"],velocity=95,gain=e["gain"]))
        return out
    def as_audio(ns,bpm=60):
        ms=lambda t:t*60000/(480*bpm)
        return [event(n["pitch"],ms(n["at"]),ms(n["duration"]),n["velocity"],**{k:n[k] for k in ("sound","voice","gain") if k in n}) for n in ns]
    def score(fs,bpm=60,control=False,**kw):
        if not fs or any(f is None for f in fs):return None
        return dict(kind="score",frames=fs,bpm=bpm,control=control,scope="Физическая MIDI-игра под внутренний синтезированный фон. Ноты фона не засчитываются как ввод ученика.",**kw)
    def frame(ref,meter=(4,4),part="solo"):
        return source(ref,{"meter":list(meter)},True,part)
    def simple(rid,notes,meter=(4,4)):
        es=[];ns=[]
        for i,n in enumerate(notes):
            pos=n//12*7+[0,2,4,5,7,9,11].index(n%12)-37
            es.append(dict(at=i*480,ticks=480,heads=[dict(position=pos,sign="")],notation="q",tie=False))
            ns.append(dict(pitch=n,at=i*480,duration=480,part="solo"))
        return dict(ref=rid,notes=ns,totalTicks=len(notes)*480,pulseTicks=480,meter=list(meter),barTicks=len(notes)*480,staves=[dict(clef="treble",part="solo",bars=[dict(ticks=len(notes)*480,events=es)])])
    def pair_audio(ns,voices,gains,duration=1000):
        return [event(n,i*(duration+500),duration,80,voice=v,gain=10**(g/20)) for i,(n,v,g) in enumerate(zip(ns,voices,gains))]
    def attach_drums(f,count=4,intro=0):
        if not f:return None
        if intro:
            shift=intro*1920
            for n in f["notes"]:n["at"]+=shift
            for s in f["staves"]:
                for b in s["bars"]:
                    for e in b["events"]:e["at"]+=shift
                s["bars"]=[dict(ticks=1920,events=[dict(at=i*1920,ticks=1920,heads=[],notation="Rw",tie=False)]) for i in range(intro)]+s["bars"]
            f["totalTicks"]+=shift
        f["countIn"]=count;f["backgroundOnlyPulse"]=True
        f["background"]=drums("drums4b",f["totalTicks"]//1920)
        f["instruction"]="Слушай четвертные доли на фоне восьмых ударных. Играй только написанные ноты. "+("Первые два такта слушай, не нажимая клавиш." if intro else "Вступи после отсчёта.")
        return f
    def chord_bg(symbols):
        v={"C":[48,52,55],"F":[41,45,48],"G":[43,47,50]}
        return [dict(pitch=n,at=i*1920,duration=1900,part="back",velocity=48,voice="piano") for i,s in enumerate(symbols) for n in v[s]]
    def adapt(t):
        tid=t["id"];p=t.get("payload") or {};refs=p.get("scoreRefs",[])
        if tid=="021.01-T01":
            return listening([("Первое звучание",sound_score(refs[0],"piano")),("Второе звучание",sound_score(refs[0],"organ"))],"Одна мелодия, одинаковые высоты и ритм, два синтезированных тембра: фортепиано и орган. Начальный среднеквадратический уровень сопоставим, воспринимаемая громкость не калибрована.")
        if tid in ("021.02-T01","021.04-T02"):
            rows=p.get("pairs") or audio_data["timbreControl"]["items"]
            labels={"pitch":"Высота","loudness":"Громкость","timbre":"Тембр"}
            cs=[]
            for row in rows:
                a=row["answer"];es=pair_audio(row["notes"],row.get("voice",row.get("voices")),row["gainDb"],row.get("durationMs",p.get("durationMs",1000)))
                cs.append(ask(es,"Что изменилось в первую очередь?",labels[a],*(x for x in labels.values() if x!=labels[a])))
            return aural(cs,p.get("minCorrect",len(cs)),tid=="021.04-T02")
        if tid=="021.03-T01":
            ts=[(label,sound_score("021.01-N001",v)) for label,v in (("Фортепиано","piano"),("Орган","organ"),("Струнные","strings"))]
            return dict(listening(ts,"Прослушай тембры и выбери один для внутреннего учебного звучания. Это не переключение Tone на WK-240."),toneChoice=True,voiceIds=["piano","organ","strings"])
        if tid in ("022.01-T01","022.02-T01"):
            ts=[(str(i+1),as_audio(drums(r))) for i,r in enumerate(p["drumRefs"])]
            qs=[q("Одинаков ли темп первых двух фонов?","Да","Нет"),q("Сколько долей в третьей группе?","3","2","4")] if tid=="022.02-T01" else []
            return listening(ts,"Синтезированные ударные: бочка, малый барабан и короткий хай-хэт. Слушай устойчивые четвертные доли, а не все удары подряд.",qs)
        if tid=="022.01-T03":
            return score([attach_drums(simple(tid,p["notes"]))],60)
        if tid=="022.03-T01":
            return score([attach_drums(frame(refs[0]))],60)
        if tid=="022.05-T02":
            f=attach_drums(frame(refs[0]),0,2)
            if f:f["minAttackRatio"]=p["minTimed"]/p["totalAttacks"]
            return score([f],60,True)
        if tid=="024.01-T01":
            a=sound_score(p["score"]);ch=as_audio(chord_bg(p["harmony"]));bass=as_audio([dict(pitch=n,at=i*1920,duration=1900,velocity=60,voice="piano") for i,n in enumerate(p["bass"])]);dr=as_audio(drums("drums4b",4))
            return listening([("Все дорожки",a+ch+bass+dr),("Без баса",a+ch+dr),("Без ударных",a+ch+bass),("Только мелодия",a)],"Отключай слои по очереди. Во всех версиях исходные ноты мелодии и темп одинаковы.")
        if tid=="029A.02-T01":
            ts=[]
            for i,pat in enumerate(("drums4a","drums4b","meter4b")):
                ts.append((str(i+1),as_audio(chord_bg(p["harmony"])+drums(pat,4))))
            return listening(ts,"Три синтезированных рисунка при одной гармонии и темпе. Сравни, сколько промежуточных ударов слышно.",[q("Что сохраняется во всех вариантах?","Гармония и темп","Число промежуточных ударов","Тембр ударных")])
        if tid in ("068A.1-T02","068A.4-T02"):
            cs=[]
            for i,root in enumerate((60,65,67) if tid=="068A.4-T02" else (60,)):
                a=[event(n,0,950,65) for n in (root,root+4,root+7)]+[event(n,1000,950,65) for n in (root-5,root-1,root+2)]
                overlap=copy.deepcopy(a)
                for e in overlap[:3]:e["durationMs"]=1500
                end=2000
                opts=("Первый","Второй")
                if i%2==0:ev=a+[dict(e,atMs=e["atMs"]+end+500) for e in overlap];right="Второй"
                else:ev=overlap+[dict(e,atMs=e["atMs"]+end+500) for e in a];right="Первый"
                if tid=="068B.1-T02":
                    return listening([("A",a),("B",overlap)],"Условный пример: B иллюстрирует запаздывающую смену педали, когда старая гармония ненадолго остаётся после новой атаки.",[q("В каком варианте старые звуки продолжаются после новой атаки?","B","A")])
                cs.append(ask(ev,"В каком примере старая гармония смешивается с новой?",right,*(x for x in opts if x!=right)))
            return aural(cs,p.get("minCorrect",len(cs)))
        if tid=="068A.2-T01":
            f=simple(tid,[60,62])
            # Two half notes replace the two quarter-note events.
            f["totalTicks"]=1920;f["barTicks"]=1920
            for i,(n,e) in enumerate(zip(f["notes"],f["staves"][0]["bars"][0]["events"])):
                n.update(at=i*960,duration=960);e.update(at=i*960,ticks=960,notation="h")
            f["staves"][0]["bars"][0]["ticks"]=1920
            f["expression"]=dict(pedal="before",calibratePedal=True,pedalPlan=[dict(tick=round(b*480),down=d) for a,z in zip(p["down"],p["up"]) for b,d in ((a,True),(z,False))])
            f["instruction"]="Две половинные ноты. Нажми педаль через четверть доли после каждой атаки и отпусти до следующей. Маркеры указаны ниже."
            return score([f],50)
        if tid=="070.3-T02":
            cs=[]
            for i,(a,b) in enumerate(((45,90),(90,45),(40,80),(85,42),(48,88))):
                ev=[event(60+i%3*2,0,900,a),event(60+i%3*2,1300,900,b)]
                cs.append(ask(ev,"Какой из двух звуков громче?","Первый" if a>b else "Второй","Второй" if a>b else "Первый"))
            return aural(cs,4)
        if tid=="116.3-T02":
            f=frame(refs[0])
            if not f:return None
            f["expression"]=dict(pedal="after",calibratePedal=True)
            return score([f],45)
        if tid=="095A.4-T01":
            cs=[];sets=[]
            for r in refs:
                f=frame(r)
                if not f:return None
                ids=[]
                for b in f["staves"][0]["bars"]:
                    for e in b["events"]:
                        if not e["heads"]:continue
                        ns=[n["pitch"] for n in f["notes"] if n["at"]==e["at"]]
                        if ns:ids.append(len(cs));cs.append(dict(notes=ns,prompt="Прочитай вертикаль. Сыграй все звуки вместе и полностью отпусти.",staffHeads=e["heads"],chord=True,classes=False))
                if len(ids)!=4:return None
                sets.append(ids)
            return dict(kind="cards",cards=cs,cardSets=sets,minimum=4,required=[],toneMinimum=0,control=True,ordered=True,scope="Свободный темп, точные группы из выбранной записи. Не независимый зачёт.")
        if tid=="097.4-T02":
            return dict(kind="cards",cards=[dict(notes=ns,prompt="Сыграй "+("две квинты вверх от До" if i==0 else "две квинты вниз от верхнего До")+". Для второго направления последняя нота — Си-бемоль.",chord=False,classes=False) for i,ns in enumerate(p["sequences"])],minimum=2,required=[],toneMinimum=0,control=True,ordered=True,scope="Точная последовательность квинт по MIDI. Написание Си-бемоль объяснено отдельно, не определяется по клавише.")
        return None
    return adapt
