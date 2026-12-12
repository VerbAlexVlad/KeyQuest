    /** Candidate attempts use separate history, never training stars or independent credit. */
    private fun methodControlPreview(lesson:String,screenIndex:Int,taskIndex:Int,t:org.json.JSONObject){
        val plan=t.getJSONObject("controlPreview")
        val variants=method001Objects(plan.getJSONArray("variants"))
        val prefs=getSharedPreferences("methodcourse_control_preview_v1",MODE_PRIVATE)
        val midiMode=plan.getString("kind")=="midi"
        routedPage({methodCourseRunTask(lesson,screenIndex,taskIndex,null)},false,"methodCourseTask","Самостоятельная проверка","Пробный контроль")
        val gen=pageGeneration
        val c=card();val body=col();val info=method001Plain("",15f)
        add(c,method001Plain("Без подсказок в попытке. Результат локальный, не зачёт курса. Независимость от прежних предъявлений не подтверждена.",14f),4)
        add(c,body,6);add(c,info,8)
        val logic=ru.keyquest.core.MethodCourseLogic
        var finished=false
        fun live()=gen==pageGeneration&&!isFinishing&&!finished
        val shown=variants.map{it.getString("id")}.filter{prefs.contains("shown_"+it)}.toSet()
        val selected=logic.nextControlVariant(variants.map{it.getString("id")},shown)
        val v=variants.firstOrNull{it.getString("id")==selected}
        fun finish(passed:Boolean,detail:String){
            if(!live()||selected==null)return
            stopLab();finished=true;body.removeAllViews()
            val saved=prefs.edit().putString("result_"+selected,if(passed)"passed" else "review").putString("detail_"+selected,detail).commit()
            info.text=detail+if(saved)"\nРезультат сохранён отдельно от звёзд." else "\nНе удалось сохранить результат."
            button(body,"Следующая попытка"){methodCourseTask(lesson,screenIndex,taskIndex)}
        }
        fun quiz(v:org.json.JSONObject){
            val items=method001Objects(v.getJSONArray("items"))
            val answers=mutableListOf<Boolean>()
            fun render(){
                if(!live())return
                body.removeAllViews()
                if(answers.size==items.size){
                    val result=logic.controlQuiz(items.map{it.getString("component")},answers,v.getInt("minCorrect"),method001ObjectsForProgress(v.getJSONArray("required")).toSet())
                    finish(result.passed,"Верных ответов: "+result.correct+"/"+items.size+if(result.passed)". Условия пробной проверки выполнены." else ". Повтори материал урока. Не все условия выполнены.")
                    return
                }
                val item=items[answers.size];val choices=item.getJSONArray("choices")
                val index=answers.size
                add(body,method001Plain("Вопрос "+(index+1)+" из "+items.size,14f),4)
                add(body,method001Plain(item.getString("prompt"),20f),6)
                for(i in (0 until choices.length()).shuffled()){
                    button(body,choices.getString(i)){
                        if(live()&&answers.size==index){answers.add(i==item.getInt("correct"));render()}
                    }
                }
            }
            render()
        }
        fun playing(v:org.json.JSONObject){
            val patterns=method001Objects(v.getJSONArray("patterns"))
            val policy=plan.getString("policy")
            val letters=listOf("C","C#","D","D#","E","F","F#","G","G#","A","A#","B")
            val results=mutableListOf<Boolean>()
            val handler=android.os.Handler(android.os.Looper.getMainLooper())
            fun render(){
                if(!live())return
                body.removeAllViews()
                if(results.size==patterns.size){
                    val pass=results.all{it}
                    finish(pass,"Верных фрагментов: "+results.count{it}+"/"+results.size+". Ритм и аппликатура не оценивались.")
                    return
                }
                val target=method001Ints(patterns[results.size].getJSONArray("notes"))
                val phrase=target.joinToString(" – "){n->if(plan.getString("display")=="letters")letters[n%12] else methodCourseName(n)+(n/12-1).toString()}
                add(body,method001Plain("Фрагмент "+(results.size+1)+" из "+patterns.size,14f),4)
                add(body,method001Plain(phrase,23f),8)
                add(body,method001Plain(if(policy=="octave_shift")"Играй в удобной октаве, сохраняя интервалы и направление." else "Играй в указанной октаве. Цифра 4 обозначает первую октаву.",14f),4)
                val cap=ru.keyquest.core.Method001Logic.Capture(target.size)
                val step=results.size
                var active=false
                fun interrupt(message:String){
                    if(!live()||!active||results.size!=step)return
                    active=false;cap.abort();finish(false,message)
                }
                fun monitor(){
                    if(!live()||!active||results.size!=step)return
                    if(!midi.ready||!hasWindowFocus())interrupt("Попытка прервана. Вариант уже предъявлен и не будет повторён.")
                    else handler.postDelayed({monitor()},150)
                }
                button(body,"Начать игру",true){
                    if(live()&&!active&&results.size==step){
                        if(!midi.ready){info.text="Подключи синтезатор по USB-MIDI."}
                        else{
                            stopLab();active=true;info.text="Играй по одному звуку. После последнего отпускания заверши фрагмент."
                            pilotInput={event->
                                if(live()&&active&&results.size==step&&midi.ready&&hasWindowFocus()){
                                    when(event){
                                        is MidiEvent.NoteOn->cap.on(event.note,event.channel,event.velocity)
                                        is MidiEvent.NoteOff->cap.off(event.note,event.channel)
                                        is MidiEvent.Control->cap.control(event.number)
                                    }
                                    if(cap.invalid)interrupt("Некорректная попытка: лишнее или одновременное нажатие, непарное отпускание либо педаль.")
                                }
                            }
                            monitor()
                        }
                    }
                }
                button(body,"Завершить фрагмент"){
                    if(live()&&active&&results.size==step){
                        if(!midi.ready||!hasWindowFocus())interrupt("Связь с инструментом прервана.")
                        else if(!cap.complete){info.text="Сначала закончи фрагмент и отпусти все клавиши."}
                        else{
                            active=false;stopLab();results.add(logic.phrase(cap.snapshot(),target,policy));info.text="";render()
                        }
                    }
                }
            }
            render()
        }
        if(v==null){info.text="Все локальные варианты уже предъявлены. Новых вариантов пока нет; повтори обычную тренировку."}
        else{
            val start=button(body,"Начать новую попытку",true){
                if(live()&&!prefs.contains("shown_"+v.getString("id"))){
                    if(midiMode&&!midi.ready){info.text="Подключи синтезатор по USB-MIDI."}
                    else if(!prefs.edit().putBoolean("shown_"+v.getString("id"),true).commit()){info.text="Не удалось записать предъявление. Попытка не начата."}
                    else{info.text="";if(midiMode)playing(v) else quiz(v)}
                }
            }
            start.tag="method-control-start"
        }
        button(c,"К экрану"){stopLab();methodCourseScreen(lesson,screenIndex)}
    }
