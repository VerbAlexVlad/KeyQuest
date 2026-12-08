from pathlib import Path
import re,json,hashlib
from PIL import Image
root=Path("KeyQuest-v2.0")
core=root/"core/src/main/kotlin/ru/keyquest/core"
app=root/"app/src/main/java/ru/keyquest/app"
assets=root/"app/src/main/assets/art_v33"
manifest=json.loads(Path("batch13-preview/manifest.json").read_text(encoding="utf-8"))["files"]
source=(core/"GuidedConcert.kt").read_text(encoding="utf-8")
lengths={"e":1,"q":2,"h":4,"w":8}
pcs={"C":0,"D":2,"E":4,"F":5,"G":7,"A":9,"B":11}
def midi(n):
    assert re.fullmatch(r"[A-G]b?[45]",n),n
    return (int(n[-1])+1)*12+pcs[n[0]]-int("b" in n)
def parse(score):
    meter,body=score.split(" ",1)
    num,den=map(int,meter.split("/"))
    assert num in (2,3,4) and den==4
    bars=[]
    for bar in body.split("/"):
        events=[]
        for token in bar.split():
            pitches,dur=token.split(":")
            notes=() if pitches=="r" else tuple(midi(n) for n in pitches.split("+"))
            assert len(notes)==len(set(notes)) and all(28<=n<=103 for n in notes)
            events.append((notes,lengths[dur]))
        assert sum(d for _,d in events)==num*2
        bars.append(events)
    assert 1<=len(bars)<=2
    return bars
scores={}
for skill,block in re.findall(r'unit\(Skill\.(CON_\w+),"""\s*(.*?)\s*"""\)',source,re.S):
    rows=[line.strip().split("|") for line in block.splitlines() if line.strip()]
    assert len(rows)==4 and all(len(row)==7 for row in rows),skill
    for i,row in enumerate(rows,1):
        name=f"concert13_{skill.lower()}_{i}.jpg"
        bars=parse(row[5])
        scores[(skill,i)]=bars
        record=manifest[name]
        assert (record["skill"],record["step"],record["score"],record["caption"])==(skill,i,row[5],row[6]),name
        asset=assets/name
        assert hashlib.sha256(asset.read_bytes()).hexdigest()==record["sha256"],name
        assert asset.read_bytes()==(Path("batch13-preview")/name).read_bytes(),name
        with Image.open(asset) as im:
            assert im.size==(1080,620),name
            im.verify()
assert len(scores)==len(manifest)==40

def patch(path,old,new):
    s=path.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(path),old[:150],s.count(old))
    path.write_text(s.replace(old,new),encoding="utf-8")

(core/"ConcertStudy.kt").write_text(Path("overlays/v66/ConcertStudy.kt").read_text(encoding="utf-8"),encoding="utf-8")
patch(app/"MainActivity.kt",'''        GuidedConcert.score(s,index)?.let{diagram->
            lessonPictures(c,listOf(VisualScene(diagram.asset,diagram.caption)))''','''        GuidedConcert.score(s,index)?.let{diagram->
            val actual=ConcertStudy.scores(s,index)
            if(actual.isEmpty()){
                lessonPictures(c,listOf(VisualScene(diagram.asset,diagram.caption)))
            }else{
                add(c,text("Партитура практического этюда",18,gold,true),8)
                add(c,text("Верхний стан — правая рука, нижний — левая. Сначала разучи их отдельно.",14,muted),4)
                for((bar,staves) in actual){
                    add(c,text("Такт "+(bar+1),15,gold,true),6)
                    add(c,ScoreView(this,staves),5,280)
                }
                add(c,text("Ноты взяты из того же этюда, который используется в MIDI-зачёте. Просмотр не начисляет зачёт.",13,muted),6)
            }''')

# Compare the actual displayed notes to independently authored right-hand
# teaching examples and both parties of the production performance data.
test=root/"tests/CoreTest.kt"
s=test.read_text(encoding="utf-8")
marker="    auditReadingExamples { condition,message -> ok(condition,message) }"
assert s.count(marker)==1
s=s.replace(marker,marker+"\n    auditConcertExamples { condition,message -> ok(condition,message) }")
cases=[]
for (skill,i),bars in scores.items():
    if skill not in ("CON_TECH","CON_FLOW","CON_REHEARSE"):continue
    serialized=[]
    for bar in bars:
        offset=0
        events=[]
        for ns,duration in bar:
            for n in ns:events.append(f"Triple({n},{offset*6},{duration*6})")
            offset+=duration
        serialized.append("listOf("+",".join(events)+")")
    cases.append(f"        (Skill.{skill} to {i-1}) to listOf("+",".join(serialized)+")")
s+="\nprivate fun auditConcertExamples(ok:(Boolean,String)->Unit){\n    val written=mapOf(\n"+",\n".join(cases)+"\n    )\n"
s+='''    for((key,bars) in written){
        val (skill,index)=key
        val d=ConcertCourse.duos.first{it.practice==Academy.lesson(skill).practice}
        val actual=ConcertStudy.scores(skill,index)
        ok(actual.size==bars.size,"concert card bar count "+key)
        for((i,pair) in actual.withIndex()){
            val (bar,staves)=pair
            ok(staves.size==2,"two concert staves "+key)
            ok(staves[0].clef==ScoreClef.TREBLE&&staves[1].clef==ScoreClef.BASS,"concert clefs "+key)
            ok(Notation.sounding(staves[0]).map{Triple(it.midi,it.onset,it.units)}==bars[i],"authored concert right part "+key)
            for((j,part) in listOf(Part.RIGHT,Part.LEFT).withIndex()){
                val beat=tickMs(1,60)
                val start=bar*staves[j].totalUnits/3*beat
                val end=start+staves[j].totalUnits/3*beat
                val actualEvents=d.expected(60,part).filter{it.startMs>=start&&it.startMs<end}.map{Triple(it.note,it.startMs,it.durationMs)}
                val expectedEvents=Notation.sounding(staves[j]).map{Triple(it.midi,start+it.onset/3*beat,it.units/3*beat)}
                ok(actualEvents==expectedEvents,"live concert score matches MIDI "+key+" "+part)
            }
        }
    }
    val boss=Challenge.FINAL_MASTER
    val total=Game.questions(boss,kotlin.random.Random(66)).size
    fun result(scores:List<Int>,correct:Int=total,midi:Int=boss.midiCount)=
        BattleResult(boss,correct,total,midi,boss.midiCount,10000L,scores.minOrNull(),scores)
    ok(result(listOf(85,85,85)).won,"final passes exactly at all three phase thresholds")
    for(i in 0..2){
        val phases=List(3){if(it==i)84 else 100}
        ok(!result(phases).won,"final rejects weak phase "+i)
        ok(result(List(3){if(it==i)85 else 100}).won,"final accepts boundary phase "+i)
    }
    ok(!result(listOf(100,100,100),correct=0).won,"final cannot skip theory")
    if(boss.midiCount>0)ok(!result(listOf(100,100,100),midi=0).won,"final cannot skip MIDI questions")
}
'''
test.write_text(s,encoding="utf-8")
gradle=root/"app/build.gradle.kts"
patch(gradle,'versionName = "3.8.39-creative-audit"','versionName = "3.8.40-concert-audit"')
patch(gradle,"versionCode = 65","versionCode = 66")
print("3.8.40: 40 concert assets checked; live two-hand scores, 12 concert examples and independent final phase thresholds.")
