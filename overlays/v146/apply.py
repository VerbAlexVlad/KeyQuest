from pathlib import Path
import shutil
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
core=root/"core/src/main/kotlin/ru/keyquest/core"
shutil.copyfile("overlays/v146/PilotExtras.kt",core/"PilotExtras.kt")
def patch(p,old,new,count=1):
    s=p.read_text(encoding="utf-8")
    assert s.count(old)==count,(str(p),old[:150],s.count(old))
    p.write_text(s.replace(old,new),encoding="utf-8")
p=app/"MainActivity.kt"
patch(p,'        if(cursor==pilotStages.size)add(c,text("Первый мини-концерт выполнен!', '''        add(c,text("МУЗЫКАЛЬНАЯ МАСТЕРСКАЯ",17,gold,true),12)
        add(c,text("Дополнительная музыка, чтобы применять знакомые навыки в новых ситуациях. Эти задания не блокируют основной урок.",15),4)
        for((i,extra) in ru.keyquest.core.PilotExtras.all.withIndex()){
            val done=pilotPrefs().getBoolean("extra_"+i,false)
            val available=ru.keyquest.core.PilotExtras.available(i,cursor)
            add(c,text(extra.stage.title+if(done)" ✓" else "",16,white,true),6)
            add(c,text(extra.stage.goal,14,muted),2)
            button(c,if(available)"Играть" else "После упражнения "+extra.requiredCursor,enabled=available){pilotStage(pilotStages.size+i)}
        }
        button(c,"Сочини свой мотив",enabled=cursor>=3){pilotCompose()}
        if(cursor==pilotStages.size)add(c,text("Первый мини-концерт выполнен!''')
patch(p,'        if(index !in pilotStages.indices||index>pilotCursor()){pilotIntro();return}', '''        val optional=index>=pilotStages.size
        val extraIndex=index-pilotStages.size
        if(if(optional)!ru.keyquest.core.PilotExtras.available(extraIndex,pilotCursor()) else index !in pilotStages.indices||index>pilotCursor()){pilotIntro();return}
        val chosen=if(optional)ru.keyquest.core.PilotExtras.stages[extraIndex] else pilotStages[index]''')
patch(p,'routedPage({pilotStage(index,tempo,fragment)},true,"pilotStage",""+pilotStages[index].title,"Первая музыка · "+(index+1)+"/"+pilotStages.size)', '''routedPage({pilotStage(index,tempo,fragment)},true,"pilotStage",chosen.title,if(optional)"Музыкальная мастерская" else "Первая музыка · "+(index+1)+"/"+pilotStages.size)''')
patch(p,'        val full=pilotStages[index]','        val full=chosen')
patch(p,'if(rehearsal)"К полной версии упражнения" else if(index+1==pilotStages.size)"Завершить урок" else "Следующее упражнение"','if(rehearsal)"К полной версии упражнения" else if(optional)"К мастерской" else if(index+1==pilotStages.size)"Завершить урок" else "Следующее упражнение"')
patch(p,'            if(rehearsal)pilotStage(index)\n            else{','''            if(rehearsal)pilotStage(index)
            else if(optional)pilotIntro()
            else{''')
patch(p,'                if(!rehearsal)pilotPrefs().edit().putInt("cursor",maxOf(pilotCursor(),index+1)).apply()','''                if(!rehearsal){
                    if(optional)pilotPrefs().edit().putBoolean("extra_"+extraIndex,true).apply()
                    else pilotPrefs().edit().putInt("cursor",maxOf(pilotCursor(),index+1)).apply()
                }''')
