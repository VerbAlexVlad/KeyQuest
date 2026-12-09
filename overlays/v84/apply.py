from pathlib import Path
import shutil
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
tests=root/"app/src/androidTest/java/ru/keyquest/app"
shutil.copyfile("overlays/v84/ReviewRoute.kt",app/"ReviewRoute.kt")
shutil.copyfile("overlays/v84/ReviewRouteInstrumentedTest.kt",tests/"ReviewRouteInstrumentedTest.kt")
def patch(path,old,new):
    s=path.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(path),old[:150],s.count(old))
    path.write_text(s.replace(old,new),encoding="utf-8")
p=app/"MainActivity.kt"
patch(p,'button(c,"Личный план повторения"){dailyPlan()}','button(c,"Личный план повторения"){dailyPlan()};button(c,"Маршрут по моим ошибкам"){reviewRoute()}')
patch(p,'    private fun guidedNotes(){','''    private fun reviewRoute(){
        val a=progress.academy
        val theory=ReviewRoute.theory(a)
        val practical=ReviewRoute.practical(a){p->runCatching{progress.practiceHistory.attempts(p)}.getOrDefault(emptyList())}
        page("reviewRoute","Маршрут повторения","Твои ошибки · доступные уроки")
        val intro=card()
        add(intro,text("Персональное повторение",20,gold,true),0)
        add(intro,text("Подбор по сохранённым ошибкам в теории и последним записанным попыткам выразительных упражнений. Открытие карточки не меняет позицию в уроке или XP.",14,muted),5)
        val t=card()
        add(t,text("Теория · "+theory.size+" тем для повторения",18,gold,true),0)
        if(theory.isEmpty())add(t,text("Нет сохранённых ошибок в доступных уроках.",14,muted),6)
        for(target in theory.take(6)){
            val name=target.step?.let{GuidedCourse.lessons.getValue(target.skill)[it].title}?:target.question!!.prompt
            add(t,text("Урок "+Beginner.level(target.skill)+" · "+target.skill.title,13,muted),9)
            button(t,name+" · ошибки: "+target.count){reviewRouteDetail(target)}
        }
        if(theory.size>6)add(t,text("Показаны первые 6 из "+theory.size+" по числу сохранённых ошибок.",13,muted),8)
        val p=card()
        add(p,text("Практика",18,gold,true),0)
        if(practical.isEmpty())add(p,text("Нет слабых показателей в последних сохранённых попытках доступных упражнений. Это не оценка всех навыков.",14,muted),6)
        for(target in practical.take(3)){
            add(p,text("Урок "+Beginner.level(target.skill)+" · "+target.skill.title,16,gold,true),10)
            add(p,text(target.advice.metric+" · "+target.advice.score+"%",15),4)
            add(p,text(target.advice.instruction,14,muted),4)
            button(p,"К упражнению"){studyLesson(target.skill)}
        }
        if(practical.size>3)add(p,text("Показаны 3 наиболее слабых упражнения из "+practical.size+".",13,muted),8)
        button(body,"К личному плану повторения"){dailyPlan()}
        button(body,"К практике"){practiceTab()}
    }
    private fun reviewRouteDetail(target:ReviewRoute.Theory){
        val s=target.skill
        if(!Academy.open(progress.academy,s)){reviewRoute();return}
        page("reviewRouteDetail","Повторение","Урок "+Beginner.level(s)+" · "+s.title)
        val c=card()
        val index=target.step
        if(index!=null){
            val step=GuidedCourse.lessons.getValue(s)[index]
            add(c,text(step.title,22,gold,true),0)
            add(c,text(step.explanation),8)
            add(c,text("Запомни: "+step.remember,16,gold,true),8)
            add(c,text("Попробуй: "+step.action),8)
            add(c,text(step.check.prompt,17,gold,true),12)
            val answer=text("",16,green)
            button(c,"Показать ответ"){answer.text=step.check.answer+"\\n"+step.check.explanation}
            add(c,answer,4)
        }else{
            val q=target.question!!
            add(c,text(q.prompt,20,gold,true),0)
            val answer=text("",16,green)
            button(c,"Показать ответ"){answer.text=q.answer+"\\n"+q.explanation}
            add(c,answer,6)
        }
        add(c,text("Это повторение без зачёта. Чтобы проверить знания, открой обычный урок.",13,muted),8)
        button(body,"Открыть урок",true){studyLesson(s)}
        button(body,"К маршруту"){reviewRoute()}
    }
    private fun guidedNotes(){''')
p=root/"app/build.gradle.kts"
patch(p,'versionName = "3.8.57-practice-coach"','versionName = "3.8.58-review-route"')
patch(p,"versionCode = 83","versionCode = 84")
print("3.8.58: read-only personalized review route based on saved theory errors and actual practice reports.")
