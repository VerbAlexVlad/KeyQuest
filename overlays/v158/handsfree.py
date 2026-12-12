from pathlib import Path
root=Path("KeyQuest-v2.0")
src=Path("overlays/v158")
app=root/"app/src/main/java/ru/keyquest/app"
p=app/"MainActivity.kt"
s=p.read_text(encoding="utf-8")
def once(old,new):
    global s
    assert s.count(old)==1,(old[:150],s.count(old))
    s=s.replace(old,new)
once("    private var methodCourseUiFixture=false",(src/"HandsfreeMethods.inc").read_text(encoding="utf-8")+"\n    private var methodCourseUiFixture=false")
# Preserve the existing MIDI event dispatcher, but consume navigation before
# the lesson capture handler. Include theory-only stage pages.
a=s.index("            pilotInput?.invoke(e)")
before=s[:a]
assert before.rstrip().endswith("{")
line=before.rsplit("\n",2)[-2]
assert "method001Task" in line and "methodCourseTask" in line,line
s=s[:a]+s[a:].replace("            pilotInput?.invoke(e)","            if(!methodHandsMidi(e))pilotInput?.invoke(e)",1)
once('screen=="method001Task"||screen=="methodCourseTask"){','screen=="method001Task"||screen=="methodCourseTask"||screen=="methodCourseScreen"||screen=="methodGuardian"||screen=="method001Intro"||screen=="methodCourseLesson"){')
# Scope edits to the first-lesson code, not to shared audio/other exercises.
a=s.index("    private fun method001Task(index:Int){")
b=s.index("\n    private fun ",a+10)
prefix=s[:a];tail=s[b:];s=s[a:b]
once("        val c=card()\n        val activeContent=col()",'''        val c=card()
        if(!methodCourseUiFixture)methodHandsTop(c,"Первый урок / Этап "+screen){method001Intro()}
        val activeContent=col()''')
once("        fun live()=generation==pageGeneration&&!isFinishing\n        fun save",'''        fun live()=generation==pageGeneration&&!isFinishing
        var autoAdvance=false
        fun advance(){
            if(!live()||!method001TaskDone(task))return
            val last=index==tasks.lastIndex||tasks[index+1].getString("screen")!=sid
            if(last&&!methodCourseUiFixture){
                if(tasks.any{it.getString("screen")==sid&&!method001TaskDone(it)}){feedback.text="Выполни все задания этого этапа.";return}
                if(!methodMarkStage("001",screen-1,screens.size)){feedback.text="Не удалось сохранить этап.";return}
            }
            if(prefs.edit().putInt("cursor",(index+1).coerceAtMost(tasks.lastIndex)).commit()){
                if(index==tasks.lastIndex){
                    if(midi.ready)methodOpenRoute("002")else methodCourseIntro()
                }else method001Task(index+1)
            }else feedback.text="Не удалось сохранить позицию."
        }
        fun save''')
once("            activeContent.visibility=View.GONE\n        }",'''            activeContent.visibility=View.GONE
            if(!methodCourseUiFixture){
                if(method001TaskDone(task)&&midi.ready){
                    autoAdvance=true
                    methodHandsInstall({true}){}
                    c.postDelayed({if(live()&&midi.ready&&hasWindowFocus())advance()else{autoAdvance=false;if(live())methodHandsInstall({true}){advance()}}},850)
                }else if(!method001TaskDone(task))methodHandsInstall({true}){method001Task(index)}
                else methodHandsInstall({true}){advance()}
            }
        }''')
once('        }else add(c,method001Plain("Проверка без подсветки. Результат пробный; история прежних версий пока неполная."),6)','''        }else {
            val warning=method001Plain("Проверка без подсветки. Результат пробный; история прежних версий пока неполная.")
            lessonExplanation=warning
            add(c,warning,6)
        }''')
# Keep theory rendering independent from exercise rendering; exercise callbacks
# may hide the theory for unassisted trials, but must never show it again.
once("                    lessonArtwork?.visibility=if(guided)View.VISIBLE else View.GONE\n                    lessonExplanation?.visibility=if(guided)View.VISIBLE else View.GONE",'''                    lessonArtwork?.visibility=if(guided&&methodCourseUiFixture)View.VISIBLE else View.GONE
                    lessonExplanation?.visibility=if(guided&&methodCourseUiFixture)View.VISIBLE else View.GONE''')
once('                button(activeContent,"Начать сравнения",true){stopLab();ear()}','''                button(activeContent,"Начать сравнения",true){stopLab();ear()}''')
# Render the controls only when the learner has finished the reading pages.
once("        when(id){","        fun renderExercise(){\n        when(id){")
pos=s.index('        button(c,if(index==tasks.lastIndex)"Завершить уровень" else "Дальше"){')
s=s[:pos]+'''        }
        if(methodCourseUiFixture){renderExercise()
            button(c,if(index==tasks.lastIndex)"Завершить уровень" else "Дальше"){advance()}
            button(c,"К списку экранов"){active=false;capture?.abort();method001Intro()}
        }else{
            methodHandsTheory(c,lessonExplanation as? android.widget.TextView,lessonArtwork,activeContent,"001:"+sid){
                renderExercise()
                methodHandsPanel(activeContent,feedback,{!active&&!autoAdvance},{method001Task(index)},{finished&&!autoAdvance})
                // Wait for explicit learner action, even after the last theory page.
                val next=methodHandsHint(c,"Продолжить / повторить"){
                    if(finished&&method001TaskDone(task))advance()
                    else if(finished)method001Task(index)
                }
                next.tag="method-hands-touch-fallback"
                fun fallback(){
                    if(!live()||!next.isAttachedToWindow)return
                    next.visibility=if(finished&&!midi.ready)View.VISIBLE else View.GONE
                    next.postDelayed({fallback()},250)
                }
                next.post{fallback()}
            }
        }
    }'''
