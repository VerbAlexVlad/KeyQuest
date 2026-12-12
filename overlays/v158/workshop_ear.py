"""Audible activities: no display of target pitches before response."""
import math
def make_ear(data,load):
    bank={s["id"]:s for s in load(data/"NOTE_BANK.json")["bank"]}
    p9=load(data/"WORLD9_EAR_DICTATION_PROFILES.json")
    profiles={s["id"]:s for s in p9["scoreProfiles"]}
    labels={1:"Полутон",2:"Целый тон",3:"Малая терция",4:"Большая терция",5:"Чистая кварта",7:"Чистая квинта",8:"Малая секста",9:"Большая секста",10:"Малая септима",11:"Большая септима",12:"Октава"}
    def seq(ns,sim=False,step=500,offset=0,vel=70):
        if not isinstance(ns,list) or not ns or not all(type(n) is int and 36<=n<=96 for n in ns):return None
        return [{"midi":n,"atMs":offset+(0 if sim else i*step),"durationMs":900 if sim else step-30,"velocity":vel} for i,n in enumerate(ns)]
    def score(ref,tempo=60):
        s=profiles.get(ref,bank.get(ref))
        if not s or s.get("issues"):return None
        if s.get("mode")=="free":
            ns=[n["midi"][0] for b in s["measures"] for n in b if len(n["midi"])==1]
            return seq(ns)
        pulse=s.get("pulseTicks",720 if s.get("meter")==[6,8] else 480)
        events=[]
        for a in s.get("attacks",[]):
            ms=lambda v:round(v*60000/(pulse*tempo))
            for n in a.get("midi",[]):
                if type(n) is not int or not 36<=n<=96:return None
                events.append({"midi":n,"atMs":ms(a["at"]),"durationMs":max(1,ms(a["at"]+a["duration"])-ms(a["at"])-15),"velocity":70})
        return events if events and all(e["atMs"]<=60000 and e["durationMs"]<=10000 for e in events) else None
    def rhythm(pattern,bpm=60,n=60):
        cursor=0;ev=[];unit=60000/bpm
        durations={"w":4,"h":2,"q":1,"e":.5,"s":.25,"dq":1.5,"de":.75,"t":1/3}
        for v in pattern:
            rest=isinstance(v,str) and v.startswith("R")
            d=durations.get(v[1:] if rest else v) if isinstance(v,str) else v
            if type(d) not in (int,float) or not 0<d<=4:return None
            if not rest:ev.append({"midi":n,"atMs":round(cursor*unit),"durationMs":max(1,round(d*unit)-20),"velocity":70})
            cursor+=d
        offset=round(2*unit)
        clicks=[{"midi":84,"atMs":round(i*unit),"durationMs":70,"velocity":45} for i in range(2+math.ceil(cursor))]
        return clicks+[dict(e,atMs=e["atMs"]+offset) for e in ev],round((cursor+2)*unit)
    def choice(ev,opts,right,prompt,tail=0,component=""):
        if not ev or right not in opts or len(opts)!=len(set(opts)):return None
        return {"events":ev,"choices":opts,"correct":opts.index(right),"prompt":prompt,"tail":tail,"component":component}
    def midi(ev,notes,prompt,first=True,chord=False,silence=0,limit=2):
        if not ev or not notes:return None
        return {"events":ev,"notes":notes,"prompt":prompt,"first":notes[0] if first else None,"chord":chord,"silence":silence,"limit":limit}
    def make(t):
        p=t.get("payload") or {};tid=t["id"];mode=t["mode"]
        cards=[];minimum=p.get("minCorrect");control="control" in mode or "candidate" in mode
        def add(c):
            if c is not None:cards.append(c)
        # Explicit comparison of metrical accents, not tempo guesses from unequal excerpts.
        if tid in ("014.01-T01","015.01-T01","014.03-T02","015.04-T01","015.05-T03","022.05-T01"):
            groups=p.get("contrastGroups") or [m[0] for m in p.get("meters",[])] or ([2,3,4] if tid=="022.05-T01" else [2,3])
            count=p.get("total",len(groups)*2)
            opts=[str(g)+" доли в группе" for g in groups]
            for i in range(count):
                g=groups[i%len(groups)]
                ev=[{"midi":60,"atMs":j*700,"durationMs":180,"velocity":90 if j%g==0 else 42} for j in range(g*3)]
                add(choice(ev,opts,str(g)+" доли в группе","Послушай акценты. Сколько долей в повторяющейся группе?",component=str(g)))
        elif tid in ("006.02-T01","006.05-T02"):
            for tempo in (50,80):
                ev=[{"midi":60,"atMs":round(i*60000/tempo),"durationMs":110,"velocity":65} for i in range(8)]
                add(choice(ev,["Медленнее","Быстрее"],"Медленнее" if tempo==50 else "Быстрее","Сравни с другим примером. Какой темп здесь?"))
            # Absolute 'fast' is ambiguous: concatenate both tempos, ask relative comparison.
            a,b=cards;cards=[]
            for first,second,answer in ((a,b,"Второй"),(b,a,"Первый")):
                end=max(e["atMs"]+e["durationMs"] for e in first["events"])
                add(choice(first["events"]+[dict(e,atMs=e["atMs"]+end+1000) for e in second["events"]],["Первый","Второй"],answer,"Какой из двух примеров быстрее?"))
        elif tid in ("012.04-T01","012.05-T03","016.05-T01","016.06-T03","018B.04-T03","020.05-T02","009.05-T03"):
            patterns=p.get("patterns") or ([[2,1,1],[1,2,1],[1,1,2]] if tid in ("012.05-T03","009.05-T03") else [[.5,.5,1],[1,.5,.5],[.5,.5,.5,.5]])
            def desc(a):
                names={.25:"шестнадцатая",.5:"восьмая",.75:"восьмая с точкой",1:"четверть",1.5:"четверть с точкой",2:"половинная",4:"целая","q":"четверть","e":"восьмая","Rq":"четвертная пауза","Re":"восьмая пауза"}
                return " + ".join(names.get(v,str(v)) for v in a)
            opts=list(dict.fromkeys(desc(a) for a in patterns))
            if len(opts)<2:return None
            for i in range(p.get("total",len(patterns))):
                a=patterns[i%len(patterns)];out=rhythm(a)
                if out:
                    ev,total=out;tail=max(0,total-max(e["atMs"]+e["durationMs"] for e in ev))
                    add(choice(ev,opts,desc(a),"Какой ритм прозвучал?",tail))
        elif tid=="017.01-T01":
            for a in p["patterns"]:
                ev,total=rhythm(a)
                add(choice(ev,["На «раз»","На «и»"],"На «и»" if a[0]=="Re" else "На «раз»","На какой половине доли звучит нота?",max(0,total-max(e["atMs"]+e["durationMs"] for e in ev))))
        elif tid=="007.03-T03":
            for ns,a in [([60,62,64],"Вверх"),([67,65,62],"Вниз"),([64,64,64],"На месте")]:add(choice(seq(ns),["Вверх","Вниз","На месте"],a,"Куда движется мелодия?"))
        elif tid in ("041B.03-T02","052A.03-T02","052B.03-T01","053.04-T02","055B.04-T01"):
            if tid=="055B.04-T01":
                roots=[60,62,65,67,69]
                for i in range(p["count"]):
                    n=roots[i//2%len(roots)];minor=i%2==1
                    add(choice(seq([n,n+(3 if minor else 4),n+7],True),["Мажор","Минор"],"Минор" if minor else "Мажор","Как звучит трезвучие?"))
            else:
                roots=p.get("roots",[60,62,65,67]);ds=p.get("intervals",[1,2])
                count=p.get("count",4);opts=[labels[d] for d in ds]
                for i in range(count):
                    n=roots[(i//len(ds))%len(roots)];d=ds[i%len(ds)]
                    sim=tid=="052B.03-T01" and i//2%2==1
                    add(choice(seq([n,n+d],sim),opts,labels[d],"Какой интервал прозвучал?",component=str(d)))
        elif tid in ("085.4-T01","086B.4-T01"):
            if "intervals" in p:
                ds=[abs(c["notes"][1]-c["notes"][0]) for c in p["intervals"]];opts=list(dict.fromkeys(labels[d] for d in ds))
                for c,d in zip(p["intervals"],ds):add(choice(seq(c["notes"],c["style"]=="simultaneous"),opts,labels[d],"Какой интервал прозвучал?",component=str(d)))
            else:
                for r,tonic,answer in zip(p["scoreRefs"],p["tonics"],p["labels"]):
                    ev=score(r);intro=seq([tonic]);opts=["Мажор","Минор"]
                    if not ev:return None
                    add(choice(intro+[dict(e,atMs=e["atMs"]+1300) for e in ev],opts,"Мажор" if answer=="major" else "Минор","Первый звук задаёт тонику. Какой лад слышен?",component=answer))
        elif tid in ("061A.1-T02","081.1-T02","065.1-T02","062.1-T02","063.1-T02","076.1-T02"):
            if tid=="061A.1-T02":
                for n,a,b in [(60,42,90),(64,90,42),(67,38,78),(62,80,40)]:
                    ev=seq([n],vel=a)+seq([n],offset=1100,vel=b)
                    add(choice(ev,["Первый","Второй"],"Первый" if a>b else "Второй","Какой звук громче?"))
            elif tid=="081.1-T02":
                ev=seq([60],vel=80)+seq([67],offset=1100,vel=45)
                add(choice(ev,["Первый","Второй"],"Второй","Какой звук выше, независимо от громкости?"))
            elif tid=="065.1-T02":
                ev=seq([60,62,64,65]);ev[2]["velocity"]=100
                add(choice(ev,["Первый","Второй","Третий","Четвёртый"],"Третий","Какой звук выделен акцентом?"))
            elif tid=="062.1-T02":
                for vs in ([35,50,68,85],[85,68,50,35]):
                    ev=seq([60,62,64,65]); 
                    for e,v in zip(ev,vs):e["velocity"]=v
                    add(choice(ev,["Громче","Тише"],"Громче" if vs[0]<vs[-1] else "Тише","Куда изменяется динамика?"))
            elif tid=="063.1-T02":
                for mode0 in ("Связно","С промежутками","Одновременно"):
                    ev=seq([60,62,64],mode0=="Одновременно")
                    if mode0=="Связно":
                        for e in ev:e["durationMs"]=510
                    elif mode0=="С промежутками":
                        for e in ev:e["durationMs"]=200
                    add(choice(ev,["Связно","С промежутками","Одновременно"],mode0,"Как звучат ноты?"))
            else:
                for sim in (True,False):add(choice(seq([60,64,67],sim),["Вместе","По очереди"],"Вместе" if sim else "По очереди","Как начались звуки?"))
        elif tid=="086B.2-T01":
            for ns,a in zip(p["sequences"],p["answers"]):
                opts=["Мажор","Минор","Недостаточно данных"]
                add(choice(seq(ns),opts,{"major":"Мажор","minor":"Минор","insufficient_context":"Недостаточно данных"}[a],"Какой лад можно определить?"))
        elif tid in ("045A.04-T01","056A.04-T01"):
            for ns,bg,target in zip(p["prompts"],p["backgroundNotes"],p["answers"]):
                ev=seq(ns)
                if not ev:return None
                ev=ev+[{"midi":bg,"atMs":0,"durationMs":len(ns)*500,"velocity":45}]
                add(midi(ev,[target],"Послушай фразу с опорным басом и сыграй учебное разрешение.",False))
        elif mode in ("chord_echo","chord_echo_control") and p.get("sets"):
            for ns in p["sets"]:add(midi(seq(ns,True),ns,"Повтори услышанный аккорд одновременно.",bool(p.get("firstNoteGiven")),True))
            if tid=="087A.4-T03":minimum=len(cards) # separate groups, both exact; not a single combined score
        elif tid in ("020.05-T01","010.06-T03","083.3-T01","090.2-T01","120B.3-T01","081.3-T02"):
            if tid=="081.3-T02":
                add(midi(seq(p["source"]),p["answer"],"Повтори рисунок от указанной новой начальной ноты."))
            elif p.get("sequences"):
                for ns in p["sequences"]:add(midi(seq(ns),ns,"Повтори мелодию на MIDI.",True))
            else:
                for i,r in enumerate(p.get("scoreRefs",[])):
                    ev=score(r,p.get("bpm",60));s=profiles.get(r,bank.get(r,{}))
                    if not ev:return None
                    ns=[a["midi"][0] for a in s.get("attacks",[]) if len(a.get("midi",[]))==1]
                    if len(ns)!=len(s.get("attacks",[])):return None
                    item=midi(ev,ns,"Повтори услышанную мелодию.",True,False,p.get("silenceMs",0),p.get("maxFullPlays",2))
                    if item and tid=="120B.3-T01":item["ref"]=r
                    add(item)
        else:return None
        if not cards:return None
        if type(minimum) is not int or not 1<=minimum<=len(cards):minimum=len(cards)
        out={"kind":"aural","cards":cards,"minimum":minimum,"minByClass":p.get("minByClass",0),"requiredComponents":[str(x) for x in p.get("coverage",[])] if tid=="022.05-T01" else [],"control":control,"chooseOne":bool(p.get("chooseOne")),"scope":"Слуховой пример с закрытым ответом. Фиксированный учебный банк, без независимого зачёта; акустическая громкость не калибрована."}
        if tid=="120B.3-T01":out["variantSaveKey"]="final_ear_variant"
        return out
    return make
