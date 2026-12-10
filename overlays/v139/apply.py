from pathlib import Path
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
def patch(p,old,new):
    s=p.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(p),old,s.count(old))
    p.write_text(s.replace(old,new),encoding="utf-8")
p=app/"MainActivity.kt"
patch(p,'button(body,"Проверить себя",true){guidedQuestion(s,index,step.practice.options.shuffled())}', '''val exercise=guidedKeyboardNotes(s,index)
        if(exercise!=null){
            button(body,"Играть на синтезаторе",true){guidedKeyboardExercise(s,index,exercise)}
        }else{
            button(body,"Проверить себя",true){guidedQuestion(s,index,step.practice.options.shuffled())}
        }
        if(Academy.lesson(s).midiRequired)button(body,"Практика по теме"){guidedPractical(s)}''')
patch(p,'        val fresh=freshMidiPress(held,e)','''        if(screen=="guidedKeyboardExercise"){
            guidedKeyboardInput?.invoke(e)
            return
        }
        val fresh=freshMidiPress(held,e)''')
patch(p,'    private fun guidedExplain(s:Skill,index:Int){',r'''    private var guidedKeyboardInput:((ru.keyquest.core.MidiEvent)->Unit)?=null
    private fun guidedKeyboardNotes(s:Skill,index:Int):List<Int>?=when(s){
        Skill.BLACK->listOf(listOf(61,63,66,68,70),listOf(48,60,72),listOf(53,65,77),listOf(64,65,71,72)).getOrNull(index)
        Skill.LETTER->listOf(listOf(60,62,64),listOf(65,67),listOf(69,71),listOf(60,62,64,65,67,69,71,72)).getOrNull(index)
        Skill.KEY->listOf(listOf(60,65),listOf(60,62,64,65,67,69,71),listOf(60),listOf(60,72,60)).getOrNull(index)
        Skill.OCTAVE->listOf(listOf(60,72),listOf(48,60,72),listOf(72,60,48),listOf(60,72)).getOrNull(index)
        Skill.FINGERS->when(index){
            1->listOf(60,62,64,65,67)
            2->listOf(48,50,52,53,55)
            3->listOf(60,62,64,65,67,65,64,62,60,48,50,52,53,55,53,52,50,48)
            else->null
        }
        else->null
    }
    private fun guidedKeyboardExercise(s:Skill,index:Int,notes:List<Int>){
        page("guidedKeyboardExercise","Игра на синтезаторе",GuidedCourse.lessons.getValue(s)[index].title)
        val c=card()
        add(c,text("Сыграй указанные ноты по одной. Отпускай клавишу перед следующей. Сначала с подсказкой, затем без подсветки.",16),0)
        if(s==Skill.FINGERS)add(c,text("Следи за пальцами самостоятельно: MIDI проверяет только клавиши.",14,muted))
        val keyboard=KeyboardView(this,minOf(48,notes.minOrNull()!!),maxOf(72,notes.maxOrNull()!!),true)
        add(c,keyboard,8,112)
        val names=listOf("До","До♯","Ре","Ре♯","Ми","Фа","Фа♯","Соль","Соль♯","Ля","Ля♯","Си")
        val letters=listOf("C","C♯","D","D♯","E","F","F♯","G","G♯","A","A♯","B")
        val target=text("",23,gold,true);add(c,target,8)
        val feedback=text("",16);add(c,feedback,5)
        var sequence=notes
        var position=0
        var round=0
        var running=false
        var wrong=false
        val down=mutableSetOf<Pair<Int,Int>>()
        val generation=pageGeneration
        val next=button(c,"Следующий шаг",true,false){
            val size=GuidedCourse.lessons.getValue(s).size
            guidedSave(s,maxOf(guidedCursor(s),index+1))
            if(index+1==size)guidedSummary(s)else guidedExplain(s,index+1)
        }
        fun render(){
            if(round>=2){
                keyboard.pressed=emptySet();target.text="Упражнение выполнено"
                next.isEnabled=true;next.alpha=1f;return
            }
            val note=sequence[position]
            keyboard.pressed=if(round==0)setOf(note)else emptySet()
            target.text=(if(round==0)"С подсказкой" else "Без подсветки")+" · "+(position+1)+"/"+sequence.size+"\n"+(if(s==Skill.LETTER)letters[note%12] else names[note%12])+" · "+letters[note%12]+(note/12-1)
        }
        render()
        button(c,"Начать заново",true){
            if(!midi.ready){feedback.text="Подключи MIDI";return@button}
            down.clear();position=0;round=0;wrong=false;sequence=notes;running=true
            next.isEnabled=false;feedback.text="Отпусти все клавиши и начни.";render()
        }
        if(!midi.ready)button(c,"Подключить MIDI"){diagnostics()}
        button(c,"К объяснению"){guidedExplain(s,index)}
        guidedKeyboardInput={event->
            if(generation==pageGeneration&&running&&midi.ready){
                when(event){
                    is ru.keyquest.core.MidiEvent.NoteOn->{
                        val key=event.channel to event.note
                        if(event.velocity>0){
                            if(down.add(key)){
                                if(down.size!=1||event.note!=sequence[position])wrong=true
                                feedback.text=if(wrong)"Не та клавиша. Отпусти и повтори." else "Верно. Отпусти клавишу."
                            }
                        }else if(down.remove(key)&&down.isEmpty()){
                            if(!wrong)position++
                            wrong=false
                        }
                    }
                    is ru.keyquest.core.MidiEvent.NoteOff->{
                        if(down.remove(event.channel to event.note)&&down.isEmpty()){
                            if(!wrong)position++
                            wrong=false
                        }
                    }
                    is ru.keyquest.core.MidiEvent.Control->if(event.number in listOf(120,123)){
                        running=false;down.clear();feedback.text="MIDI сброшено. Начни заново."
                    }
                }
                if(position==sequence.size){
                    round++;position=0
                    if(round==1){sequence=if(s==Skill.FINGERS)notes else notes.shuffled();feedback.text="Теперь без подсветки."}
                    else{running=false;feedback.text="Оба раунда выполнены."}
                }
                render()
            }
        }
        add(body,c,0)
    }
    private fun guidedExplain(s:Skill,index:Int){''')
# The event type may be in app or core; use the existing import/type resolution.
s=p.read_text(encoding="utf-8").replace("ru.keyquest.core.MidiEvent","MidiEvent")
p.write_text(s,encoding="utf-8")
patch(root/"app/build.gradle.kts",'versionName = "3.8.114-offline-scores"','versionName = "3.8.115-guided-midi"')
patch(root/"app/build.gradle.kts","versionCode = 140","versionCode = 141")
print("3.8.115: first-world guided MIDI note drills, existing final credits retained.")
