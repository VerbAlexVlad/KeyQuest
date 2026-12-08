from pathlib import Path
root=Path("KeyQuest-v2.0")
core=root/"core/src/main/kotlin/ru/keyquest/core"
app=root/"app/src/main/java/ru/keyquest/app"

def patch(path,old,new):
    s=path.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(path),old[:150],s.count(old))
    path.write_text(s.replace(old,new),encoding="utf-8")

# Test questions are shuffled. Resume at the earliest missed lesson step, not
# the first question encountered in the randomized test.
patch(core/"GuidedCourse.kt",
      '    fun contains(s:Skill)=s in lessons',
      '''    fun firstReviewStep(s:Skill,missedIds:Set<String>):Int? =
        lessons[s]?.indexOfFirst{it.check.id in missedIds || it.practice.id in missedIds}?.takeIf{it>=0}
    fun contains(s:Skill)=s in lessons''')
patch(app/"MainActivity.kt",
      '            button(c,"Повторить первый ошибочный шаг",true){val i=GuidedCourse.lessons.getValue(s).indexOfFirst{it.check.id==wrong.first().first.id}.coerceAtLeast(0);guidedSave(s,i);guidedExplain(s,i)}',
      '''            val reviewIndex=GuidedCourse.firstReviewStep(s,wrong.map{it.first.id}.toSet())?:0
            guidedSave(s,reviewIndex)
            button(c,"Повторить первый ошибочный шаг",true){guidedExplain(s,reviewIndex)}''')

# Audit all 120 lessons, not just recently added worlds.
test=root/"tests/CoreTest.kt"
s=test.read_text(encoding="utf-8")
idx=s.rfind("    println(")
assert idx>0
s=s[:idx]+'''    for((skill,steps) in GuidedCourse.lessons){
        val bank=GuidedCourse.bank(skill)
        ok(steps.size==4&&bank.size==8,"audit: four steps and eight questions "+skill.name)
        ok(steps.all{it.title.isNotBlank()&&it.explanation.isNotBlank()&&it.remember.isNotBlank()&&it.action.isNotBlank()},"audit: complete instructions "+skill.name)
        ok(bank.all{q->q.skill==skill&&q.prompt.isNotBlank()&&q.explanation.isNotBlank()&&q.options.size>=2&&q.options.all{it.isNotBlank()}&&q.options.distinct().size==q.options.size&&q.options.count{it==q.answer}==1},"audit: valid choices "+skill.name)
        val byId=steps.map{it.check}.associateBy{it.id}
        for(seed in 0..15){
            val exam=GuidedCourse.exam(skill,Random(seed))
            ok(exam.size==4&&exam.map{it.id}.toSet()==byId.keys&&exam.all{q->val original=byId.getValue(q.id);q.answer==original.answer&&q.options.toSet()==original.options.toSet()&&q.explanation==original.explanation},"audit: shuffled exam preserves answers "+skill.name+" seed "+seed)
        }
        for(i in steps.indices){
            ok(GuidedCourse.firstReviewStep(skill,setOf(steps[i].check.id))==i,"audit: single-error review "+skill.name+" step "+i)
        }
        ok(GuidedCourse.firstReviewStep(skill,linkedSetOf(steps.last().check.id,steps[1].check.id))==1,"audit: earliest review independent of question order "+skill.name)
        ok(GuidedCourse.firstReviewStep(skill,emptySet())==null&&GuidedCourse.firstReviewStep(skill,setOf("unknown_question_id"))==null,"audit: no unrelated review "+skill.name)
    }
'''+s[idx:]
test.write_text(s,encoding="utf-8")

# Every possible guided error ID must survive profile serialization together
# with legacy questions. Existing wrong-answer / retry test is retained.
test=root/"app/src/androidTest/java/ru/keyquest/app/ProgressInstrumentedTest.kt"
patch(test,
      '            val guided=GuidedCourse.bank(skill).first()\n            val legacy=Academy.bank(skill).first()\n            val errors=mapOf(guided.id to 2,legacy.id to 3)',
      '''            val legacy=Academy.bank(skill).first()
            val errors=GuidedCourse.bank(skill).associate{it.id to 2}+(legacy.id to 3)''')
gradle=root/"app/build.gradle.kts"
patch(gradle,'versionName = "3.8.16-concert-guide"','versionName = "3.8.17-course-audit"')
patch(gradle,"versionCode = 42","versionCode = 43")
print("Course audit: 120 lessons, 960 guided IDs, earliest-error resume.")
