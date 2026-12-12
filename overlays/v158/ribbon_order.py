from pathlib import Path
import re
root=Path("KeyQuest-v2.0")
src=Path("overlays/v158")
app=root/"app/src/main/java/ru/keyquest/app"
p=app/"MainActivity.kt"
s=p.read_text(encoding="utf-8")
def replace_method(name,file):
    global s
    a=s.index("    private fun "+name+"(){")
    b=s.index("\n    private fun ",a+10)
    s=s[:a]+(src/file).read_text(encoding="utf-8").rstrip()+s[b:]
replace_method("methodCourseIntro","MethodRibbon.inc")
replace_method("method001Intro","MethodFirstGrid.inc")
def once(old,new):
    global s
    assert s.count(old)==1,(old[:150],s.count(old))
    s=s.replace(old,new)
once('        val s=screens[screen-1]\n        routedPage({method001Task(index)}', '''        if(!methodRequireStage("001",screen-1))return
        if(!methodCourseUiFixture){
            val missing=(0 until index).firstOrNull{tasks[it].getString("screen")==sid&&!method001TaskDone(tasks[it])}
            if(missing!=null){
                android.app.AlertDialog.Builder(this).setTitle("Сначала предыдущее задание").setPositiveButton("К заданию"){_,_->method001Task(missing)}.setNegativeButton("Закрыть",null).show()
                return
            }
        }
        val s=screens[screen-1]
        routedPage({method001Task(index)}''')
once('''        button(c,if(index==tasks.lastIndex)"К списку экранов" else "Дальше"){
            if(!finished){active=false;capture?.abort();save("not_checked","Задание оставлено непроверенным.")}
            if(prefs.edit().putInt("cursor",(index+1).coerceAtMost(tasks.lastIndex)).commit()){
                if(index==tasks.lastIndex)method001Intro()else method001Task(index+1)
            }else feedback.text="Не удалось сохранить позицию."
        }''','''        button(c,if(index==tasks.lastIndex)"Завершить уровень" else "Дальше"){
            if(!methodCourseUiFixture&&!method001TaskDone(task)){
                feedback.text="Сначала выполни это задание. Неверный или непроверенный ответ не открывает следующий этап."
                return@button
            }
            val last=index==tasks.lastIndex||tasks[index+1].getString("screen")!=sid
            if(last&&!methodCourseUiFixture){
                if(tasks.any{it.getString("screen")==sid&&!method001TaskDone(it)}){
                    feedback.text="Выполни все задания этого этапа.";return@button
                }
                if(!methodMarkStage("001",screen-1,screens.size)){feedback.text="Не удалось сохранить этап.";return@button}
            }
            if(prefs.edit().putInt("cursor",(index+1).coerceAtMost(tasks.lastIndex)).commit()){
                if(index==tasks.lastIndex)methodCourseIntro()else method001Task(index+1)
            }else feedback.text="Не удалось сохранить позицию."
        }''')
p.write_text(s,encoding="utf-8")
# The old artwork had exactly 120 slots; the new curriculum has 153.
p=app/"RoyalRouteArt.kt"
s=p.read_text(encoding="utf-8")
assert s.count("number in 1..120")==1
p.write_text(s.replace("number in 1..120","number in 1..153"),encoding="utf-8")
# Keep the old first-lesson isolated tests; exercise real order in a separate suite.
tests=root/"app/src/androidTest/java/ru/keyquest/app"
p=tests/"Method001PreviewTest.kt"
s=p.read_text(encoding="utf-8")
needle="    private fun open(a:MainActivity,i:Int){"
assert s.count(needle)==1
s=s.replace(needle,needle+'\n        MainActivity::class.java.getDeclaredField("methodCourseUiFixture").apply{isAccessible=true}.setBoolean(a,true)')
p.write_text(s,encoding="utf-8")
# New production navigation tests replace tests of the removed free-mode layout.
p=tests/"MethodPrimaryCourseTest.kt"
old=p.read_text(encoding="utf-8")
# Retain the distribution retirement and former entry regression tests.
def test_block(name):
    a=old.index("    @Test fun "+name+"(")
    b=old.find("\n    @Test ",a+1)
    if b<0:b=old.rfind("\n}")
    return old[a:b]
new=(src/"MethodRibbonTest.kt").read_text(encoding="utf-8")
new=new.rstrip()[:-1]+test_block("retiredDistributionCannotOpenHistoricalPilotEvenWithFixtureFlag")+"\n"+test_block("formerLessonEntryCannotOpenLegacyCourse")+"\n}\n"
p.write_text(new,encoding="utf-8")
