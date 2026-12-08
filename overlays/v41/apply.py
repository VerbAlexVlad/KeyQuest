from pathlib import Path
import shutil,runpy
root=Path("KeyQuest-v2.0")
core=root/"core/src/main/kotlin/ru/keyquest/core"
app=root/"app/src/main/java/ru/keyquest/app"
shutil.copyfile("overlays/v41/GuidedCreativity.kt",core/"GuidedCreativity.kt")
runpy.run_path("overlays/art12/render.py",run_name="__main__")
def patch(path,old,new):
    s=path.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(path),old[:150],s.count(old))
    path.write_text(s.replace(old,new),encoding="utf-8")
patch(core/"GuidedCourse.kt"," + GuidedReading.lessons"," + GuidedReading.lessons + GuidedCreativity.lessons")
patch(app/"MainActivity.kt",'        GuidedReading.score(s,index)?.let{diagram->','''        GuidedCreativity.score(s,index)?.let{diagram->
            lessonPictures(c,listOf(VisualScene(diagram.asset,diagram.caption)))
        }
        GuidedReading.score(s,index)?.let{diagram->''')
test=root/"tests/CoreTest.kt"
patch(test,'+CreativeCourse.reading,"guided course covers first ten worlds in order"','+CreativeCourse.reading+CreativeCourse.creative,"guided course covers first eleven worlds in order"')
patch(test,'it.size==800&&it.map{q->q.id}.distinct().size==800},"800 unique guided questions"','it.size==880&&it.map{q->q.id}.distinct().size==880},"880 unique guided questions"')
anchor='    ok(GuidedReading.lessons.keys.toList()==CreativeCourse.reading,"ten reading lessons authored in order")'
patch(test,anchor,'''    ok(GuidedCreativity.lessons.keys.toList()==CreativeCourse.creative,"ten creative lessons authored in order")
    ok(CreativeCourse.creative.all{s->GuidedCreativity.lessons.getValue(s).indices.all{i->GuidedCreativity.score(s,i)!=null}},"all 40 creative steps have score cards")
    ok(CreativeCourse.creative.all{s->Academy.lesson(s).practice==CreativeCourse.lessons.first{it.skill==s}.practice},"creative practical requirements unchanged")
    ok(CreativeCourse.creative.all{s->GuidedCourse.bank(s).size==8&&GuidedCourse.exam(s,Random(9)).all{q->q.explanation in GuidedCreativity.lessons.getValue(s).map{it.remember}}},"creative exams linked to authored rules")
    ok(Challenge.values().all{b->Game.questions(b,Random(17)).filter{it.skill in CreativeCourse.creative}.all{it.id.startsWith("guided_")}},"creative boss questions use guided bank")
'''+anchor)
gradle=root/"app/build.gradle.kts"
patch(gradle,'versionName = "3.8.14-reading-guide"','versionName = "3.8.15-creative-guide"')
patch(gradle,"versionCode = 40","versionCode = 41")
print("World 11: 40 guided blocks, 80 questions, 40 score cards; existing practice and profile retained.")
