from pathlib import Path
import shutil
root=Path("KeyQuest-v2.0")
core=root/"core/src/main/kotlin/ru/keyquest/core"
app=root/"app/src/main/java/ru/keyquest/app"

def patch(p,old,new):
    s=p.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(p),old[:150],s.count(old))
    p.write_text(s.replace(old,new),encoding="utf-8")

for filename in ("ConcertEditorial.kt","ConcertWorkshop.kt"):
    shutil.copyfile("overlays/v113/"+filename,core/filename)
patch(core/"GuidedConcert.kt",
      'blocks.mapValues{(_,b)->b.map{it.step}}',
      'blocks.mapValues{(s,b)->b.mapIndexed{i,block->ConcertEditorial.revise(s,i,block.step)}}')

p=app/"MainActivity.kt"
patch(p,'    private fun addIndependentPractice(s:Skill){','''    private fun addConcertWorkshop(s:Skill){
        val plan=ConcertWorkshop.plans[s]?:return
        val block=card()
        block.tag="concert-workshop"
        add(block,text("Концертная мастерская",19,gold,true),0)
        add(block,text("План самостоятельной работы. Эти упражнения не начисляют XP и не заменяют обязательный зачёт. При боли остановись.",14,muted),6)
        add(block,text(plan.title,17,gold,true),8)
        for((i,step) in plan.steps.withIndex())add(block,text((i+1).toString()+". "+step,15),6)
        add(block,text("Результат: "+plan.evidence,14,gold,true),8)
        add(block,text("Запиши результат самостоятельно: отметки и записи в этой карточке не сохраняются.",13,muted),5)
        val ranges=ConcertWorkshop.ranges(s)
        if(ranges.isEmpty())return
        add(block,text("Разучи такт или переход",17,gold,true),10)
        add(block,text("Ноты обеих партий взяты из действующего концертного этюда. Выбери руку и фрагмент. Прослушивание не является зачётом.",14,muted),5)
        val content=col()
        add(block,content,8)
        var rangeIndex=0
        var part=Part.RIGHT
        fun show(){
            stopLab()
            val sample=ConcertWorkshop.fragment(s,ranges[rangeIndex],part)
            content.removeAllViews()
            add(content,text(sample.range.label+" · "+part.title+" · "+(rangeIndex+1)+"/"+ranges.size,16,gold,true),0)
            for((i,bars) in sample.bars.withIndex()){
                add(content,text("Такт "+(sample.range.first+i+1),14,muted),5)
                add(content,ScoreView(this,bars),5,if(bars.size==2)280 else 165)
            }
            add(content,text("Прослушивание: "+bpm+" BPM. Играй медленнее при необходимости.",13,muted),5)
            button(content,"Послушать фрагмент"){
                ensureAudio(content){
                    if(content.isAttachedToWindow){
                        stopLab();val token=labToken;val start=System.nanoTime()+150_000_000L
                        val beatNs=60_000_000_000L/bpm.coerceAtLeast(1)
                        for(e in sample.events){
                            val from=start+e.onset*beatNs/12
                            val until=start+(e.onset+e.units)*beatNs/12
                            at(from,token){val stream=audio.note(e.midi,e.velocity);at(until,token){audio.stop(stream)}}
                        }
                    }
                }
            }
            button(content,"Остановить звук"){stopLab()}
            button(content,"Предыдущий фрагмент"){rangeIndex=(rangeIndex+ranges.size-1)%ranges.size;show()}
            button(content,"Следующий фрагмент"){rangeIndex=(rangeIndex+1)%ranges.size;show()}
            for(p in listOf(Part.RIGHT,Part.LEFT,Part.BOTH)){
                button(content,p.title){part=p;show()}
            }
            add(content,text("Проверь высоты, атаки, длительности и паузы. Разучи трудную руку отдельно, соедини и верни переход в полное исполнение.",14,muted),6)
        }
        var opened=false
        button(block,"Открыть фрагменты"){if(!opened){opened=true;show()}}
    }
    private fun addIndependentPractice(s:Skill){''')
patch(p,'        addCreativeProjects(s)\n    }','        addCreativeProjects(s)\n        addConcertWorkshop(s)\n    }')

test=root/"tests/CoreTest.kt"
patch(test,'    auditCreativeEditorial { condition,message -> ok(condition,message) }',
      '    auditCreativeEditorial { condition,message -> ok(condition,message) }\n    auditConcertEditorial { condition,message -> ok(condition,message) }')
with test.open("a",encoding="utf-8") as f:
    f.write(Path("overlays/v113/ConcertEditorialAudit.inc").read_text(encoding="utf-8"))
p=root/"app/build.gradle.kts"
patch(p,'versionName = "3.8.88-creative-editorial"','versionName = "3.8.89-concert-editorial"')
patch(p,"versionCode = 114","versionCode = 115")
print("3.8.89: reviewed 40 concert blocks, added ten rehearsal plans and exact duet fragments.")
