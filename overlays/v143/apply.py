from pathlib import Path
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
core=root/"core/src/main/kotlin/ru/keyquest/core"
def patch(p,old,new,count=1):
    s=p.read_text(encoding="utf-8")
    assert s.count(old)==count,(str(p),old[:150],s.count(old))
    p.write_text(s.replace(old,new),encoding="utf-8")
p=app/"MainActivity.kt"
# card() already attaches itself to body. Remove only the duplicated adds
# in the four newly introduced screens; do not touch unrelated UI.
s=p.read_text(encoding="utf-8")
for method in ("pilotIntro","pilotStage","guidedRhythmExercise","guidedKeyboardExercise"):
    a=s.index("    private fun "+method+"(")
    b=s.index("\n    private ",a+10)
    part=s[a:b]
    assert part.count("        add(body,c,0)")==1,method
    s=s[:a]+part.replace("        add(body,c,0)\n","")+s[b:]
p.write_text(s,encoding="utf-8")
m=core/"PilotMusic.kt"
patch(m,"fun evaluate(stage:Stage,hits:List<Hit>):Evaluation {","""fun fragments(stage:Stage):List<List<Tone>> {
        if(!stage.timed)return listOf(stage.tones)
        val out=mutableListOf<List<Tone>>()
        var bar=mutableListOf<Tone>()
        var count=0
        for(t in stage.tones){
            bar.add(t);count+=t.beats
            require(count<=4)
            if(count==4){out.add(bar.toList());bar=mutableListOf();count=0}
        }
        if(bar.isNotEmpty())out.add(bar.toList())
        return out
    }
    fun evaluate(stage:Stage,hits:List<Hit>,bpm:Int=60):Evaluation {
        require(bpm in 40..60)
        val beat=60_000L/bpm""")
patch(m,"it.beats*1000L;onset+=pair.second","it.beats*beat;onset+=pair.second")
patch(p,"private fun pilotPlay(tones:List<ru.keyquest.core.PilotMusic.Tone>){","private fun pilotPlay(tones:List<ru.keyquest.core.PilotMusic.Tone>,tempo:Int=60){")
patch(p,"t.beats*1_000_000_000L","t.beats*(60_000_000_000L/tempo)",2)
patch(p,"    private fun pilotStage(index:Int){","    private fun pilotStage(index:Int,tempo:Int=60,fragment:Int=-1){")
patch(p,'routedPage({pilotStage(index)},true,"pilotStage"','routedPage({pilotStage(index,tempo,fragment)},true,"pilotStage"')
patch(p,"        val stage=pilotStages[index]\n        val c=card()","""        val full=pilotStages[index]
        val fragments=ru.keyquest.core.PilotMusic.fragments(full)
        val rehearsal=tempo!=60||fragment>=0
        val stage=if(fragment in fragments.indices)full.copy(tones=fragments[fragment]) else full
        val beat=60_000L/tempo
        val c=card()
        if(rehearsal)add(c,text("РЕПЕТИЦИЯ · "+tempo+" BPM"+if(fragment>=0)" · такт "+(fragment+1) else "",16,gold,true),0)""")
patch(p,'        add(c,text(stage.instruction,16),8)','''        if(index==1){
            add(c,text("ПРАВАЯ РУКА · исходная позиция",15,gold,true),8)
            add(c,text("До (C) — 1, большой     Ре (D) — 2, указательный     Ми (E) — 3, средний",16),4)
            add(c,text("Проверь себя: кисть не проваливается, пальцы округлены, плечи свободны. Если появляется напряжение, остановись и встряхни руку.",14,muted),4)
        }
        if(index==4){
            add(c,text("Читай снизу вверх: до — на короткой добавочной линии; ре — под первой линией; ми — на первой линии. Закрашенная головка со штилем здесь длится одну долю, пустая со штилем — две.",15),4)
            add(c,text("Счет: 1 — до, 2 — ре, 3 — ми, 4 — продолжаем держать ми.",15,gold,true),4)
        }
        if(fragment>=0)add(c,text("Сыграй только показанный такт. После репетиции вернись к целому упражнению.",16),8)
        else add(c,text(stage.instruction,16),8)
        if(stage.mode=="score")add(c,text("Аппликатура этой пьесы: C4 = 1, D4 = 2, E4 = 3. MIDI не проверяет пальцы.",14,muted),4)''')
patch(p,'val next=button(c,if(index+1==pilotStages.size)"Завершить урок" else "Следующее упражнение",true,false){\n            pilotPrefs().edit().putInt("cursor",maxOf(pilotCursor(),index+1)).apply()\n            if(index+1==pilotStages.size)pilotIntro()else pilotStage(index+1)','''val next=button(c,if(rehearsal)"К полной версии упражнения" else if(index+1==pilotStages.size)"Завершить урок" else "Следующее упражнение",true,false){
            if(rehearsal)pilotStage(index)
            else{
                pilotPrefs().edit().putInt("cursor",maxOf(pilotCursor(),index+1)).apply()
                if(index+1==pilotStages.size)pilotIntro()else pilotStage(index+1)
            }''')
