from pathlib import Path
import shutil,runpy
root=Path("KeyQuest-v2.0")
core=root/"core/src/main/kotlin/ru/keyquest/core"
app=root/"app/src/main/java/ru/keyquest/app"
shutil.copyfile("overlays/v39/GuidedCasio.kt",core/"GuidedCasio.kt")
runpy.run_path("overlays/art10/render.py",run_name="__main__")
def patch(path,old,new):
    s=path.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(path),old[:150],s.count(old))
    path.write_text(s.replace(old,new),encoding="utf-8")
patch(core/"GuidedCourse.kt"," + GuidedExpression.lessons"," + GuidedExpression.lessons + GuidedCasio.lessons")
p=app/"MainActivity.kt"
patch(p,'        val remember=card();add(remember,text("ЗАПОМНИ",14,gold,true),0);',
'''        GuidedCasio.panel(s,index)?.let{diagram->
            lessonPictures(c,listOf(VisualScene(diagram.asset,diagram.caption)))
            add(c,text("Условная схема панели, не фотография и не считывание состояния Casio.",12,muted),4)
            button(c,"Справочник WK-240"){casioPanel()}
        }
        val remember=card();add(remember,text("ЗАПОМНИ",14,gold,true),0);''')
test=root/"tests/CoreTest.kt"
patch(test,'GuidedCourse.lessons.keys.toList()==Beginner.worlds.flatten()+HandsCourse.skills+HarmonyCourse.skills+ExpressionCourse.skills,"guided course covers first eight worlds in order"','GuidedCourse.lessons.keys.toList()==Beginner.worlds.flatten()+HandsCourse.skills+HarmonyCourse.skills+ExpressionCourse.skills+CreativeCourse.casio,"guided course covers first nine worlds in order"')
patch(test,'it.size==640&&it.map{q->q.id}.distinct().size==640},"640 unique guided questions"','it.size==720&&it.map{q->q.id}.distinct().size==720},"720 unique guided questions"')
anchor='    ok(GuidedExpression.lessons.keys.toList()==ExpressionCourse.skills,"20 ear and expression lessons authored in order")'
patch(test,anchor,'''    ok(GuidedCasio.lessons.keys.toList()==CreativeCourse.casio,"ten Casio guided lessons in world order")
    ok(CreativeCourse.casio.all{s->Academy.lesson(s).practice==null&&GuidedCasio.lessons.getValue(s).indices.all{i->GuidedCasio.panel(s,i)!=null}},"Casio practical requirements unchanged and every step has panel art")
    ok(CreativeCourse.casio.all{s->GuidedCourse.bank(s).size==8&&GuidedCourse.exam(s,Random(9)).all{q->q.explanation in GuidedCasio.lessons.getValue(s).map{it.remember}}},"Casio exams linked to authored rules")
    ok(Challenge.values().all{b->Game.questions(b,Random(17)).filter{it.skill in CreativeCourse.casio}.all{it.id.startsWith("guided_")}},"Casio boss questions use guided bank")
'''+anchor)
gradle=root/"app/build.gradle.kts"
patch(gradle,'versionName = "3.8.12-art-batch09"','versionName = "3.8.13-casio-guide"')
patch(gradle,"versionCode = 38","versionCode = 39")
print("World 9: 40 guided blocks, 80 questions, 40 panel illustrations; legacy question IDs and profile retained.")
