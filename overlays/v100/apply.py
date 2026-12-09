from pathlib import Path
import shutil
root=Path("KeyQuest-v2.0")
core=root/"core/src/main/kotlin/ru/keyquest/core"
shutil.copyfile("overlays/v100/CourseTransfer.kt",core/"CourseTransfer.kt")

def patch(p,old,new):
    s=p.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(p),old[:150],s.count(old))
    p.write_text(s.replace(old,new),encoding="utf-8")

# A second independently authored applied scenario per lesson.
p=core/"GuidedCourse.kt"
patch(p,"steps.mapIndexed{i,step->revise(skill,i,step)}",
      "steps.mapIndexed{i,step->CourseTransfer.revise(skill,i,revise(skill,i,step))}")

# The teaching text must distinguish general music theory from the specific
# two-handed exercise. No changes to score notes, finger suggestions or MIDI criteria.
patch(core/"GuidedHands.kt",
      "Партия — последовательность нот, которую играет одна рука.",
      "Партия — музыкальный материал отдельного голоса или исполнителя. В этом учебном этюде у каждой руки своя партия.")
# State the duration unit explicitly in the question, not only in the chapter.
# These anchors are formative checks, independent of the existing applied exam revisions.
patch(core/"GuidedNext.kt","Четвертная нота занимает?|1 долю|2 доли|4 доли",
      "Сколько четвертных долей занимает четвертная нота?|1 долю|2 доли|4 доли")
patch(core/"GuidedNext.kt","Целая нота занимает?|4 доли|2 доли|1 долю",
      "Сколько четвертных долей занимает целая нота?|4 доли|2 доли|1 долю")
patch(core/"GuidedNext.kt","Сколько долей в половинной?|2|1|4",
      "Сколько четвертных долей занимает половинная нота?|2|1|4")
patch(core/"GuidedNext.kt","Половинная с точкой занимает?|3 доли|2 доли|4 доли",
      "Сколько четвертных долей занимает половинная с точкой?|3 доли|2 доли|4 доли")

# A full, post-overlay audit of the actual active and optional banks.
test=root/"tests/CoreTest.kt"
patch(test,"    auditAppliedCourse { condition,message -> ok(condition,message) }",
      "    auditAppliedCourse { condition,message -> ok(condition,message) }\n    auditFinalCurriculum { condition,message -> ok(condition,message) }")
with test.open("a",encoding="utf-8") as f:
    f.write(Path("overlays/v100/CurriculumAudit.inc").read_text(encoding="utf-8"))

p=root/"app/build.gradle.kts"
patch(p,'versionName = "3.8.75-royal-route"','versionName = "3.8.76-curriculum-review"')
patch(p,"versionCode = 101","versionCode = 102")
print("3.8.76: second applied check in every lesson; duration and party terminology; complete final-bank inventory and regression checks.")
