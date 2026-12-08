from pathlib import Path
root=Path("KeyQuest-v2.0")
core=root/"core/src/main/kotlin/ru/keyquest/core"

def patch(path,old,new):
    s=path.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(path),old[:150],s.count(old))
    path.write_text(s.replace(old,new),encoding="utf-8")

# Explain the timing before the learner reaches the first performance test.
p=core/"GuidedCourse.kt"
patch(p,"Наш мотив начинается до–ре–ми–фа, затем соль–фа–до. Сначала выучи порядок нот.",
      "Наш мотив начинается до–ре–ми–фа, затем соль–фа–до. Первые шесть нот играются по одной четвертной доле, последнее до удерживается две доли. Сначала выучи порядок нот.")
patch(p,"1. Найди C4. 2. Сыграй до, ре, ми, фа правой рукой. 3. Затем соль, фа, до. 4. Послушай пример и сравни порядок. Пока не торопись.",
      "Сначала сыграй семь нот по порядку без спешки. Затем при 50 BPM сыграй первый такт до–ре–ми–фа на 1–2–3–4, второй такт соль–фа–до на 1–2–3; последнее до держи на 3–4 и отпусти на следующий 1.")
p=core/"GuidedNext.kt"
patch(p,"1. Считай 1–2–3-и–4. 2. На 1 до, на 2 тишина. 3. На 3 ре, на «и» тишина, на 4 ми. 4. Открой практику.",
      "1. Отпусти педаль сустейна. Считай 1–2–3-и–4. 2. На 1 до, на 2 отпусти и молчи. 3. На 3 ре, на «и» отпусти, на 4 ми. 4. Открой практику.")
patch(p,"1. Установи 40–50 BPM. 2. Разучи до–ре–ми–фа без метронома. 3. Соедини с соль и ми. 4. Затем открой практику.",
      "1. Разучи до–ре–ми–фа без метронома. 2. При 40 BPM сыграй четыре равных звука за один удар, проговаривая та-ка-та-ка. 3. Соль играй на 2, ми удерживай на 3–4. 4. Соедини без ускорения, затем открой практику.")

# Compare the independently authored figures with production assessment events.
# Keep the new checks in their own JVM method to avoid the main size limit.
test=root/"tests/CoreTest.kt"
s=test.read_text(encoding="utf-8")
marker="    auditAppliedCourse { condition,message -> ok(condition,message) }"
assert s.count(marker)==1
s=s.replace(marker,marker+"\n    auditPracticeAlignment { condition,message -> ok(condition,message) }")
s+='''
private fun auditPracticeAlignment(ok:(Boolean,String)->Unit){
    val bpm=60
    val tick=tickMs(1,bpm)
    val first=Patterns.forPractice(Practice.FIRST)!!.expected(bpm)
    ok(first.map{it.note}==listOf(60,62,64,65,67,65,60),"first motif pitch sequence")
    ok(first.map{it.startMs}==(0..6).map{it*4L*tick},"first motif quarter pulse")
    ok(first.map{it.durationMs}==List(6){4L*tick}+listOf(8L*tick),"first motif six quarters and final half")

    // Each selected example explicitly claims to show an actual scored bar.
    // The pair is (figure index, zero-based bar index in the real pattern).
    val examples=listOf(
        Triple(Skill.HALVES,0,0), Triple(Skill.HALVES,1,1),
        Triple(Skill.QUARTERS,0,0), Triple(Skill.SIXTEENTHS,0,0),
        Triple(Skill.RESTS,0,0), Triple(Skill.ACCENTS,0,0),
        Triple(Skill.ACCENTS,1,2), Triple(Skill.DOTS,1,0),
        Triple(Skill.COMPOUND,1,0)
    )
    for((skill,figureIndex,barIndex) in examples){
        val bar=GuidedNext.figures(skill,3)[figureIndex].bars.single()
        val events=Patterns.forPractice(Academy.lesson(skill).practice)!!.expected(bpm)
        val written=Notation.sounding(bar)
        // The compound-meter exercise can count eighths rather than quarters;
        // derive its time scale from the first eighth and verify every interval.
        val unitMs=if(skill==Skill.COMPOUND)events.first().durationMs.toDouble()/written.first().units else tick.toDouble()/3.0
        fun ms(units:Int)=kotlin.math.round(units*unitMs).toLong()
        val start=ms(barIndex*bar.totalUnits)
        val end=start+ms(bar.totalUnits)
        val actual=events.filter{it.startMs>=start&&it.startMs<end}
        val expected=written.map{Triple(it.midi,start+ms(it.onset),ms(it.units))}
        ok(actual.map{Triple(it.note,it.startMs,it.durationMs)}==expected,"scored notation matches "+skill.name+" bar "+(barIndex+1))
    }

    // Validate the exact scored notes, onset and duration for each hand,
    // including pauses, across all ten authored two-handed exercises.
    for(skill in HandsCourse.skills){
        val duo=GuidedHands.duo(skill)
        for(part in listOf(Part.RIGHT,Part.LEFT)){
            var offset=0L
            val written=mutableListOf<Triple<Int,Long,Long>>()
            for(i in duo.right.bars.indices){
                val bar=GuidedHands.score(skill,i,part)
                for(note in Notation.sounding(bar)){
                    written+=Triple(note.midi,offset+note.onset/3*tick,note.units/3*tick)
                }
                offset+=bar.totalUnits/3*tick
            }
            val actual=duo.expected(bpm,part).map{Triple(it.note,it.startMs,it.durationMs)}
            ok(actual==written,"two-hand notation matches scored "+skill.name+" "+part.name)
        }
    }
}
'''
test.write_text(s,encoding="utf-8")
gradle=root/"app/build.gradle.kts"
patch(gradle,'versionName = "3.8.32-course-review"','versionName = "3.8.33-practice-alignment"')
patch(gradle,"versionCode = 58","versionCode = 59")
print("3.8.33: clarify first motif timing, pauses and sixteenths; cross-check real scored practice against notation.")
