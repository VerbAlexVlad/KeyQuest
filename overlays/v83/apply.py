from pathlib import Path
import shutil
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
tests=root/"app/src/androidTest/java/ru/keyquest/app"
shutil.copyfile("overlays/v83/PracticeCoach.kt",app/"PracticeCoach.kt")
shutil.copyfile("overlays/v83/PracticeCoachInstrumentedTest.kt",tests/"PracticeCoachInstrumentedTest.kt")
def patch(path,old,new):
    s=path.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(path),old[:150],s.count(old))
    path.write_text(s.replace(old,new),encoding="utf-8")
p=app/"MainActivity.kt"
patch(p,'''        val priorities=PracticeReport.priorities(metrics)
        if(priorities.isNotEmpty()){
            add(report,text("В первую очередь: "+priorities.first().name.lowercase(),15,gold,true),10)
            add(report,text(priorities.first().advice,14),4)
        }else if(metrics.isNotEmpty()){
            add(report,text("Все показанные компоненты не ниже 85%.",14,green),8)
        }''','''        val plan=PracticeCoach.plan(metrics)
        if(plan.isNotEmpty()){
            add(report,text("Твой следующий шаг",18,gold,true),12)
            for((i,step) in plan.withIndex()){
                add(report,text((i+1).toString()+". "+step.metric+" · "+step.score+"%",15,gold,true),8)
                add(report,text(step.instruction,14),4)
            }
            add(report,text("После короткой тренировки повтори исходное упражнение в его обычном режиме.",13,muted),8)
        }else if(metrics.isNotEmpty()){
            add(report,text("Все показанные компоненты не ниже 85%.",14,green),8)
            add(report,text("Закрепи результат ещё одним ровным исполнением. Зачёт определяется правилами задания.",13,muted),4)
        }''')
patch(p,'''        add(report,text("Лучший балл среди последних "+comparison.recent.size+": "+comparison.best,16,gold,true),10)''','''        PracticeCoach.recurring(comparison.recent)?.let{weak->
            add(report,text("Навык требует внимания: "+weak.metric,16,gold,true),10)
            add(report,text("Ниже 85% в "+weak.weakAttempts+" из "+weak.examined+" последних попыток этого упражнения, включая текущую. Удели этому навыку отдельную тренировку.",14,muted),4)
        }
        add(report,text("Лучший балл среди последних "+comparison.recent.size+": "+comparison.best,16,gold,true),10)''')
p=root/"app/build.gradle.kts"
patch(p,'versionName = "3.8.56-boss-diagnostics"','versionName = "3.8.57-practice-coach"')
patch(p,"versionCode = 82","versionCode = 83")
print("3.8.57: personalized practice steps and recurring weakness from same-exercise history.")