patch(p,'    private fun pilotPlay(tones:',r'''    private fun pilotCompose(){
        if(pilotCursor()<3){pilotIntro();return}
        routedPage({pilotCompose()},true,"pilotCompose","Сочини свой мотив","Музыкальная мастерская")
        val c=card()
        add(c,text("Музыка может начинаться с твоей собственной идеи. Попробуй придумать четыре звука из до, ре и ми. Можно повторять ноты. Сначала закончи на до, затем попробуй закончить на ре: сравни ощущения.",17),0)
        val keyboard=KeyboardView(this,60,72,true)
        keyboard.pressed=setOf(60,62,64);add(c,keyboard,8,112)
        val output=text("—  —  —  —",24,gold,true);add(c,output,8)
        val status=text("Нажми «Записать четыре ноты» и сыграй.",16);add(c,status,4)
        val generation=pageGeneration
        val pitches=mutableListOf<Int>()
        val down=mutableSetOf<Pair<Int,Int>>()
        var candidate:Int?=null
        var invalid=false
        var recording=false
        val names=mapOf(60 to "До",62 to "Ре",64 to "Ми")
        fun refresh(){
            output.text=(pitches.map{names.getValue(it)}+List(4-pitches.size){"—"}).joinToString("  ")
        }
        button(c,"Записать четыре ноты",true){
            if(!midi.ready){status.text="Сначала подключи MIDI.";return@button}
            stopLab();pitches.clear();down.clear();candidate=null;invalid=false
            recording=true;refresh();status.text="Играй по одной клавише. Отпускай каждую перед следующей."
        }
        button(c,"Послушать свой мотив"){
            if(pitches.size==4&&!recording)ensureAudio(c){pilotPlay(pitches.map{ru.keyquest.core.PilotMusic.Tone(it)})}
            else status.text="Сначала сыграй четыре ноты."
        }
        button(c,"К мастерской"){pilotIntro()}
        add(c,text("Приложение воспроизводит выбранные высоты ровными четвертями, а не записывает исходный ритм или звук инструмента. У творчества нет проходного балла.",13,muted),6)
        pilotInput={event->
            if(recording&&generation==pageGeneration&&midi.ready){
                fun release(p:Int,ch:Int){
                    if(down.remove(ch to p)&&down.isEmpty()){
                        if(!invalid&&candidate!=null){
                            pitches.add(candidate!!);refresh()
                            if(pitches.size==4){
                                recording=false
                                status.text=if(pitches.last()==60)"Мотив готов. Послушай, как он заканчивается на до. Затем создай другой." else "Мотив готов. Послушай его и попробуй другой последний звук."
                            }else status.text="Получено "+pitches.size+" из 4."
                        }else status.text="Попробуй одну из трех белых клавиш: до, ре или ми."
                        candidate=null;invalid=false
                    }
                }
                when(event){
                    is MidiEvent.NoteOn->if(event.velocity>0){
                        if(down.add(event.channel to event.note)){
                            if(down.size==1&&event.note in names.keys)candidate=event.note else invalid=true
                        }
                    }else release(event.note,event.channel)
                    is MidiEvent.NoteOff->release(event.note,event.channel)
                    is MidiEvent.Control->if(event.number in listOf(120,123)){
                        recording=false;down.clear();status.text="MIDI сброшено. Начни запись заново."
                    }
                }
            }
        }
    }
    private fun pilotPlay(tones:''')
patch(p,'        if(screen=="pilotStage"){','        if(screen=="pilotStage"||screen=="pilotCompose"){')
test=root/"tests/CoreTest.kt"
patch(test,'    ok(pilot.fragments(pilot.stages.last())==pilot.bars,"pilot rehearsal splits at real bar boundaries")','''    ok(pilot.fragments(pilot.stages.last())==pilot.bars,"pilot rehearsal splits at real bar boundaries")
    run{
        val extras=ru.keyquest.core.PilotExtras
        ok(extras.all.size==5,"five additional transfer exercises")
        ok(extras.all.none{it.stage.tones.any{t->t.pitch !in setOf(60,62,64)}},"extras use only introduced pitches")
        ok(extras.all.filter{it.stage.timed}.all{e->pilot.fragments(e.stage).size==4&&pilot.fragments(e.stage).all{bar->bar.sumOf{it.beats}==4}},"three original pieces have four complete bars")
        ok(!extras.available(0,2)&&extras.available(0,3)&&!extras.available(2,4)&&extras.available(2,5),"extras unlock only after prerequisites")
        for(e in extras.all){
            var start=0L
            val played=e.stage.tones.map{t->val hit=ru.keyquest.core.PilotMusic.Hit(t.pitch,start,t.beats*1000L-100);start+=t.beats*1000L;hit}
            ok(pilot.evaluate(e.stage,played).passed,"extra ideal "+e.stage.title)
            ok(!pilot.evaluate(e.stage,emptyList()).passed,"extra requires real notes")
        }
    }''')
patch(root/"app/build.gradle.kts",'versionName = "4.0.3-pilot-visual"','versionName = "4.0.4-pilot-workshop"')
patch(root/"app/build.gradle.kts","versionCode = 147","versionCode = 148")
print("4.0.4: five optional repertoire/ear activities and MIDI motif workshop.")
