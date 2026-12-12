"""Final local practice routes. Author-generated examples are not independently validated reserves."""
def make_release(data,load,bank,source,versions):
    def f(ref,part="solo"):
        return source(ref,{"meter":[4,4]},True,part)
    def score(fs,bpm=50,control=False,**kw):
        if not fs or any(x is None for x in fs):return None
        return dict(kind="score",frames=fs,bpm=bpm,control=control,scope="Учебная MIDI-диагностика, не независимый зачёт. Внутренний фон исключён из MIDI-ввода.",**kw)
    def studio(phase,scope,**kw):
        return dict(kind="studio",phase=phase,control=False,scope=scope,**kw)
    def ev(n,a,d,v=70):return dict(midi=n,atMs=a,durationMs=d,velocity=v)
    def card(es,prompt,right,wrong):
        return dict(events=es,prompt=prompt,choices=[right,wrong],correct=0,limit=2)
    def aural(cs,m,scope):
        return dict(kind="aural",cards=cs,minimum=m,minByClass=0,requiredComponents=[],control=True,scope=scope+" Это новый учебный набор, независимость и порог освоения не подтверждены.")
    def metric(ns,groups,unit=400):
        a=[ev(n,i*unit,unit-40,72 if i in groups else 48) for i,n in enumerate(ns)]
        return a
    def triplets(root,triplet):
        times=[0,333,667,1000,1500,2000] if triplet else [0,250,750,1000,1500,2000]
        return [ev(root+i%3,times[i],(times[i+1]-times[i]-35) if i<5 else 450) for i in range(6)]+[ev(84,j*1000,60,55) for j in range(3)]
    def adapt(t):
        tid=t["id"];p=t.get("payload") or {}
        if tid=="060.04-T03":
            fs=[]
            voicings={"C":[60,64,67],"F":[60,65,69],"G":[59,62,67]}
            for i,(r,syms) in enumerate(zip(p["scoreRefs"],p["studentSymbols"])):
                a=f(r,"RH")
                if not a:return None
                ns=[dict(pitch=n,at=j*1920,duration=1920,part="LH") for j,s in enumerate(syms) for n in voicings[s]]
                if a["totalTicks"]!=len(syms)*1920:return None
                a["background"]=a["notes"];a["notes"]=ns;a["ref"]+= "-fixed-chords"
                # Show chord names and specified voicings without claiming an unseen response.
                a["instruction"]="Сыграй только три заданных аккорда на первой доле каждого такта. Внутренняя мелодия звучит отдельно."
                a["chordLabels"]=[s+": "+", ".join(str(n) for n in voicings[s]) for s in syms]
                a["staves"]=[dict(part="LH",clef="bass",bars=[dict(ticks=1920,events=[dict(at=j*1920,ticks=1920,heads=[dict(position=(n//12)*7+[0,2,4,5,7,9,11].index(n%12)-25,sign="") for n in voicings[s]],notation="w",tie=False)]) for j,s in enumerate(syms)])]
                a["minAttackRatio"]=p["minAttackRatio"];fs.append(a)
            return score(fs,45,True)
        if tid=="030.06-T01":
            return studio("record","Необязательная запись собственного исполнения в MIDI, не запись звука Casio.",takes=1,bars=4,bpm=55)
        if tid=="066.4-T03":
            cs=[]
            for i,ns in enumerate(([60,62,64,65,67,65,64,60],[64,65,67,69,67,65,62,60],[67,65,64,62,64,62,60,60],[60,64,67,65,64,62,60,60])):
                # Same pitches, an audible release and breath after sound 4 or 6.
                gap=4 if i%2==0 else 6
                es=[ev(n,j*500+(400 if j>=gap else 0),430 if j==gap-1 else 480) for j,n in enumerate(ns)]
                cs.append(card(es,"После какого звука слышен дополнительный промежуток?","После "+str(gap),"После "+str(6 if gap==4 else 4)))
            return aural(cs,3,"Четыре авторских слуховых примера: различение слышимой границы по дополнительной паузе, без нотных дуг.")
        if tid=="079A.4-T02":
            cs=[]
            for i,r in enumerate([60,62,64,65]):
                a=triplets(r,True);b=triplets(r,False);first=i%2==0
                x,y=(a,b) if first else (b,a)
                cs.append(card(x+[dict(e,atMs=e["atMs"]+3500) for e in y],"В каком фрагменте первая доля разделена на три равные части?","Первом" if first else "Втором","Втором" if first else "Первом"))
            return aural(cs,3,"Четыре пары: триоль и неравные подразделения одной доли. Пульс одинаков.")
        if tid=="079B.2-T02":
            cs=[]
            for i,ns in enumerate(([60,62,64,65,67,64],[64,65,67,69,67,65],[67,65,64,62,60,62],[60,64,67,64,65,60])):
                a=metric(ns,{0,2,4});b=metric(ns,{0,3});first=i%2==0
                x,y=(a,b) if first else (b,a)
                cs.append(card(x+[dict(e,atMs=e["atMs"]+3200) for e in y],"Где слышны три доли, каждая по две восьмые (3/4)?","В первом" if first else "Во втором","Во втором" if first else "В первом"))
            return aural(cs,3,"Четыре пары 3/4 и 6/8 с акцентами; восьмая в обеих версиях длится 400 мс.")
        if tid=="103B.4-T04":
            return studio("motif","Собственный трёхнотный мотив и точный диатонический перенос вверх; ритм сохранён.")
        if tid=="108A.3-T02":
            return studio("chordMaps","Физическая игра аккордов из двух собственных сохранённых гармонических карт; без равенства с независимым зачётом.")
        if tid=="109.3-T02":
            return studio("quantize","Исходные времена и отдельная версия сетки; сохранение или отмена по выбору.")
        if tid=="109.4-T01":
            a=f(p["externalRefs"][0])
            return studio("record","Два отдельных четырёхтактовых MIDI-дубля, прослушивание и сохранение исходных времён.",takes=2,bars=4,bpm=55,frame=a) if a else None
        if tid=="110.1-T01":
            return studio("projectChoice","Выбор собственного проекта A, B или C. Черновики каждой формы хранятся отдельно.")
        if tid=="110.2-T01":
            return studio("projectEditor","Редактор выбранной формы A/B либо живая блюзовая заготовка C. Черновики не перезаписывают прежние сохранённые версии.")
        if tid=="110.3-T01":
            return studio("projectExpression","Личный план динамики и сопровождения для сохранённого проекта.")
        if tid=="110.3-T02":
            return studio("projectRehearsal","Репетиция по собственной партитуре или свободному блюзовому плану.")
        if tid=="110.4-T01":
            return studio("projectRecord","Полный дубль выбранной формы с прослушиванием и сохранением MIDI.")
        if tid=="110.5-T01":
            return studio("projectControl","Техническая проверка выбранной формы, а не оценка художественного результата.")
        if tid=="110.5-T02":
            return studio("projectPortfolio","Название, выбранная версия, пояснение и честный статус исполнения.")
        if tid=="112.4-T01":
            return studio("workMap","Паспорт выбранной редакции и два конкретных участка работы, не автоматическая оценка техники.",versions=versions)
        if tid=="120B.1-T01":
            return studio("diagnosticMenu","Четыре отдельные карточки диагностики; предыдущие попытки не объявляются независимым зачётом.",entries=[{"lesson":"120B","task":"120B.2-T01","title":"Чтение"},{"lesson":"120B","task":"120B.3-T01","title":"Слух"},{"lesson":"120B","task":"120B.3-T02","title":"Ритм"},{"lesson":"120B","task":"120B.4-T01","title":"Гармония"}])
        return None
    return adapt
