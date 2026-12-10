from pathlib import Path
import shutil
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
core=root/"core/src/main/kotlin/ru/keyquest/core"
shutil.copyfile("overlays/v142/PilotMusic.kt",core/"PilotMusic.kt")
def patch(p,old,new):
    s=p.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(p),old,s.count(old))
    p.write_text(s.replace(old,new),encoding="utf-8")
p=app/"MainActivity.kt"
patch(p,"    private fun guidedStart(s:Skill){",'''    private fun guidedStart(s:Skill){
        if(s==Skill.SETUP&&pilotEnabled()){pilotIntro();return}
'''.rstrip())
patch(p,"    private var guidedRhythmInput:",r'''    private val pilotStages get()=ru.keyquest.core.PilotMusic.stages
    private fun pilotPrefs()=getSharedPreferences("keyquest_4_pilot",MODE_PRIVATE)
    private fun pilotEnabled()=pilotPrefs().getBoolean("enabled",true)
    private fun pilotCursor()=pilotPrefs().getInt("cursor",0).coerceIn(0,pilotStages.size)
    private var pilotInput:((MidiEvent)->Unit)?=null
    private fun pilotIntro(){
        routedPage({pilotIntro()},true,"pilotIntro","Твоя первая музыка","KEY QUEST 4.0 · пробный урок")
        val c=card()
        add(c,text("Сегодня ты сыграешь свою первую маленькую пьесу из трех нот. Не нужно заранее учить всю нотную грамоту. Будем слушать, пробовать и постепенно соединять звуки.",18),0)
        add(c,text("Понадобятся Casio, MIDI и примерно 20–30 минут. Можно заниматься частями. Сядь удобно, проверь, что плечи свободны, выбери обычный тембр фортепиано и отключи автоаккомпанемент.",15))
        val cursor=pilotCursor()
        bar(c,cursor,pilotStages.size)
        button(c,"Послушать, что получится"){ensureAudio(c){pilotPlay(ru.keyquest.core.PilotMusic.bars.flatten())}}
        for((i,stage) in pilotStages.withIndex()){
            add(c,text((i+1).toString()+". "+stage.title+if(i<cursor)" ✓" else "",16))
            if(i<=cursor)button(c,if(i==cursor)"Начать / продолжить" else "Повторить",enabled=true){pilotStage(i)}
        }
        if(cursor==pilotStages.size)add(c,text("Первый мини-концерт выполнен! Прогресс пробного курса сохранен отдельно.",17,green,true))
        button(c,"Старый курс"){pilotPrefs().edit().putBoolean("enabled",false).apply();guidedStart(Skill.SETUP)}
        button(c,"В миры"){home()}
        add(body,c,0)
    }
    private fun pilotPlay(tones:List<ru.keyquest.core.PilotMusic.Tone>){
        stopLab();val token=labToken;var time=System.nanoTime()+150_000_000L
        for(t in tones){
            val from=time;val until=from+t.beats*1_000_000_000L-100_000_000L
            at(from,token){val stream=audio.note(t.pitch);at(until,token){audio.stop(stream)}}
            time+=t.beats*1_000_000_000L
        }
    }
    private fun pilotStage(index:Int){
        if(index !in pilotStages.indices||index>pilotCursor()){pilotIntro();return}
        routedPage({pilotStage(index)},true,"pilotStage",""+pilotStages[index].title,"Первая музыка · "+(index+1)+"/"+pilotStages.size)
        val stage=pilotStages[index]
        val c=card()
        add(c,text("ЗАЧЕМ ЭТО НУЖНО",14,gold,true),0);add(c,text(stage.goal,20,white,true))
        add(c,text(stage.explanation,17),8)
        val keyboard=KeyboardView(this,if(index==0)48 else 60,if(index==0)83 else 72,true)
        val names=listOf("C","C♯","D","D♯","E","F","F♯","G","G♯","A","A♯","B")
        fun name(p:Int)=names[p%12]+(p/12-1)
        if(stage.mode=="guided"){keyboard.pressed=setOf(stage.tones.first().pitch);add(c,keyboard,8,112)}
        if(stage.mode=="score"){
            var sum=0;var group=mutableListOf<ru.keyquest.core.ScoreNote>()
            val bars=mutableListOf<ru.keyquest.core.ScoreBar>()
            for(t in stage.tones){
                val length=when(t.beats){1->ru.keyquest.core.ScoreLength.QUARTER;2->ru.keyquest.core.ScoreLength.HALF;else->ru.keyquest.core.ScoreLength.WHOLE}
                group.add(ru.keyquest.core.ScoreNote(length,ru.keyquest.core.WrittenPitch.parse(name(t.pitch))))
                sum+=t.beats
                if(sum==4){
                    bars.add(ru.keyquest.core.ScoreBar(ru.keyquest.core.Meter(4,4),ru.keyquest.core.ScoreClef.TREBLE,notes=group.toList()))
                    group=mutableListOf();sum=0
                }
            }
            for(b in bars)add(c,ScoreView(this,listOf(b),showMeter=true),6,128)
        }
        add(c,text(stage.instruction,16),8)
        val feedback=text("Подключи инструмент и нажми Старт.",16);add(c,feedback,8)
        val generation=pageGeneration
        val handler=android.os.Handler(android.os.Looper.getMainLooper())
        var active=false
        var attempt=0
        var start=0L
        var invalid=false
        var heldPitch:Int?=null
        var heldChannel:Int?=null
        var pressedAt=0L
        val hits=mutableListOf<ru.keyquest.core.PilotMusic.Hit>()
        val next=button(c,if(index+1==pilotStages.size)"Завершить урок" else "Следующее упражнение",true,false){
            pilotPrefs().edit().putInt("cursor",maxOf(pilotCursor(),index+1)).apply()
            if(index+1==pilotStages.size)pilotIntro()else pilotStage(index+1)
        }
        fun live(id:Int)=generation==pageGeneration&&attempt==id&&!isFinishing
        fun finish(id:Int){
            if(!live(id)||!active)return
            active=false
            val result=ru.keyquest.core.PilotMusic.evaluate(stage,hits)
            if(!invalid&&heldPitch==null&&midi.ready&&result.passed){
                feedback.text="Получилось! "+if(stage.timed)"Ноты, ритм и длительности в пределах допуска." else "Все ноты сыграны правильно."
                next.isEnabled=true;next.alpha=1f
                pilotPrefs().edit().putInt("cursor",maxOf(pilotCursor(),index+1)).apply()
            }else{
                feedback.text=when{
                    invalid->"Было лишнее нажатие или сигнал педали. Отпусти клавиши и повтори."
                    !result.pitch->"Последовательность нот не совпала. Послушай образец и сыграй снова."
                    !result.rhythm->"Ноты верны, но вступления не совпали с пульсом. Считай вместе с щелчками."
                    else->"Проверь, сколько времени держишь каждую клавишу."
                }
                next.isEnabled=false
            }
        }
        button(c,"Послушать образец"){if(!active)ensureAudio(c){pilotPlay(stage.tones)}}
        button(c,if(stage.timed)"Старт · 60 BPM" else "Старт",true){
            if(!midi.ready){feedback.text="Сначала подключи MIDI.";return@button}
            ensureAudio(c){
                stopLab();attempt++;val id=attempt;active=true;invalid=false;hits.clear();heldPitch=null;heldChannel=null
                next.isEnabled=false
                if(stage.mode=="guided")keyboard.pressed=setOf(stage.tones.first().pitch)
                start=android.os.SystemClock.uptimeMillis()+if(stage.timed)4250L else 0L
                feedback.text=if(stage.timed)"Отпускай клавиши перед новой нотой. Слушай отсчет." else "Играй!"
                if(stage.timed){
                    val total=stage.tones.sumOf{it.beats}
                    for(i in -4..total){
                        handler.postDelayed({
                            if(live(id)&&active){
                                feedback.text=if(i<0)"Отсчет "+(i+5)+"/4" else "Доля "+(i+1)+" · 60 BPM"
                                val stream=audio.note(if(i<0)84 else 76)
                                handler.postDelayed({audio.stop(stream)},55)
                            }
                        },maxOf(0L,start+i*1000L-android.os.SystemClock.uptimeMillis()))
                    }
                    handler.postDelayed({finish(id)},maxOf(0L,start+total*1000L+400-android.os.SystemClock.uptimeMillis()))
                }
            }
        }
        pilotInput={event->
            if(active&&generation==pageGeneration&&midi.ready){
                val now=android.os.SystemClock.uptimeMillis()-start
                fun release(p:Int,ch:Int){
                    if(heldPitch==p&&heldChannel==ch){
                        hits.add(ru.keyquest.core.PilotMusic.Hit(p,pressedAt,now-pressedAt))
                        heldPitch=null;heldChannel=null
                        if(stage.mode=="guided"&&hits.size<stage.tones.size){
                            keyboard.pressed=setOf(stage.tones[hits.size].pitch)
                        }
                        if(!stage.timed&&hits.size>=stage.tones.size)finish(attempt)
                    }
                }
                when(event){
                    is MidiEvent.NoteOn->if(event.velocity>0){
                        if(heldPitch!=null||now< -250||hits.size>=stage.tones.size){invalid=true}
                        else if(!stage.timed&&stage.mode=="guided"&&event.note!=stage.tones[hits.size].pitch){
                            feedback.text="Нужна клавиша "+name(stage.tones[hits.size].pitch)+". Найди подсветку и попробуй снова."
                        }else{
                            heldPitch=event.note;heldChannel=event.channel;pressedAt=now
                        }
                    }else release(event.note,event.channel)
                    is MidiEvent.NoteOff->release(event.note,event.channel)
                    is MidiEvent.Control->if(event.number in listOf(64,120,123))invalid=true
                }
            }
        }
        button(c,"Подключение MIDI"){diagnostics()}
        button(c,"К уроку"){pilotIntro()}
        add(body,c,0)
    }
    private var guidedRhythmInput:''')
