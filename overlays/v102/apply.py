from pathlib import Path
import shutil
root=Path("KeyQuest-v2.0")
core=root/"core/src/main/kotlin/ru/keyquest/core"
app=root/"app/src/main/java/ru/keyquest/app"

def patch(p,old,new):
    s=p.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(p),old[:150],s.count(old))
    p.write_text(s.replace(old,new),encoding="utf-8")

shutil.copyfile("overlays/v102/BeginnerEditorial.kt",core/"BeginnerEditorial.kt")
patch(core/"GuidedCourse.kt",
      "steps.mapIndexed{i,step->CourseTransfer.revise(skill,i,revise(skill,i,step))}",
      "steps.mapIndexed{i,step->BeginnerEditorial.revise(skill,i,CourseTransfer.revise(skill,i,revise(skill,i,step)))}")

# The original beginner sequence used equal-duration playback. Use the same
# production timing as the first scored motif, including its final half note.
p=app/"MainActivity.kt"
patch(p,'button(c,"Послушать пример"){ensureAudio(c){stopLab();playSequence(step.notes){}}}',
      '''button(c,if(s==Skill.FIRST)"Послушать мотив · 50 BPM" else "Послушать пример"){
                ensureAudio(c){
                    stopLab()
                    if(s==Skill.FIRST){
                        val token=labToken
                        val start=System.nanoTime()+100_000_000L
                        for(n in Patterns.forPractice(Practice.FIRST)!!.expected(50)){
                            val from=start+n.startMs*1_000_000L
                            val until=from+n.durationMs*1_000_000L
                            at(from,token){val stream=audio.note(n.note);at(until,token){audio.stop(stream)}}
                        }
                    }else playSequence(step.notes){}
                }
            }''')

# This instruction used to imply that every step requires physical keyboard
# work, even ear and recall activities; allow the appropriate modality.
patch(p,'add(action,text("Выполни на инструменте. Приложение не считывает настройки панели.",12,muted),6)',
      'add(action,text("Выполни упражнение указанным способом. Настройки панели, посадку и пальцы приложение не проверяет.",12,muted),6)')

test=root/"tests/CoreTest.kt"
patch(test,'    auditIndependentPractice { condition,message -> ok(condition,message) }',
      '    auditIndependentPractice { condition,message -> ok(condition,message) }\n    auditBeginnerEditorial { condition,message -> ok(condition,message) }')
with test.open("a",encoding="utf-8") as f:
    f.write(Path("overlays/v102/BeginnerEditorialAudit.inc").read_text(encoding="utf-8"))

p=root/"app/build.gradle.kts"
patch(p,'versionName = "3.8.77-practice-goals"','versionName = "3.8.78-beginner-editorial"')
patch(p,"versionCode = 103","versionCode = 104")
print("3.8.78: 40 beginner explanations, rules, activities and formative questions; production first-motif playback.")
