"""Remaining source-backed learner exercises. No invented certification."""
import copy
def make_last(data,load,bank,source,group_frame,groups):
    def f(ref,meter=(4,4),part="solo",**p):
        return source(ref,dict(meter=list(meter),**p),True,part)
    def score(fs,bpm=50,control=False,**kw):
        if not fs or any(x is None for x in fs):return None
        return dict(kind="score",frames=fs,bpm=bpm,control=control,scope="Учебная нотная и MIDI-практика. Высоты, атаки, физические удержания и паузы; независимый зачёт не выдаётся.",**kw)
    def q(prompt,right,*wrong):return dict(prompt=prompt,choices=[str(right),*(str(x) for x in wrong)],correct=0)
    def ev(n,a,d,v=70):return dict(midi=n,atMs=a,durationMs=d,velocity=v)
    def listen(ts,qs,scope):
        return dict(kind="listen",tracks=[dict(title=n,events=es) for n,es in ts],questions=qs,scope=scope,control=False)
    def sequence(ns):return [ev(n,i*600,540) for i,n in enumerate(ns)]
    def read(fs,scope):
        if any(x is None for x in fs):return None
        return dict(kind="reading",frames=fs,control=False,scope=scope)
    def plan_choices(frame,control=False,different=False):
        if not frame:return None
        count=len(frame["notes"])
        # Presets are explicit learner-selectable plans; velocity is relative to calibration, not acoustic dB.
        opts=[]
        for tempo,style,peak in ((55,"legato",2),(70,"staccato",1),(60,"legato",1),(65,"staccato",2)):
            dynamics=["p"]*4;dynamics[peak]="mf"
            e=dict(calibrate=True,dynamics=dynamics)
            if style=="legato":
                e["legato"]=[i for i in range(count-1) if frame["notes"][i]["at"]+frame["notes"][i]["duration"]==frame["notes"][i+1]["at"] and frame["notes"][i]["pitch"]!=frame["notes"][i+1]["pitch"]]
            else:e["staccato"]=[i for i,n in enumerate(frame["notes"]) if n["duration"]<=480]
            title=str(tempo)+" BPM · "+("связно" if style=="legato" else "короткие ноты отделённо")+" · p, вершина в такте "+str(peak+1)+", затем тише"
            opts.append(dict(id=str(tempo)+"-"+style+"-"+str(peak),title=title,bpm=tempo,expression=e))
        frame["expressionChoices"]=opts;frame["differentPlan"]=different
        return frame
    def together(refs,rid,meter=(4,4),student=("RH","LH"),background=()):
        return group_frame(dict(id=rid,parts={"RH":refs[0],"LH":refs[1]},studentParts=list(student),backgroundParts=list(background)),dict(meter=list(meter)),True)
    def adapt(t):
        tid=t["id"];p=t.get("payload") or {};refs=p.get("scoreRefs",[])
        if tid=="036.04-T01":
            return dict(kind="freeMidi",frames=[dict(instruction="Послушай верхнюю фразу. Ответь двумя басовыми звуками: сначала Ре, Ми или Соль малой октавы, затем До малой октавы. Выбор первого звука свободный.",allowed=p["lowerPool"]+[p["last"]],final=[p["last"]],firstAllowed=p["lowerPool"],minAttacks=2,maxAttacks=2,minDistinct=2,beats=4,bpm=50,restBeats=0,promptEvents=sequence(p["upper"]),background=[])],control=False,scope="Свободный ответ на синтезаторе. Проверяется только выбранное условие и MIDI-ввод, не художественный результат.")
        if tid=="039.01-T03":
            return listen([("A",[ev(48,0,1200),ev(67,0,1200)]),("B",[ev(55,0,1200),ev(67,0,1200)])],[q("Какая часть изменилась?","Нижняя","Верхняя","Обе")],"Один верхний звук и разные нижние. Сравни вертикальные созвучия.")
        if tid=="056A.01-T02":
            a=[60,62,64,62];b=[60,62,64,62,60]
            return listen([("A",sequence(a)+[ev(48,0,len(a)*600,45)]),("B",sequence(b)+[ev(48,0,len(b)*600,45)])],[q("Какая фраза завершилась на тонике До?","B","A")],"Открытая и завершённая фразы над опорным басом До. Это учебное условие, не оценка вкуса.")
        if tid=="057B.02-T02":
            a=f(refs[0],part="upper",clef="treble");b=f(refs[1],part="lower",clef="treble")
            if not a or not b or a["totalTicks"]!=b["totalTicks"]:return None
            a["notes"]+=b["notes"];a["staves"]+=b["staves"];a["notes"].sort(key=lambda n:(n["at"],n["pitch"]))
            a["instruction"]="Один раз нажми Соль и удерживай 12 долей. Два других звука меняй на первой доле каждого такта. Педаль выключена."
            a["requiredDurations"]=[5760]
            return score([a],50)
        if tid=="068B.1-T02":
            # Event ordering is visible; listening alone cannot determine a foot movement.
            return dict(kind="builder",frames=[dict(prompt="Вариант B: расположи действия при запаздывающей смене педали. Старый звук уже удерживается.",options=[dict(value=n,label=n) for n in ("Новый аккорд","Отпустить педаль","Снова нажать педаль")],target=["Новый аккорд","Отпустить педаль","Снова нажать педаль"])],control=False,scope="Порядок действий при смене педали, не проверка физического движения.")
        if tid=="069.3-T01":
            baseline=f(refs[0]);a=f(refs[0]);b=f(refs[0])
            if not baseline or not a or not b:return None
            baseline["ref"]+="-baseline";baseline["instruction"]="Сначала сыграй ноты и ритм без дополнительных требований."
            a["ref"]+="-plan1";b["ref"]+="-plan2"
            return score([baseline,plan_choices(a),plan_choices(b,different=True)],55)
        if tid=="069.4-T01":
            return score([plan_choices(f(r),True,different=i>0) for i,r in enumerate(refs)],55,True)
        if tid=="078B.2-T02":
            a=f("078B.1-N001");b=f("078B.2-N001")
            if not a or not b:return None
            a["questions"]=[q("Что звучит в начале второго такта?","Продолжение Соль","Новая Соль","Тишина")]
            b["questions"]=[q("Что звучит в начале второго такта?","Тишина","Продолжение Соль","Новая Соль")]
            return read([a,b],"Сравни связку через тактовую черту с восьмой паузой.")
        if tid=="078B.4-T02":
            return dict(kind="rhythmDictation",frames=[dict(total=3840,bar=1920,meter=[4,4],cells=[])],construction=True,control=False,scope="Собственная ритмическая запись. Проверяются два полных такта и настоящая связка через границу тактов.")
        if tid=="089B.1-T02":
            a=f(refs[0])
            if a:a["instruction"]="Сыграй сохранённую верную запись диктанта, сначала прочитав её. Темп 55 BPM."
            return score([a],55,writtenSource="089B.1-T01")
        if tid=="090.2-T03":
            a=f(refs[0])
            if a:a["requiredDurations"]=p["requiredDurations"];a["minAttackRatio"]=p["minAttackRatio"];a["instruction"]="Повтори ритм и высоты по слуху, не раскрывая партитуру."
            return score([a],55,True,echo=True,maxPlays=2,requiresReports=["090.2-T01","090.2-T02"])
        if tid=="091.1-T01":
            a=together(["091.2-N001","091.2-N002"],tid,(3,4))
            if a:a["instruction"]="Разбор известного примера: размер 3/4, Фа-диез, пауза верхнего голоса во втором такте. Послушай, затем сыграй медленно."
            return score([a],45)
        if tid=="103B.4-T03":
            a=f("103B.4-N002");b=f("103B.4-N003")
            if a:a["instruction"]="Перенос на Соль по ступеням."
            if b:b["instruction"]="Перенос на Ми с сохранением точных интервалов."
            return score([a,b],50,requiresReports=["103B.4-T01"])
        if tid=="108A.4-T01":
            a=f(refs[0])
            if not a:return None
            notes=bank[refs[0]]["attacks"]
            audio=[ev(n,round(x["at"]*1000/480),round(x["duration"]*1000/480)-20) for x in notes for n in x["midi"]]
            return dict(kind="builder",frames=[dict(prompt="Послушай четыре такта. Подбери аккорды, содержащие опорные звуки каждого такта, с финальным C. Это одна учебная гармонизация.",options=[dict(value=s,label=s) for s in ("C","F","G","Am")],target=p["answer"],events=audio)],control=True,scope="Гармонизация по условию: опорные звуки и финальная тоника, не оценка музыкального вкуса.")
        if tid=="108B.2-T01":
            a=f(p["externalRefs"][0],part="RH");b=f(refs[0],part="LH")
            if not a or not b:return None
            c=together([p["externalRefs"][0],refs[0]],tid+"-both")
            if not c:return None
            b["instruction"]="Сначала квинты отдельно.";a["instruction"]="Мелодия отдельно.";c["instruction"]="Соедини партии в медленном темпе."
            return score([b,a,c],45)
        if tid=="120B.3-T02":
            fs=[f(r) for r in refs]
            for a in fs:
                if a:a["minAttackRatio"]=p["timingRatio"];a["instruction"]="Повтори тот же вариант после отсчёта, включая заключительную тишину."
            return score(fs,55,True,echo=True,maxPlays=3,variantReadKey="final_ear_variant",requiresReports=["120B.3-T01"])
        return None
    return adapt