patch(p,"val result=ru.keyquest.core.PilotMusic.evaluate(stage,hits)","val result=ru.keyquest.core.PilotMusic.evaluate(stage,hits,tempo)")
patch(p,'                pilotPrefs().edit().putInt("cursor",maxOf(pilotCursor(),index+1)).apply()\n            }else{\n                feedback.text=when{','''                if(!rehearsal)pilotPrefs().edit().putInt("cursor",maxOf(pilotCursor(),index+1)).apply()
            }else{
                feedback.text=when{''')
patch(p,'        button(c,"Послушать образец"){if(!active)ensureAudio(c){pilotPlay(stage.tones)}}','''        button(c,"Послушать образец"){if(!active)ensureAudio(c){pilotPlay(stage.tones,tempo)}}
        if(stage.timed&&!rehearsal){
            button(c,"Репетиция медленнее · 40 BPM"){pilotStage(index,40)}
            if(fragments.size>1)for(i in fragments.indices){
                button(c,"Отдельно такт "+(i+1)+" · 50 BPM"){pilotStage(index,50,i)}
            }
        }
        if(rehearsal)button(c,"Вернуться к полной версии"){pilotStage(index)}''')
patch(p,'button(c,if(stage.timed)"Старт · 60 BPM" else "Старт",true)','button(c,if(stage.timed)"Старт · "+tempo+" BPM" else "Старт",true)')
patch(p,'+if(stage.timed)4250L else 0L','+if(stage.timed)4*beat+250L else 0L')
patch(p,'else "Доля "+(i+1)+" · 60 BPM"','else "Доля "+(i+1)+" · "+tempo+" BPM"')
patch(p,'start+i*1000L-android.os.SystemClock.uptimeMillis()','start+i*beat-android.os.SystemClock.uptimeMillis()')
patch(p,'start+total*1000L+400-android.os.SystemClock.uptimeMillis()','start+total*beat+400-android.os.SystemClock.uptimeMillis()')
test=root/"tests/CoreTest.kt"
patch(test,'    ok(pilot.stages.size==8&&pilot.bars.all{b->b.sumOf{it.beats}==4},"pilot lesson: eight stages and four complete bars")','''    ok(pilot.stages.size==8&&pilot.bars.all{b->b.sumOf{it.beats}==4},"pilot lesson: eight stages and four complete bars")
    ok(pilot.fragments(pilot.stages.last())==pilot.bars,"pilot rehearsal splits at real bar boundaries")
    val slow=pilot.stages.last()
    var slowTime=0L
    val slowHits=slow.tones.map{t->val hit=ru.keyquest.core.PilotMusic.Hit(t.pitch,slowTime,t.beats*1500L-100);slowTime+=t.beats*1500L;hit}
    ok(pilot.evaluate(slow,slowHits,40).passed,"pilot slow rehearsal uses selected tempo")
    ok(!pilot.evaluate(slow,slowHits,60).passed,"slow rehearsal is not a full-tempo credit")''')
# Exercise the new screen on a real Android view hierarchy; verify it cannot
# advance a fresh exercise without MIDI input.
androidtest=root/"app/src/androidTest/java/ru/keyquest/app/GlossaryNavigationTest.kt"
source=androidtest.read_text(encoding="utf-8")
idx=source.rfind("}")
assert idx>0
source=source[:idx]+r'''
    @Test fun pilotFirstStageOpensAndRequiresMidi(){
        ActivityScenario.launch(MainActivity::class.java).use{scenario->
            scenario.onActivity{activity->
                val intro=MainActivity::class.java.getDeclaredMethod("pilotIntro")
                intro.isAccessible=true
                intro.invoke(activity)
                val stage=MainActivity::class.java.getDeclaredMethod("pilotStage",Int::class.javaPrimitiveType,Int::class.javaPrimitiveType,Int::class.javaPrimitiveType)
                stage.isAccessible=true
                stage.invoke(activity,0,60,-1)
                fun walk(v:View):Sequence<View> = sequence{
                    yield(v)
                    if(v is ViewGroup)for(i in 0 until v.childCount)yieldAll(walk(v.getChildAt(i)))
                }
                val root=activity.findViewById<View>(android.R.id.content)
                val advance=walk(root).filterIsInstance<android.widget.Button>().first{it.text.toString()=="Следующее упражнение"}
                assertFalse("a new attempt cannot be credited by touching the advance button",advance.isEnabled)
                activity.onBackPressed()
                val f=MainActivity::class.java.getDeclaredField("screen");f.isAccessible=true
                assertEquals("pilotIntro",f.get(activity))
            }
        }
    }
'''+source[idx:]
androidtest.write_text(source,encoding="utf-8")
patch(root/"app/build.gradle.kts",'versionName = "4.0.0-pilot1"','versionName = "4.0.1-pilot-rehearsal"')
patch(root/"app/build.gradle.kts","versionCode = 144","versionCode = 145")
print("4.0.1: fix duplicated views, add optional slow and per-bar rehearsals, clearer beginner prompts.")
