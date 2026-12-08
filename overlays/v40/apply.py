from pathlib import Path
import shutil,runpy
root=Path("KeyQuest-v2.0")
core=root/"core/src/main/kotlin/ru/keyquest/core"
app=root/"app/src/main/java/ru/keyquest/app"
shutil.copyfile("overlays/v40/GuidedReading.kt",core/"GuidedReading.kt")
runpy.run_path("overlays/art11/render.py",run_name="__main__")
def patch(path,old,new):
    s=path.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(path),old[:150],s.count(old))
    path.write_text(s.replace(old,new),encoding="utf-8")
patch(core/"GuidedCourse.kt"," + GuidedCasio.lessons"," + GuidedCasio.lessons + GuidedReading.lessons")
patch(app/"MainActivity.kt",'        GuidedCasio.panel(s,index)?.let{diagram->','''        GuidedReading.score(s,index)?.let{diagram->
            lessonPictures(c,listOf(VisualScene(diagram.asset,diagram.caption)))
        }
        GuidedCasio.panel(s,index)?.let{diagram->''')
test=root/"tests/CoreTest.kt"
patch(test,'+CreativeCourse.casio,"guided course covers first nine worlds in order"','+CreativeCourse.casio+CreativeCourse.reading,"guided course covers first ten worlds in order"')
patch(test,'it.size==720&&it.map{q->q.id}.distinct().size==720},"720 unique guided questions"','it.size==800&&it.map{q->q.id}.distinct().size==800},"800 unique guided questions"')
anchor='    ok(GuidedCasio.lessons.keys.toList()==CreativeCourse.casio,"ten Casio guided lessons in world order")'
patch(test,anchor,'''    ok(GuidedReading.lessons.keys.toList()==CreativeCourse.reading,"ten reading lessons authored in order")
    ok(CreativeCourse.reading.all{s->GuidedReading.lessons.getValue(s).indices.all{i->GuidedReading.score(s,i)!=null}},"all 40 reading steps have score cards")
    ok(CreativeCourse.reading.all{s->Academy.lesson(s).practice==CreativeCourse.lessons.first{it.skill==s}.practice},"reading practical requirements unchanged")
    ok(CreativeCourse.reading.all{s->GuidedCourse.bank(s).size==8&&GuidedCourse.exam(s,Random(9)).all{q->q.explanation in GuidedReading.lessons.getValue(s).map{it.remember}}},"reading exams linked to authored rules")
    ok(Challenge.values().all{b->Game.questions(b,Random(17)).filter{it.skill in CreativeCourse.reading}.all{it.id.startsWith("guided_")}},"reading boss questions use guided bank")
'''+anchor)
gradle=root/"app/build.gradle.kts"
patch(gradle,'versionName = "3.8.13-casio-guide"','versionName = "3.8.14-reading-guide"')
patch(gradle,"versionCode = 39","versionCode = 40")
print("World 10: 40 guided blocks, 80 questions, 40 score cards; existing practice and profile retained.")
