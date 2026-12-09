from pathlib import Path
import shutil
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
tests=root/"app/src/androidTest/java/ru/keyquest/app"
shutil.copyfile("overlays/v85/TimingHistory.kt",app/"TimingHistory.kt")
shutil.copyfile("overlays/v85/TimingHistoryInstrumentedTest.kt",tests/"TimingHistoryInstrumentedTest.kt")
def patch(path,old,new):
    s=path.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(path),old[:150],s.count(old))
    path.write_text(s.replace(old,new),encoding="utf-8")
# Mastery explicitly bounds error counters to 1..100.
patch(tests/"ReviewRouteInstrumentedTest.kt",'"unknown_id" to 999','"unknown_id" to 99')
p=app/"Progress.kt"
patch(p,'    internal val practiceHistory=PracticeHistory(prefs)','    internal val practiceHistory=PracticeHistory(prefs)\n    internal val timingHistory=TimingHistory(prefs)')
patch(p,'                k==PracticeHistory.KEY->{require(o.getInt("schema")==2&&type=="string");val v=entry.getString("value");PracticeHistory.validate(v);editor.putString(k,v)}',
'''                k==PracticeHistory.KEY->{require(o.getInt("schema")==2&&type=="string");val v=entry.getString("value");PracticeHistory.validate(v);editor.putString(k,v)}
                k==TimingHistory.KEY->{require(o.getInt("schema")==2&&type=="string");val v=entry.getString("value");TimingHistory.validate(v);editor.putString(k,v)}''')
p=app/"MainActivity.kt"
# Use the tempo captured at the start of the attempt, not a mutable global preference.
patch(p,'else rhythmResult(p,source,r,hideGuide,quiet,readingPractice)','else rhythmResult(p,source,r,hideGuide,quiet,readingPractice,speed)')
patch(p,'private fun rhythmResult(p:Pattern,source:Input,r:TimingReport,hideGuide:Boolean=false,quiet:Boolean=false,readingPractice:Practice?=null){',
      'private fun rhythmResult(p:Pattern,source:Input,r:TimingReport,hideGuide:Boolean=false,quiet:Boolean=false,readingPractice:Practice?=null,playedBpm:Int=bpm){')
patch(p,'timingDiagnostics(c,r,"Темп: "+bpm+" BPM · "+if(source==Input.MIDI)"Casio MIDI" else "Экран")',
'''timingDiagnostics(c,r,"Темп: "+playedBpm+" BPM · "+if(source==Input.MIDI)"Casio MIDI" else "Экран");
        val timingKey=TimingHistory.Series(
            if(readingPractice!=null)TimingHistory.Family.READING else TimingHistory.Family.RHYTHM,
            readingPractice?.name?:p.title,readingPractice?:Patterns.evidence(p),source,playedBpm,
            when{quiet->TimingHistory.Mode.QUIET;hideGuide->TimingHistory.Mode.NO_GUIDE;else->TimingHistory.Mode.GUIDED})
        timingHistoryPanel(c,timingKey,TimingHistory.Attempt.from(r),saved);''')
patch(p,'timingDiagnostics(c,r.combined,PracticeReport.party(part!=Part.LEFT,part!=Part.RIGHT)+" · "+speed+" BPM")',
'''timingDiagnostics(c,r.combined,PracticeReport.party(part!=Part.LEFT,part!=Part.RIGHT)+" · "+speed+" BPM")
            if(theory==null){
                val key=TimingHistory.Series(TimingHistory.Family.DUO,d.title,d.practice,Input.MIDI,speed,
                    when(part){Part.RIGHT->TimingHistory.Mode.RIGHT;Part.LEFT->TimingHistory.Mode.LEFT;Part.BOTH->TimingHistory.Mode.BOTH})
                timingHistoryPanel(c,key,TimingHistory.Attempt.from(r.combined,r.evidence),saved)
            }''')
