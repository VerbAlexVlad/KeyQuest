from pathlib import Path
root=Path("KeyQuest-v2.0")
core=root/"core/src/main/kotlin/ru/keyquest/core"
app=root/"app/src/main/java/ru/keyquest/app"

def patch(p,old,new):
    s=p.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(p),old[:150],s.count(old))
    p.write_text(s.replace(old,new),encoding="utf-8")

# Monophonic alignment retains wrong-note feedback. For a genuinely
# simultaneous group, use independent pitch alignment (as Polyphony does).
p=core/"Rhythm.kt"
patch(p,"/** Sequence alignment, one event per expected note. Monophonic training only. */",
      "/** Sequence alignment, with independent pitch matching for simultaneous groups. */")
patch(p,"        val actual=played.sortedBy{it.startMs}.map{it.copy(startMs=it.startMs-offsetMs,endMs=it.endMs?.minus(offsetMs))}",
'''        if(expected.groupBy{it.startMs}.values.any{group->group.map{it.note}.distinct().size>1}){
            val matches=mutableListOf<Match>()
            val extras=mutableListOf<Played>()
            for(note in (expected.map{it.note}+played.map{it.note}).distinct()){
                val e=expected.filter{it.note==note}
                val a=played.filter{it.note==note}
                if(e.isEmpty()){extras+=a.map{it.copy(startMs=it.startMs-offsetMs,endMs=it.endMs?.minus(offsetMs))};continue}
                val report=assess(e,a,bpm,offsetMs)
                matches+=report.matches
                extras+=report.extras
            }
            return TimingReport(matches.sortedBy{expected.indexOf(it.expected)},extras.sortedBy{it.startMs},
                max(75L,(60000.0/bpm*.18).roundToLong()))
        }
        val actual=played.sortedBy{it.startMs}.map{it.copy(startMs=it.startMs-offsetMs,endMs=it.endMs?.minus(offsetMs))}''')

# Separate simultaneous attack precision from each note's timing.
# Teaching threshold, not a MIDI protocol requirement.
p=core/"Polyphony.kt"
patch(p,"    val evidence get()=listOfNotNull(combined,right,left).minOf{minOf(it.pitchPercent,it.rhythmPercent,it.durationPercent)}",
'''    val chordToleranceMs get()=(combined.onsetToleranceMs*.6).roundToLong().coerceIn(45L,100L)
    val chordPercent get()=if(chordSpreadMs.isEmpty())100 else
        (100.0*chordSpreadMs.count{it<=chordToleranceMs}/chordSpreadMs.size).roundToInt()
    val evidence get()=minOf(chordPercent,listOfNotNull(combined,right,left).minOf{minOf(it.pitchPercent,it.rhythmPercent,it.durationPercent)})''')

# CC64 repeats (including an initial released-state report) are not
# additional pedal transitions. Preserve raw calibrated events in report.
p=core/"Expression.kt"
patch(p,"        val pedalScore=if(t.pedals.isEmpty())if(marks.any{it.down})0 else 100 else if(marks.size==t.pedals.size&&marks.zip(t.pedals).all{(a,b)->a.down==b.down&&abs(a.ms-b.ms)<=if(t.practice==Practice.PEDAL_CHANGE)250 else 400})100 else 0",
'''        val transitions=mutableListOf<PedalMark>()
        var down=false
        for(mark in marks){
            if(mark.down!=down){transitions+=mark;down=mark.down}
        }
        val chronological=marks.zipWithNext().all{(a,b)->a.ms<=b.ms}
        val pedalScore=if(!chronological)0 else if(t.pedals.isEmpty())if(transitions.any{it.down})0 else 100
            else if(transitions.size==t.pedals.size&&transitions.zip(t.pedals).all{(a,b)->
                a.down==b.down&&abs(a.ms-b.ms)<=if(t.practice==Practice.PEDAL_CHANGE)250 else 400
            })100 else 0''')

p=app/"MainActivity.kt"
patch(p,'            add(c,text("Для зачёта обеих партий учитывается минимальный показатель: "+r.evidence+"%.",14,muted),6)',
'''            if(r.chordSpreadMs.isNotEmpty()){
                add(c,text("Одновременность: "+r.chordPercent+"% · допустимый разброс "+r.chordToleranceMs+" мс",15,if(r.chordPercent>=85)green else gold,true),6)
                add(c,text("Слишком разнесённые атаки: "+r.chordSpreadMs.count{it>r.chordToleranceMs}+" из "+r.chordSpreadMs.size+". Сыграй обе партии вместе, без намеренного арпеджирования.",14,muted),4)
            }
            add(c,text("Для зачёта учитывается минимальный показатель: "+r.evidence+"%.",14,muted),6)''')

