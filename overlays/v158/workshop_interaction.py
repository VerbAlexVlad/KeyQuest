"""Early learner interaction, persisted rhythm practice and advanced written/physical tasks."""
import copy
def make_interaction(data,load,bank,source):
    p9=load(data/"WORLD9_EAR_DICTATION_PROFILES.json")
    profiles={s["id"]:s for s in p9["scoreProfiles"]}
    def q(prompt,right,*wrong):
        return dict(prompt=prompt,choices=[str(right),*(str(x) for x in wrong)],correct=0)
    def score(fs,bpm=50,control=False,**kw):
        if not fs or any(f is None for f in fs):return None
        return dict(kind="score",frames=fs,bpm=bpm,control=control,scope="MIDI-практика: реальные нажатия, длительности и тишина. Не независимый зачёт.",**kw)
    def frame(ref,meter=(4,4),part="solo"):
        return source(ref,{"meter":list(meter)},True,part)
    def rhythm_frame(rid,pattern,pitch=60,meter=(4,4)):
        tick={"q":480,"h":960,"w":1920,"Rq":480,"Rh":960,"Rw":1920}
        ns=[];events=[];cursor=0
        pos=pitch//12*7+[0,2,4,5,7,9,11].index(pitch%12)-37
        for v in pattern:
            d=tick[v] if isinstance(v,str) else 480*v
            rest=isinstance(v,str) and v.startswith("R")
            events.append(dict(at=cursor,ticks=d,heads=[] if rest else [dict(position=pos,sign="")],notation=str(v),tie=False))
            if not rest:ns.append(dict(pitch=pitch,at=cursor,duration=d,part="solo"))
            cursor+=d
        return dict(ref=rid,notes=ns,totalTicks=cursor,pulseTicks=480,meter=list(meter),barTicks=cursor,countIn=4,unmetered=False,silentPractice=not bool(ns),staves=[dict(part="solo",clef="treble",bars=[dict(ticks=cursor,events=events)])])
    def reading(frames,control=False):
        return dict(kind="reading",frames=frames,control=control,scope="Расположение головок на нотном стане. Сначала посмотри на запись, затем ответь.")
    def staff(rid,positions,question,clef="none",signs=None,instruction=None):
        es=[dict(at=i*480,ticks=0,heads=[dict(position=n,sign="")],tie=False) for i,n in enumerate(positions)]
        f=dict(ref=rid,staves=[dict(clef=clef,part="solo",keySigns=signs or {},bars=[dict(events=es,ticks=max(480,len(es)*480))])],questions=question,unmetered=True)
        if instruction:f["instruction"]=instruction
        return f
    def free_seq(ref):
        s=bank.get(ref)
        if not s or s.get("mode")!="free" or s.get("issues"):return None
        ns=[n["midi"][0] for b in s["measures"] for n in b if len(n["midi"])==1]
        if not ns:return None
        es=[];notes=[]
        for i,n in enumerate(ns):
            pos=n//12*7+[0,2,4,5,7,9,11].index(n%12)-25
            es.append(dict(at=i*480,ticks=0,heads=[dict(position=pos,sign="")],tie=False))
            notes.append(dict(pitch=n,at=i*480,duration=480,part="LH"))
        return dict(ref=ref,notes=notes,totalTicks=len(ns)*480,pulseTicks=480,meter=[4,4],barTicks=len(ns)*480,unmetered=True,freeSequence=True,instruction="Прочитай и сыграй свободно, без промежуточных клавиш и без отсчёта.",staves=[dict(part="LH",clef="bass",bars=[dict(events=es,ticks=len(ns)*480)])])
    def ev(n,a,d,v=70):
        return dict(midi=n,atMs=round(a),durationMs=max(1,round(d)),velocity=v)
    def dictation(ref,meter=None,limit=8):
        s=profiles.get(ref,bank.get(ref))
        if not s or s.get("issues"):return None
        m=s.get("meter") or meter
        if not m:return None
        bt=m[0]*1920//m[1];total=s.get("totalTicks");pulse=s.get("pulseTicks",720 if m==[6,8] else 480)
        if type(total) is not int or total%bt:return None
        notation=s.get("notation") or [n for bar in s.get("measures",[]) for n in bar]
        cells=[];cursor=0
        for n in notation:
            if n["at"]!=cursor or n["duration"] not in (120,160,240,360,480,720,960,1440,1920) or n["duration"]>bt-cursor%bt:return None
            cells.append(dict(pitch=60 if n["midi"] else None,ticks=n["duration"],tie=bool(n.get("tieFromPrevious"))))
            cursor+=n["duration"]
        if cursor!=total or not cells:return None
        ms=lambda t:t*1000/pulse
        es=[ev(84,ms(i*pulse),60,45) for i in range(2+total//pulse+1)]
        for a in s.get("attacks",[]):
            if a["midi"]:es.append(ev(60,ms(a["at"]+2*pulse),ms(a["duration"])-20))
        if not all(0<=e["atMs"]<=60000 and 0<e["durationMs"]<=10000 for e in es):return None
        return dict(ref=ref,meter=m,total=total,bar=bt,cells=cells,events=es,maxPlays=limit)
    def free_frame(instruction,allowed,beats=8,bpm=55,final=(),minA=2,minD=1,rest=0,harmony=(),**extra):
        roots={"C":[48,52,55],"F":[41,45,48],"G":[43,47,50]}
        bg=[dict(pitch=n,at=i*1920,duration=1860) for i,s in enumerate(harmony) for n in roots[s]]
        return dict(instruction=instruction,allowed=list(allowed),final=list(final),beats=beats,bpm=bpm,minAttacks=minA,minDistinct=minD,restBeats=rest,background=bg,**extra)
    def free(fs,control=False):
        return dict(kind="freeMidi",frames=fs,control=control,scope="Свободная игра на синтезаторе. Проверяются только явно заданные технические условия: время, физическая тишина, высоты, число атак и окончание. Музыкальный вкус не оценивается.")
    def summary(entries):
        return dict(kind="summary",entries=[dict(task=t,title=s) for t,s in entries],control=False,scope="Раздельные локальные результаты. Нет усреднения, автоматического подтверждения освоения или аппаратных навыков.")
    def adapt(t):
        tid=t["id"];p=t.get("payload") or {};refs=p.get("scoreRefs",[])
        if tid=="006.01-T02":
            return dict(kind="pulseTap",bpm=60,count=8,control=False,scope="Слушай равномерные щелчки и касайся кнопки на каждый. Это знакомство с пульсом.")
        if tid=="007.03-T01":
            pairs=[(0,2),(5,3),(1,4),(7,6)]
            fs=[staff(tid+str(i),list(a),[q("Какая головка выше?","Левая" if a[0]>a[1] else "Правая","Правая" if a[0]>a[1] else "Левая")]) for i,a in enumerate(pairs)]
            fs.append(staff(tid+"-order",[4,1,7],[q("Порядок головок от низкой к высокой, если нумеровать слева направо?","2, 1, 3","1, 2, 3","3, 1, 2")]))
            return reading(fs)
        if tid=="007.05-T01":
            fs=[]
            for i,n in enumerate([0,3,-2,6,1,8,5,-4,2,7]):
                if n<0:qs=[q("Где головка?","На добавочной линейке под станом","На линейке внутри стана","В промежутке")]
                elif n%2==0:qs=[q("Где головка?","На линейке","В промежутке","На добавочной линейке")]
                else:qs=[q("Где головка?","В промежутке","На линейке","На добавочной линейке")]
                fs.append(staff(tid+str(i),[n],qs))
            fs.append(staff(tid+"-extra",[0,6],[q("Откуда считаем линейки?","Снизу","Сверху"),q("Какой из двух звуков выше по расположению?","Правый","Левый")]))
            return reading(fs,True)
        if tid=="009.05-T02":
            patterns=[[1,1,2],[2,2],[4],[2,1,1],[1,2,1],[1,1,1,1]]
            fs=[]
            for i,a in enumerate(patterns):
                f=rhythm_frame(tid+"-"+str(i),a);f["unmetered"]=True;f["patternKey"]=",".join(map(str,a));f["instruction"]="Сыграй свою собранную дорожку на До. Сохрани пульс и длительности."
                fs.append(f)
            return score(fs,50,patternSource="009.05-T01")
        if tid=="012.04-T02":
            fs=[];sets=[]
            for note in (60,62,64,65,67):
                ids=[]
                for a in ([2,1,1],[1,2,1]):
                    f=rhythm_frame(tid+"-"+str(note)+"-"+str(len(ids)),a,note);f["instruction"]="Сыграй два ритмических рисунка на выбранной клавише."
                    ids.append(len(fs));fs.append(f)
                sets.append(ids)
            return score(fs,50,choiceSets=sets,choiceLabels=["До","Ре","Ми","Фа","Соль"])
        if tid=="013.04-T02":
            patterns=[["q","Rq","h"],["Rh","q","Rq"],["w"],["Rw"]]
            fs=[rhythm_frame(tid+"-"+str(n)+"-"+str(i),a,n) for n in (60,62) for i,a in enumerate(patterns)]
            for f in fs:f["instruction"]="Сыграй ритм на указанной клавише. Пустой такт выдержи до конца, не нажимая клавиш."
            return score(fs,50)
        if tid in ("031.04-T02","032B.03-T01"):
            f=free_seq(refs[0]);g=frame(refs[1],part="LH")
            if not f or not g:return None
            return score([f,g],45,tid=="031.04-T02")
        if tid=="045A.04-T03":
            return free([free_frame("Придумай короткую мелодию из белых клавиш. Последняя нота — До первой октавы.",[60,62,64,65,67,69,71,72],8,50,[60],2,2)])
        if tid=="056A.04-T02":
            white=[60,62,64,65,67,69,71,72]
            return free([free_frame("Придумай незавершённую фразу: закончи на звуке, отличном от До.",white,8,55,[62,64,65,67,69,71],2,2,harmony=["C","G"]),free_frame("Теперь придумай ответ, завершив его на До.",white,8,55,[60,72],2,2,harmony=["G","C"])])
        if tid in ("106.1-T03","106.2-T02","106.3-T02","106.4-T01"):
            if tid=="106.1-T03":
                return free([free_frame("Придумай свой ответ из белых клавиш над двумя тактами До мажора. Не нужно повторять готовую мелодию.",[60,62,64,65,67,69,71,72],8,55,(),2,1,harmony=["C","C"],showAllowed=False)])
            if tid=="106.2-T02":
                return free([free_frame("Импровизируй на До, Ре и Ми. Сделай хотя бы одну полную четвертную паузу, действительно отпустив клавиши.",[60,62,64],8,55,(),2,1,1)])
            if tid=="106.3-T02":
                return free([free_frame("Четыре такта импровизации на До, Ре, Ми, Соль, Ля. Слушай смену фона.",[60,62,64,67,69],16,55,(),4,2,0,["C","C","F","C"])])
            return free([free_frame("За 16 долей сыграй не меньше четырёх атак, используй хотя бы две разные высоты и оставь четвертную тишину.",[60,62,64,67,69],16,55,(),4,2,1,["C","C","F","C"])],True)
        if tid in ("077B.4-T01","088B.2-T01","088B.3-T01","090.2-T02"):
            fs=[dictation(r,[4,4],2 if tid in ("077B.4-T01","090.2-T02") else 8) for r in refs]
            if not fs or any(f is None for f in fs):return None
            return dict(kind="rhythmDictation",frames=fs,control=tid in ("077B.4-T01","090.2-T02"),scope="Диктант с вводом длительностей, пауз и лиг. Сравнение звуковой структуры, а не одного жёсткого написания.")
        if tid in ("097.1-T01","097.2-T01"):
            fs=[]
            for i,(key,signs) in enumerate(zip(p["keys"],p["signs"])):
                labels=[", ".join(x) or "Нет знаков" for x in p["signs"]]
                correct=labels[i]
                fs.append(staff(tid+str(i),[],[q("Какие знаки показаны при ключе?",correct,*(x for x in labels if x!=correct))],"treble",{s[0]:s[1:] for s in signs},"Тональность "+key+". "+("Следующий шаг по квинте вверх добавляет один диез." if tid.startswith("097.1") else "Следующий шаг по квинте вниз добавляет один бемоль.")))
            return reading(fs)
        if tid=="020.05-T05":
            return summary([("020.05-T01","Чтение"),("020.05-T02","Слух"),("020.05-T03","Ритм"),("020.05-T04","Знаки и повторения")])
        if tid=="030.06-T02":
            return summary(list(zip(p["required"],["Мелодия под фон","Две партии","Управление формой"])))
        if tid=="120B.5-T01":
            return summary([("120A.2-T01","Концерт"),("120B.2-T01","Чтение"),("120B.2-T02","Две партии"),("120B.3-T01","Слух: высоты"),("120B.3-T02","Слух: ритм"),("120B.4-T01","Гармония"),("070.4-T01","Выразительность"),("116.3-T02","Педаль"),("070.4-T02","Самопроверка техники")])
        return None
    return adapt
