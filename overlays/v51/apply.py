from pathlib import Path
root=Path("KeyQuest-v2.0")
core=root/"core/src/main/kotlin/ru/keyquest/core"

def patch(path,old,new,count=1):
    s=path.read_text(encoding="utf-8")
    assert s.count(old)==count,(str(path),old[:150],s.count(old))
    path.write_text(s.replace(old,new),encoding="utf-8")

# Retain the existing tolerance for normal/long notes, but don't allow the
# 120 ms absolute floor to certify a near-zero hold on short subdivisions.
# The same report feeds rhythm, polyphony and expression exercises.
patch(core/"Rhythm.kt",
      "    val durationCorrect get()=matches.count{it.durationErrorMs?.let{e->abs(e)<=max(120L,(it.expected.durationMs*.25).roundToLong())}==true}",
      """    val durationCorrect get()=matches.count{match->
        val duration=match.expected.durationMs
        val tolerance=minOf(max(120L,(duration*.25).roundToLong()),duration/2)
        match.durationErrorMs?.let{error->error > -duration && abs(error)<=tolerance}==true
    }""")

# Test the production TimingReport, with realistic short notes, including
# missing releases, an extra attack, a missing note, and calibration offset.
patch(root/"tests/CoreTest.kt",
      '    ok(press(MidiEvent.NoteOn(60,90,0,12)),"channel reset clears physical hold")\n    val q=Quiz(Kind.KEY,Input.MIDI,listOf(Question(60),Question(62)))',
      """    ok(press(MidiEvent.NoteOn(60,90,0,12)),"channel reset clears physical hold")
    run {
        val duration=tickMs(1,200)
        val expected=listOf(Expected(60,0,duration,1))
        fun hold(end:Long?)=Timing.assess(expected,listOf(Played(60,0,end,80)),200)
        ok(hold(duration).durationPercent==100&&hold(duration).score==100,"perfect fast sixteenth")
        ok(hold(0L).durationPercent==0&&hold(0L).score==80,"zero-length press cannot pass timed score")
        ok(hold(1L).durationPercent==0,"near-zero short hold is not correct")
        ok(hold(duration+duration/2).durationPercent==100,"short-note tolerance boundary")
        ok(hold(duration+duration/2+1).durationPercent==0,"short-note tolerance exceeded")
        ok(hold(null).durationPercent==0,"missing NoteOff cannot earn duration")
        ok(hold(-1L).durationPercent==0,"negative duration cannot earn credit")
        val shifted=Timing.assess(expected,listOf(Played(60,100,100+duration,80)),200,100)
        ok(shifted.score==100,"calibration shifts onset without changing duration")
        val extra=Timing.assess(expected,listOf(Played(60,0,duration,80),Played(61,500,575,80)),200)
        ok(extra.extras.size==1&&extra.score==50,"extra notes penalize every timing metric")
        ok(Timing.assess(expected,emptyList(),200).score==0,"missing note receives no credit")
        for(bpm in listOf(30,60,90,120,160,200)){
            for(pattern in Patterns.all){
                val notes=pattern.expected(bpm)
                val played=notes.map{Played(it.note,it.startMs,it.startMs+it.durationMs,80)}
                val report=Timing.assess(notes,played,bpm)
                ok(report.score==100&&report.extras.isEmpty(),"perfect pattern "+pattern.title+" at "+bpm)
            }
        }
        // The usual 120 ms floor remains unchanged for a quarter at 120 BPM.
        val normal=listOf(Expected(60,0,500,1))
        ok(Timing.assess(normal,listOf(Played(60,0,625,80)),120).durationPercent==100,"long-note tolerance preserved")
        ok(Timing.assess(normal,listOf(Played(60,0,626,80)),120).durationPercent==0,"long-note tolerance boundary")
    }
    val q=Quiz(Kind.KEY,Input.MIDI,listOf(Question(60),Question(62)))""")

gradle=root/"app/build.gradle.kts"
patch(gradle,'versionName = "3.8.24-midi-safety"','versionName = "3.8.25-performance-audit"')
patch(gradle,"versionCode = 50","versionCode = 51")
print("3.8.25: duration tolerance for short notes and timed performance regression checks.")