test=root/"tests/CoreTest.kt"
patch(test,'    auditTimedPractice { condition,message -> ok(condition,message) }',
      '    auditTimedPractice { condition,message -> ok(condition,message) }\n    auditExpressionTransitions { condition,message -> ok(condition,message) }')
with test.open("a",encoding="utf-8") as f:
    f.write("""
private fun auditExpressionTransitions(ok:(Boolean,String)->Unit){
    for(p in listOf(Practice.PEDAL,Practice.PEDAL_CHANGE)){
        val t=ExpressionTraining.task(p)
        val played=t.notes.map{Played(it.note,it.startMs,it.startMs+it.durationMs,80)}
        val repeated=listOf(PedalMark(-10,false))+t.pedals.flatMap{listOf(it,it.copy(ms=it.ms+10))}
        val r=ExpressionTraining.assess(t,played,repeated)
        ok(r.evidence==100&&r.pedalEvents==repeated,"duplicate pedal states do not penalize "+p)
        ok(ExpressionTraining.assess(t,played,t.pedals.dropLast(1)).pedal==0,"missing release still fails "+p)
        val extra=listOf(PedalMark(-20,true),PedalMark(-10,false))+t.pedals
        ok(ExpressionTraining.assess(t,played,extra).pedal==0,"actual extra transitions fail "+p)
        val late=t.pedals.map{it.copy(ms=it.ms+401)}
        ok(ExpressionTraining.assess(t,played,late).pedal==0,"late transitions fail "+p)
        ok(ExpressionTraining.assess(t,played,t.pedals.reversed()).pedal==0,"unordered input fails "+p)
        val shift=200L
        val shifted=played.map{it.copy(startMs=it.startMs+shift,endMs=it.endMs?.plus(shift))}
        ok(ExpressionTraining.assess(t,shifted,repeated.map{it.copy(ms=it.ms+shift)},shift).evidence==100,"calibrated repeated pedal "+p)
    }
    for(p in listOf(Practice.LEGATO,Practice.STACCATO,Practice.INTERPRET)){
        val t=ExpressionTraining.task(p)
        val played=t.notes.mapIndexed{i,it->Played(it.note,it.startMs,it.startMs+it.durationMs,50+i*10)}
        ok(ExpressionTraining.assess(t,played,listOf(PedalMark(0,false),PedalMark(100,false))).evidence==100,"released-state reports harmless "+p)
        ok(ExpressionTraining.assess(t,played,listOf(PedalMark(0,true),PedalMark(100,false))).pedal==0,"actual pedal use fails "+p)
    }
    val duo=Duos.forPractice(Practice.POSITION)!!
    for(bpm in listOf(30,60,90,120,160,200)){
        val notes=duo.expected(bpm,Part.BOTH)
        val ideal=notes.map{Played(it.note,it.startMs,it.startMs+it.durationMs,80)}
        val r=Polyphony.assess(duo,Part.BOTH,ideal.reversed(),bpm)
        ok(r.evidence==100&&r.chordPercent==100,"polyphonic input ordering "+bpm)
        val delta=r.chordToleranceMs+1
        val spread=ideal.map{if(it.note<60)it.copy(startMs=it.startMs+delta,endMs=it.endMs?.plus(delta))else it}
        val s=Polyphony.assess(duo,Part.BOTH,spread,bpm)
        ok(s.combined.rhythmPercent==100&&s.chordPercent==0&&s.evidence==0,"in-time individual notes but separated attacks "+bpm)
        val boundary=ideal.map{if(it.note<60)it.copy(startMs=it.startMs+r.chordToleranceMs,endMs=it.endMs?.plus(r.chordToleranceMs))else it}
        ok(Polyphony.assess(duo,Part.BOTH,boundary,bpm).evidence==100,"spread boundary inclusive "+bpm)
        val chord=listOf(Expected(60,0,500,1),Expected(64,0,500,1),Expected(67,0,500,1))
        val staggered=listOf(Played(67,0,500,80),Played(60,10,510,80),Played(64,20,520,80))
        ok(Timing.assess(chord,staggered,bpm).score==100,"timed chord pitch matching "+bpm)
    }
}
""")
p=root/"app/build.gradle.kts"
patch(p,'versionName = "3.8.92-timed-practice-audit"','versionName = "3.8.93-expression-audit"')
patch(p,"versionCode = 118","versionCode = 119")
print("3.8.93: simultaneous pitch matching, two-hand attack spread, normalized pedal transitions and regressions.")
