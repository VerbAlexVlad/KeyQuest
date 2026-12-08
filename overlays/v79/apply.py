from pathlib import Path
import shutil
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
tests=root/"app/src/androidTest/java/ru/keyquest/app"
shutil.copyfile("overlays/v79/PracticeHistory.kt",app/"PracticeHistory.kt")
def patch(path,old,new):
    s=path.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(path),old[:150],s.count(old))
    path.write_text(s.replace(old,new),encoding="utf-8")
p=app/"Progress.kt"
patch(p,'    internal val guidedResume=GuidedResume(prefs,context.getSharedPreferences("guided_v3",Context.MODE_PRIVATE))',
'''    internal val guidedResume=GuidedResume(prefs,context.getSharedPreferences("guided_v3",Context.MODE_PRIVATE))
    internal val practiceHistory=PracticeHistory(prefs)''')
patch(p,'                k==GuidedResume.KEY->{require(o.getInt("schema")==2&&type=="string");val v=entry.getString("value");GuidedResume.validate(v);editor.putString(k,v)}',
'''                k==GuidedResume.KEY->{require(o.getInt("schema")==2&&type=="string");val v=entry.getString("value");GuidedResume.validate(v);editor.putString(k,v)}
                k==PracticeHistory.KEY->{require(o.getInt("schema")==2&&type=="string");val v=entry.getString("value");PracticeHistory.validate(v);editor.putString(k,v)}''')
p=app/"MainActivity.kt"
patch(p,'    private fun noteInventoryPanel(parent:LinearLayout,expected:List<Int>,played:List<Int>){',
'''    private fun practiceHistoryPanel(parent:LinearLayout,p:Practice,attempt:PracticeHistory.Attempt,saved:Boolean){
        val report=col().apply{
            tag="practice-history-panel"
            background=CastleSkin.panel(panel,palette.outline,radius=dp(12).toFloat())
            setPadding(dp(12),dp(12),dp(12),dp(12))
        }
        add(report,text("Динамика навыка",19,gold,true),0)
        val comparison=if(saved)runCatching{progress.practiceHistory.record(p,attempt)}.getOrNull() else null
        if(comparison==null){
            add(report,text("История этой попытки не сохранена.",14,muted),6)
            add(parent,report,8);return
        }
        val previous=comparison.previous
        if(previous==null)add(report,text("Первая записанная попытка этого упражнения.",15,muted),6)
        else{
            val labels=listOf("Общая оценка","Ноты","Ритм","Удержание","Выразительность","Педаль")
            for((i,now) in attempt.values().withIndex()){
                val before=previous.values()[i];val delta=now-before
                val line=row().apply{gravity=Gravity.CENTER_VERTICAL}
                line.addView(text(labels[i],14,white),LinearLayout.LayoutParams(0,-2,1f))
                line.addView(text(before.toString()+" → "+now+"  ("+(if(delta>0)"+" else "")+delta+" п.п.)",14,if(delta>0)green else if(delta<0)red else muted,true))
                add(report,line,6)
            }
        }
        add(report,text("Лучший балл среди последних "+comparison.recent.size+": "+comparison.best,16,gold,true),10)
        add(report,text("Последние попытки · общий балл",13,muted),7)
        val recent=comparison.recent.takeLast(5)
        for((i,entry) in recent.withIndex()){
            add(report,text((comparison.recent.size-recent.size+i+1).toString()+". "+entry.total+" / 100",13),5)
            bar(report,entry.total,100)
        }
        add(report,text("Сравниваются только попытки одного упражнения. Хранятся последние 30, начиная с этой версии.",12,muted),9)
        add(parent,report,8)
    }
    private fun noteInventoryPanel(parent:LinearLayout,expected:List<Int>,played:List<Int>){''')
patch(p,'''            noteInventoryPanel(c,ExpressionTraining.task(p).notes.map{it.note},played.map{it.note})''',
'''            noteInventoryPanel(c,ExpressionTraining.task(p).notes.map{it.note},played.map{it.note})
            practiceHistoryPanel(c,p,PracticeHistory.Attempt(r.evidence,r.pitch,r.rhythm,r.hold,r.expressive,r.pedal),saved)''')
p=tests/"ProgressInstrumentedTest.kt"
patch(p,'    @Test fun backupRoundTrip() {','''    @Test fun practiceHistoryIsBoundedAndRoundTripsWithProfile(){
        val p=Practice.DYN
        val another=Practice.CRESC
        val first=PracticeHistory.Attempt(60,70,80,40,50,100)
        val second=PracticeHistory.Attempt(85,90,90,80,85,100)
        val initial=progress.practiceHistory.record(p,first)!!
        assertNull(initial.previous)
        assertEquals(60,initial.best)
        val next=progress.practiceHistory.record(p,second)!!
        assertEquals(first,next.previous)
        assertEquals(85,next.best)
        assertNull(progress.practiceHistory.record(another,first)!!.previous)
        repeat(31){i->progress.practiceHistory.record(p,first.copy(total=i))!!}
        val snapshot=progress.backup()
        assertTrue(JSONObject(snapshot).getJSONObject("data").has(PracticeHistory.KEY))
        val expected=Progress(context).practiceHistory.attempts(p)
        assertEquals(30,expected.size)
        assertEquals(1,expected.first().total)
        assertEquals(30,expected.last().total)
        val invalid=JSONObject(snapshot)
        invalid.getJSONObject("data").getJSONObject(PracticeHistory.KEY).put("value","{\\"DYN\\":[[101,0,0,0,0,0]]}")
        assertTrue(runCatching{progress.restore(invalid.toString())}.isFailure)
        assertEquals(expected,Progress(context).practiceHistory.attempts(p))
        assertTrue(progress.restore("{\\"format\\":\\"keyquest-progress\\",\\"schema\\":1,\\"data\\":{}}"))
        assertTrue(progress.practiceHistory.attempts(p).isEmpty())
        assertTrue(progress.restore(snapshot))
        assertEquals(expected,Progress(context).practiceHistory.attempts(p))
        assertEquals(listOf(first),Progress(context).practiceHistory.attempts(another))
    }

    @Test fun backupRoundTrip() {''')
p=root/"app/build.gradle.kts"
patch(p,'versionName = "3.8.52-note-inventory"','versionName = "3.8.53-practice-history"')
patch(p,"versionCode = 78","versionCode = 79")
print("3.8.53: bounded per-exercise history, previous-score comparisons and validated backup.")
