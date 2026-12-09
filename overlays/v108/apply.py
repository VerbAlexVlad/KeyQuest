from pathlib import Path
import shutil
root=Path("KeyQuest-v2.0")
core=root/"core/src/main/kotlin/ru/keyquest/core"
app=root/"app/src/main/java/ru/keyquest/app"

def patch(p,old,new):
    s=p.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(p),old[:150],s.count(old))
    p.write_text(s.replace(old,new),encoding="utf-8")

for filename in ("EarEditorial.kt","EarTransfer.kt"):
    shutil.copyfile("overlays/v108/"+filename,core/filename)
patch(core/"GuidedExpression.kt",
      'blocks.mapValues{(_,bs)->bs.map{it.step}}',
      'blocks.mapValues{(s,bs)->bs.mapIndexed{i,b->EarEditorial.revise(s,i,b.step)}}')

p=app/"MainActivity.kt"
patch(p,'    private fun addIndependentPractice(s:Skill){','''    private fun addEarTransfer(s:Skill){
        if(s !in EarTransfer.skills)return
        val block=card()
        block.tag="ear-transfer"
        add(block,text(if(s==Skill.EAR_INNER)"Представь, затем послушай" else "Слушай без подсказок",19,gold,true),0)
        add(block,text("Самостоятельная проба без XP. Сначала выполни задание, затем открой разбор. Здесь можно переслушивать после попытки; правила обязательного зачёта не меняются.",14,muted),6)
        val content=col()
        add(block,content,8)
        var previous:String?=null
        fun show(){
            stopLab()
            val sample=EarTransfer.next(s,previous)
            previous=sample.key
            content.removeAllViews()
            add(content,text(sample.prompt,17),0)
            val status=text("Готово к прослушиванию.",13,muted)
            add(content,status,6)
            val solution=col().apply{
                tag="ear-transfer-solution"
                visibility=View.GONE
            }
            lateinit var listen:Button
            lateinit var reveal:Button
            lateinit var next:Button
            listen=button(content,"Послушать",true){
                ensureAudio(content){
                    if(previous==sample.key&&content.isAttachedToWindow){
                        stopLab();val token=labToken
                        listen.isEnabled=false;reveal.isEnabled=false;next.isEnabled=false
                        status.text="Слушай до конца…"
                        val start=System.nanoTime()+120_000_000L
                        val countIn=if(s==Skill.EAR_RHYTHM)2000L else 0L
                        if(countIn>0)for(i in 0..3){
                            val from=start+i*500_000_000L
                            at(from,token){val stream=audio.note(76,70);at(from+100_000_000L,token){audio.stop(stream)}}
                        }
                        var cursor=countIn
                        for(t in sample.tones){
                            val from=start+cursor*1_000_000L
                            val until=from+t.hold*1_000_000L
                            at(from,token){
                                val streams=t.notes.map{audio.note(it,t.velocity)}
                                at(until,token){streams.forEach{audio.stop(it)}}
                            }
                            cursor+=t.slot
                        }
                        at(start+cursor*1_000_000L,token){
                            if(previous==sample.key){
                                status.text="Теперь выполни задание, затем проверь себя."
                                listen.isEnabled=true;reveal.isEnabled=true;next.isEnabled=true
                            }
                        }
                    }
                }
            }
            reveal=button(content,"Проверить себя",enabled=false){
                solution.visibility=View.VISIBLE
                status.text="Сравни с собственной попыткой."
            }
            add(solution,text(sample.answer,18,gold,true),0)
            add(solution,text(sample.explanation,15),6)
            val all=sample.tones.flatMap{it.notes}
            val low=(all.minOrNull()!!/12*12).coerceAtLeast(Notes.LOW)
            var high=maxOf(low+12,all.maxOrNull()!!).coerceAtMost(Notes.HIGH)
            if(Notes.isBlack(high)&&high<Notes.HIGH)high++
            val keys=KeyboardView(this,low,high,true)
            keys.pressed=all.toSet()
            add(solution,keys,7,100)
            add(solution,text(sample.tones.joinToString(" → "){t->t.notes.joinToString(" + "){Notes.label(it)}},14,white,true),6)
            val figure=GuidedExpression.Figure(sample.tones,"Разбор")
            if(s==Skill.EAR_RHYTHM||s==Skill.EAR_INNER)add(solution,ExpressionTimelineView(this,figure),6,115)
            add(solution,text("Сравни свою попытку. Пение, внутреннее представление и игра в этой пробе автоматически не оцениваются.",13,muted),5)
            add(content,solution,8)
            next=button(content,"Следующий пример"){show()}
        }
        button(block,"Открыть упражнение"){if(previous==null)show()}
    }
    private fun addIndependentPractice(s:Skill){''')
patch(p,'        addHarmonyTransfer(s)\n    }','        addHarmonyTransfer(s)\n        addEarTransfer(s)\n    }')

test=root/"tests/CoreTest.kt"
patch(test,'    auditHarmonyEditorial { condition,message -> ok(condition,message) }',
      '    auditHarmonyEditorial { condition,message -> ok(condition,message) }\n    auditEarEditorial { condition,message -> ok(condition,message) }')
with test.open("a",encoding="utf-8") as f:
    f.write(Path("overlays/v108/EarEditorialAudit.inc").read_text(encoding="utf-8"))
p=root/"app/build.gradle.kts"
patch(p,'versionName = "3.8.83-harmony-editorial"','versionName = "3.8.84-ear-editorial"')
patch(p,"versionCode = 109","versionCode = 110")
print("3.8.84: reviewed 40 ear-training blocks, added 42 audio-first independent probes.")
