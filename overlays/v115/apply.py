from pathlib import Path
import shutil,re
root=Path("KeyQuest-v2.0")
core=root/"core/src/main/kotlin/ru/keyquest/core"
app=root/"app/src/main/java/ru/keyquest/app"

def patch(p,old,new):
    s=p.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(p),old[:150],s.count(old))
    p.write_text(s.replace(old,new),encoding="utf-8")

shutil.copyfile("overlays/v115/CourseProgress.kt",core/"CourseProgress.kt")
p=core/"Game.kt"
patch(p,'GUARDIAN("Страж клавиатуры",setOf(Skill.SETUP,Skill.LETTER,Skill.KEY),listOf(Skill.SETUP,Skill.LETTER,Skill.KEY),14,200)',
      'GUARDIAN("Страж клавиатуры",Beginner.worlds[0].toSet(),listOf(Skill.SETUP,Skill.LETTER,Skill.KEY),14,200)')
s=p.read_text(encoding="utf-8")
line=next(x for x in s.splitlines() if x.strip().startswith("fun eligible("))
m=re.fullmatch(r'    fun eligible\(a:AcademyState,g:GameState,c:Challenge\)=c\.required\.all\{Academy\.completed\(a,it\)\}&&\((when\(c\)\{.*\})\.all\{won\(g,it\)\}\)',line)
assert m,line
patch(p,line,
      '    fun missingLessons(a:AcademyState,c:Challenge)=worlds.flatMap{it.skills}.filter{it in c.required&&!Academy.completed(a,it)}\n'
      '    fun missingBattles(g:GameState,c:Challenge):List<Challenge>=('+m.group(1)+').filterNot{won(g,it)}\n'
      '    fun eligible(a:AcademyState,g:GameState,c:Challenge)=missingLessons(a,c).isEmpty()&&missingBattles(g,c).isEmpty()'
      .replace("List<Challenge>=","List<Challenge> = "))
# Kotlin needs a space before '=' following a generic type.
s=p.read_text(encoding="utf-8").replace("List<Challenge>=","List<Challenge> = ")
p.write_text(s,encoding="utf-8")

# A readiness-aware plan; preserve the old three-argument API for existing callers.
p=core/"Academy.kt"
s=p.read_text(encoding="utf-8")
line=next(x for x in s.splitlines() if x.strip().startswith("fun plan(state:AcademyState,"))
assert "due(state,now)" in line and "practicalPassed" in line
patch(p,line,'    fun plan(state:AcademyState,now:Long,minutes:Int,midiReady:Boolean=true):List<Skill> = CourseProgress.plan(state,now,minutes,midiReady)')

# Persist only the actual complete guided exam, never a partial or forged set.
p=app/"Progress.kt"
patch(p,'        val updated=Academy.record(academy,skill,items,answers,elapsed,System.currentTimeMillis(),diagnostic)',
      '        if(!diagnostic&&!CourseProgress.isCurrentExam(skill,items))return false\n        val updated=Academy.record(academy,skill,items,answers,elapsed,System.currentTimeMillis(),diagnostic)')

p=app/"MainActivity.kt"
patch(p,'Academy.plan(state,System.currentTimeMillis(),studyMinutes)','Academy.plan(state,System.currentTimeMillis(),studyMinutes,midi.ready)')
patch(p,'else if(!Academy.practicalPassed(state,s))"Нужно практическое подтверждение" else "Свободное повторение",14,muted));button(v,"Начать",true){studyLesson(s)}',
      'else if(!Academy.practicalPassed(state,s))if(Academy.lesson(s).midiRequired&&!midi.ready)"Нужен подключённый Casio для зачёта" else "Нужно практическое подтверждение" else "Свободное повторение",14,muted));button(v,if(s in due&&Academy.theoryPassed(state,s))"Проверить знания" else "Начать",true){if(s in due&&Academy.theoryPassed(progress.academy,s))beginStudy(s,false)else studyLesson(s)}')
patch(p,'''else campaignHint(b.title,if(Game.won(progress.game,b))"Испытание уже пройдено."
                                else "Освой необходимые уроки и предыдущие испытания, чтобы открыть этот этап.",
                                Game.won(progress.game,b))''',
      '''else {
                                val blockers=CourseProgress.bossBlockers(progress.academy,progress.game,b)
                                val prefix=if(Game.won(progress.game,b))"Прежняя победа и XP сохранены. Для новой попытки:\\n" else "Для допуска:\\n"
                                campaignHint(b.title,prefix+blockers.joinToString("\\n"),Game.won(progress.game,b))
                            }''')

# Update the original small guardian fixture to model all ten completed lessons.
# Keep historical battle shape (12 theory, 14 MIDI), so saved victories decode unchanged.
test=root/"tests/CoreTest.kt"
patch(test,'    ok(guide.won&&keyBattle.won&&Game.eligible(midi,g2,Challenge.GUARDIAN),"mini boss victories unlock main boss")',
'''    ok(guide.won&&keyBattle.won&&!Game.eligible(midi,g2,Challenge.GUARDIAN),"mini boss victories alone cannot skip seven lessons")
    var guardianReady=midi.copy(mastery=midi.mastery+Game.worlds.first().skills.associateWith{Mastery(attempts=1,lastScore=100,best=100,passed=true)})
    for(s in Game.worlds.first().skills){
        val l=Academy.lesson(s)
        l.practice?.let{pr->guardianReady=Academy.practice(guardianReady,pr,if(l.midiRequired)Input.MIDI else Input.TOUCH,100,now)}
    }
    ok(Game.eligible(guardianReady,g2,Challenge.GUARDIAN),"all first-world lessons and mini bosses unlock guardian")''')
patch(test,'    val g3=Game.record(midi,g2,boss);val g4=Game.record(midi,g3,boss)',
           '    val g3=Game.record(guardianReady,g2,boss);val g4=Game.record(guardianReady,g3,boss)')
patch(test,'ok(boss.won&&Game.xp(midi,g3)==450&&Game.level(midi,g3)==5,"boss victory reward and level")',
           'ok(boss.won&&Game.xp(guardianReady,g3)==800&&Game.level(guardianReady,g3)==9,"boss victory reward and level")')
patch(test,'ok(Game.xp(midi,g3)==Game.xp(midi,g4)&&g4.history.size==4,"repeat victory saved but cannot farm XP")',
           'ok(Game.xp(guardianReady,g3)==Game.xp(guardianReady,g4)&&g4.history.size==4,"repeat victory saved but cannot farm XP")')
patch(test,'ok(Game.xp(midi,Game.record(midi,g4,failBoss))==450,"failed retry does not remove XP")',
           'ok(Game.xp(guardianReady,Game.record(guardianReady,g4,failBoss))==800,"failed retry does not remove XP")')
patch(test,'    auditCurriculumIntegrity { condition,message -> ok(condition,message) }',
           '    auditCurriculumIntegrity { condition,message -> ok(condition,message) }\n    auditProgression { condition,message -> ok(condition,message) }')
with test.open("a",encoding="utf-8") as f:
    f.write(Path("overlays/v115/ProgressionAudit.inc").read_text(encoding="utf-8"))
p=root/"app/build.gradle.kts"
patch(p,'versionName = "3.8.90-course-integrity"','versionName = "3.8.91-progression-audit"')
patch(p,"versionCode = 116","versionCode = 117")
print("3.8.91: complete first-world guardian gate, exact guided exam persistence, readiness-aware review plan and full progression audit.")
