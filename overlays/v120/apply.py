from pathlib import Path
root=Path("KeyQuest-v2.0")
tests=root/"app/src/androidTest/java/ru/keyquest/app"

def patch(p,old,new):
    s=p.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(p),old[:150],s.count(old))
    p.write_text(s.replace(old,new),encoding="utf-8")

# allViews() returns a Sequence, not a Collection.
patch(tests/"NavigationInstrumentedTest.kt",
      "views().filterIsInstance<LessonModeMark>().size",
      "views().filterIsInstance<LessonModeMark>().count()")

# Include both supported input modes in the credit audit, independently of the
# existing simulated campaign. The table is a review inventory, not a claim
# that all practice content is pedagogically correct or physically verified.
p=root/"tests/CoreTest.kt"
patch(p,"    auditExpressionTransitions { condition,message -> ok(condition,message) }",
      "    auditExpressionTransitions { condition,message -> ok(condition,message) }\n    auditPracticeInputModes { condition,message -> ok(condition,message) }")
with p.open("a",encoding="utf-8") as f:
    f.write("""
private fun auditPracticeInputModes(ok:(Boolean,String)->Unit){
    val now=100L*DAY_MS
    val known=Mastery(attempts=1,lastScore=100,best=100,due=now+DAY_MS,last=now,passed=true)
    val rows=mutableListOf("lesson\\tskill\\tpractice\\tmode\\ttouch_84\\ttouch_85\\tmidi_84\\tmidi_85\\tindependent_task")
    for((i,s) in Game.worlds.flatMap{it.skills}.withIndex()){
        val l=Academy.lesson(s)
        val p=l.practice
        val state=AcademyState(mastery=mapOf(s to known))
        val goal=LessonPracticeGoals.get(s)
        val results=mutableListOf<String>()
        val mode=if(l.midiRequired)"MIDI" else if(p!=null)"BOTH" else "BOOK"
        ok(!l.midiRequired||p!=null,"MIDI lesson has practice "+s.name)
        if(p==null){
            ok(Academy.practicalPassed(state,s),"no extra evidence for theory-only lesson "+s.name)
            repeat(4){results.add("N/A")}
        }else{
            for(input in listOf(Input.TOUCH,Input.MIDI)){
                for(score in listOf(84,85)){
                    val updated=Academy.practice(state,p,input,score,now)
                    val passed=Academy.practicalPassed(updated,s)
                    results.add(passed.toString())
                    val expected=score>=85&&(!l.midiRequired||input==Input.MIDI)
                    ok(passed==expected,"practice mode "+s.name+" "+input+" "+score)
                }
            }
        }
        rows+=(listOf((i+1).toString(),s.name,p?.name?:"NONE",mode)+results+
            listOf(goal.task.replace('\\t',' ').replace('\\n',' '))).joinToString("\\t")
    }
    val directory=System.getenv("KEYQUEST_COURSE_AUDIT_DIR")
    if(!directory.isNullOrBlank()){
        val dir=java.io.File(directory);dir.mkdirs()
        java.io.File(dir,"36-practice-input-mode-matrix.tsv").writeText("\\uFEFF"+rows.joinToString("\\n")+"\\n",Charsets.UTF_8)
    }
}
""".replace("replace('\t',' ').replace('\n',' ')","replace('\\t',' ').replace('\\n',' ')"))
p=root/"app/build.gradle.kts"
patch(p,'versionName = "3.8.95-route-fix"','versionName = "3.8.96-practice-mode-audit"')
patch(p,"versionCode = 121","versionCode = 122")
print("3.8.96: sequence count correction and practice mode credit matrix.")
