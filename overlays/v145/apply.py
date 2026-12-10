from pathlib import Path
import shutil
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
shutil.copyfile("overlays/v145/PilotTimeView.kt",app/"PilotTimeView.kt")
def patch(p,old,new,count=1):
    s=p.read_text(encoding="utf-8")
    assert s.count(old)==count,(str(p),old[:150],s.count(old))
    p.write_text(s.replace(old,new),encoding="utf-8")
p=app/"MainActivity.kt"
patch(p,'        val feedback=text("Подключи инструмент и нажми Старт.",16);add(c,feedback,8)','''        val visual=if(stage.timed)PilotTimeView(this,stage.tones,tempo,white,gold,green,0xffd69a52.toInt()) else null
        // Keep the final concert free of visual timing assistance until feedback.
        if(visual!=null){
            add(c,visual,8,138)
            if(index==pilotStages.lastIndex&&!rehearsal)visual.visibility=View.GONE
        }
        val feedback=text("Подключи инструмент и нажми Старт.",16);add(c,feedback,8)''')
patch(p,'            correction.removeAllViews()\n            if(!invalid&&heldPitch==null&&midi.ready&&result.passed){','''            correction.removeAllViews()
            visual?.visibility=View.VISIBLE
            visual?.update(null,hits)
            if(!invalid&&heldPitch==null&&midi.ready&&result.passed){''')
patch(p,'                correction.removeAllViews()\n                next.isEnabled=false','''                correction.removeAllViews()
                visual?.update(null,emptyList(),actual=false)
                if(index==pilotStages.lastIndex&&!rehearsal)visual?.visibility=View.GONE
                next.isEnabled=false''')
patch(p,'                    val total=stage.tones.sumOf{it.beats}\n                    for(i in -4..total){','''                    val total=stage.tones.sumOf{it.beats}
                    if(visual!=null&&visual.visibility==View.VISIBLE){
                        val frame=object:Runnable{
                            override fun run(){
                                if(!live(id)||!active)return
                                val elapsed=android.os.SystemClock.uptimeMillis()-start
                                val pending=heldPitch?.let{ru.keyquest.core.PilotMusic.Hit(it,pressedAt,(elapsed-pressedAt).coerceAtLeast(0))}
                                visual.update(elapsed,hits,pending)
                                handler.postDelayed(this,33)
                            }
                        }
                        handler.post(frame)
                    }
                    for(i in -4..total){''')
patch(p,'        if(index==1){\n            add(c,text("ПРАВАЯ РУКА · исходная позиция"','''        if(index==1){
            add(c,PilotFingerView(this,white,gold),8,148)
            add(c,text("ПРАВАЯ РУКА · исходная позиция"''')
patch(root/"app/build.gradle.kts",'versionName = "4.0.2-pilot-feedback"','versionName = "4.0.3-pilot-visual"')
patch(root/"app/build.gradle.kts","versionCode = 146","versionCode = 147")
shutil.copyfile("overlays/v145/PilotFingerView.kt",app/"PilotFingerView.kt")
print("4.0.3: live note duration visualization and finger-number diagram.")
