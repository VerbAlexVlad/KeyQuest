"""Reviewed early rhythm examples and task-specific sound comparisons."""
def make_finish(bank):
    def q(prompt,right,*wrong):
        return {"prompt":prompt,"choices":[str(right),*(str(x) for x in wrong)],"correct":0}
    def event(n,a,d,v=70):
        return {"midi":n,"atMs":a,"durationMs":max(1,d),"velocity":v}
    def duration(ev):
        return max((e["atMs"]+e["durationMs"] for e in ev),default=0)
    def safe(ev):
        return ev and all(0<=e["atMs"]<=60000 and 0<e["durationMs"]<=10000 and 0<=e["midi"]<=127 and 1<=e["velocity"]<=127 for e in ev)
    def seq(ns,sim=False,step=500):
        if not ns or not all(type(n) is int and 36<=n<=96 for n in ns):return []
        return [event(n,0 if sim else i*step,900 if sim else step-25) for i,n in enumerate(ns)]
    def aud(ref,bpm=60,velocity=70,ratio=.98,pulse=480):
        s=bank.get(ref)
        if not s or s.get("issues"):return []
        if s.get("mode")=="free":return seq([n for bar in s.get("measures",[]) for a in bar for n in a.get("midi",[])])
        ms=lambda t:round(t*60000/(bpm*pulse))
        return [event(n,ms(a["at"]),round(ms(a["duration"])*ratio),velocity[i%len(velocity)] if isinstance(velocity,list) else velocity) for i,a in enumerate(s.get("attacks",[])) for n in a["midi"]]
    def listen(items,explanation,questions=None):
        if not items or not all(safe(ev) for _,ev in items):return None
        return {"kind":"listen","tracks":[{"title":name,"events":ev} for name,ev in items],"questions":questions or [],"scope":"Слушай и сравнивай. "+explanation,"control":False}
    def choice(ev,opts,right,prompt):
        return {"events":ev,"choices":opts,"correct":opts.index(right),"prompt":prompt}
    def aural(cards,minimum=None,control=False):
        if not cards or not all(safe(c["events"]) for c in cards):return None
        return {"kind":"aural","cards":cards,"minimum":minimum or len(cards),"minByClass":0,"requiredComponents":[],"control":control,"scope":"Слуховой опыт с закрытым ответом. Не измерение акустической громкости или независимое освоение."}
    def midi(ev,ns,prompt,first=None,chord=False):
        return {"events":ev,"notes":ns,"prompt":prompt,"first":first,"chord":chord,"limit":2}
    def pulse(count,step=1000,accent=4):
        return [event(84,i*step,65,75 if i%accent==0 else 42) for i in range(count)]
    def chord(symbol):
        root={"C":48,"F":41,"G":43,"D":50,"Bb":46,"A":45,"E":40}.get(symbol.rstrip("m7"))
        if root is None:return []
        return [root,root+(3 if "m" in symbol else 4),root+7]+([root+10] if symbol.endswith("7") else [])
    def progression(symbols,step=1800):
        return [event(n,i*step,step-40,65) for i,sym in enumerate(symbols) for n in chord(sym)]
    def frame(ref,ns,beats,holds,tempo,meter=(4,4),count=4,unmetered=False):
        spell={0:"C",2:"D",4:"E",5:"F",7:"G",9:"A",11:"B"}
        if not ns or len(ns)!=len(beats) or len(ns)!=len(holds) or any(n%12 not in spell for n in ns):return None
        notes=[];events=[];cursor=0
        total=round(max(a+d for a,d in zip(beats,holds))*480);bar=meter[0]*1920//meter[1]
        for n,a,d in zip(ns,beats,holds):
            at=round(a*480);dt=round(d*480)
            if at<cursor:return None
            if at>cursor:events.append({"at":cursor,"ticks":at-cursor,"heads":[],"notation":"","tie":False})
            pos=(n//12)*7+"CDEFGAB".index(spell[n%12])-37
            events.append({"at":at,"ticks":dt,"heads":[{"position":pos,"sign":""}],"notation":"","tie":False})
            notes.append({"pitch":n,"at":at,"duration":dt,"part":"solo"});cursor=at+dt
        bars=[]
        for start in range(0,total,bar):
            es=[e for e in events if start<=e["at"]<start+bar]
            if any(e["at"]+e["ticks"]>start+bar for e in es):return None
            bars.append({"events":es,"ticks":min(bar,total-start)})
        return {"ref":ref,"notes":notes,"totalTicks":total,"pulseTicks":480,"meter":list(meter),"barTicks":bar,"countIn":count,"bpm":tempo,"unmetered":unmetered,"staves":[{"part":"solo","clef":"treble","key":"","keySigns":{},"bars":bars}]}
    def scores(fs,bpm=60,control=False,attack=False):
        if not fs or any(f is None for f in fs):return None
        return {"kind":"score","frames":fs,"control":control,"bpm":bpm,"attackOnly":attack,"scope":"Нотная запись и MIDI. "+("Проверяются высоты и моменты атак; длительности не входят в условия." if attack else "Отдельные показатели высоты, атаки, удержания и пауз.")+" Без независимого зачёта."}
    def cards(items,minimum=None,control=False,required=None):
        return {"kind":"cards","cards":items,"minimum":minimum or len(items),"required":required or [],"toneMinimum":0,"control":control,"scope":"Учебные MIDI-карточки. Проверяется высота и последовательность, а не работа пальцев."}
    def note(n):
        return {"notes":[n],"prompt":"Прочитай запись и сыграй.","chord":False,"classes":False,"clef":"treble","component":str(n)}
    def adapt(t):
        p=t.get("payload") or {};tid=t["id"];mode=t["mode"];control="control" in mode or "candidate" in mode
        if tid=="006.03-T02":
            return scores([frame(tid+"-"+str(i),s["notes"],list(range(len(s["notes"]))),[1]*len(s["notes"]),s["bpm"],unmetered=True) for i,s in enumerate(p["series"])],attack=True)
        if tid=="006.04-T02":
            return scores([frame(tid+"-"+str(i),[60]*len(a),a,[1]*len(a) if i==0 else [2]*len(a),60,unmetered=True) for i,a in enumerate(p["attackBeats"])],attack=True)
        if tid=="006.05-T01":
            return scores([frame(tid+"-"+str(i)+"-"+str(b),ns,p["attackBeats"],[1]*len(ns),b,unmetered=True) for b in p["bpm"] for i,ns in enumerate(p["sequences"])],attack=True)
        if tid in ("012.01-T03","015.01-T03","016.01-T02"):
            bs=p.get("bpm",50);bs=bs if isinstance(bs,list) else [bs]
            return scores([frame(tid+"-"+str(b),p["notes"],p["attackBeats"],[p.get("holdBeats",1)]*len(p["notes"]),b,tuple(p.get("meter",[4,4])),p.get("countIn",4)) for b in bs],attack=tid!="016.01-T02")
        if tid=="009.07-T03":return scores([frame(tid,[60],[0],[4],50,unmetered=True)],50,True)
        if tid=="016.05-T02":return scores([frame(tid,[60]*3,[0,.5,1],[.5,.5,1],50,(2,4),2)],50)
        if tid in ("011A.05-T01","011B.05-T01","008.06-T01"):
            pool=p.get("allowedNotes",p.get("coverage"));count=p.get("count",p.get("total"))
            ns=pool+[pool[i%len(pool)] for i in range(count-len(pool))]
            return cards([note(n) for n in ns],p["minCorrect"],True,[str(n) for n in pool])
        if tid=="011B.03-T01":return cards([note(s["notes"][i%len(s["notes"])]) for s in p["sets"] for i in range(s["count"])])
        if tid in ("042.02-T02","043.03-T01"):
            return cards([dict(notes=[n],prompt="Найди "+name+". Обрати внимание: здесь используется белая клавиша.",chord=False,classes=False) for name,n in p["cards"]])
        if tid in ("095A.1-T01","095A.2-T01","095A.3-T01","099A.2-T01"):
            names={0:"C",2:"D",3:"Eb",4:"E",5:"F",6:"F#",7:"G",8:"G#",9:"A",11:"B"}
            cs=[]
            for ns in p["sets"]:
                if any(n%12 not in names for n in ns):return None
                hs=[{"position":(n//12)*7+"CDEFGAB".index(names[n%12][0])-37,"sign":names[n%12][1:]} for n in ns]
                cs.append(dict(notes=ns,prompt="Прочитай вертикальную фигуру и сыграй звуки вместе.",chord=True,classes=False,staffHeads=hs))
            return cards(cs)
        if tid in ("090.1-T02","108A.2-T02","120B.4-T02"):
            progs=p.get("variants") or [p.get("progression",p.get("symbols",[]))]
            if not all(syms and all(chord(s) for s in syms) for syms in progs):return None
            return dict(cards([dict(notes=chord(s),prompt="Сыграй аккорд "+s+"; отпусти все клавиши.",chord=True,classes=True) for syms in progs for s in syms],control=control),ordered=True)
        checks={
          "014.01-T02":["На «раз» коснись коленей, на «два» хлопни.","Повтори несколько раз, не меняя темп."],
          "015.01-T02":["На «раз» коснись коленей, на «два» и «три» хлопни.","Повтори четыре группы."],
          "016.01-T01":["Под метроном 50 BPM произнеси «раз-и, два-и».","Проверь, что «и» находится ровно посередине."],
          "012.01-T02":["Хлопни на первой доле.","На второй, третьей и четвёртой коснись колена."],
          "011B.02-T02":["Перенеси руку к верхним нотам без растяжения.","Проверь, что запястье и плечо расслаблены."],
          "011B.05-T03":["Повтори перенос руки в спокойном темпе.","Отметь, сохраняется ли комфорт."],
          "071.1-T01":["Положи руку на клавиши свободно, без зажатого запястья.","Подними один палец, не удерживая остальные силой."],
          "070.4-T02":["Проверь комфорт, отсутствие напряжения и понятность педали.","Отметь, что ещё требует практики."]
        }
        if tid in checks:return {"kind":"checklist","items":checks[tid],"control":False,"scope":"Самостоятельное наблюдение. Отмеченное действие не подтверждает MIDI-навык."}
        if tid=="006.01-T01":
            a=aud(p["scoreRefs"][0]);return listen([("Без щелчков",a),("С пульсом",a+pulse(8))],"Мелодия не ускоряется; щелчки дают равномерную опору.")
        if tid=="009.03-T01":return listen([("Две четверти",aud(p["scoreRefs"][0])),("Одна половинная",[event(60,0,1980)])],"Два способа занять одинаковое время.",[q("Сколько атак у второй записи?",1,2,4)])
        if tid in ("006.04-T01","016.02-T02"):
            aa=p.get("attackBeats") or [[0,1],[0,.5,1,1.5]];count=4 if tid.startswith("006.") else 2
            items=[]
            for i,a in enumerate(aa):
                ev=pulse(count)
                for j,b in enumerate(a):
                    end=a[j+1] if j+1<len(a) else count
                    ev.append(event(60,round(b*1000),round((end-b)*1000)-20))
                items.append(("Пример "+str(i+1),ev))
            return listen(items,"Сравни пульс и число звуков.",[q("Темп щелчков одинаковый?","Да","Нет"),q("Число атак одинаковое?","Нет","Да")])
        if tid in ("018B.01-T01","019A.01-T01"):return listen([("Пример "+str(i+1),aud(r,p.get("bpm",60))) for i,r in enumerate(p["scoreRefs"])],"Сравни длительности и количество отдельных нажатий.")
        if tid=="011A.03-T02":return listen([("Пример 1",seq(p["items"][0])),("Пример 2",seq(p["items"][1]))],"Сравни движение по соседним нотам и скачки.",[q("В каком примере есть скачки?","Во втором","В первом")])
        if tid=="012.01-T01":return listen([("Четыре доли",[event(84,i*800,70,[90,42,65,42][i%4]) for i in range(12)])],"Первая доля сильная, третья слабее первой, вторая и четвёртая слабые.")
        if tid=="034.02-T01":return listen([("Вместе",[event(48,0,900),event(64,0,900)]),("С задержкой",[event(48,0,900),event(64,500,900)])],"Слышна разница между общим и раздельным началом.")
        if tid=="007.05-T02":return aural([midi(seq(ns),ns,"Повтори контур с указанной первой клавиши.",ns[0]) for ns in [[60,62,64],[64,62,60]]])
        if tid in ("045A.01-T01","045A.02-T01","045A.03-T01","048.01-T02","048.03-T01","052A.03-T01","055B.01-T02","056A.01-T01","073B.3-T01","081.3-T01","082.2-T01"):
            ns=p.get("sequences") or ([p["sequence"]] if p.get("sequence") else p.get("sets"))
            evs=[seq(a,sim=bool(p.get("sets"))) for a in ns] if ns else [aud(r) for r in p.get("scoreRefs",[])]
            bg=p.get("backgroundNotes") or [p.get("backgroundNote")]*len(evs)
            if len(bg)!=len(evs):return None
            evs=[e+[event(b,0,duration(e),40)] if type(b) is int and e else e for e,b in zip(evs,bg)]
            questions={
              "045A.03-T01":[q("Во втором варианте третья ступень…","Понижена на полутон","Повышена","Не меняется")],
              "052A.03-T01":[q("Какой интервал шире?","Второй","Первый","Одинаковые")],
              "081.3-T01":[q("Какие рисунки имеют одинаковые расстояния?","1 и 2","1 и 3","2 и 3")],
              "082.2-T01":[q("Какой из первых двух рисунков содержит скачок?","Второй","Первый")],
              "073B.3-T01":[q("Какой из первых двух примеров соответствует Соль мажору?","Первый","Второй"),q("Какой из третьего и четвёртого соответствует Фа мажору?","Третий","Четвёртый")]
            }.get(tid,[])
            return listen([("Пример "+str(i+1),e) for i,e in enumerate(evs)],"Сравни интервалы, опору и характер окончания.",questions)
        if tid in ("045A.01-T02","045A.02-T02"):
            refs=p["scoreRefs"];targets=p.get("answers",p.get("expectedAnswer"));bg=p.get("backgroundNotes",[p.get("backgroundNote")])
            if not len(refs)==len(targets)==len(bg):return None
            cs=[]
            for r,n,b in zip(refs,targets,bg):
                ev=aud(r);cs.append(midi(ev+[event(b,0,duration(ev),40)],[n],"Закончи фразу на указанной тонике.",n))
            return aural(cs)
        if tid in ("061A.1-T01","061A.2-T01","061B.3-T01","061B.3-T02","062.1-T01","064.1-T01","065.1-T01","116.1-T01"):
            refs=p.get("scoreRefs",[])
            if tid in ("061B.3-T01","061B.3-T02"):
                refs=["061B.3-N001","061B.3-N002"]
                evs=[aud(refs[0],velocity=a)+aud(refs[1],velocity=b) for a,b in [(72,43),(45,90)]]
                return listen([("A",evs[0]),("B",evs[1])],"Сравни мелодию и бас.",[q("Где бас намеренно тише мелодии?","A","B")])
            r=refs[0]
            if tid=="061A.1-T01":evs=[aud(r,velocity=v) for v in p["velocity"]]
            elif tid=="061A.2-T01":evs=[aud(r,velocity=[42,42,42,83,83,83])]
            elif tid=="064.1-T01":evs=[aud(r,ratio=v) for v in p["holdRatios"]]
            elif tid=="116.1-T01":evs=[aud(r,velocity=50),aud(r,velocity=85)]
            else:evs=[aud(r,velocity=vs) for vs in p["velocityCurves"]]
            return listen([("Пример "+str(i+1),e) for i,e in enumerate(evs)],"Сравни динамику или удержание при неизменных высотах и темпе. Громкость зависит от аудиосистемы.")
        if tid in ("061A.4-T03","061B.4-T03","062.4-T03","065.4-T02"):
            count=p.get("count",4);cs=[]
            for i in range(count):
                n=[60,62,64,65,67][i%5]
                if tid=="062.4-T03":
                    vs=[40,55,70,85] if i%2==0 else [85,70,55,40]
                    cs.append(choice([event(n,j*600,540,v) for j,v in enumerate(vs)],["Громче","Тише"],"Громче" if i%2==0 else "Тише","Куда меняется динамика?"))
                elif tid=="065.4-T02":
                    idx=i%4;ev=[event(n,j*600,450,90 if j==idx else 42) for j in range(4)]
                    cs.append(choice(ev,["1","2","3","4"],str(idx+1),"На каком звуке акцент?"))
                elif tid=="061B.4-T03":
                    a,b=(40,85) if i%2==0 else (85,40)
                    ev=[event(60,j*500,450,a) for j in range(4)]+[event(48,0,1980,b)]
                    cs.append(choice(ev,["Мелодия","Бас"],"Бас" if b>a else "Мелодия","Какая партия выделяется?"))
                else:
                    a,b=(40,85) if i%2==0 else (85,40)
                    cs.append(choice([event(n,0,600,a),event(n,950,600,b)],["Первый","Второй"],"Второй" if b>a else "Первый","Какой звук громче?"))
            return aural(cs,p.get("minCorrect",count),control)
        if tid=="084A.3-T02":
            return aural([midi(seq(ns),ns,"Повтори мелодический интервал.",ns[0]) for ns in p["sequences"]]+[midi(seq(ns,True),ns,"Повтори гармонический интервал одновременно.",ns[0],True) for ns in p["sets"]])
        if tid=="084B.4-T03":
            labels={"m3":"Малая терция","M3":"Большая терция","P4":"Чистая кварта"}
            return aural([choice(seq(x["notes"],True),list(labels.values()),labels[x["label"]],"Назови гармонический интервал.") for x in p["intervals"]])
        if tid=="087A.4-T02":
            return aural([choice(progression(syms),["На тонике","Не на тонике"],"На тонике" if a else "Не на тонике","Тональность "+key+". Где закончилось звучание?") for syms,key,a in zip(p["progressions"],p["keys"],p["answers"])],p["minCorrect"],True)
        if tid in ("087A.1-T01","087A.3-T02"):return listen([("Пример "+str(i+1),aud(r)) for i,r in enumerate(p["scoreRefs"])],"Слушай переход от напряжения к тонике.")
        if tid=="090.3-T03":
            ev=[event(n,i*1200,1150) for i,ns in enumerate(p["sets"]) for n in ns]
            return listen([("Оборот в Фа мажоре",ev)],"Сравни функции трезвучий.",[q("Тоника Фа мажора?","F","C","Bb"),q("Доминанта Фа мажора?","C","F","Bb")])
        if tid=="105A.1-T01":return listen([("Трезвучия",progression(p["harmony"],2400)),("Септаккорды",progression(p["alternate"],2400))],"Сравни одну и ту же 12-тактовую форму с разными аккордами.",[q("На каком такте заканчивается первая группа C?",4,3,5)])
        if tid in ("101.1-T01","103A.1-T01","106.1-T01","107.2-T01","114.1-T01","117.1-T01"):
            evs=[aud(r,p.get("bpm",60)) for r in p["scoreRefs"]]
            questions={"101.1-T01":[q("Что изменилось между тактами?","Ритм","Высоты","Тембр")],"103A.1-T01":[q("Где финальная нота длится три доли?","B","A")],"106.1-T01":[q("Какой такт изменён?",2,1,3)],"107.2-T01":[q("Где больше атак?","A","B")],"114.1-T01":[q("Что изменено в B?","Ритм","Высота","Число атак"),q("Что изменено в C?","Высота","Ритм","Число атак"),q("Что изменено в D?","Пропущена повторная атака","Изменена высота","Изменён тембр")]}.get(tid,[])
            if tid=="117.1-T01":
                ev=evs[0];skip=round(p["skipTick"]*1000/480);resume=round(p["resumeTick"]*1000/480)
                evs=[[dict(e,atMs=e["atMs"]+(2000 if e["atMs"]>=skip else 0)) for e in ev],[e for e in ev if not skip<=e["atMs"]<resume]]
                questions=[q("В каком варианте пульс сохраняется?","B","A")]
            return listen([(chr(65+i),e) for i,e in enumerate(evs)],"Сравни примеры, затем ответь.",questions)
        return None
    return adapt
