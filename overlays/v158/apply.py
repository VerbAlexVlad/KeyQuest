from pathlib import Path
import shutil, runpy
root=Path("KeyQuest-v2.0")
src=Path("overlays/v158")
runpy.run_path(str(src/"catalog.py"))
app=root/"app/src/main/java/ru/keyquest/app"
core=root/"core/src/main/kotlin/ru/keyquest/core"
shutil.copyfile(src/"MethodCourseLogic.kt",core/"MethodCourseLogic.kt")
shutil.copyfile(src/"MethodTiming.kt",core/"MethodTiming.kt")
shutil.copyfile(src/"MethodEar.kt",core/"MethodEar.kt")
shutil.copyfile(src/"MethodCourseAssetsTest.kt",root/"app/src/androidTest/java/ru/keyquest/app/MethodCourseAssetsTest.kt")
p=app/"MainActivity.kt"
s=p.read_text(encoding="utf-8")
def patch(old,new):
    global s
    assert s.count(old)==1,(old[:150],s.count(old))
    s=s.replace(old,new)
anchor='        button(c,"Новый курс · урок 001 (тест)",true){method001Intro()}'
patch(anchor,anchor+'\n        button(c,"Новый курс · все занятия (предпросмотр)"){methodCourseIntro()}')
anchor='        button(c,"К прежнему пробному курсу"){pilotIntro()}'
patch(anchor,'        button(c,"Все занятия нового курса"){methodCourseIntro()}\n'+anchor)
patch('screen=="method001Task"){','screen=="method001Task"||screen=="methodCourseTask"){')
patch('    private fun pilotIntro(){',(src/"MainActivityMethods.inc").read_text(encoding="utf-8")+'\n    private fun pilotIntro(){')
p.write_text(s,encoding="utf-8")
p=app/"Method001Keys.kt"
s=p.read_text(encoding="utf-8")
old='mapOf(0 to "До",2 to "Ре",4 to "Ми")'
assert s.count(old)==1
p.write_text(s.replace(old,'mapOf(0 to "До",2 to "Ре",4 to "Ми",5 to "Фа",7 to "Соль",9 to "Ля",11 to "Си")'),encoding="utf-8")
g=root/"app/build.gradle.kts"
v=g.read_text(encoding="utf-8")
assert 'versionName = "4.0.15-method001-preview"' in v and "versionCode = 159" in v
g.write_text(v.replace('versionName = "4.0.15-method001-preview"','versionName = "4.0.18-methodcourse-preview"').replace("versionCode = 159","versionCode = 162"),encoding="utf-8")
test=root/"tests/CoreTest.kt"
t=test.read_text(encoding="utf-8")
anchor='    auditMethod001 { condition,message -> ok(condition,message) }'
assert t.count(anchor)==1
t=t.replace(anchor,anchor+'\n    auditMethodCourse { condition,message -> ok(condition,message) }')
t=t.replace(anchor,anchor+'\n    auditMethodTiming { condition,message -> ok(condition,message) }')
t=t.replace(anchor,anchor+'\n    auditMethodEar { condition,message -> ok(condition,message) }')
t+="\n"+(src/"MethodCourseChecks.inc").read_text(encoding="utf-8")+"\n"+(src/"MethodTimingChecks.inc").read_text(encoding="utf-8")+"\n"+(src/"MethodEarChecks.inc").read_text(encoding="utf-8")
test.write_text(t,encoding="utf-8")
print("4.0.18 preview: ear, theory and dictation practice, no course credit.")
