from pathlib import Path
import shutil,runpy
root=Path("KeyQuest-v2.0")
core=root/"core/src/main/kotlin/ru/keyquest/core"
app=root/"app/src/main/java/ru/keyquest/app"
shutil.copyfile("overlays/v42/GuidedConcert.kt",core/"GuidedConcert.kt")
runpy.run_path("overlays/art13/render.py",run_name="__main__")
def patch(path,old,new):
    s=path.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(path),old[:150],s.count(old))
    path.write_text(s.replace(old,new),encoding="utf-8")
patch(core/"GuidedCourse.kt"," + GuidedCreativity.lessons"," + GuidedCreativity.lessons + GuidedConcert.lessons")
p=app/"MainActivity.kt"
patch(p,'        GuidedCreativity.score(s,index)?.let{diagram->','''        GuidedConcert.score(s,index)?.let{diagram->
            lessonPictures(c,listOf(VisualScene(diagram.asset,diagram.caption)))
            ConcertCourse.duos.firstOrNull{it.practice==Academy.lesson(s).practice}?.let{d->
                button(c,"Открыть этюд: "+d.title){duoDetail(d)}
            }
            if(s==Skill.CON_SELECT||s==Skill.CON_ANALYZE||s==Skill.CON_PLAN)button(c,"Репертуар и фрагменты"){readingMenu()}
            if(s==Skill.CON_FINAL)button(c,"Концертный зал"){concertHome()}
        }
        GuidedCreativity.score(s,index)?.let{diagram->''')
patch(p,'            in ExpressionCourse.skills->{','''            in ConcertCourse.skills->{
                add(c,text("Разучи обе партии отдельно, затем вместе. Для практического зачёта используй штатный этюд и Casio; учебные карточки не начисляют зачёт.",16),0)
                ConcertCourse.duos.firstOrNull{it.practice==Academy.lesson(s).practice}?.let{d->
                    button(c,"Открыть этюд: "+d.title,true){duoDetail(d)}
                }
                button(c,"Концертный зал"){concertHome()}
            }
            in ExpressionCourse.skills->{''')
test=root/"tests/CoreTest.kt"
patch(test,'+CreativeCourse.creative,"guided course covers first eleven worlds in order"','+CreativeCourse.creative+ConcertCourse.skills,"guided course covers all twelve worlds in order"')
patch(test,'it.size==880&&it.map{q->q.id}.distinct().size==880},"880 unique guided questions"','it.size==960&&it.map{q->q.id}.distinct().size==960},"960 unique guided questions"')
anchor='    ok(GuidedCreativity.lessons.keys.toList()==CreativeCourse.creative,"ten creative lessons authored in order")'
patch(test,anchor,'''    ok(GuidedConcert.lessons.keys.toList()==ConcertCourse.skills,"ten concert lessons authored in order")
    ok(GuidedCourse.lessons.size==120&&GuidedCourse.lessons.values.sumOf{it.size}==480,"complete guided curriculum")
    ok(ConcertCourse.skills.all{s->GuidedConcert.lessons.getValue(s).indices.all{i->GuidedConcert.score(s,i)!=null}},"all 40 concert steps have score cards")
    ok(ConcertCourse.skills.all{s->Academy.lesson(s).practice==ConcertCourse.lessons.first{it.skill==s}.practice},"concert practice requirements unchanged")
    ok(ConcertCourse.skills.filter{Academy.lesson(it).practice!=null}==listOf(Skill.CON_TECH,Skill.CON_FLOW,Skill.CON_REHEARSE),"three mandatory concert practical credits")
    ok(ConcertCourse.skills.all{s->GuidedCourse.bank(s).size==8&&GuidedCourse.exam(s,Random(9)).all{q->q.explanation in GuidedConcert.lessons.getValue(s).map{it.remember}}},"concert exams linked to authored rules")
    ok(Challenge.values().all{b->Game.questions(b,Random(17)).filter{it.skill in ConcertCourse.skills}.all{it.id.startsWith("guided_")}},"concert boss questions use guided bank")
'''+anchor)
gradle=root/"app/build.gradle.kts"
patch(gradle,'versionName = "3.8.15-creative-guide"','versionName = "3.8.16-concert-guide"')
patch(gradle,"versionCode = 41","versionCode = 42")
print("World 12: 40 guided blocks, 80 questions, 40 score cards; 120 guided lessons.")
