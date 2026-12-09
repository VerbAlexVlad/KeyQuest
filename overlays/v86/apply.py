from pathlib import Path
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
tests=root/"app/src/androidTest/java/ru/keyquest/app"
def patch(path,old,new):
    s=path.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(path),old[:150],s.count(old))
    path.write_text(s.replace(old,new),encoding="utf-8")
patch(app/"TimingHistory.kt","    fun latest():Map<Series,Attempt>","    fun all():Map<Series,List<Attempt>> = read()\n    fun latest():Map<Series,Attempt>")
patch(app/"PracticeHistory.kt","    fun attempts(p:Practice)","    fun all():Map<Practice,List<Attempt>> = read()\n    fun attempts(p:Practice)")
p=app/"MainActivity.kt"
patch(p,'button(c,"Маршрут по моим ошибкам"){reviewRoute()}','button(c,"Маршрут по моим ошибкам"){reviewRoute()};button(c,"Дневник развития"){practiceJournal()}')
patch(p,'    private fun reviewRoute(){','''    private fun practiceJournal(family:Int=0,sourceFilter:Int=0){
        page("practiceJournal","Дневник развития","История сохранённых попыток")
        val intro=card()
        add(intro,text("Мои занятия",20,gold,true),0)
        add(intro,text("Сравнивай результаты внутри одного упражнения и одинаковых условий. В сохранённых записях нет даты и времени.",14,muted),6)
        val categories=listOf("Все","Ритм","Чтение","Две руки","Выразительность")
        add(intro,text("Раздел: "+categories[family],15,gold,true),8)
        categories.forEachIndexed{i,name->
            if(i!=family)button(intro,name){practiceJournal(i,sourceFilter)}
        }
        val sources=listOf("Все источники","Casio MIDI","Экран")
        add(intro,text("Ввод: "+sources[sourceFilter],15,gold,true),8)
        sources.forEachIndexed{i,name->
            if(i!=sourceFilter)button(intro,name){practiceJournal(family,i)}
        }
        val timingResult=runCatching{progress.timingHistory.all()}
        val expressionResult=runCatching{progress.practiceHistory.all()}
        if(timingResult.isFailure||expressionResult.isFailure)
            add(intro,text("Часть истории не удалось прочитать. Данные не изменены.",14,red),6)
        val timing=timingResult.getOrDefault(emptyMap()).entries.toList().asReversed().filter{(key,_)->
            (family==0||(family==1&&key.family==TimingHistory.Family.RHYTHM)||
                (family==2&&key.family==TimingHistory.Family.READING)||(family==3&&key.family==TimingHistory.Family.DUO))&&
                (sourceFilter==0||(sourceFilter==1&&key.source==Input.MIDI)||(sourceFilter==2&&key.source==Input.TOUCH))
        }
        val expression=if((family==0||family==4)&&sourceFilter!=2)expressionResult.getOrDefault(emptyMap()) else emptyMap()
        add(intro,text("Серий: "+(timing.size+expression.size)+" · записей: "+
            (timing.sumOf{it.value.size}+expression.values.sumOf{it.size}),16,gold,true),10)
        if(timing.isEmpty()&&expression.isEmpty())add(intro,text("Нет сохранённых попыток по выбранным фильтрам.",14,muted),8)
        for((key,attempts) in timing){
            val c=card()
            val mode=when(key.mode){
                TimingHistory.Mode.GUIDED->"с подсказками"
                TimingHistory.Mode.NO_GUIDE->"без подсказок"
                TimingHistory.Mode.QUIET->"исчезающий метроном"
                TimingHistory.Mode.RIGHT->"правая партия"
                TimingHistory.Mode.LEFT->"левая партия"
                TimingHistory.Mode.BOTH->"обе партии"
            }
            val conditions=key.bpm.toString()+" BPM · "+(if(key.source==Input.MIDI)"Casio MIDI" else "Экран")+" · "+mode
            add(c,text(key.exercise,18,gold,true),0)
            add(c,text(conditions,13,muted),4)
            val names=listOf("Общий балл","Ноты","Ритм","Удержание","Показатель зачёта")
            val scores=attempts.map{it.values()}
            journalSummary(c,scores)
            button(c,"Подробнее"){journalDetail(key.exercise,conditions,names,scores,family,sourceFilter)}
        }
        for((p,attempts) in expression){
            val c=card()
            val skill=Game.worlds.flatMap{it.skills}.firstOrNull{Academy.lesson(it).practice==p}
            val name=skill?.title?:p.name
            val conditions="Выразительность · MIDI · прежний формат без темпа"
            add(c,text(name,18,gold,true),0)
            add(c,text(conditions,13,muted),4)
            val names=listOf("Показатель зачёта","Ноты","Ритм","Удержание","Штрих / динамика","Педаль")
            val scores=attempts.map{it.values()}
            journalSummary(c,scores)
            button(c,"Подробнее"){journalDetail(name,conditions,names,scores,family,sourceFilter)}
        }
        button(body,"К практике"){practiceTab()}
    }
    private fun journalSummary(parent:LinearLayout,scores:List<List<Int>>){
        if(scores.isEmpty())return
        val last=scores.last().first()
        add(parent,text("Попыток: "+scores.size+" · последняя: "+last+"% · лучшая: "+scores.maxOf{it.first()}+"%",15),6)
        if(scores.size>1){
            val delta=last-scores[scores.lastIndex-1].first()
            add(parent,text("К предыдущей: "+(if(delta>0)"+" else "")+delta+" п.п.",14,if(delta>0)green else if(delta<0)red else muted),4)
        }
        bar(parent,last,100)
    }
    private fun journalDetail(name:String,conditions:String,names:List<String>,scores:List<List<Int>>,family:Int,sourceFilter:Int){
        page("journalDetail","Динамика",name)
        val c=card()
        add(c,text(conditions,14,muted),0)
        journalSummary(c,scores)
        add(c,text("Попытки в порядке записи, от новой к старой",15,gold,true),10)
        for(i in scores.indices.reversed()){
            val item=card()
            add(item,text("Попытка "+(i+1),17,gold,true),0)
            for((j,score) in scores[i].withIndex()){
                val delta=if(i>0)score-scores[i-1][j] else null
                val suffix=if(delta==null)"" else " · "+(if(delta>0)"+" else "")+delta+" п.п."
                add(item,text(names[j]+": "+score+"%"+suffix,14),4)
                bar(item,score,100)
            }
        }
        button(body,"К дневнику"){practiceJournal(family,sourceFilter)}
    }
    private fun reviewRoute(){''')
p=tests/"TimingHistoryInstrumentedTest.kt"
patch(p,'        assertEquals(80,h.latest().size)','''        assertEquals(80,h.latest().size)
        val before=prefs.getString(TimingHistory.KEY,"[]")
        val snapshot=h.all()
        assertEquals(80,snapshot.size)
        assertEquals(h.latest(),snapshot.mapValues{it.value.last()})
        assertEquals(before,prefs.getString(TimingHistory.KEY,"[]"))''')
p=root/"app/build.gradle.kts"
patch(p,'versionName = "3.8.59-timing-history"','versionName = "3.8.60-journal"')
patch(p,"versionCode = 85","versionCode = 86")
print("3.8.60: read-only practice journal, filters and per-attempt detail.")
