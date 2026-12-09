from pathlib import Path
import shutil
root=Path("KeyQuest-v2.0")
core=root/"core/src/main/kotlin/ru/keyquest/core"
app=root/"app/src/main/java/ru/keyquest/app"

def patch(p,old,new):
    s=p.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(p),old[:150],s.count(old))
    p.write_text(s.replace(old,new),encoding="utf-8")

for filename in ("HandsEditorial.kt","HandsFragments.kt"):
    shutil.copyfile("overlays/v105/"+filename,core/filename)
patch(core/"GuidedHands.kt",
      'bs.mapIndexed{i,b->GuidedStep(b.title,b.explanation,b.rule,b.action,item(s,i+1,"learn",b.learn,b.rule),item(s,i+1,"check",b.exam,b.rule))}',
      'bs.mapIndexed{i,b->HandsEditorial.revise(s,i,GuidedStep(b.title,b.explanation,b.rule,b.action,item(s,i+1,"learn",b.learn,b.rule),item(s,i+1,"check",b.exam,b.rule)))}')
p=app/"MainActivity.kt"
patch(p,'    private fun guidedDuo(d:Duo,s:Skill,stage:Int){','''    private fun handsFragmentPractice(parent:LinearLayout,s:Skill,part:Part){
        val block=col()
        block.tag="hands-fragment-practice"
        add(parent,block,12)
        add(block,text("Разучивание трудного места",19,gold,true),0)
        add(block,text("Выбери один такт или переход между соседними тактами. Сначала разберись с нотами и пальцами, затем сыграй медленно. Повтори 2–3 раза ровно и без напряжения; при ошибке замедлись или разбери ещё меньший участок. Это самопроверка, не MIDI-зачёт.",14,muted),6)
        val content=col()
        fun show(range:HandsFragments.Range){
            stopLab()
            val sample=HandsFragments.get(s,range,part)
            content.removeAllViews()
            add(content,text(range.label+" · "+part.title,16,gold,true),0)
            for((i,bars) in sample.bars.withIndex()){
                add(content,text("Такт "+(range.first+i+1),14,muted),6)
                add(content,ScoreView(this,bars),5,if(bars.size==2)280 else 165)
                for(b in bars){
                    add(content,text(if(b.clef==ScoreClef.TREBLE)"Правая" else "Левая",13,gold,true),3)
                    add(content,StudyTimelineView(this,b),3,78)
                }
            }
            button(content,"Послушать фрагмент"){
                ensureAudio(content){
                    stopLab();val token=labToken;val start=System.nanoTime()+150_000_000L
                    val beatNs=60_000_000_000L/bpm.coerceAtLeast(1)
                    for(e in sample.events){
                        val from=start+e.onset*beatNs/12
                        val until=start+(e.onset+e.units)*beatNs/12
                        at(from,token){val stream=audio.note(e.midi,e.velocity);at(until,token){audio.stop(stream)}}
                    }
                }
            }
            add(content,text("Проверь: правильные высоты, одновременные вступления там, где они записаны, полные длительности и паузы. Не используй педаль; пальцы контролируй сам.",14,muted),6)
        }
        for(range in HandsFragments.ranges(s))button(block,range.label){show(range)}
        add(block,content,6)
    }
    private fun guidedDuo(d:Duo,s:Skill,stage:Int){''')
# Insert after the tempo control, before the existing complete lesson scores.
patch(p,'        for(i in d.right.bars.indices){\n            guidedHandFigures(c,s,listOf(GuidedHands.Figure(i,part,"Посмотри на начало, длительность и отпускание каждого звука.")))',
      '        handsFragmentPractice(c,s,part)\n        for(i in d.right.bars.indices){\n            guidedHandFigures(c,s,listOf(GuidedHands.Figure(i,part,"Посмотри на начало, длительность и отпускание каждого звука.")))')
test=root/"tests/CoreTest.kt"
patch(test,'    auditRhythmEditorial { condition,message -> ok(condition,message) }',
      '    auditRhythmEditorial { condition,message -> ok(condition,message) }\n    auditHandsEditorial { condition,message -> ok(condition,message) }')
with test.open("a",encoding="utf-8") as f:
    f.write(Path("overlays/v105/HandsEditorialAudit.inc").read_text(encoding="utf-8"))
p=root/"app/build.gradle.kts"
patch(p,'versionName = "3.8.80-rhythm-editorial"','versionName = "3.8.81-hands-editorial"')
patch(p,"versionCode = 106","versionCode = 107")
print("3.8.81: reviewed all 40 two-hand blocks; exact fragment practice per stage.")
