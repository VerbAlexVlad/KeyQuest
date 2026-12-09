from pathlib import Path
import shutil
root=Path("KeyQuest-v2.0")
core=root/"core/src/main/kotlin/ru/keyquest/core"
app=root/"app/src/main/java/ru/keyquest/app"

def patch(p,old,new):
    s=p.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(p),old[:150],s.count(old))
    p.write_text(s.replace(old,new),encoding="utf-8")

for filename in ("NotationEditorial.kt","ReadingTransfer.kt"):
    shutil.copyfile("overlays/v103/"+filename,core/filename)

# Revise the original authoritative notation teaching data before the
# previously applied exam scenarios. Keep the existing figure definitions.
patch(core/"GuidedNext.kt",
      'bs.mapIndexed{i,b->GuidedStep(b.title,b.explanation,b.rule,b.action,item(s,i+1,"learn",b.learn,b.rule),item(s,i+1,"check",b.exam,b.rule))}',
      'bs.mapIndexed{i,b->NotationEditorial.revise(s,i,GuidedStep(b.title,b.explanation,b.rule,b.action,item(s,i+1,"learn",b.learn,b.rule),item(s,i+1,"check",b.exam,b.rule)))}')

p=app/"MainActivity.kt"
patch(p,'    private fun addIndependentPractice(s:Skill){','''    private fun addReadingTransfer(s:Skill){
        if(s !in ReadingTransfer.skills)return
        val block=card()
        block.tag="reading-transfer"
        add(block,text("Самостоятельное чтение",19,gold,true),0)
        add(block,text("Новая нотная запись без подписей клавиш и предварительного аудио. Сначала прочитай и сыграй, затем проверь себя. Это дополнительная тренировка, не зачёт.",14,muted),6)
        val content=col()
        add(block,content,8)
        var previous:String?=null
        fun show(){
            val sample=ReadingTransfer.next(s,previous)
            previous=sample.key
            content.removeAllViews()
            add(content,text(sample.instruction,16),0)
            val score=ScoreView(this,sample.bars,showMeter=sample.showMeter)
            score.tag="reading-transfer-score"
            add(content,score,8,if(sample.bars.size==2)250 else 158)
            val answer=text(sample.answer,16).apply{
                tag="reading-transfer-answer"
                visibility=View.GONE
            }
            button(content,"Проверить ноты"){
                answer.visibility=View.VISIBLE
            }
            add(content,answer,6)
            button(content,"Следующая запись"){show()}
        }
        button(block,"Открыть упражнение"){
            if(previous==null)show()
        }
    }
    private fun addIndependentPractice(s:Skill){''')
patch(p,'        add(block,text("Оцени результат сам. Приложение не подтверждает выполнение этой пробы и не начисляет за неё XP.",13,muted),8)',
      '        add(block,text("Оцени результат сам. Приложение не подтверждает выполнение этой пробы и не начисляет за неё XP.",13,muted),8)\n        addReadingTransfer(s)')

test=root/"tests/CoreTest.kt"
patch(test,'    auditBeginnerEditorial { condition,message -> ok(condition,message) }',
      '    auditBeginnerEditorial { condition,message -> ok(condition,message) }\n    auditNotationEditorial { condition,message -> ok(condition,message) }')
with test.open("a",encoding="utf-8") as f:
    f.write(Path("overlays/v103/NotationEditorialAudit.inc").read_text(encoding="utf-8"))

p=root/"app/build.gradle.kts"
patch(p,'versionName = "3.8.78-beginner-editorial"','versionName = "3.8.79-notation-editorial"')
patch(p,"versionCode = 104","versionCode = 105")
print("3.8.79: all 40 notation blocks revised; independent unlabelled reading cards for ten lessons.")
