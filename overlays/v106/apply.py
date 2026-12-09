from pathlib import Path
import shutil
root=Path("KeyQuest-v2.0")
core=root/"core/src/main/kotlin/ru/keyquest/core"
app=root/"app/src/main/java/ru/keyquest/app"

def patch(p,old,new):
    s=p.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(p),old[:150],s.count(old))
    p.write_text(s.replace(old,new),encoding="utf-8")

for filename in ("TonalityEditorial.kt","TonalityTransfer.kt"):
    shutil.copyfile("overlays/v106/"+filename,core/filename)
patch(core/"GuidedHarmony.kt",
      'bs.mapIndexed{i,b->GuidedStep(b.title,b.explanation,b.rule,b.action,item(s,i+1,"learn",b.learn,b.rule),item(s,i+1,"check",b.exam,b.rule))}',
      'bs.mapIndexed{i,b->TonalityEditorial.revise(s,i,GuidedStep(b.title,b.explanation,b.rule,b.action,item(s,i+1,"learn",b.learn,b.rule),item(s,i+1,"check",b.exam,b.rule)))}')
# Preserve sounded pitches while spelling the transposition into B major.
patch(core/"GuidedHarmony.kt",'"C4 D4 E4 B3 D♭4 E♭4","Сохраняем рисунок мелодии."',
      '"C4 D4 E4 B3 C♯4 D♯4","Перенос из до мажора в си мажор: сохраняем интервалы."')

p=app/"MainActivity.kt"
patch(p,'    private fun addIndependentPractice(s:Skill){','''    private fun addTonalityTransfer(s:Skill){
        if(s !in TonalityTransfer.skills)return
        val block=card()
        block.tag="tonality-transfer"
        add(block,text("Построй самостоятельно",19,gold,true),0)
        add(block,text("Сначала найди ноты на Casio или запиши их на бумаге. Затем раскрой решение и сравни названия, октавы и физические клавиши. Это самостоятельная тренировка, не зачёт.",14,muted),6)
        val content=col()
        add(block,content,8)
        var previous:String?=null
        fun show(){
            stopLab()
            val sample=TonalityTransfer.next(s,previous)
            previous=sample.key
            content.removeAllViews()
            add(content,text(sample.prompt,17),0)
            val solution=col().apply{
                tag="tonality-transfer-solution"
                visibility=View.GONE
            }
            button(content,"Показать решение"){solution.visibility=View.VISIBLE}
            add(solution,text(sample.answer,16),0)
            add(solution,text(sample.notes.joinToString(" → "){it.toString()},16,gold,true),7)
            val pitches=sample.notes.map{it.midi}
            val low=(pitches.minOrNull()!!/12*12).coerceAtLeast(Notes.LOW)
            val high=maxOf(low+12,pitches.maxOrNull()!!).coerceAtMost(Notes.HIGH)
            val keys=KeyboardView(this,low,high,true)
            keys.pressed=pitches.toSet()
            add(solution,keys,7,100)
            add(solution,text("Подсветка показывает нужные клавиши, не порядок атак. Энгармонические имена могут отличаться от подписей клавиатуры.",13,muted),5)
            if(sample.kind=="fingers")add(solution,text("Пальцы: "+sample.parameter.replace(",","–")+". Проверь их сам.",15,gold,true),6)
            button(solution,"Послушать решение"){
                ensureAudio(solution){stopLab();playSequence(pitches){}}
            }
            add(content,solution,8)
            button(content,"Следующее задание"){show()}
        }
        button(block,"Открыть упражнение"){if(previous==null)show()}
    }
    private fun addIndependentPractice(s:Skill){''')
patch(p,'        addRhythmTransfer(s)\n    }','        addRhythmTransfer(s)\n        addTonalityTransfer(s)\n    }')

test=root/"tests/CoreTest.kt"
patch(test,'    auditHandsEditorial { condition,message -> ok(condition,message) }',
      '    auditHandsEditorial { condition,message -> ok(condition,message) }\n    auditTonalityEditorial { condition,message -> ok(condition,message) }')
with test.open("a",encoding="utf-8") as f:
    f.write(Path("overlays/v106/TonalityEditorialAudit.inc").read_text(encoding="utf-8"))
p=root/"app/build.gradle.kts"
patch(p,'versionName = "3.8.81-hands-editorial"','versionName = "3.8.82-tonality-editorial"')
patch(p,"versionCode = 107","versionCode = 108")
print("3.8.82: reviewed 40 tonality blocks, corrected written transposition, added 40 construction cards.")
