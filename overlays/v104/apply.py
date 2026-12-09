from pathlib import Path
import shutil
root=Path("KeyQuest-v2.0")
core=root/"core/src/main/kotlin/ru/keyquest/core"
app=root/"app/src/main/java/ru/keyquest/app"

def patch(p,old,new):
    s=p.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(p),old[:150],s.count(old))
    p.write_text(s.replace(old,new),encoding="utf-8")

for filename in ("RhythmEditorial.kt","RhythmTransfer.kt"):
    shutil.copyfile("overlays/v104/"+filename,core/filename)

# Keep the original figures and earlier revised exam scenarios and IDs.
patch(core/"GuidedNext.kt",
      'bs.mapIndexed{i,b->NotationEditorial.revise(s,i,GuidedStep(b.title,b.explanation,b.rule,b.action,item(s,i+1,"learn",b.learn,b.rule),item(s,i+1,"check",b.exam,b.rule)))}',
      'bs.mapIndexed{i,b->RhythmEditorial.revise(s,i,NotationEditorial.revise(s,i,GuidedStep(b.title,b.explanation,b.rule,b.action,item(s,i+1,"learn",b.learn,b.rule),item(s,i+1,"check",b.exam,b.rule))))}')

p=app/"MainActivity.kt"
patch(p,'    private fun addIndependentPractice(s:Skill){','''    private fun addRhythmTransfer(s:Skill){
        if(s !in RhythmTransfer.skills)return
        val block=card()
        block.tag="rhythm-transfer"
        add(block,text("Самостоятельный ритм",19,gold,true),0)
        add(block,text("Сначала прочитай запись и прохлопай или сыграй её на одной клавише. Затем раскрой счёт, сравни свою попытку и послушай пример. Без зачёта и XP.",14,muted),6)
        val content=col()
        add(block,content,8)
        var previous:String?=null
        fun show(){
            stopLab()
            val sample=RhythmTransfer.next(s,previous)
            previous=sample.key
            content.removeAllViews()
            add(content,text(sample.prompt,16),0)
            val score=ScoreView(this,listOf(sample.bar),showMeter=true)
            score.tag="rhythm-transfer-score"
            add(content,score,8,158)
            val solution=col().apply{
                tag="rhythm-transfer-solution"
                visibility=View.GONE
            }
            button(content,"Проверить счёт"){
                solution.visibility=View.VISIBLE
            }
            add(solution,text(sample.answer,16),0)
            add(solution,StudyTimelineView(this,sample.bar),8,78)
            add(solution,text("Золотой участок — удержание звука, серый — пауза. При связующей лиге не повторяй атаку.",13,muted),5)
            button(solution,"Послушать пример · четверть = 60 BPM"){
                ensureAudio(solution){
                    stopLab();val token=labToken;val start=System.nanoTime()+100_000_000L
                    for(n in Notation.sounding(sample.bar)){
                        val from=start+n.onset*1_000_000_000L/12
                        val until=start+(n.onset+n.units)*1_000_000_000L/12
                        at(from,token){val stream=audio.note(n.midi,n.velocity);at(until,token){audio.stop(stream)}}
                    }
                }
            }
            add(content,solution,8)
            button(content,"Следующий рисунок"){show()}
        }
        button(block,"Открыть упражнение"){if(previous==null)show()}
    }
    private fun addIndependentPractice(s:Skill){''')
patch(p,'        addReadingTransfer(s)\n    }','        addReadingTransfer(s)\n        addRhythmTransfer(s)\n    }')

test=root/"tests/CoreTest.kt"
patch(test,'    auditNotationEditorial { condition,message -> ok(condition,message) }',
      '    auditNotationEditorial { condition,message -> ok(condition,message) }\n    auditRhythmEditorial { condition,message -> ok(condition,message) }')
with test.open("a",encoding="utf-8") as f:
    f.write(Path("overlays/v104/RhythmEditorialAudit.inc").read_text(encoding="utf-8"))

p=root/"app/build.gradle.kts"
patch(p,'versionName = "3.8.79-notation-editorial"','versionName = "3.8.80-rhythm-editorial"')
patch(p,"versionCode = 105","versionCode = 106")
print("3.8.80: reviewed all 40 rhythm blocks and added 40 independent rhythm cards.")
