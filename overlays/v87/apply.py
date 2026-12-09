from pathlib import Path
import shutil
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
tests=root/"app/src/androidTest/java/ru/keyquest/app"
shutil.copyfile("overlays/v87/ActivityDays.kt",app/"ActivityDays.kt")
shutil.copyfile("overlays/v87/ActivityDaysInstrumentedTest.kt",tests/"ActivityDaysInstrumentedTest.kt")
def patch(path,old,new):
    s=path.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(path),old[:150],s.count(old))
    path.write_text(s.replace(old,new),encoding="utf-8")
p=app/"TimingHistory.kt"
patch(p,'        return if(prefs.edit().putString(KEY,raw).commit())Comparison(previous.lastOrNull(),recent)else null',
'''        val editor=prefs.edit().putString(KEY,raw)
        val kind=when(key.family){
            Family.RHYTHM->ActivityDays.Kind.RHYTHM
            Family.READING->ActivityDays.Kind.READING
            Family.DUO->ActivityDays.Kind.DUO
        }
        ActivityDays(prefs).stage(editor,kind)
        return if(editor.commit())Comparison(previous.lastOrNull(),recent)else null''')
p=app/"PracticeHistory.kt"
patch(p,'        val ok=prefs.edit().putString(KEY,encode(data+(p to recent))).commit()',
'''        val editor=prefs.edit().putString(KEY,encode(data+(p to recent)))
        ActivityDays(prefs).stage(editor,ActivityDays.Kind.EXPRESSION)
        val ok=editor.commit()''')
p=app/"Progress.kt"
patch(p,'    internal val timingHistory=TimingHistory(prefs)','    internal val timingHistory=TimingHistory(prefs)\n    internal val activityDays=ActivityDays(prefs)')
patch(p,'                k==TimingHistory.KEY->{require(o.getInt("schema")==2&&type=="string");val v=entry.getString("value");TimingHistory.validate(v);editor.putString(k,v)}',
'''                k==TimingHistory.KEY->{require(o.getInt("schema")==2&&type=="string");val v=entry.getString("value");TimingHistory.validate(v);editor.putString(k,v)}
                k==ActivityDays.KEY->{require(o.getInt("schema")==2&&type=="string");val v=entry.getString("value");ActivityDays.validate(v);editor.putString(k,v)}''')
p=app/"MainActivity.kt"
patch(p,'        val categories=listOf("Все","Ритм","Чтение","Две руки","Выразительность")',
'''        button(intro,"Календарь занятий и статистика"){activityCalendar()}
        val categories=listOf("Все","Ритм","Чтение","Две руки","Выразительность")''')
patch(p,'    private fun journalSummary(parent:LinearLayout,scores:List<List<Int>>){',
'''    private fun activityCalendar(length:Int=7){
        page("activityCalendar","Календарь занятий","Завершённые практические попытки")
        val c=card()
        add(c,text("Регулярность тренировок",20,gold,true),0)
        add(c,text("Учитываются сохранённые попытки ритма, чтения, двух рук и выразительности с версии 3.8.61. Это не время игры и не число пройденных уроков.",14,muted),6)
        val result=runCatching{progress.activityDays.all()}
        if(result.isFailure){
            add(c,text("Не удалось прочитать календарь. Сохранённые данные не изменены.",14,red),6)
            button(body,"К дневнику"){practiceJournal()}
            return
        }
        val today=ActivityDays.localDay()
        val days=result.getOrThrow()
        val week=ActivityDays.period(days,today,7)
        val month=ActivityDays.period(days,today,30)
        val now=ActivityDays.period(days,today,1)
        add(c,text("Сегодня: "+now.total+" попыток",18,gold,true),10)
        add(c,text("Текущая серия: "+ActivityDays.streak(days,today)+" дн.",17,gold,true),6)
        add(c,text("Лучшая серия среди сохранённых дней: "+ActivityDays.bestStreak(days,today)+" дн.",14),4)
        add(c,text("За 7 дней: "+week.activeDays+" активных дней · "+week.total+" попыток",15),8)
        add(c,text("За 30 дней: "+month.activeDays+" активных дней · "+month.total+" попыток",15),4)
        if(now.total==0&&ActivityDays.streak(days,today)>0)
            add(c,text("Сегодня пока нет попыток. Серия включает занятия по вчерашний день.",13,muted),4)
        button(c,if(length==7)"Показать 30 дней" else "Показать 7 дней"){activityCalendar(if(length==7)30 else 7)}
        val selected=ActivityDays.period(days,today,length)
        val names=listOf("Ритм","Чтение","Две руки","Выразительность")
        val breakdown=card()
        add(breakdown,text("По направлениям · "+length+" дн.",18,gold,true),0)
        for(i in names.indices){
            add(breakdown,text(names[i]+": "+selected.totals[i]+" попыток",14),6)
            bar(breakdown,selected.totals[i],maxOf(1,selected.total))
        }
        val chart=card()
        add(chart,text("Календарь · "+length+" дн.",18,gold,true),0)
        val map=selected.days.associateBy{it.epochDay}
        val max=maxOf(1,selected.days.maxOfOrNull{it.total}?:0)
        for(day in today downTo (today-length+1)){
            val count=map[day]?.total?:0
            add(chart,text(ActivityDays.label(day)+" · "+count+" попыток",14,if(count>0)green else muted),7)
            bar(chart,count,max)
        }
        add(chart,text("Ноль означает отсутствие записанных попыток; старые занятия без даты не восстанавливаются.",12,muted),8)
        button(body,"К дневнику"){practiceJournal()}
    }
    private fun journalSummary(parent:LinearLayout,scores:List<List<Int>>){''')
