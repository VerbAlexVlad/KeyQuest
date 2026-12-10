from pathlib import Path
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
core=root/"core/src/main/kotlin/ru/keyquest/core"
def patch(p,old,new,count=1):
    s=p.read_text(encoding="utf-8")
    assert s.count(old)==count,(str(p),old[:150],s.count(old))
    p.write_text(s.replace(old,new),encoding="utf-8")
p=app/"MainActivity.kt"
# Keep the stable legacy route, expose the pilot through its explicit button.
patch(p,'        if(s==Skill.SETUP&&pilotEnabled()){pilotIntro();return}', '        // The pilot is opened by its dedicated button, not by replacing the legacy route.')
m=core/"PilotMusic.kt"
patch(m,'    data class Hit(val pitch:Int,val onset:Long,val duration:Long)',r'''    data class Issue(val kind:String,val note:Int,val bar:Int,val expectedPitch:Int,
        val actualPitch:Int?=null,val deltaMs:Long=0)
    // Only compare times after the pitch sequence matches. An insertion or
    // omission shifts later indices, so avoid misleading timing diagnoses.
    fun firstIssue(stage:Stage,hits:List<Hit>,bpm:Int=60):Issue?{
        require(bpm in 40..60)
        val beat=60_000L/bpm
        var position=0L
        fun issue(kind:String,i:Int,delta:Long=0):Issue{
            return Issue(kind,i+1,stage.tones.take(i).sumOf{it.beats}/4+1,
                stage.tones[i].pitch,hits.getOrNull(i)?.pitch,delta)
        }
        for(i in stage.tones.indices){
            if(hits.getOrNull(i)==null)return issue("missing",i)
            if(hits[i].pitch!=stage.tones[i].pitch)return issue("pitch",i)
        }
        if(hits.size>stage.tones.size)return issue("extra",stage.tones.lastIndex)
        if(!stage.timed)return null
        for(i in stage.tones.indices){
            val expected=stage.tones[i].beats*beat
            val h=hits[i]
            val delta=h.onset-position
            if(kotlin.math.abs(delta)>250)return issue("onset",i,delta)
            if(h.duration !in (expected*65/100)..(expected+250))
                return issue("duration",i,h.duration-expected)
            position+=expected
        }
        return null
    }
    data class Hit(val pitch:Int,val onset:Long,val duration:Long)''')
patch(p,'        val generation=pageGeneration\n        val handler=android.os.Handler(android.os.Looper.getMainLooper())\n        var active=false\n        var attempt=0','''        val generation=pageGeneration
        val handler=android.os.Handler(android.os.Looper.getMainLooper())
        var active=false
        var attempt=0''')
patch(p,'        fun live(id:Int)=generation==pageGeneration&&attempt==id&&!isFinishing','''        val correction=col()
        add(c,correction,6)
        var failures=0
        fun live(id:Int)=generation==pageGeneration&&attempt==id&&!isFinishing''')
patch(p,'            val result=ru.keyquest.core.PilotMusic.evaluate(stage,hits,tempo)','''            val result=ru.keyquest.core.PilotMusic.evaluate(stage,hits,tempo)
            correction.removeAllViews()''')
patch(p,'                next.isEnabled=false\n            }\n        }\n        button(c,"Послушать образец"){if(!active)ensureAudio(c){pilotPlay(stage.tones,tempo)}}',r'''                next.isEnabled=false
                failures++
                val problem=if(!invalid)ru.keyquest.core.PilotMusic.firstIssue(stage,hits,tempo) else null
                if(problem!=null){
                    val label="Нота "+problem.note+if(stage.timed)" · такт "+(if(fragment>=0)fragment+1 else problem.bar) else ""
                    add(correction,text(label,17,gold,true),0)
                    val advice=when(problem.kind){
                        "missing"->"Не услышал нажатие "+name(problem.expectedPitch)+". Сыграй эту клавишу и полностью отпусти."
                        "pitch"->"Ожидалась "+name(problem.expectedPitch)+", сыграна "+name(problem.actualPitch!!)+". Сравни эти клавиши."
                        "extra"->"После последней ноты появилось лишнее нажатие."
                        "onset"->"Нота вступила на "+kotlin.math.abs(problem.deltaMs)+" мс "+(if(problem.deltaMs<0)"раньше" else "позже")+". Сначала проговори счёт под щелчки."
                        else->"Нота удержана "+(if(problem.deltaMs<0)"слишком коротко" else "слишком долго")+". Считай доли до отпускания клавиши."
                    }
                    add(correction,text(advice,16),4)
                    if(problem.kind=="pitch"||problem.kind=="missing"){
                        val expected=KeyboardView(this,minOf(60,problem.expectedPitch,problem.actualPitch?:60),maxOf(72,problem.expectedPitch,problem.actualPitch?:72),true)
                        expected.pressed=setOf(problem.expectedPitch)
                        add(correction,expected,4,96)
                        button(correction,"Послушать нужную ноту"){ensureAudio(correction){pilotPlay(listOf(ru.keyquest.core.PilotMusic.Tone(problem.expectedPitch)))}}
                    }
                    if(stage.timed&&!rehearsal){
                        val barIndex=(problem.bar-1).coerceIn(0,fragments.lastIndex)
                        button(correction,"Разобрать этот такт · 40 BPM",true){pilotStage(index,40,barIndex)}
                    }
                }
                if(failures>=2&&!rehearsal&&stage.timed){
                    add(correction,text("Два раза не получилось? Не ускоряйся. Сначала сыграй медленно, затем вернись к полной версии.",14,muted),6)
                    button(correction,"Медленная репетиция"){pilotStage(index,40)}
                }
            }
        }
        button(c,"Послушать образец"){if(!active)ensureAudio(c){pilotPlay(stage.tones,tempo)}}''')
