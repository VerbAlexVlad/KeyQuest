from pathlib import Path
import shutil
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
tests=root/"app/src/androidTest/java/ru/keyquest/app"

def patch(path,old,new):
    s=path.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(path),old[:150],s.count(old))
    path.write_text(s.replace(old,new),encoding="utf-8")

shutil.copyfile("overlays/v44/GuidedResume.kt",app/"GuidedResume.kt")
shutil.copyfile("overlays/v44/GuidedResumeTest.kt",tests/"GuidedResumeTest.kt")
p=app/"MainActivity.kt"
patch(p,'''    private fun guidedCursor(s:Skill)=guidedPrefs().getInt(s.name,0).coerceIn(0,GuidedCourse.lessons.getValue(s).size)
    private fun guidedSave(s:Skill,n:Int){guidedPrefs().edit().putInt(s.name,n).apply()}''',
'''    private fun guidedResumeStore()=GuidedResume(guidedPrefs())
    private fun guidedCursor(s:Skill)=guidedResumeStore().cursor(s)
    private fun guidedSave(s:Skill,n:Int){guidedResumeStore().save(s,n)}
    private fun guidedContinue(s:Skill){
        val i=guidedCursor(s)
        if(i==GuidedCourse.lessons.getValue(s).size)guidedSummary(s)else guidedExplain(s,i)
    }''')
patch(p,'''        if(passed){
            button(c,if(Academy.practicalPassed(progress.academy,s))"Повторить урок" else "Перейти к практике",true)''',
'''        if(passed){
            if(guidedResumeStore().active(s)){
                val i=guidedCursor(s)
                val label=if(i==steps.size)"Продолжить повторение: итоги" else "Продолжить повторение: шаг "+(i+1)+" из "+steps.size
                button(c,label,true){guidedContinue(s)}
            }
            button(c,if(Academy.practicalPassed(progress.academy,s))"Повторить урок с начала" else "Перейти к практике",true)''')
patch(p,'''        }else button(c,if(guidedCursor(s)>0)"Продолжить с сохранённого шага" else "Начать",true){val i=guidedCursor(s);if(i==steps.size)guidedSummary(s)else guidedExplain(s,i)}''',
'''        }else{
            val i=guidedCursor(s)
            val label=when{
                i==steps.size->"Перейти к итогам"
                guidedResumeStore().active(s)->"Продолжить: шаг "+(i+1)+" из "+steps.size
                else->"Начать"
            }
            button(c,label,true){guidedContinue(s)}
        }
        button(body,"К миру"){worldDetail(Game.worlds.first{ s in it.skills })}''')
patch(p,'''    private fun guidedExplain(s:Skill,index:Int){
        val steps=GuidedCourse.lessons.getValue(s);val step=steps[index]''',
'''    private fun guidedExplain(s:Skill,index:Int){
        val steps=GuidedCourse.lessons.getValue(s);val step=steps[index]
        if(!guidedResumeStore().active(s))guidedSave(s,index)''')
patch(p,'''        if(index>0)button(body,"Предыдущий шаг"){guidedExplain(s,index-1)}''',
'''        if(index>0)button(body,"Предыдущий шаг"){guidedExplain(s,index-1)}
        button(body,"К началу урока (прогресс сохранён)"){guidedStart(s)}''')
patch(p,'''        button(body,"Вернуться к объяснению"){guidedExplain(s,index)}''',
'''        button(body,"Вернуться к объяснению"){guidedExplain(s,index)}
        button(body,"К началу урока (прогресс сохранён)"){guidedStart(s)}''')
patch(p,'''            button(body,"Повторить объяснения"){guidedSave(s,0);guidedExplain(s,0)}''',
'''            button(body,"Повторить объяснения"){guidedSave(s,0);guidedExplain(s,0)}
            button(body,"К началу урока (прогресс сохранён)"){guidedStart(s)}''')
patch(p,'''        if(wrong.isEmpty()){
            guidedSave(s,0)''',
'''        if(wrong.isEmpty()){
            guidedResumeStore().finish(s)''')
gradle=root/"app/build.gradle.kts"
patch(gradle,'versionName = "3.8.17-course-audit"','versionName = "3.8.18-resume-guide"')
patch(gradle,"versionCode = 43","versionCode = 44")
print("Guided resume: independent active marker, legacy cursor migration, explicit navigation and Android tests.")
