from pathlib import Path
import shutil
root=Path("KeyQuest-v2.0")
core=root/"core/src/main/kotlin/ru/keyquest/core"
app=root/"app/src/main/java/ru/keyquest/app"
shutil.copyfile("overlays/v101/LessonPracticeGoals.kt",core/"LessonPracticeGoals.kt")

def patch(p,old,new):
    s=p.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(p),old[:150],s.count(old))
    p.write_text(s.replace(old,new),encoding="utf-8")

# A voluntary practice task for every guided lesson, without changing progress.
p=app/"MainActivity.kt"
patch(p,'    private fun guidedSummary(s:Skill,review:Boolean=false){','''    private fun addIndependentPractice(s:Skill){
        val goal=LessonPracticeGoals.get(s)
        val block=card()
        block.tag="independent-practice"
        add(block,text("Самостоятельная проба",19,gold,true),0)
        add(block,text("Попробуй без подсказки. Это тренировка, а не обязательный зачёт.",14,muted),5)
        add(block,text(goal.task,17),9)
        val observation=text(goal.observation,16).apply{
            tag="independent-practice-criteria"
            visibility=View.GONE
            setLineSpacing(dp(3).toFloat(),1f)
        }
        button(block,"Показать критерии самопроверки"){
            observation.visibility=if(observation.visibility==View.VISIBLE)View.GONE else View.VISIBLE
        }
        add(block,observation,8)
        add(block,text("Оцени результат сам. Приложение не подтверждает выполнение этой пробы и не начисляет за неё XP.",13,muted),8)
    }
    private fun guidedSummary(s:Skill,review:Boolean=false){''')
# The recap remains intact; place the independent task before it so the learner
# can try first and consult the rules afterwards.
patch(p,'        page("guidedSummary","Главное из урока",s.title)',
      '        page("guidedSummary","Главное из урока",s.title)\n        addIndependentPractice(s)')
# The same optional practice is accessible for students who already passed theory.
patch(p,'        page("guidedPractical","Практика",s.title)',
      '        page("guidedPractical","Практика",s.title)\n        addIndependentPractice(s)')

test=root/"tests/CoreTest.kt"
patch(test,'    auditFinalCurriculum { condition,message -> ok(condition,message) }',
      '    auditFinalCurriculum { condition,message -> ok(condition,message) }\n    auditIndependentPractice { condition,message -> ok(condition,message) }')
with test.open("a",encoding="utf-8") as f:
    f.write(Path("overlays/v101/PracticeGoalsAudit.inc").read_text(encoding="utf-8"))

p=root/"app/build.gradle.kts"
patch(p,'versionName = "3.8.76-curriculum-review"','versionName = "3.8.77-practice-goals"')
patch(p,"versionCode = 102","versionCode = 103")
print("3.8.77: independent practice and self-check for all 120 lessons; full guardian inventory.")
