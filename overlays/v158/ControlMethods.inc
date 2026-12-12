    /** Candidate attempts use separate history, never training stars or independent credit. */
    private fun methodControlPreview(lesson:String,screenIndex:Int,taskIndex:Int,t:org.json.JSONObject){
        val plan=t.getJSONObject("controlPreview")
        val variants=method001Objects(plan.getJSONArray("variants"))
        val prefs=getSharedPreferences("methodcourse_control_preview_v1",MODE_PRIVATE)
        val kind=plan.getString("kind")
        val midiMode=kind in setOf("midi","timed","ear_midi")
        routedPage({methodCourseRunTask(lesson,screenIndex,taskIndex,null)},false,"methodCourseTask","Самостоятельная проверка","Пробный контроль")
        val gen=pageGeneration
        val c=card();val body=col();val info=method001Plain("",15f)
        if(!methodCourseUiFixture)methodHandsTop(c,"Этап "+(screenIndex+1)+" / Проверка"){methodCourseLesson(lesson)}
        add(c,method001Plain("Без подсказок в попытке. Результат локальный, не зачёт курса. Независимость от прежних предъявлений не подтверждена.",14f),4)
        add(c,body,6);add(c,info,8)
        val logic=ru.keyquest.core.MethodCourseLogic
        var finished=false
        var handsIdle:()->Boolean={true}
        fun live()=gen==pageGeneration&&!isFinishing&&!finished
        val shown=variants.map{it.getString("id")}.filter{prefs.contains("shown_"+it)}.toSet()
        val fresh=logic.nextControlVariant(variants.map{it.getString("id")},shown)
        val rehearsal=fresh==null
        val selected=fresh?:variants.lastOrNull()?.getString("id")
        val v=variants.firstOrNull{it.getString("id")==selected}
        fun finish(passed:Boolean?,detail:String){
            if(!live()||selected==null)return
            stopLab();finished=true;body.removeAllViews()
            val saved=if(rehearsal){
                val edit=prefs.edit().putString("rehearsal_result_"+selected,logic.previewAttemptResult(passed)).putString("rehearsal_detail_"+selected,detail)
                if(passed==true)edit.putString("rehearsal_pass_"+t.getString("id"),"passed")
                edit.commit()
            }else prefs.contains("shown_"+selected)&&!prefs.contains("result_"+selected)&&
                prefs.edit().putString("result_"+selected,logic.previewAttemptResult(passed)).putString("detail_"+selected,detail).commit()
            info.text=detail+if(saved)(if(rehearsal)"\nРезультат репетиции сохранён отдельно от первой попытки." else "\nРезультат сохранён отдельно от звёзд.") else "\nНе удалось сохранить результат."
            button(body,"Следующая попытка"){methodCourseTask(lesson,screenIndex,taskIndex)}
            if(saved&&passed==true&&midi.ready)methodHandsAdvanceCourse(lesson,screenIndex)
        }
        fun ear(v:org.json.JSONObject){
            val cards=method001Objects(v.getJSONArray("cards")).let{if(it.any{c->c.has("maxPlays")})it else it.shuffled()}
            val answers=mutableListOf<Boolean>()
            val plays=mutableListOf<Int>()
            val silence=v.optLong("silenceMs",0L)
            val echo=kind=="ear_midi"
            val handler=android.os.Handler(android.os.Looper.getMainLooper())
            fun render(){
                if(!live())return
                body.removeAllViews()
                if(answers.size==cards.size){
                    val pass=logic.earControlPassed(cards.map{it.optString("class")},answers,v.getInt("minimum"),v.getInt("minByClass"))
                    val detail="Верных: "+answers.count{it}+"/"+cards.size+" · прослушивания: "+plays.joinToString(", ")+". "+if(pass)"Пробные условия выполнены." else "Условия не выполнены. Вернись к тренировкам."
                    finish(pass,detail);return
                }
                val step=answers.size;val item=cards[step]
                val limit=item.optInt("maxPlays",v.getInt("maxPlays"))
                var started=0;var heard=false;var pending=false;var active=false
                handsIdle={!pending&&!active}
                fun current()=live()&&answers.size==step
                fun respond(ok:Boolean){
                    if(!current())return
                    active=false;stopLab();answers.add(ok);plays.add(started);info.text="";render()
                }
                add(body,method001Plain("Пример "+(step+1)+" из "+cards.size,16f),4)
                val notes=if(echo)method001Ints(item.getJSONArray("notes"))else emptyList()
                if(echo){
                    add(body,method001Plain(if(item.optBoolean("firstNoteGiven"))(if(item.optBoolean("bassMix"))"Повтори только нижнюю партию. Первый звук: " else "Повтори услышанные звуки. Первый звук: ")+methodCourseName(notes.first())+(notes.first()/12-1) else "Сыграй самый низкий звук услышанного аккорда.",18f),4)
                }else add(body,method001Plain(item.getString("prompt"),18f),4)
                button(body,"Послушать",true){
                    if(!current()||pending||active)return@button
                    if(started>=limit){info.text="Лимит прослушиваний исчерпан.";return@button}
                    started++;heard=false;pending=true
                    info.text="Слушай до конца. "+started+"/"+limit
                    val sample=org.json.JSONObject().put("audio",org.json.JSONArray().put(org.json.JSONObject().put("id","control-ear").put("events",item.getJSONArray("events"))))
                    ensureAudio(c){
                        if(current()&&pending)method001Audio(sample,"control-ear",onError={
                            if(current())finish(null,"Воспроизведение прервано. Вариант не оценён.")
                        }){
                            if(current()&&pending){
                                if(silence>0L){
                                    info.text="Подожди "+silence/1000L+" секунд, сохраняя мелодию в памяти."
                                    handler.postDelayed({if(current()&&pending){pending=false;heard=true;info.text="Теперь ответь."}},silence)
                                }else{pending=false;heard=true;info.text="Теперь ответь."}
                            }
                        }
                    }
                }
                if(!echo){
                    val choices=item.getJSONArray("choices")
                    for(k in (0 until choices.length()).shuffled())button(body,choices.getString(k)){
                        if(current()&&heard&&!pending)respond(k==item.getInt("correct"))
                        else if(current())info.text="Сначала дослушай пример."
                    }
                }else{
                    val cap=ru.keyquest.core.Method001Logic.Capture(notes.size)
                    fun interrupt(message:String){if(current()&&active){active=false;cap.abort();finish(null,message)}}
                    fun monitor(){
                        if(!current()||!active)return
                        if(!midi.ready||!hasWindowFocus())interrupt("Связь или окно потеряны. Попытка прервана.")
                        else handler.postDelayed({monitor()},100)
                    }
                    button(body,"Начать ответ на MIDI"){
                        if(!current()||active)return@button
                        if(!heard||pending){info.text="Сначала дослушай пример.";return@button}
                        if(!midi.ready){info.text="Подключи синтезатор по MIDI.";return@button}
                        stopLab();active=true;info.text="Играй по одному звуку, затем заверши ответ."
                        pilotInput={event->
                            if(current()&&active&&midi.ready&&hasWindowFocus()){
                                when(event){
                                    is MidiEvent.NoteOn->cap.on(event.note,event.channel,event.velocity)
                                    is MidiEvent.NoteOff->cap.off(event.note,event.channel)
                                    is MidiEvent.Control->cap.control(event.number)
                                }
                                if(cap.invalid)interrupt("Некорректная попытка: лишнее нажатие, педаль или непарное отпускание.")
                                else if(!methodCourseUiFixture&&cap.complete)respond(cap.snapshot()==notes)
                            }
                        }
                        monitor()
                    }
                    button(body,"Зафиксировать ответ"){
                        if(current()&&active){
                            if(!midi.ready||!hasWindowFocus())interrupt("Связь с инструментом прервана.")
                            else if(cap.complete)respond(cap.snapshot()==notes)
                            else info.text="Закончи ответ и отпусти все клавиши."
                        }
                    }
                }
                button(body,"Пропустить пример"){if(current()&&heard&&!pending&&!active)respond(false)}
            }
            render()
        }
        // KEYQUEST_DICTATION_CONTROL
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
        // Static treble staff: no pitch labels, cursor, or answer-key highlights.
        fun staff(notes:List<Int>,durations:List<Int>,starts:List<Int>,total:Int){
            add(body,method001Plain(if(total==3840)"Скрипичный ключ · 4/4" else "Скрипичный ключ",14f),4)
            val view=object:android.view.View(this@MainActivity){
                val paint=android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG)
                override fun onDraw(canvas:android.graphics.Canvas){
                    canvas.drawColor(0xfffaf7ed.toInt())
                    val w=width.toFloat();val h=height.toFloat()
                    val step=minOf(h/12f,w/24f);val bottom=h*.65f
                    val left=step*3.4f;val right=w-step
                    paint.color=0xff252525.toInt();paint.strokeWidth=1.5f
                    for(i in 0..4)canvas.drawLine(step,bottom-i*step,right,bottom-i*step,paint)
                    paint.textSize=step*3.5f
                    canvas.drawText("𝄞",step,bottom+step*.5f,paint)
                    val available=right-left-step*1.5f
                    fun x(t:Int)=left+available*t/total.toFloat()
                    for(i in notes.indices){
                        val degree=when(notes[i]){60->-2;62->-1;64->0;65->1;67->2;else->0}
                        val y=bottom-degree*step/2f;val px=x(starts[i])
                        if(notes[i]==60)canvas.drawLine(px-step*.8f,y,px+step*.8f,y,paint)
                        paint.style=if(durations[i]==960||durations[i]==0)android.graphics.Paint.Style.STROKE else android.graphics.Paint.Style.FILL
                        paint.strokeWidth=2f
                        canvas.drawOval(px-step*.54f,y-step*.35f,px+step*.54f,y+step*.35f,paint)
                        paint.style=android.graphics.Paint.Style.FILL
                        if(durations[i]>0)canvas.drawLine(px+step*.5f,y,px+step*.5f,y-step*2.7f,paint)
                    }
                    if(total==3840)canvas.drawLine(x(1920)-step*.75f,bottom-4*step,x(1920)-step*.75f,bottom,paint)
                    canvas.drawLine(right,bottom-4*step,right,bottom,paint)
                }
            }
            add(body,view,6,180)
        }
        var chosenTempo=50
        fun timed(v:org.json.JSONObject){
            body.removeAllViews()
            val timing=ru.keyquest.core.MethodTiming
            val ticks=method001Objects(v.getJSONArray("notes"))
            val totalTicks=v.getInt("totalTicks")
            val tempo=chosenTempo
            fun ms(t:Int)=kotlin.math.round(t.toDouble()*60000.0/(tempo*480)).toLong()
            val notes=ticks.map{a->val at=a.getInt("at");ru.keyquest.core.MethodTiming.Note(a.getInt("pitch"),ms(at),ms(at+a.getInt("duration"))-ms(at))}
            val total=ms(totalTicks);val pulse=ms(480)
            val required=method001Ints(v.getJSONArray("requiredHolds"))
            add(body,method001Plain("Темп: "+tempo+" BPM. После трёх сигналов начни играть. Без педали.",16f),4)
            if(plan.getString("display")=="staff")staff(ticks.map{it.getInt("pitch")},ticks.map{it.getInt("duration")},ticks.map{it.getInt("at")},totalTicks)
            else add(body,method001Plain(ticks.joinToString(" – "){methodCourseName(it.getInt("pitch"))},24f),6)
            add(body,method001Plain("Проверяем все высоты, не менее "+v.getInt("minAttacks")+" из "+notes.size+" атак"+if(required.isEmpty())". Длительность удержания не оценивается." else " и удержание половинных нот. Допуски пробные.",14f),4)
            var pending=false;var active=false
            handsIdle={!pending&&!active}
            val cap=ru.keyquest.core.MethodTiming.Capture()
            val beat=method001Plain("Приготовься",18f);add(body,beat,6)
            button(body,"Начать с отсчётом",true){
                if(!live()||pending||active)return@button
                if(!midi.ready){info.text="Подключи синтезатор по MIDI.";return@button}
                pending=true
                ensureAudio(c){
                    if(!live()||!pending)return@ensureAudio
                    pending=false
                    if(!midi.ready||!hasWindowFocus()){finish(null,"Попытка прервана.");return@ensureAudio}
                    stopLab();active=true
                    val token=labToken
                    val origin=System.nanoTime()/1_000_000L+250L+3*pulse
                    val handler=android.os.Handler(android.os.Looper.getMainLooper())
                    fun fail(message:String){if(active&&live()){active=false;cap.abort();finish(null,message)}}
                    for(tick in -3 until totalTicks/480){
                        val moment=origin+ms(tick*480)
                        at(moment*1_000_000L,token){
                            if(active&&live()){
                                val stream=audio.note(84,48)
                                if(stream==0)fail("Отсчёт не воспроизведён. Попытка не оценена.")
                                else at((moment+65L)*1_000_000L,token){audio.stop(stream)}
                            }
                        }
                    }
                    pilotInput={event->
                        if(active&&live()&&midi.ready&&hasWindowFocus()){
                            val now=System.nanoTime()/1_000_000L-origin
                            when(event){
                                is MidiEvent.NoteOn->cap.on(event.note,event.channel,event.velocity,now)
                                is MidiEvent.NoteOff->cap.off(event.note,event.channel,now)
                                is MidiEvent.Control->cap.control(event.number)
                            }
                            if(cap.invalid)fail("Некорректные MIDI-события. Попытка не оценена.")
                        }
                    }
                    fun monitor(){
                        if(!active||!live()){cap.abort();return}
                        if(!midi.ready||!hasWindowFocus()){fail("Связь или окно потеряны. Попытка прервана.");return}
                        val elapsed=System.nanoTime()/1_000_000L-origin
                        if(elapsed>=total+minOf(250L,pulse/5)+100L){
                            active=false
                            val r=timing.control(notes,cap.snapshot(),total,pulse,cap.complete,v.getInt("minAttacks"),required)
                            val result=if(!r.valid)"Попытка не соответствует условиям: число нот, отпускания или порядок событий." else "Высоты: "+r.correctPitch+"/"+r.expected+" · атаки: "+r.attacks+"/"+r.expected+" · половинные: "+r.holds+"/"+r.requiredHolds
                            finish(r.passed,"Темп "+tempo+" BPM. "+result)
                            return
                        }
                        beat.text=if(elapsed<0)"Отсчёт: "+((-elapsed+pulse-1)/pulse).coerceAtMost(3L) else if(elapsed<total)"Играй" else "Отпусти клавиши"
                        handler.postDelayed({monitor()},30)
                    }
                    monitor()
                }
            }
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
                if(plan.getString("display")=="staff"){
                    staff(target,List(target.size){0},target.indices.map{it*480},target.size*480)
                    add(body,method001Plain("Сыграй ноты со стана в свободном темпе. Длительности не оцениваются.",14f),4)
                }else{
                    add(body,method001Plain(phrase,23f),8)
                    add(body,method001Plain(if(policy=="octave_shift")"Играй в удобной октаве, сохраняя интервалы и направление." else "Играй в указанной октаве. Цифра 4 обозначает первую октаву.",14f),4)
                }
                val cap=ru.keyquest.core.Method001Logic.Capture(target.size)
                val step=results.size
                var active=false
                handsIdle={!active}
                fun interrupt(message:String){
                    if(!live()||!active||results.size!=step)return
                    active=false;cap.abort();finish(null,message)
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
                                    else if(!methodCourseUiFixture&&cap.complete){active=false;stopLab();results.add(logic.phrase(cap.snapshot(),target,policy));info.text="";render()}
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
        if(kind.startsWith("ear_"))add(c,method001Plain(
            if(v?.optBoolean("newStimulusCandidate")==true)"Новый звуковой вариант: полное совпадение проверяемой последовательности или набора высот с текущими исходниками исключено. Равноценность и личная история требуют проверки."
            else "Фиксированный набор из методики. Независимость этого материала не подтверждена.",
            13f),4)
        if(v==null){info.text="Варианты отсутствуют."}
        else{
            if(kind=="timed"){
                val tempoText=method001Plain("Выбран темп: "+chosenTempo+" BPM",16f)
                add(body,tempoText,4)
                for(bpm in method001Ints(plan.getJSONArray("tempos")))button(body,bpm.toString()+" BPM"){
                    chosenTempo=bpm;tempoText.text="Выбран темп: "+bpm+" BPM"
                }
            }
            val start=button(body,if(rehearsal)"Повторить знакомый вариант" else "Начать новую попытку",true){
                if(live()&&(rehearsal||!prefs.contains("shown_"+v.getString("id")))){
                    if(midiMode&&!midi.ready){info.text="Подключи синтезатор по USB-MIDI."}
                    else if(!rehearsal&&!prefs.edit().putBoolean("shown_"+v.getString("id"),true).commit()){info.text="Не удалось записать предъявление. Попытка не начата."}
                    else{info.text="";when(kind){"timed"->timed(v);"midi"->playing(v);"ear_choice","ear_midi"->ear(v);"ear_dictation"->written(v);else->quiz(v)}}
                }
            }
            start.tag="method-control-start"
        }
        if(methodCourseUiFixture||!midi.ready)button(c,"К экрану"){stopLab();methodCourseScreen(lesson,screenIndex)}
        if(!methodCourseUiFixture&&kind!="ear_dictation")methodHandsPanel(body,info,{finished||handsIdle()},{if(methodTaskEvidence(t))methodHandsAdvanceCourse(lesson,screenIndex)else methodCourseTask(lesson,screenIndex,taskIndex)},{finished})
    }