patch(p,'    private fun practiceHistoryPanel(parent:LinearLayout,p:Practice,attempt:PracticeHistory.Attempt,saved:Boolean){',
'''    private fun timingHistoryPanel(parent:LinearLayout,key:TimingHistory.Series,attempt:TimingHistory.Attempt,saved:Boolean){
        val c=col()
        c.tag="timing-history-panel"
        add(c,text("Динамика исполнения",19,gold,true),8)
        val comparison=if(saved)runCatching{progress.timingHistory.record(key,attempt)}.getOrNull() else null
        if(comparison==null){
            add(c,text("История попытки не сохранена.",14,muted),4)
            add(parent,c,8);return
        }
        val before=comparison.previous
        if(before==null)add(c,text("Первая записанная попытка в этих условиях.",14,muted),4)
        else{
            val names=listOf("Общий балл","Ноты","Ритм","Удержание","Показатель зачёта")
            for((i,score) in attempt.values().withIndex()){
                val old=before.values()[i];val delta=score-old
                add(c,text(names[i]+": "+old+" → "+score+" ("+(if(delta>0)"+" else "")+delta+" п.п.)",14,
                    if(delta>0)green else if(delta<0)red else muted),4)
            }
        }
        add(c,text("Лучший балл среди последних "+comparison.recent.size+": "+comparison.recent.maxOf{it.total},15,gold,true),8)
        for(item in comparison.recent.takeLast(5)){
            add(c,text(item.total.toString()+" / 100",13),4)
            bar(c,item.total,100)
        }
        add(c,text("Сравнение: "+key.bpm+" BPM · "+(if(key.source==Input.MIDI)"Casio MIDI" else "Экран")+
            if(key.family==TimingHistory.Family.READING)" · один вид чтения, партитуры могут отличаться" else " · один режим упражнения",12,muted),6)
        add(parent,c,8)
    }
    private fun practiceHistoryPanel(parent:LinearLayout,p:Practice,attempt:PracticeHistory.Attempt,saved:Boolean){''')
# Extend the review route without reclassifying boss results or fabricating expression scores.
patch(p,'        button(body,"К личному плану повторения"){dailyPlan()}',
'''        val timing=runCatching{progress.timingHistory.latest()}.getOrDefault(emptyMap())
        val weakTiming=timing.entries.mapNotNull{(key,attempt)->
            val practice=key.practice?:return@mapNotNull null
            val skill=Game.worlds.flatMap{it.skills}.firstOrNull{Academy.lesson(it).practice==practice&&Academy.open(a,it)&&Academy.theoryPassed(a,it)}
                ?:return@mapNotNull null
            val advice=PracticeCoach.plan(attempt.metrics()).firstOrNull()?:return@mapNotNull null
            Triple(key,skill,advice)
        }.sortedBy{it.third.score}
        if(weakTiming.isNotEmpty()){
            val tc=card()
            add(tc,text("Ритм, чтение и этюды",18,gold,true),0)
            for((key,skill,advice) in weakTiming.take(3)){
                add(tc,text(skill.title+" · "+key.bpm+" BPM · "+(if(key.source==Input.MIDI)"Casio MIDI" else "Экран"),15,gold,true),8)
                add(tc,text("Режим: "+when(key.mode){
                    TimingHistory.Mode.GUIDED->"с подсказками"
                    TimingHistory.Mode.NO_GUIDE->"без подсказок"
                    TimingHistory.Mode.QUIET->"исчезающий метроном"
                    TimingHistory.Mode.RIGHT->"правая партия"
                    TimingHistory.Mode.LEFT->"левая партия"
                    TimingHistory.Mode.BOTH->"обе партии"
                },13,muted),4)
                add(tc,text(advice.metric+" · "+advice.score+"%",15),4)
                add(tc,text(advice.instruction,14,muted),4)
                button(tc,"К уроку"){studyLesson(skill)}
            }
        }
        button(body,"К личному плану повторения"){dailyPlan()}''')
p=tests/"ProgressInstrumentedTest.kt"
patch(p,'    @Test fun backupRoundTrip() {','''    @Test fun timingHistoryRoundTripsWithBackup(){
        val key=TimingHistory.Series(TimingHistory.Family.RHYTHM,"Пульс",Practice.PULSE,Input.MIDI,60,TimingHistory.Mode.GUIDED)
        val score=TimingHistory.Attempt(80,90,70,80,70)
        assertNotNull(progress.timingHistory.record(key,score))
        val snapshot=progress.backup()
        assertTrue(JSONObject(snapshot).getJSONObject("data").has(TimingHistory.KEY))
        val invalid=JSONObject(snapshot)
        invalid.getJSONObject("data").getJSONObject(TimingHistory.KEY).put("value","[{}]")
        assertTrue(runCatching{progress.restore(invalid.toString())}.isFailure)
        assertEquals(listOf(score),Progress(context).timingHistory.attempts(key))
        assertTrue(progress.restore("""{"format":"keyquest-progress","schema":1,"data":{}}"""))
        assertTrue(progress.timingHistory.attempts(key).isEmpty())
        assertTrue(progress.restore(snapshot))
        assertEquals(listOf(score),Progress(context).timingHistory.attempts(key))
    }
    @Test fun backupRoundTrip() {''')
p=root/"app/build.gradle.kts"
patch(p,'versionName = "3.8.58-review-route"','versionName = "3.8.59-timing-history"')
patch(p,"versionCode = 84","versionCode = 85")
print("3.8.59: bounded timing history with independent conditions, review route and backup; corrected invalid review test fixture.")