# First note-finding exercise originally required touching an on-screen keyboard.
# Use the actual MIDI pitches, preserving exact target and octave.
once('''                    add(activeContent,Method001Keys(this,range[0],range[1],pick={n->
                        if(n==q.getInt("target"))correct++
                        i++;search()
                    }),3,132)''','''                    fun select(n:Int){
                        if(n==q.getInt("target"))correct++
                        i++;search()
                    }
                    add(activeContent,Method001Keys(this,range[0],range[1],pick={n->select(n)}),3,132)
                    if(!methodCourseUiFixture){
                        add(activeContent,method001Plain("Сыграй До в показанном регистре на синтезаторе.",14f),4)
                        methodHandsInstall({!active&&!finished}){n->if(n in range[0]..range[1])select(n)}
                    }''')
# The panel handler is installed before rendering so a task-specific handler
# may override it (e.g. direct note recognition).
once('''                renderExercise()
                methodHandsPanel(activeContent,feedback,{!active&&!autoAdvance},{method001Task(index)},{finished&&!autoAdvance})''','''                methodHandsPanel(activeContent,feedback,{!active&&!autoAdvance},{method001Task(index)},{finished&&!autoAdvance})
                renderExercise()''')
# Optional audio is a separate choice before the exercise. Playback never completes it.
once('''                button(activeContent,"Послушать",true){ensureAudio(c){method001Audio(data,"first_light"){save("viewed","Образец прослушан. Играть будем позже.")}}}''','''                if(methodCourseUiFixture){
                    button(activeContent,"Послушать",true){ensureAudio(c){method001Audio(data,"first_light"){save("viewed","Образец прослушан. Играть будем позже.")}}}
                }else{
                    var heard=false
                    add(activeContent,method001Plain("Послушай короткую мелодию. Можно повторять сколько угодно, а продолжить — когда будешь готов.",16f),4)
                    button(activeContent,"Послушать",true){
                        if(live()&&!finished&&!methodHandsAudioBusy())ensureAudio(c){method001Audio(data,"first_light",onError={feedback.text="Не удалось проиграть. Повтори."}){heard=true;feedback.text="Пример закончился. Можно послушать ещё раз или продолжить."}}
                    }
                    button(activeContent,"Продолжить обучение"){
                        if(live()&&!finished&&!methodHandsAudioBusy())save("viewed",if(heard)"Образец прослушан." else "Ознакомление завершено, звуковой пример пропущен.")
                    }
                }''')
once('''                quiz(List(refs.length()){i->bank.first{it.getString("id")==refs.getString(i)}})
                if(id=="001.03-T01")button(c,"Послушать пример звука"){
                    if(live()&&!finished)ensureAudio(c){method001Audio(data,"single_note")}
                }''','''                val questions=List(refs.length()){i->bank.first{it.getString("id")==refs.getString(i)}}
                if(id=="001.03-T01"&&!methodCourseUiFixture){
                    add(activeContent,method001Plain("Послушай, как звучит одна нота. Затем переходи к вопросу, когда будешь готов.",16f),4)
                    button(activeContent,"Послушать пример звука",true){
                        if(live()&&!finished&&!methodHandsAudioBusy())ensureAudio(c){method001Audio(data,"single_note",onError={feedback.text="Не удалось проиграть. Повтори."}){feedback.text="Пример закончился. Можно повторить или продолжить."}}
                    }
                    button(activeContent,"Продолжить обучение"){
                        if(live()&&!finished&&!methodHandsAudioBusy()){feedback.text="";quiz(questions)}
                    }
                }else{
                    quiz(questions)
                    if(id=="001.03-T01")button(c,"Послушать пример звука"){if(live()&&!finished)ensureAudio(c){method001Audio(data,"single_note")}}
                }''')
# Automatic ear playback and advance between comparisons; retain explicit
# replay controls for touch and retry without replacing the assessment.
once('                    button(activeContent,"Послушать два звука",true){','                    val listen=button(activeContent,"Послушать два звука",true){')
once('                        button(activeContent,"Следующее сравнение",true){if(live()&&!finished&&answers.size==questionIndex+1){stopLab();feedback.text="";ear()}}','''                        val nextComparison=button(activeContent,"Следующее сравнение",true){if(live()&&!finished&&answers.size==questionIndex+1){stopLab();feedback.text="";ear()}}
                        // Wait for explicit next-comparison command.''')
once('''                    }
                }
                add(activeContent,method001Plain("Три примера:''','''                    }
                    // Wait for explicit listening command.
                }
                add(activeContent,method001Plain("Три примера:''')
once('                    if(!midi.ready){\n                        current?.abort();active=false;capture=null','                    if(!midi.ready||!hasWindowFocus()){\n                        current?.abort();active=false;capture=null')
once('if(live()&&active&&!finished&&midi.ready){','if(live()&&active&&!finished&&midi.ready&&hasWindowFocus()){')
# Keep audio note capture disabled during app playback; duration follows the
# already validated source events, with a small release guard.
s=prefix+s+"\n"+tail
a=s.index("    private fun method001Audio(")
b=s.index("\n    private fun ",a+10)
part=s[a:b]
old="        val playback=ru.keyquest.core.Method001Logic.DemoPlayback(events.size)"
assert part.count(old)==1
part=part.replace(old,'''        methodHandsAudioGeneration=pageGeneration
        methodHandsAudioUntil=android.os.SystemClock.elapsedRealtime()+250L+events.maxOf{it.getLong("atMs")+it.getLong("durationMs")}
'''+old)
s=s[:a]+part+s[b:]
p.write_text(s,encoding="utf-8")
