"""Source-backed reading, accompaniment listening and intentional recovery.
All results are local practice, not independent certification.
"""
import copy

def make_advanced(bank,source):
    def q(prompt,right,*wrong):
        return dict(prompt=prompt,choices=[str(right),*(str(x) for x in wrong)],correct=0)
    def frame(ref,meter=(4,4)):
        return source(ref,{"meter":list(meter)},True)
    def score(fs,bpm=50,control=False,**kw):
        if not fs or any(f is None for f in fs):return None
        return dict(kind="score",frames=fs,bpm=bpm,control=control,scope="Учебная нотная практика с MIDI-диагностикой. Не независимый зачёт.",**kw)
    def read(ref,qs,meter=(4,4)):
        f=frame(ref,meter)
        if not f:return None
        f["questions"]=qs
        return dict(kind="reading",frames=[f],control=False,scope="Прочитай нотную запись и ответь. Сначала самостоятельно, без подсказки.")
    def ev(n,a,d,v=70):
        return dict(midi=n,atMs=round(a),durationMs=max(1,round(d)),velocity=v)
    def aud(ref,shift=0):
        s=bank.get(ref)
        if not s or s.get("issues") or s.get("mode")!="timed":return []
        return [ev(n,(a["at"]+shift)*1000/480,a["duration"]*980/480) for a in s.get("attacks",[]) for n in a["midi"]]
    def listen(items,scope,qs=()):
        if not items or not all(es and all(0<=e["atMs"]<=60000 and 0<e["durationMs"]<=10000 and 0<=e["midi"]<=127 for e in es) for _,es in items):return None
        return dict(kind="listen",tracks=[dict(title=n,events=es) for n,es in items],questions=list(qs),scope=scope,control=False)
    roots={"C":48,"F":41,"G":43,"D":50,"Bb":46,"A":45,"E":40}
    def harmony(symbols,barMs=4000):
        out=[]
        for i,s in enumerate(symbols):
            r=roots.get(s.rstrip("m"))
            if r is None:return []
            out.extend(ev(n,i*barMs,barMs-60,42) for n in (r,r+(3 if s.endswith("m") else 4),r+7))
        return out
    def with_harmony(ref,symbols):
        a=aud(ref)
        s=bank.get(ref,{})
        if not a or s.get("totalTicks")!=1920*len(symbols):return []
        h=harmony(symbols)
        return a+h if h else []
    def recovery(ref,tick):
        f=frame(ref)
        if not f or not any(n["at"]==tick for n in f["notes"]):return None
        g=copy.deepcopy(f);g["ref"]+="-intentional-skip"
        g["notes"]=[n for n in g["notes"] if n["at"]!=tick]
        if not g["notes"]:return None
        g["instruction"]="Намеренно пропусти атаку на доле "+str(tick//480+1)+" от начала. Не останавливайся: продолжи в исходном пульсе. Отчёт относится только к оставшимся нотам."
        return g
    def adapt(t):
        tid=t["id"];p=t.get("payload") or {};refs=p.get("scoreRefs",[])
        if tid=="009.06-T01":
            f=frame("009.06-N001")
            if not f:return None
            f["unmetered"]=True;f["instruction"]="Послушай две четверти и половинную. Считай равномерно: 1, 2, 3, 4; последний звук занимает два счёта."
            return score([f],50,demoOnly=True)
        if tid=="010.02-T02":
            return read("010.02-N001",[q("Сколько четвертных долей занимает последний звук?","4","2","1"),q("Каковы длительности трёх нот первого такта?","1, 1, 2","2, 1, 1","1, 2, 1")])
        if tid=="013.01-T01":
            a=aud("013.01-N001")
            if not a:return None
            return listen([("Ноты и пульс",a+[ev(84,i*1000,60,45) for i in range(4)])],"Слышны четыре равномерных щелчка и три ноты. Определи место тишины.",[q("На какой доле нет ноты мелодии?","2","1","3","4")])
        if tid=="020.01-T01":
            return read("020.01-N001",[q("Какой размер?","4/4","3/4","2/4"),q("Какая первая нота?","Соль","До","Ми"),q("Какие две восьмые идут подряд?","Фа и Ми","Соль и Фа","Ре и До")])
        if tid=="048.04-T01":
            f=frame("048.04-N001")
            if not f or f["totalTicks"]!=7680:return None
            f["background"]=[dict(pitch=57,at=i*1920,duration=1920,part="LH") for i in range(4)]
            f["instruction"]="Играй мелодию правой рукой. Низкое Ля звучит в приложении и не засчитывается как твоя игра."
            return score([f],50)
        if tid=="064.2-T02":
            return read("064.2-N001",[q("В каком такте точка увеличивает длительность первой ноты?","В первом","Во втором"),q("На какой доле звучит Ре второго такта?","На второй","На первой","На третьей")])
        if tid=="068B.2-T01":
            opts=["Новый аккорд","Поднять педаль","Снова нажать педаль","Отпустить клавиши"]
            return dict(kind="builder",frames=[dict(prompt="Собери порядок смены запаздывающей педали. Старый аккорд удерживается педалью до взятия нового.",options=[dict(value=x,label=x) for x in opts[::-1]],target=opts)],control=False,scope="Мысленная последовательность движений. Физическое использование педали здесь не оценивается.")
        if tid=="079B.1-T01":
            a=aud("079B.1-N001")
            if not a:return None
            return listen([("Шесть восьмых",a+[ev(84,0,65,75),ev(84,1500,65,60)])],"Шесть равных восьмых, две крупные доли. Считай РАЗ-два-три, ЧЕТЫРЕ-пять-шесть.",[q("Сколько крупных долей?","2","3","6")])
        if tid=="092.1-T01":
            seqs=[[60,62,64],[60,64,67],[60,60,60]]
            return listen([("Пример "+str(i+1),[ev(n,j*600,540) for j,n in enumerate(ns)]) for i,ns in enumerate(seqs)],"Сравни поступенное движение, скачки на терции и повтор звука.",[q("В каком примере движение по соседним ступеням?","1","2","3"),q("В каком примере повторяется один звук?","3","1","2")])
        if tid=="093.2-T01":
            a=aud("093.2-N001")
            if not a:return None
            pulse=[ev(84,i*1000,60,45) for i in range(12)]
            skipped=[e for e in a if e["atMs"]!=2000]
            delayed=[dict(e,atMs=e["atMs"]+2000) if e["atMs"]>=2000 else e for e in a]
            return listen([("A",delayed+pulse),("B",skipped+pulse)],"Сравни остановку с продолжением после ошибки.",[q("Где исполнитель пропустил ноту, но не потерял пульс?","B","A")])
        if tid=="093.2-T02":
            return score([recovery("093.2-N001",960)],45)
        if tid=="093.3-T01":
            f=frame("093.3-N001")
            if not f:return None
            g=copy.deepcopy(f);g["ref"]+="-landmarks";g["notes"]=[n for n in g["notes"] if n["at"]%1920==0]
            if len(g["notes"])!=4:return None
            g["instruction"]="Сыграй только первые ноты четырёх тактов, выдерживая паузы между ними."
            g["notes"]=[dict(n,duration=480) for n in g["notes"]]
            f["instruction"]="Теперь сыграй весь отрывок без остановок."
            return score([g,f],45)
        if tid=="094.3-T01":
            a=aud("094.3-N001");b=aud("094.3-N002")
            if not a or not b:return None
            return listen([("A",a+[ev(84,i*1000,60,60) for i in range(3)]),("B",b+[ev(84,i*1500,60,60) for i in range(2)])],"Скорость восьмых одинакова; меняется группировка.",[q("В каком примере три четвертные доли?","A","B"),q("В каком примере две группы по три восьмых?","B","A")])
        if tid=="102.1-T01":
            a=with_harmony("102.1-N001",["C","G","C","C"])
            return listen([("Мелодия и аккорды",a)],"Слушай фразу-вопрос и её ответ в контексте гармонии.")
        if tid=="102.2-T01":
            return listen([("A",with_harmony("102.2-N001",["C","C"])),("B",with_harmony("102.2-N002",["C","C"]))],"Сравни два варианта мелодии над одинаковой гармонией.")
        if tid=="103B.3-T02":
            a=frame("103B.3-N001",(3,4));b=frame("103B.3-N002",(3,4))
            if not a or not b:return None
            b["staves"]=a["staves"];b["instruction"]="Продолжи последовательность: сыграй только следующий такт из трёх четвертей, начав с Ми первой октавы. Продолжи движение по ступеням вниз."
            return score([b],50,True)
        if tid=="103B.4-T01":
            a=frame("103B.4-N001");b=frame("103B.4-N002");c=frame("103B.4-N003")
            if not a or not b or not c:return None
            b["staves"]=copy.deepcopy(a["staves"]);c["staves"]=copy.deepcopy(a["staves"])
            b["instruction"]="Перенеси рисунок с Фа на Соль по белым клавишам, сохраняя длительности."
            c["instruction"]="Перенеси тот же рисунок на Ми, сохраняя точные интервалы в полутонах и длительности."
            return score([b,c],50,True)
        if tid=="105B.2-T01":
            return listen([("A",with_harmony("105B.2-N001",["C","C"])),("B",with_harmony("105B.2-N002",["C","C"]))],"Сравни мелодические варианты на одинаковом гармоническом фоне.")
        if tid=="105B.3-T01":
            return listen([("A",aud("105B.3-N001")),("B",aud("105B.3-N002"))],"Сравни равные восьмые и неравные длительности в отношении 2:1.",[q("Где первая из двух восьмых длится дольше второй?","B","A")])
        if tid=="107.1-T01":
            a=aud("107.1-N001");b=aud("107.1-N002",3840);a2=aud("107.1-N001",7680)
            if not a or not b or not a2:return None
            return listen([("Три раздела",a+b+a2)],"Слушай возвращение первоначальной темы после контрастного раздела.",[q("Как называется такая форма?","ABA","ABC","AAA")])
        if tid=="108A.1-T01":
            a=with_harmony("108A.1-N001",["C","F","G","C"])
            return listen([("Мелодия и гармония",a)],"Аккорд создаёт опору, но не каждый звук мелодии обязан входить в аккорд.",[q("Входит ли Ре в трезвучие До мажор?","Нет","Да")])
        if tid=="108A.2-T01":
            maps=[["C","C"],["Am","F"],["Am","C"]]
            return listen([("Вариант "+str(i+1),with_harmony("108A.2-N001",m)) for i,m in enumerate(maps)],"Одна мелодия может звучать над разной гармонией.",[q("В каких трезвучиях содержится До?","C, F, Am","D, G, Em","G, D, Bm")])
        if tid=="112.1-T01":
            return listen([("Фразы",with_harmony("112.1-N001",["C","G","C","C"]))],"Услышь две фразы по два такта. Сравни их окончания.")
        if tid=="117.1-T02":
            return score([frame("117.1-N001"),recovery("117.1-N001",960)],45)
        if tid=="117.4-T01":
            return score([recovery("117.4-N001",960)],45,True)
        return None
    return adapt