patch(p,'        val fresh=freshMidiPress(held,e)','''        if(screen=="pilotStage"){
            pilotInput?.invoke(e)
            return
        }
        val fresh=freshMidiPress(held,e)''')
# Always offer a route back to the pilot even when legacy mode is selected.
patch(p,'    private fun guidedStart(s:Skill){\n        if(s==Skill.SETUP&&pilotEnabled()){pilotIntro();return}', '''    private fun guidedStart(s:Skill){
        if(s==Skill.SETUP&&pilotEnabled()){pilotIntro();return}''')
s=p.read_text(encoding="utf-8")
start=s.index("    private fun guidedStart(s:Skill){")
end=s.index("    private fun ",start+10)
segment=s[start:end]
# Existing guided intro route contains the page name; insert after its entire line.
lines=segment.splitlines(keepends=True)
i=next(i for i,line in enumerate(lines) if '"guidedIntro"' in line and ('page(' in line or 'routedPage(' in line))
lines.insert(i+1,'        if(s==Skill.SETUP)button(body,"Новый урок 4.0",true){pilotPrefs().edit().putBoolean("enabled",true).apply();pilotIntro()}\n')
p.write_text(s[:start]+"".join(lines)+s[end:],encoding="utf-8")
test=root/"tests/CoreTest.kt"
patch(test,'    auditNotationEditorial { condition,message -> ok(condition,message) }','''    auditNotationEditorial { condition,message -> ok(condition,message) }
    val pilot=ru.keyquest.core.PilotMusic
    ok(pilot.stages.size==8&&pilot.bars.all{b->b.sumOf{it.beats}==4},"pilot lesson: eight stages and four complete bars")
    for(stage in pilot.stages){
        var time=0L
        val hits=stage.tones.map{t->val hit=ru.keyquest.core.PilotMusic.Hit(t.pitch,time,t.beats*1000L-100);time+=t.beats*1000L;hit}
        ok(pilot.evaluate(stage,hits).passed,"pilot ideal "+stage.title)
        ok(!pilot.evaluate(stage,emptyList()).passed,"pilot cannot pass with no notes")
        ok(!pilot.evaluate(stage,hits.map{it.copy(pitch=it.pitch+1)}).passed,"pilot rejects wrong pitches")
        if(stage.timed)ok(!pilot.evaluate(stage,hits.map{it.copy(onset=it.onset+600)}).passed,"pilot rejects wrong timing")
    }''')
patch(root/"app/build.gradle.kts",'versionName = "3.8.117-rhythm-midi"','versionName = "4.0.0-pilot1"')
patch(root/"app/build.gradle.kts","versionCode = 143","versionCode = 144")
print("4.0 pilot: independent first lesson with eight MIDI stages and scoring tests.")
