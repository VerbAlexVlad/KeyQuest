from pathlib import Path
import shutil
root=Path("KeyQuest-v2.0")
core=root/"core/src/main/kotlin/ru/keyquest/core"
app=root/"app/src/main/java/ru/keyquest/app"

def patch(p,old,new):
    s=p.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(p),old[:150],s.count(old))
    p.write_text(s.replace(old,new),encoding="utf-8")

for filename in ("HarmonyEditorial.kt","HarmonyTransfer.kt"):
    shutil.copyfile("overlays/v107/"+filename,core/filename)
patch(core/"GuidedHarmony.kt",
      'bs.mapIndexed{i,b->TonalityEditorial.revise(s,i,GuidedStep(b.title,b.explanation,b.rule,b.action,item(s,i+1,"learn",b.learn,b.rule),item(s,i+1,"check",b.exam,b.rule)))}',
      'bs.mapIndexed{i,b->HarmonyEditorial.revise(s,i,TonalityEditorial.revise(s,i,GuidedStep(b.title,b.explanation,b.rule,b.action,item(s,i+1,"learn",b.learn,b.rule),item(s,i+1,"check",b.exam,b.rule))))}')
p=app/"MainActivity.kt"
patch(p,'    private fun addIndependentPractice(s:Skill){','''    private fun addHarmonyTransfer(s:Skill){
        if(s !in HarmonyTransfer.skills)return
        val block=card()
        block.tag="harmony-transfer"
        add(block,text("Построй гармонию самостоятельно",19,gold,true),0)
        add(block,text("Сначала построй решение на инструменте, затем сравни состав, бас, октавы и порядок групп. Для свободной гармонизации варианты — примеры, а не единственные правильные ответы. Это самопроверка без XP.",14,muted),6)
        val content=col()
        add(block,content,8)
        var previous:String?=null
        fun show(){
            stopLab()
            val sample=HarmonyTransfer.next(s,previous)
            previous=sample.key
            content.removeAllViews()
            add(content,text(sample.prompt,17),0)
            val solution=col().apply{
                tag="harmony-transfer-solution"
                visibility=View.GONE
            }
            button(content,"Показать решение"){solution.visibility=View.VISIBLE}
            add(solution,text(sample.answer,16),0)
            val all=sample.groups.flatten().map{it.midi}
            var low=(all.minOrNull()!!/12*12).coerceAtLeast(Notes.LOW)
            if(all.maxOrNull()!!-low>26)low=all.minOrNull()!!.coerceAtLeast(Notes.LOW)
            if(Notes.isBlack(low)&&low>Notes.LOW)low--
            var high=maxOf(low+12,all.maxOrNull()!!).coerceAtMost(Notes.HIGH)
            if(Notes.isBlack(high)&&high<Notes.HIGH)high++
            fun play(groups:List<List<Int>>){
                ensureAudio(solution){
                    stopLab();val token=labToken;val start=System.nanoTime()+120_000_000L
                    for((i,group) in groups.withIndex()){
                        val time=start+i*900_000_000L
                        at(time,token){
                            val streams=group.distinct().map{audio.note(it)}
                            at(time+750_000_000L,token){streams.forEach{audio.stop(it)}}
                        }
                    }
                }
            }
            if(sample.groups.all{it.size==1}){
                add(solution,text(sample.groups.flatten().joinToString(" → "){it.toString()},16,gold,true),7)
                val keys=KeyboardView(this,low,high,true)
                keys.pressed=all.toSet()
                add(solution,keys,7,100)
                add(solution,text("Клавиши подсвечены для поиска. Играй по одной в указанном порядке.",13,muted),5)
                button(solution,"Послушать арпеджио"){play(sample.groups.map{g->g.map{it.midi}})}
            }else{
                for((i,g) in sample.groups.withIndex()){
                    val pitches=g.map{it.midi}
                    val label=if(sample.kind=="accomp")"Вариант "+(i+1) else "Группа "+(i+1)
                    add(solution,text(label+": "+g.joinToString(" + "){it.toString()},15,gold,true),8)
                    val keys=KeyboardView(this,low,high,true)
                    keys.pressed=pitches.toSet()
                    add(solution,keys,4,94)
                    if(g.size>1)add(solution,text("Бас: "+g.first().toString()+". Нажми все клавиши группы вместе.",13,muted),4)
                    if(sample.kind=="accomp")button(solution,"Послушать вариант с мелодической нотой"){
                        play(listOf((pitches+sample.root.midi).distinct()))
                    }
                }
                if(sample.kind!="accomp")button(solution,"Послушать группы по порядку"){
                    play(sample.groups.map{g->g.map{it.midi}})
                }
            }
            add(solution,text("Между группами отпускай клавиши. Приложение не оценивает эту пробу, физические пальцы и качество звучания.",13,muted),7)
            add(content,solution,8)
            button(content,"Следующее задание"){show()}
        }
        button(block,"Открыть упражнение"){if(previous==null)show()}
    }
    private fun addIndependentPractice(s:Skill){''')
patch(p,'        addTonalityTransfer(s)\n    }','        addTonalityTransfer(s)\n        addHarmonyTransfer(s)\n    }')

test=root/"tests/CoreTest.kt"
patch(test,'    auditTonalityEditorial { condition,message -> ok(condition,message) }',
      '    auditTonalityEditorial { condition,message -> ok(condition,message) }\n    auditHarmonyEditorial { condition,message -> ok(condition,message) }')
with test.open("a",encoding="utf-8") as f:
    f.write(Path("overlays/v107/HarmonyEditorialAudit.inc").read_text(encoding="utf-8"))
p=root/"app/build.gradle.kts"
patch(p,'versionName = "3.8.82-tonality-editorial"','versionName = "3.8.83-harmony-editorial"')
patch(p,"versionCode = 108","versionCode = 109")
print("3.8.83: reviewed all 40 harmony blocks and added 40 chord/voice-leading construction cards.")
