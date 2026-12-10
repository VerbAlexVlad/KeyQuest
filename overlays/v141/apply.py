from pathlib import Path
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
def patch(p,old,new):
    s=p.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(p),old,s.count(old))
    p.write_text(s.replace(old,new),encoding="utf-8")
p=app/"MainActivity.kt"
patch(p,'        if(exercise!=null){','''        if(s in ru.keyquest.core.RhythmTransfer.skills){
            button(body,"Играть ритм на синтезаторе",true){guidedRhythmExercise(s,index)}
        }else if(exercise!=null){''')
patch(p,'        val fresh=freshMidiPress(held,e)','''        if(screen=="guidedRhythmExercise"){
            guidedRhythmInput?.invoke(e)
            return
        }
        val fresh=freshMidiPress(held,e)''')
patch(p,'    private var guidedKeyboardInput:',r'''    private var guidedRhythmInput:((MidiEvent)->Unit)?=null
    private fun guidedRhythmExercise(s:Skill,index:Int){
        page("guidedRhythmExercise","Ритм на синтезаторе",GuidedCourse.lessons.getValue(s)[index].title)
        val sample=ru.keyquest.core.RhythmTransfer.bank(s)[index]
        val c=card()
        add(c,text("Играй записанный ритм на до первой октавы (C4), без педали. Сначала с образцом, затем самостоятельно.",16),0)
        add(c,ScoreView(this,listOf(sample.bar),showMeter=true),8,158)
        val timeline=StudyTimelineView(this,sample.bar)
        add(c,timeline,8,78)
        val tempo=if(s==Skill.SIXTEENTHS||s==Skill.LENGTH)40 else 50
        val beat=60_000L/tempo
        val expected=sample.expected.map{(start,length)->start*beat/12 to length*beat/12}
        val total=sample.bar.totalUnits*beat/12
        val status=text("",18,gold,true);add(c,status,8)
        val feedback=text("",15);add(c,feedback,8)
        val generation=pageGeneration
        var round=0
        var active=false
        var start=0L
        var press:Long?=null
        var channel:Int?=null
        var extra=false
        var pedal=false
        val played=mutableListOf<Pair<Long,Long>>()
        val handler=android.os.Handler(android.os.Looper.getMainLooper())
        var attempt=0
        val next=button(c,"Следующий шаг",true,false){
            val size=GuidedCourse.lessons.getValue(s).size
            guidedSave(s,maxOf(guidedCursor(s),index+1))
            if(index+1==size)guidedSummary(s)else guidedExplain(s,index+1)
        }
        fun live(id:Int)=generation==pageGeneration&&id==attempt&&!isFinishing
        fun finish(id:Int){
            if(!live(id)||!active)return
            active=false
            val noteOk=played.size==expected.size&&!extra&&press==null&&!pedal
            val timing=noteOk&&played.zip(expected).all{(actual,target)->
                val tolerance=minOf(220L,maxOf(85L,target.second/3))
                kotlin.math.abs(actual.first-target.first)<=tolerance
            }
            val lengths=noteOk&&played.zip(expected).all{(actual,target)->
                kotlin.math.abs(actual.second-target.second)<=maxOf(85L,minOf(350L,target.second/3))
            }
            if(timing&&lengths&&midi.ready){
                round++
                if(round==2){
                    status.text="Оба раунда выполнены";feedback.text="Ноты, вступления и длительности верны."
                    next.isEnabled=true;next.alpha=1f
                }else{
                    timeline.visibility=View.GONE
                    status.text="Раунд 2: без схемы длительностей"
                    feedback.text="Нажми Старт и сыграй по нотам."
                }
            }else{
                status.text="Повтори попытку"
                feedback.text=if(!noteOk)"Проверь количество нажатий, паузы и педаль." else if(!timing)"Проверь моменты вступления." else "Проверь длительность удержания."
            }
        }
        button(c,"Послушать образец"){
            if(round==0&&!active)ensureAudio(c){
                stopLab();val token=labToken;val base=System.nanoTime()+150_000_000L
                for(n in ru.keyquest.core.Notation.sounding(sample.bar)){
                    val from=base+n.onset*beat*1_000_000L/12
                    val until=base+(n.onset+n.units)*beat*1_000_000L/12
                    at(from,token){val stream=audio.note(n.midi,n.velocity);at(until,token){audio.stop(stream)}}
                }
            }
        }
        button(c,"Старт · "+tempo+" BPM",true){
            if(!midi.ready){feedback.text="Подключи MIDI";return@button}
            if(round>=2)return@button
            ensureAudio(c){
                stopLab();attempt++;val id=attempt
                played.clear();press=null;channel=null;extra=false;pedal=false;active=true
                start=android.os.SystemClock.uptimeMillis()+4*beat+250
                feedback.text="Отпусти все клавиши. Вступай после четырёх щелчков."
                val count=((total+beat-1)/beat).toInt()
                for(i in -4..count){
                    val tick=start+i*beat
                    handler.postDelayed({
                        if(live(id)&&active){
                            status.text=if(i<0)"Отсчёт: "+(i+5) else "Доля "+(i+1)
                            val stream=audio.note(if(i<0)84 else 76)
                            handler.postDelayed({audio.stop(stream)},55)
                        }
                    },maxOf(0L,tick-android.os.SystemClock.uptimeMillis()))
                }
                handler.postDelayed({finish(id)},maxOf(0L,start+total+400-android.os.SystemClock.uptimeMillis()))
            }
        }
        guidedRhythmInput={event->
            if(active&&generation==pageGeneration){
                val now=android.os.SystemClock.uptimeMillis()-start
                fun release(note:Int,ch:Int){
                    val p=press
                    if(note==60&&p!=null&&channel==ch){
                        played.add(p to (now-p));press=null;channel=null
                    }
                }
                when(event){
                    is MidiEvent.NoteOn->if(event.velocity>0){
                        if(event.note!=60||press!=null||now< -220||now>total){extra=true}
                        else{press=now;channel=event.channel}
                    }else release(event.note,event.channel)
                    is MidiEvent.NoteOff->release(event.note,event.channel)
                    is MidiEvent.Control->if(event.number==64){pedal=true}else if(event.number in listOf(120,123)){extra=true}
                }
            }
        }
        status.text="Раунд 1: с подсказкой"
        if(!midi.ready)button(c,"Подключить MIDI"){diagnostics()}
        button(c,"К объяснению"){guidedExplain(s,index)}
        add(body,c,0)
    }
    private var guidedKeyboardInput:''')
patch(root/"app/build.gradle.kts",'versionName = "3.8.116-reading-midi"','versionName = "3.8.117-rhythm-midi"')
patch(root/"app/build.gradle.kts","versionCode = 142","versionCode = 143")
print("3.8.117: 40 guided rhythm cards with timed MIDI attacks and releases.")
