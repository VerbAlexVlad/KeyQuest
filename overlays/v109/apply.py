from pathlib import Path
import shutil
root=Path("KeyQuest-v2.0")
core=root/"core/src/main/kotlin/ru/keyquest/core"
app=root/"app/src/main/java/ru/keyquest/app"

def patch(p,old,new):
    s=p.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(p),old[:150],s.count(old))
    p.write_text(s.replace(old,new),encoding="utf-8")

for filename in ("ExpressionEditorial.kt","ExpressionCompare.kt"):
    shutil.copyfile("overlays/v109/"+filename,core/filename)
patch(core/"GuidedExpression.kt",
      'blocks.mapValues{(s,bs)->bs.mapIndexed{i,b->EarEditorial.revise(s,i,b.step)}}',
      'blocks.mapValues{(s,bs)->bs.mapIndexed{i,b->ExpressionEditorial.revise(s,i,EarEditorial.revise(s,i,b.step))}}')

p=app/"MainActivity.kt"
patch(p,'    private fun addIndependentPractice(s:Skill){','''    private fun addExpressionCompare(s:Skill){
        if(s !in ExpressionCompare.skills)return
        val block=card()
        block.tag="expression-compare"
        add(block,text("Сравни два исполнения",19,gold,true),0)
        add(block,text("Один мотив, два варианта. Сначала послушай A и B, затем сыграй их сам. Сравнение не начисляет XP и не заменяет MIDI-зачёт.",14,muted),6)
        val content=col()
        add(block,content,8)
        fun show(index:Int){
            stopLab()
            val sample=ExpressionCompare.bank(s)[index]
            content.removeAllViews()
            add(content,text("Пример "+(index+1)+" из "+ExpressionCompare.bank(s).size+" · "+sample.title,16,gold,true),0)
            add(content,text(sample.task,15),6)
            val status=text("Выбери A или B.",13,muted)
            add(content,status,6)
            for((name,f) in listOf("A" to sample.a,"B" to sample.b)){
                val panel=col()
                add(panel,text("Исполнение "+name,16,gold,true),0)
                val timeline=ExpressionTimelineView(this,f)
                add(panel,timeline,6,if(sample.kind=="pedal")155 else 115)
                button(panel,"Послушать "+name){
                    ensureAudio(panel){
                        if(panel.isAttachedToWindow){
                            stopLab();val token=labToken;val start=System.nanoTime()+120_000_000L
                            status.text="Звучит "+name
                            var cursor=0L
                            for((i,t) in f.tones.withIndex()){
                                val onset=cursor
                                val from=start+onset*1_000_000L
                                at(from,token){
                                    timeline.active=i
                                    val streams=t.notes.map{audio.note(it,t.velocity)}
                                    val release=onset+t.hold
                                    val down=f.pedal.lastOrNull{it.ms<=release}?.down==true
                                    val until=if(down)f.pedal.firstOrNull{it.ms>release&&!it.down}?.ms?:release else release
                                    at(start+until*1_000_000L,token){streams.forEach{audio.stop(it)}}
                                }
                                cursor+=t.slot
                            }
                            at(start+cursor*1_000_000L,token){
                                timeline.active=-1
                                status.text="Исполнение "+name+" закончено. Сравни с другим вариантом."
                            }
                        }
                    }
                }
                add(content,panel,9)
            }
            button(content,"Остановить звук"){stopLab();status.text="Звук остановлен."}
            if(sample.kind=="pedal")add(content,text("Звучание сустейна в телефоне приблизительное. На дорожке показаны события CC64, а не акустическая запись. Проверь эффект на своём инструменте.",13,muted),6)
            val feedback=text(sample.observation,15).apply{visibility=View.GONE}
            button(content,"На что обратить внимание"){feedback.visibility=View.VISIBLE}
            add(content,feedback,7)
            button(content,"Другой пример"){show((index+1)%ExpressionCompare.bank(s).size)}
        }
        var opened=false
        button(block,"Открыть упражнение"){if(!opened){opened=true;show(0)}}
    }
    private fun addIndependentPractice(s:Skill){''')
patch(p,'        addEarTransfer(s)\n    }','        addEarTransfer(s)\n        addExpressionCompare(s)\n    }')

test=root/"tests/CoreTest.kt"
patch(test,'    auditEarEditorial { condition,message -> ok(condition,message) }',
      '    auditEarEditorial { condition,message -> ok(condition,message) }\n    auditExpressionEditorial { condition,message -> ok(condition,message) }')
with test.open("a",encoding="utf-8") as f:
    f.write(Path("overlays/v109/ExpressionEditorialAudit.inc").read_text(encoding="utf-8"))
p=root/"app/build.gradle.kts"
patch(p,'versionName = "3.8.84-ear-editorial"','versionName = "3.8.85-expression-editorial"')
patch(p,"versionCode = 110","versionCode = 111")
print("3.8.85: reviewed 40 expression blocks, added 20 controlled A/B comparisons.")
