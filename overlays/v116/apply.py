from pathlib import Path
root=Path("KeyQuest-v2.0")
core=root/"core/src/main/kotlin/ru/keyquest/core"

def patch(p,old,new):
    s=p.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(p),old[:150],s.count(old))
    p.write_text(s.replace(old,new),encoding="utf-8")

# Retain the 120 ms floor for ordinary notes, but prevent a short
# subdivision from being accepted at 50% or 150% of its written length.
# The percentage cap is a teaching-policy choice, not a MIDI standard.
patch(core/"Rhythm.kt",
      "val tolerance=minOf(max(120L,(duration*.25).roundToLong()),duration/2)",
      "val tolerance=minOf(max(120L,(duration*.25).roundToLong()),duration*2/5)")
test=root/"tests/CoreTest.kt"
patch(test,'hold(duration+duration/2).durationPercent==100',
      'hold(duration+duration*2/5).durationPercent==100')
patch(test,'hold(duration+duration/2+1).durationPercent==0',
      'hold(duration+duration*2/5+1).durationPercent==0')
patch(test,'    auditProgression { condition,message -> ok(condition,message) }',
      '    auditProgression { condition,message -> ok(condition,message) }\n    auditTimedPractice { condition,message -> ok(condition,message) }')
with test.open("a",encoding="utf-8") as f:
    f.write("""
private fun auditTimedPractice(ok:(Boolean,String)->Unit){
    val rows=mutableListOf("bpm\\tlength_ticks\\tduration_ms\\ttolerance_ms")
    for(bpm in listOf(30,60,90,120,160,200)){
        for(ticks in listOf(1,2,4,8)){
            val d=tickMs(ticks,bpm)
            val tolerance=minOf(kotlin.math.max(120L,kotlin.math.round(d*.25).toLong()),d*2/5)
            val expected=listOf(Expected(60,0,d,ticks))
            fun hold(end:Long?)=Timing.assess(expected,listOf(Played(60,0,end,80)),bpm)
            ok(hold(d).score==100,"perfect duration at "+bpm+" / "+ticks)
            ok(hold(d-tolerance).durationPercent==100,"short boundary inclusive "+bpm+" / "+ticks)
            ok(hold(d+tolerance).durationPercent==100,"long boundary inclusive "+bpm+" / "+ticks)
            ok(hold(d-tolerance-1).durationPercent==0,"too short "+bpm+" / "+ticks)
            ok(hold(d+tolerance+1).durationPercent==0,"too long "+bpm+" / "+ticks)
            ok(hold(null).durationPercent==0&&hold(0L).durationPercent==0,"missing or zero release "+bpm+" / "+ticks)
            ok(Timing.assess(expected,listOf(Played(72,0,d,80)),bpm).score<85,"wrong octave cannot certify "+bpm+" / "+ticks)
            rows+=listOf(bpm,ticks,d,tolerance).joinToString("\\t")
        }
        val d=tickMs(4,bpm)
        val chord=listOf(Expected(60,0,d,4),Expected(64,0,d,4),Expected(67,0,d,4))
        val perfect=chord.map{Played(it.note,0,d,80)}
        ok(Timing.assess(chord,perfect,bpm).score==100,"simultaneous chord "+bpm)
        ok(Timing.assess(chord,perfect.reversed(),bpm).score==100,"MIDI order within chord irrelevant "+bpm)
        ok(Timing.assess(chord,perfect.dropLast(1),bpm).score<100,"missing chord note "+bpm)
        ok(Timing.assess(chord,perfect+Played(61,0,d,80),bpm).score<100,"extra chord note "+bpm)
        val rolled=listOf(Played(60,0,d,80),Played(64,d,2*d,80),Played(67,2*d,3*d,80))
        ok(Timing.assess(chord,rolled,bpm).score<100,"sequential notes not a perfect simultaneous chord "+bpm)
    }
    val directory=System.getenv("KEYQUEST_COURSE_AUDIT_DIR")
    if(!directory.isNullOrBlank()){
        val dir=java.io.File(directory);dir.mkdirs()
        java.io.File(dir,"35-timed-practice-tolerances.tsv").writeText("\\uFEFF"+rows.joinToString("\\n")+"\\n",Charsets.UTF_8)
    }
}
""".replace("kotlin.math.round(d*.25).toLong()", "kotlin.math.floor(d*.25+0.5).toLong()"))
p=root/"app/build.gradle.kts"
patch(p,'versionName = "3.8.91-progression-audit"','versionName = "3.8.92-timed-practice-audit"')
patch(p,"versionCode = 117","versionCode = 118")
print("3.8.92: bounded short-note duration tolerance and timed practice matrix.")