patch(p,'        add(c,text("Попытки в порядке записи, от новой к старой",15,gold,true),10)',
'''        val trend=card()
        add(trend,text("Динамика общего показателя",18,gold,true),0)
        for((i,values) in scores.withIndex()){
            add(trend,text((i+1).toString()+" · "+values.first()+"%",13),4)
            bar(trend,values.first(),100)
        }
        val skills=card()
        add(skills,text("Изменение компонентов",18,gold,true),0)
        for(j in names.indices){
            val first=scores.first()[j]
            val last=scores.last()[j]
            val diff=last-first
            val change=if(scores.size>1)" · "+(if(diff>0)"+" else "")+diff+" п.п." else ""
            add(skills,text(names[j]+": "+first+" → "+last+"%"+change,14,
                if(diff>0)green else if(diff<0)red else muted),6)
        }
        add(skills,text("Сравнение первой и последней из сохранённых попыток, не оценка всех музыкальных навыков.",13,muted),6)
        add(c,text("Подробности ниже: от новой попытки к старой",15,gold,true),10)''')
# The original detail card precedes the charts; attach the chronological note to the last chart instead.
patch(p,'        add(c,text("Подробности ниже: от новой попытки к старой",15,gold,true),10)',
'        add(skills,text("Подробности ниже: от новой попытки к старой",15,gold,true),10)')
p=tests/"ProgressInstrumentedTest.kt"
patch(p,'    @Test fun backupRoundTrip() {','''    @Test fun activityDaysRoundTripWithProfile(){
        val p=Practice.DYN
        val a=PracticeHistory.Attempt(80,90,75,80,75,100)
        assertNotNull(progress.practiceHistory.record(p,a))
        val expected=progress.activityDays.all()
        assertTrue(expected.isNotEmpty())
        val snapshot=progress.backup()
        assertTrue(JSONObject(snapshot).getJSONObject("data").has(ActivityDays.KEY))
        val invalid=JSONObject(snapshot)
        invalid.getJSONObject("data").getJSONObject(ActivityDays.KEY).put("value","[[100,0,0,0,0]]")
        assertTrue(runCatching{progress.restore(invalid.toString())}.isFailure)
        assertEquals(expected,Progress(context).activityDays.all())
        assertTrue(progress.restore("""{"format":"keyquest-progress","schema":1,"data":{}}"""))
        assertTrue(progress.activityDays.all().isEmpty())
        assertTrue(progress.restore(snapshot))
        assertEquals(expected,Progress(context).activityDays.all())
    }
    @Test fun backupRoundTrip() {''')
p=root/"app/build.gradle.kts"
patch(p,'versionName = "3.8.60-journal"','versionName = "3.8.61-activity"')
patch(p,"versionCode = 86","versionCode = 87")
print("3.8.61: local calendar, weekly/monthly counts, streaks and comparable skill trends.")