patch(p,'                stopLab();attempt++;val id=attempt;active=true;invalid=false;hits.clear();heldPitch=null;heldChannel=null','''                stopLab();attempt++;val id=attempt;active=true;invalid=false;hits.clear();heldPitch=null;heldChannel=null
                correction.removeAllViews()''')
# Contrasting, original listening examples link the concepts to music.
patch(p,'        button(c,"Послушать образец"){if(!active)ensureAudio(c){pilotPlay(stage.tones,tempo)}}', '''        if(!rehearsal&&index in listOf(0,2,4)){
            val experiment=col()
            add(c,experiment,8)
            add(experiment,text("МУЗЫКАЛЬНЫЙ ЭКСПЕРИМЕНТ",14,gold,true),0)
            val a=when(index){
                0->listOf(ru.keyquest.core.PilotMusic.Tone(48),ru.keyquest.core.PilotMusic.Tone(60),ru.keyquest.core.PilotMusic.Tone(72))
                2->listOf(ru.keyquest.core.PilotMusic.Tone(60),ru.keyquest.core.PilotMusic.Tone(62),ru.keyquest.core.PilotMusic.Tone(64))
                else->listOf(ru.keyquest.core.PilotMusic.Tone(60,2),ru.keyquest.core.PilotMusic.Tone(62,2))
            }
            val b=when(index){
                0->a.reversed()
                2->a.reversed()
                else->listOf(ru.keyquest.core.PilotMusic.Tone(60),ru.keyquest.core.PilotMusic.Tone(60),ru.keyquest.core.PilotMusic.Tone(62),ru.keyquest.core.PilotMusic.Tone(62))
            }
            add(experiment,text(when(index){
                0->"Сравни движение вверх и вниз. Сыграй оба примера и найди такие же до в других частях клавиатуры."
                2->"Послушай две короткие фразы. Одна идет вверх, другая вниз. Попробуй напеть каждую, затем подбери ее на клавишах."
                else->"Два длинных звука и четыре коротких занимают одинаковое время. Послушай, простучи пульс и сыграй оба варианта."
            },15),4)
            button(experiment,"Послушать пример A"){if(!active)ensureAudio(experiment){pilotPlay(a)}}
            button(experiment,"Послушать пример B"){if(!active)ensureAudio(experiment){pilotPlay(b)}}
            add(experiment,text("Свободный эксперимент: не влияет на зачёт.",12,muted),4)
        }
        button(c,"Послушать образец"){if(!active)ensureAudio(c){pilotPlay(stage.tones,tempo)}}''')
test=root/"tests/CoreTest.kt"
patch(test,'    ok(!pilot.evaluate(slow,slowHits,60).passed,"slow rehearsal is not a full-tempo credit")','''    ok(!pilot.evaluate(slow,slowHits,60).passed,"slow rehearsal is not a full-tempo credit")
    ok(pilot.firstIssue(slow,slowHits,40)==null,"no diagnostic for valid performance")
    val wrongPitch=slowHits.mapIndexed{i,h->if(i==3)h.copy(pitch=h.pitch+1)else h}
    ok(pilot.firstIssue(slow,wrongPitch,40)?.let{it.kind=="pitch"&&it.note==4&&it.bar==2}==true,"locate pitch error in second bar")
    val pilotLateHit=slowHits.mapIndexed{i,h->if(i==3)h.copy(onset=h.onset+500)else h}
    ok(pilot.firstIssue(slow,pilotLateHit,40)?.let{it.kind=="onset"&&it.deltaMs==500L}==true,"locate late attack")
    val short=slowHits.mapIndexed{i,h->if(i==2)h.copy(duration=200)else h}
    ok(pilot.firstIssue(slow,short,40)?.kind=="duration","detect short hold")
    ok(pilot.firstIssue(slow,slowHits.dropLast(1),40)?.kind=="missing","detect omitted final note")''')
patch(root/"app/build.gradle.kts",'versionName = "4.0.1-pilot-rehearsal"','versionName = "4.0.2-pilot-feedback"')
patch(root/"app/build.gradle.kts","versionCode = 145","versionCode = 146")
print("4.0.2: dedicated pilot route, targeted note/timing feedback and suggested bar rehearsal.")
