    /** Source-backed score and construction work, deliberately separate from formal training credit. */
    private fun methodSourceWorkshop(lesson:String,screenIndex:Int,taskIndex:Int,t:org.json.JSONObject,supplement:Boolean=false){
        val w=t.getJSONObject(if(supplement)"supplement" else "workshop");val id=t.getString("id");val control=w.optBoolean("control")
        routedPage({methodCourseRunTask(lesson,screenIndex,taskIndex,null,supplement)},false,"methodCourseTask","Музыкальная мастерская",if(control)"Пробная проверка" else "Работа с нотами")
        val gen=pageGeneration;val c=card();val body=col();val info=method001Plain("",15f)
        if(!methodCourseUiFixture)methodHandsTop(c,"Этап "+(screenIndex+1)+" / Мастерская"){methodCourseLesson(lesson)}
        val prefs=getSharedPreferences("methodcourse_source_workshop_v1",MODE_PRIVATE)
        val timing=ru.keyquest.core.MethodTiming;val logic=ru.keyquest.core.MethodCourseLogic
        var finished=false
        var handsIdle:()->Boolean={true}
        var firstAttempt=false
        var presented=false
        var activeQuizReserve:org.json.JSONObject?=null
        val firstKey="first_control_"+id
        val firstReportKey="first_control_report_"+id
        fun history()=logic.firstControlHistory(prefs.getString(firstKey,null),prefs.contains("report_"+id)||prefs.all.keys.any{it.startsWith("shown_"+id+"_")})
        fun live()=gen==pageGeneration&&!isFinishing&&!finished
        // Separate pool for the original synthesized instructional sounds. No MIDI input is generated.
        val specialFiles=mutableMapOf<String,Int>();val specialLoaded=mutableSetOf<Int>();val specialStreams=mutableSetOf<Int>()
        var specialFailed=false
        var specialToken=labToken
        val specialHandler=android.os.Handler(android.os.Looper.getMainLooper())
        val needsSpecial=w.toString().contains("\"sound\"")||w.toString().contains("\"voice\"")
        val specialPool=if(needsSpecial)android.media.SoundPool.Builder().setMaxStreams(24).setAudioAttributes(android.media.AudioAttributes.Builder().setUsage(android.media.AudioAttributes.USAGE_GAME).setContentType(android.media.AudioAttributes.CONTENT_TYPE_MUSIC).build()).build() else null
        fun stopSpecial(){for(stream in specialStreams)specialPool?.stop(stream);specialStreams.clear()}
        if(specialPool!=null){
            specialPool.setOnLoadCompleteListener{_,sample,status->if(status==0)specialLoaded.add(sample)else specialFailed=true}
            val keys=listOf("piano","organ","strings").flatMap{v->listOf(36,48,60,72,84,96).map{v+"_"+it}}+listOf("click","kick","snare","closed_hihat","shaker")
            for(key in keys){
                try{assets.openFd("workshop_sounds/"+key+".wav").use{fd->val sample=specialPool.load(fd,1);if(sample==0)specialFailed=true else specialFiles[key]=sample}}catch(_:Exception){specialFailed=true}
            }
            fun watchSpecial(){
                if(!live()){stopSpecial();specialPool.release();return}
                if(specialToken!=labToken){stopSpecial();specialToken=labToken}
                specialHandler.postDelayed({watchSpecial()},30)
            }
            watchSpecial()
        }
        fun specialReady()=specialPool!=null&&!specialFailed&&specialFiles.isNotEmpty()&&specialLoaded.containsAll(specialFiles.values)
        fun playSpecial(n:org.json.JSONObject,pitchKey:String):Int{
            val pool=specialPool?:return 0
            if(!specialReady())return 0
            val note=n.optInt(pitchKey,60)
            val sound=n.optString("sound");val voice=n.optString("voice","piano")
            val base=listOf(36,48,60,72,84,96).minByOrNull{kotlin.math.abs(it-note)}?:60
            val key=if(sound.isNotBlank())sound else voice+"_"+base
            val rate=if(sound.isNotBlank())1f else Math.pow(2.0,(note-base)/12.0).toFloat().coerceIn(.5f,2f)
            val gain=(n.optInt("velocity",70)/127f*n.optDouble("gain",1.0).toFloat()).coerceIn(.01f,1f)
            val sample=specialFiles[key]?:return 0
            val stream=pool.play(sample,gain,gain,1,0,rate)
            if(stream!=0)specialStreams.add(stream)
            return stream
        }
        fun workshopAudio(data:org.json.JSONObject,name:String,onError:()->Unit,onEnd:()->Unit){
            val sample=method001Objects(data.getJSONArray("audio")).firstOrNull{it.getString("id")==name}
            val events=sample?.let{method001Objects(it.getJSONArray("events"))}.orEmpty()
            if(events.none{it.has("voice")||it.has("sound")}){method001Audio(data,name,onError,onEnd);return}
            if(!specialReady()||events.any{it.optLong("atMs",-1) !in 0L..60000L||it.optLong("durationMs",-1) !in 1L..10000L}){onError();return}
            stopLab();stopSpecial();val token=labToken;specialToken=token
            val origin=System.nanoTime()+180_000_000L
            var end=0L;var failed=false;var played=0
            for(n in events){
                val a=origin+n.getLong("atMs")*1_000_000L;val b=a+n.getLong("durationMs")*1_000_000L
                end=maxOf(end,b)
                at(a,token){
                    if(live()&&!failed){
                        val stream=playSpecial(n,"midi")
                        if(stream==0){failed=true;stopSpecial();stopLab();onError()}
                        else{played++;at(b,token){specialPool?.stop(stream);specialStreams.remove(stream)}}
                    }
                }
            }
            at(end+80_000_000L,token){if(live()&&!failed){stopSpecial();if(played==events.size)onEnd()else onError()}}
        }
        add(c,method001Plain(w.getString("scope"),14f),4);add(c,body,6);add(c,info,8)
        fun finish(report:String,outcome:String="report_only"){
            if(!live())return
            stopLab();finished=true;body.removeAllViews()
            val reserveId=activeQuizReserve?.getString("id")
            if(reserveId!=null){
                val saved=prefs.contains("quiz_reserve_shown_"+reserveId)&&!prefs.contains("quiz_reserve_result_"+reserveId)&&
                    prefs.edit().putString("quiz_reserve_result_"+reserveId,outcome).putString("quiz_reserve_report_"+reserveId,report).commit()
                info.text=report+if(saved)"\\nРезультат нового набора сохранён отдельно от первой попытки. Независимый зачёт не начислен." else "\\nНе удалось сохранить результат."
                button(body,"К заданию"){methodCourseScreen(lesson,screenIndex)}
                if(saved&&outcome=="passed"&&midi.ready)methodHandsAdvanceCourse(lesson,screenIndex)
                return
            }
            val edit=prefs.edit().putString(if(supplement)"supplement_report_"+id else "report_"+id,report)
            if(control){
                edit.putString("last_control_outcome_"+id,outcome)
                if(logic.mayRecordFirstControl(prefs.getString(firstKey,null),firstAttempt)){
                    edit.putString(firstKey,"recorded").putString(firstReportKey,report).putString("first_control_outcome_"+id,outcome)
                }
            }
            if(supplement)edit.putString("supplement_state_"+id,outcome)
            else edit.putString("stage_workshop_outcome_"+id,outcome)
            val saved=edit.commit()
            val resultLabel=when(outcome){"passed"->"Условия упражнения выполнены. ";"review"->"Нужно повторить упражнение. ";"not_evaluated"->"Попытка не оценена. ";else->""}
            info.text=resultLabel+report+if(saved)(if(control&&firstAttempt)"\nПервый локальный отчёт сохранён отдельно. Независимость не подтверждена." else if(control)"\nОтчёт репетиции сохранён. Первый результат не изменён." else "\nЛокальный отчёт сохранён. Звёзды и независимый зачёт не начислены.") else "\nОтчёт не сохранён."
            button(body,"К заданию"){methodCourseScreen(lesson,screenIndex)}
            if(saved&&outcome=="passed"&&midi.ready)methodHandsAdvanceCourse(lesson,screenIndex)
            else if(saved&&outcome=="report_only"&&!supplement&&midi.ready)methodHandsAdvanceCourse(lesson,screenIndex)
        }
        fun noteName(n:Int)=methodCourseName(n)+" "+(n/12-1)
        // Render each measure on its own row, so small phones do not squeeze the notation.
        fun showStaff(stave:org.json.JSONObject){
            val bass=stave.getString("clef")=="bass";val bars=method001Objects(stave.getJSONArray("bars"))
            val sig=stave.optJSONObject("keySigns")
            val signs=if(sig==null)emptyList() else (if(sig.keys().asSequence().any{sig.getString(it)=="#"})listOf("F","C","G","D","A","E","B")else listOf("B","E","A","D","G","C","F")).filter{sig.has(it)}
            val part=when(stave.optString("part")){"RH"->"Правая партия · ";"LH"->"Левая партия · ";else->""}
            add(body,method001Plain(part+(if(stave.optString("clef")=="none")"Нотный стан" else if(bass)"Басовый ключ" else "Скрипичный ключ"),15f),4)
            for((barIndex,bar) in bars.withIndex()){
                val events=method001Objects(bar.getJSONArray("events"))
                val view=object:android.view.View(this@MainActivity){
                    val pen=android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG)
                    override fun onDraw(canvas:android.graphics.Canvas){
                        val h=height.toFloat();val ww=width.toFloat()
                        canvas.drawColor(0xfffaf7ed.toInt())
                        val heads=events.flatMap{method001Objects(it.getJSONArray("heads"))}
                        val low=minOf(-4,heads.minOfOrNull{it.getInt("position")}?:0)
                        val high=maxOf(12,heads.maxOfOrNull{it.getInt("position")}?:8)
                        val step=minOf(h/(high-low+9f),ww/(events.size.coerceAtLeast(1)*7f+10f+signs.size*2f))
                        val bottom=h*.5f+(high+low)*step/2
                        fun y(p:Int)=bottom-p*step
                        val meter=stave.optJSONArray("meter");val left=maxOf(ww*.22f,step*(6+signs.size*2+if(meter!=null)3 else 0)).coerceAtMost(ww*.55f);val right=ww-step*1.5f
                        pen.color=0xff252525.toInt();pen.strokeWidth=1.5f;pen.style=android.graphics.Paint.Style.FILL
                        for(l in 0..4)canvas.drawLine(step,y(l*2),right,y(l*2),pen)
                        pen.textSize=step*7
                        if(stave.optString("clef")!="none")canvas.drawText(if(bass)"𝄢" else "𝄞",step*.7f,y(2),pen)
                        val sharpPos=if(bass)listOf(6,3,7,4,1,5,2)else listOf(8,5,9,6,3,7,4)
                        val flatPos=if(bass)listOf(2,5,1,4,0,3,6)else listOf(4,7,3,6,2,5,1)
                        for((j,name) in signs.withIndex()){
                            val sharp=sig?.getString(name)=="#";pen.textSize=step*2.7f
                            canvas.drawText(if(sharp)"♯" else "♭",step*(4.7f+2*j),y((if(sharp)sharpPos else flatPos)[j])+step*.8f,pen)
                        }
                        if(meter!=null){pen.textSize=step*3.1f;val mx=step*(5.2f+signs.size*2);canvas.drawText(meter.getInt(0).toString(),mx,y(5),pen);canvas.drawText(meter.getInt(1).toString(),mx,y(1),pen)}
                        val spacing=(right-left)/events.size.coerceAtLeast(1)
                        val startTick=events.firstOrNull()?.optInt("at")?:0;val barTicks=bar.optInt("ticks",0)
                        fun eventX(i:Int):Float=if(barTicks>0)left+step+(right-left-3*step)*(events[i].getInt("at")-startTick)/barTicks.toFloat() else left+(i+.5f)*spacing
                        for((i,ev) in events.withIndex()){
                            val x=eventX(i)
                            val ns=method001Objects(ev.getJSONArray("heads"));val d=ev.getInt("ticks")
                            val notation=ev.optString("notation")
                            if(ns.isEmpty()){
                                val mark=when(d){1920->"𝄻";960->"𝄼";480->"𝄽";240->"𝄾";120->"𝄿";else->"𝄽"}
                                pen.textSize=step*5;canvas.drawText(mark,x-step,y(3),pen)
                                if(d in setOf(360,720,1440)){canvas.drawCircle(x+step*1.7f,y(3),step*.24f,pen)}
                                continue
                            }
                            for(head in ns){
                                val p=head.getInt("position");val yy=y(p)
                                var ledger=-2;while(ledger>=p){canvas.drawLine(x-step*1.4f,y(ledger),x+step*1.4f,y(ledger),pen);ledger-=2}
                                ledger=10;while(ledger<=p){canvas.drawLine(x-step*1.4f,y(ledger),x+step*1.4f,y(ledger),pen);ledger+=2}
                                val sign=head.optString("sign")
                                if(sign.isNotBlank()){
                                    pen.textSize=step*2.7f
                                    canvas.drawText(when(sign){"#"->"♯";"b"->"♭";else->"♮"},x-step*2.8f,yy+step*.8f,pen)
                                }
                                pen.style=if(d>=960||d==0)android.graphics.Paint.Style.STROKE else android.graphics.Paint.Style.FILL
                                canvas.drawOval(x-step,yy-step*.68f,x+step,yy+step*.68f,pen)
                                pen.style=android.graphics.Paint.Style.FILL
                                if(d in setOf(360,720,1440))canvas.drawCircle(x+step*1.6f,yy,step*.23f,pen)
                            }
                            if(d in 1..1919){
                                val top=ns.maxOf{it.getInt("position")};val bottomPos=ns.minOf{it.getInt("position")}
                                val up=when(ev.optString("stem")){"up"->true;"down"->false;else->(top+bottomPos)<=8}
                                val sx=x+if(up)step else -step
                                val startY=y(if(up)bottomPos else top);val endY=y(if(up)top else bottomPos)+if(up)-step*5 else step*5
                                canvas.drawLine(sx,startY,sx,endY,pen)
                                val flags=if(d<=120)2 else if(d<=240||d==360)1 else 0
                                for(flag in 0 until flags){val fy=endY+(if(up)1 else -1)*flag*step*1.3f;val path=android.graphics.Path();path.moveTo(sx,fy);path.quadTo(sx+step*2,fy+(if(up)1 else -1)*step*1.2f,sx+step*1.1f,fy+(if(up)1 else -1)*step*3);pen.style=android.graphics.Paint.Style.STROKE;canvas.drawPath(path,pen);pen.style=android.graphics.Paint.Style.FILL}
                            }
                            if(d==160){pen.textSize=step*1.6f;canvas.drawText("3",x-step*.3f,y(high)+step,pen)}
                            if(ev.optBoolean("staccato"))canvas.drawCircle(x,y(ns.minOf{it.getInt("position")})+step*1.7f,step*.24f,pen)
                            if(ev.optBoolean("accent")){pen.textSize=step*2.7f;canvas.drawText(">",x-step,y(ns.minOf{it.getInt("position")})+step*3.4f,pen)}
                            if(ev.has("dynamic")){pen.textSize=step*2.2f;canvas.drawText(ev.getString("dynamic"),x-step,y(low)+step*2,pen)}
                            val hairpin=ev.optString("hairpin")
                            if(hairpin.isNotBlank()){
                                val endIndex=ev.optInt("hairpinEnd",events.lastIndex).coerceIn(i,events.lastIndex)
                                val endX=eventX(endIndex);val yy=y(low)+step*2.7f
                                val a=if(hairpin=="grow")0f else step*.8f;val b=if(hairpin=="grow")step*.8f else 0f
                                canvas.drawLine(x,yy-a,endX,yy-b,pen);canvas.drawLine(x,yy+a,endX,yy+b,pen)
                            }
                            if(ev.has("slurEnd")){
                                val endIndex=ev.optInt("slurEnd",i).coerceIn(i,events.lastIndex)
                                val endX=eventX(endIndex);val yy=y(high)+step*1.6f
                                val arc=android.graphics.Path();arc.moveTo(x,yy);arc.quadTo((x+endX)/2,yy-step*2,endX,yy)
                                pen.style=android.graphics.Paint.Style.STROKE;canvas.drawPath(arc,pen);pen.style=android.graphics.Paint.Style.FILL
                            }
                            if(ev.optBoolean("tie")){
                                val yy=y(ns.first().getInt("position"))+step*1.3f
                                val path=android.graphics.Path();val prev=if(i==0)left-step else eventX(i-1);path.moveTo(prev,yy);path.quadTo((prev+x)/2,yy+step*2,x,yy);pen.style=android.graphics.Paint.Style.STROKE;canvas.drawPath(path,pen);pen.style=android.graphics.Paint.Style.FILL
                            }
                        }
                        canvas.drawLine(right,y(0),right,y(8),pen)
                    }
                }
                add(body,method001Plain("Такт "+(barIndex+1),13f),3);add(body,view,4,140)
            }
        }
        fun singleStaff(n:Int,clef:String){
            val pos=ru.keyquest.core.MethodEar.naturalPosition(n)?:return
            val h=org.json.JSONObject().put("position",pos-(if(clef=="bass")25 else 37)).put("sign","")
            val ev=org.json.JSONObject().put("heads",org.json.JSONArray().put(h)).put("ticks",0).put("at",0)
            val bar=org.json.JSONObject().put("events",org.json.JSONArray().put(ev))
            showStaff(org.json.JSONObject().put("clef",clef).put("bars",org.json.JSONArray().put(bar)))
        }
        fun aural(){
            val all=method001Objects(w.getJSONArray("cards"))
            val choose=w.optBoolean("chooseOne");val handler=android.os.Handler(android.os.Looper.getMainLooper())
            fun series(items:List<org.json.JSONObject>){
                val answers=mutableListOf<Boolean>();val playCounts=mutableListOf<Int>()
                fun render(){
                    if(!live())return
                    body.removeAllViews()
                    if(answers.size==items.size){
                        if(w.has("variantSaveKey")&&items.size==1&&items[0].has("ref")){
                            if(!prefs.edit().putString(w.getString("variantSaveKey"),items[0].getString("ref")).commit()){finish("Не удалось сохранить выбранный вариант. Повтори попытку.");return}
                        }
                        val components=items.map{it.optString("component")}
                        val required=method001ObjectsForProgress(w.getJSONArray("requiredComponents"))
                        val ok=logic.earControlPassed(components,answers,if(choose)1 else w.getInt("minimum"),w.optInt("minByClass"))&&required.all{k->items.indices.any{components[it]==k&&answers[it]}}
                        finish("Верных: "+answers.count{it}+"/"+items.size+" · прослушивания: "+playCounts.joinToString(", ")+(if(ok)". Пробные условия выполнены." else ". Нужна повторная тренировка."),logic.previewAttemptResult(ok));return
                    }
                    val step=answers.size;val item=items[step];val isMidi=item.has("notes")
                    var plays=0;var heard=false;var pending=false;var active=false
                    handsIdle={!pending&&!active}
                    val limit=item.optInt("limit",if(control)2 else 5)
                    fun current()=live()&&answers.size==step
                    fun respond(ok:Boolean){if(current()){stopLab();active=false;answers.add(ok);playCounts.add(plays);info.text="";render()}}
                    add(body,method001Plain("Пример "+(step+1)+"/"+items.size,16f),4)
                    add(body,method001Plain(item.getString("prompt"),18f),4)
                    if(isMidi&&!item.isNull("first")){
                        val n=item.getInt("first");val lo=(n/12)*12;val keys=Method001Keys(this,lo,lo+11);keys.marked=setOf(n)
                        add(body,method001Plain("Исходная клавиша: "+noteName(n),14f),4);add(body,keys,4,100)
                    }
                    button(body,"Послушать",true){
                        if(!current()||active||pending)return@button
                        if(plays>=limit){info.text="Лимит прослушиваний исчерпан.";return@button}
                        plays++;pending=true;heard=false
                        info.text="Слушай до конца. "+plays+"/"+limit
                        val sample=org.json.JSONObject().put("audio",org.json.JSONArray().put(org.json.JSONObject().put("id","source-aural").put("events",item.getJSONArray("events"))))
                        ensureAudio(c){if(current()&&pending)workshopAudio(sample,"source-aural",onError={if(current())finish("Воспроизведение прервано. Не оценено.","not_evaluated")}){
                            val delay=item.optLong("tail",0)+item.optLong("silence",0)
                            if(delay>0)info.text="Сохрани услышанное в памяти."
                            handler.postDelayed({if(current()&&pending){pending=false;heard=true;info.text="Теперь ответь."}},delay)
                        }}
                    }
                    if(!isMidi){
                        val opts=item.getJSONArray("choices")
                        for(k in (0 until opts.length()).shuffled())button(body,opts.getString(k)){if(current()&&heard&&!pending)respond(k==item.getInt("correct"))else if(current())info.text="Сначала дослушай пример."}
                    }else{
                        val ns=method001Ints(item.getJSONArray("notes"));val chord=item.optBoolean("chord")
                        val cap=ru.keyquest.core.MethodTiming.Capture()
                        fun monitor(){if(current()&&active){if(!midi.ready||!hasWindowFocus()){cap.abort();finish("Связь или окно потеряны. Не оценено.","not_evaluated")}else handler.postDelayed({monitor()},100)}}
                        button(body,"Начать ответ на MIDI"){
                            if(!current()||active)return@button
                            if(!heard||pending){info.text="Сначала дослушай пример.";return@button}
                            if(!midi.ready){info.text="Подключи инструмент по MIDI.";return@button}
                            stopLab();active=true;info.text="Сыграй ответ, затем отпусти клавиши."
                            pilotInput={event->
                                if(current()&&active&&midi.ready&&hasWindowFocus()){
                                    val now=System.nanoTime()/1_000_000L
                                    when(event){is MidiEvent.NoteOn->cap.on(event.note,event.channel,event.velocity,now);is MidiEvent.NoteOff->cap.off(event.note,event.channel,now);is MidiEvent.Control->cap.control(event.number)}
                                    if(cap.invalid)respond(false)
                                    else if(!methodCourseUiFixture&&cap.complete&&cap.snapshot().isNotEmpty()&&(chord||cap.snapshot().size>=ns.size)){
                                        val p=cap.snapshot();respond(if(chord)timing.chord(ns,p,true,180)else p.map{it.pitch}==ns&&p.zipWithNext().all{(a,b)->a.off<=b.on})
                                    }
                                }
                            };monitor()
                        }
                        button(body,"Зафиксировать ответ"){
                            if(current()&&active&&cap.complete){
                                val p=cap.snapshot()
                                respond(if(chord)timing.chord(ns,p,true,180)else p.map{it.pitch}==ns&&p.zipWithNext().all{(a,b)->a.off<=b.on})
                            }else if(current())info.text="Закончи ответ и отпусти клавиши."
                        }
                    }
                    button(body,"Пропустить"){if(current()&&heard&&!pending&&!active)respond(false)}
                };render()
            }
            if(choose){
                add(body,method001Plain("Выбери вариант перед прослушиванием.",16f),4)
                for(i in all.indices)button(body,"Вариант "+(i+1)){series(listOf(all[i]))}
            }else series(all.shuffled())
        }
        fun quiz(){
            val qdata=activeQuizReserve?:w
            val items=method001Objects(qdata.getJSONArray("items")).shuffled();var i=0;var correct=0
            fun render(){
                if(!live())return
                body.removeAllViews()
                if(i==items.size){finish("Верных: "+correct+"/"+items.size+". Ориентир: "+qdata.getInt("minimum")+".",logic.localOutcome(correct,items.size,qdata.getInt("minimum")));return}
                val step=i;val item=items[i];val options=item.getJSONArray("choices")
                add(body,method001Plain("Вопрос "+(i+1)+"/"+items.size,16f),4)
                add(body,method001Plain(item.getString("prompt"),20f),6)
                for(k in (0 until options.length()).shuffled())button(body,options.getString(k)){
                    if(live()&&i==step){if(k==item.getInt("correct"))correct++;i++;render()}
                }
            }
            render()
        }
        fun cards(selectedCards:List<org.json.JSONObject>?=null){
            val original=selectedCards?:method001Objects(w.getJSONArray("cards"))
            val selections=if(selectedCards==null)w.optJSONArray("cardSets") else null
            if(selections!=null){
                for(i in 0 until selections.length())button(body,"Вариант "+(i+1)){
                    if(!live())return@button
                    val ids=method001Ints(selections.getJSONArray(i))
                    body.removeAllViews();cards(ids.map{original[it]})
                }
                return
            }
            val items=if(w.optBoolean("ordered"))original else original.shuffled();val results=mutableListOf<Boolean>()
            val required=method001ObjectsForProgress(w.getJSONArray("required")).toSet()
            val handler=android.os.Handler(android.os.Looper.getMainLooper())
            fun render(){
                if(!live())return
                body.removeAllViews()
                if(results.size==items.size){
                    val components=items.indices.filter{results[it]}.map{items[it].optString("component")}
                    val ok=results.count{it}>=(if(selectedCards!=null)items.size else w.getInt("minimum"))&&components.containsAll(required)&&components.count{it=="tone"}>=w.optInt("toneMinimum")
                    finish("Верных карточек: "+results.count{it}+"/"+items.size+(if(ok)". Пробные условия выполнены." else ". Не все пробные условия выполнены."),logic.previewAttemptResult(ok));return
                }
                val step=results.size;val item=items[step];val ns=method001Ints(item.getJSONArray("notes"));val chord=item.optBoolean("chord")
                var active=false
                handsIdle={!active}
                fun current()=live()&&results.size==step
                fun advance(ok:Boolean){if(current()){active=false;stopLab();results.add(ok);info.text="";render()}}
                add(body,method001Plain("Карточка "+(step+1)+"/"+items.size,16f),4)
                val prompt=item.getString("prompt")
                add(body,method001Plain(if(item.has("startPitch"))prompt.replace(Regex("указанной ноты: [0-9]+"),noteName(item.getInt("startPitch"))) else prompt,18f),4)
                if(item.has("staffHeads")){
                    val ev=org.json.JSONObject().put("heads",item.getJSONArray("staffHeads")).put("ticks",0).put("at",0)
                    showStaff(org.json.JSONObject().put("clef",item.optString("clef","treble")).put("bars",org.json.JSONArray().put(org.json.JSONObject().put("events",org.json.JSONArray().put(ev)))))
                }else if(item.optBoolean("staffSequence")){
                    val clef=item.getString("clef");val offset=if(clef=="bass")25 else 37
                    val events=org.json.JSONArray();for((j,n) in ns.withIndex()){val pos=ru.keyquest.core.MethodEar.naturalPosition(n)?:continue;events.put(org.json.JSONObject().put("heads",org.json.JSONArray().put(org.json.JSONObject().put("position",pos-offset).put("sign",""))).put("ticks",0).put("at",j*480))}
                    showStaff(org.json.JSONObject().put("clef",clef).put("bars",org.json.JSONArray().put(org.json.JSONObject().put("events",events))))
                }else if(item.has("clef"))singleStaff(ns.first(),item.getString("clef"))
                if(item.optBoolean("showNotes"))add(body,method001Plain(ns.joinToString(if(chord)" + " else " → "){noteName(it)},20f),4)
                if(item.has("startPitch")){
                    val n=item.getInt("startPitch");val lo=(n/12)*12
                    val keys=Method001Keys(this,lo,lo+11);keys.marked=setOf(n);add(body,keys,4,100)
                }
                val cap=ru.keyquest.core.MethodTiming.Capture()
                fun monitor(){if(current()&&active){if(!midi.ready||!hasWindowFocus()){cap.abort();finish("Попытка прервана, не оценена.","not_evaluated")}else handler.postDelayed({monitor()},100)}}
                fun evaluateCard(){
                    if(current()&&active&&cap.complete){
                        val played=cap.snapshot()
                        val ok=if(chord){
                            val alternatives=item.optJSONArray("alternatives")
                            val matching=if(alternatives!=null)(0 until alternatives.length()).any{method001Ints(alternatives.getJSONArray(it)).sorted()==played.map{n->n.pitch}.sorted()} else if(item.optBoolean("classes"))logic.chordClasses(ns,played.map{it.pitch},if(item.has("bassClass"))item.getInt("bassClass") else null) else ns.sorted()==played.map{it.pitch}.sorted()
                            matching&&timing.chord(played.map{it.pitch}.sorted(),played,true,180)
                        }else logic.phrase(played.map{it.pitch},ns,item.optString("policy","exact"))&&played.zipWithNext().all{(a,b)->a.off<=b.on}
                        advance(ok)
                    }else if(current())info.text="Начни ответ и отпусти все клавиши."
                }
                button(body,"Начать ответ на MIDI",true){
                    if(!current()||active)return@button
                    if(!midi.ready){info.text="Подключи синтезатор по USB-MIDI.";return@button}
                    stopLab();active=true;info.text=if(chord)"Нажми аккорд одновременно, затем отпусти все клавиши." else "Сыграй по одному звуку и отпусти клавиши."
                    pilotInput={event->
                        if(current()&&active&&midi.ready&&hasWindowFocus()){
                            val now=System.nanoTime()/1_000_000L
                            when(event){is MidiEvent.NoteOn->cap.on(event.note,event.channel,event.velocity,now);is MidiEvent.NoteOff->cap.off(event.note,event.channel,now);is MidiEvent.Control->cap.control(event.number)}
                            if(cap.invalid)advance(false)
                            else if(!methodCourseUiFixture&&cap.complete&&cap.snapshot().isNotEmpty()&&(chord||cap.snapshot().size>=ns.size))evaluateCard()
                        }
                    };monitor()
                }
                button(body,"Зафиксировать ответ"){evaluateCard()}
                button(body,"Пропустить"){if(current()&&!active)advance(false)}
            }
            render()
        }
        fun scores(frames:List<org.json.JSONObject> = method001Objects(w.getJSONArray("frames")),initialTempo:Int=w.optInt("bpm",50),projectKey:String?=null){
            val sets=w.optJSONArray("choiceSets")
            val demoOnly=w.optBoolean("demoOnly");val choose=w.optBoolean("chooseOne");val echo=w.optBoolean("echo")
            val reports=mutableListOf<String>();var position=0;var tempo=initialTempo
            val frameOutcomes=mutableMapOf<Int,String>()
            fun finishScore(report:String){finish(report,if(supplement)logic.followUpOutcome(frames.size,frameOutcomes) else "report_only")}
            val chosenPlans=mutableSetOf<String>()
            val handler=android.os.Handler(android.os.Looper.getMainLooper())
            fun show(index:Int){
                if(!live())return
                body.removeAllViews()
                if(index>=frames.size){finishScore(reports.joinToString("\n").ifBlank{"Примеры прослушаны."});return}
                val f=frames[index];val ref=f.getString("ref");val totalTicks=f.getInt("totalTicks");val pulseTicks=f.getInt("pulseTicks")
                val planOptions=f.optJSONArray("expressionChoices")
                if(planOptions!=null&&!f.has("chosenPlan")){
                    add(body,method001Plain("Выбери план исполнения до начала игры.",18f),4)
                    for(plan in method001Objects(planOptions)){
                        val key=plan.getString("id")
                        if(f.optBoolean("differentPlan")&&key in chosenPlans)continue
                        button(body,plan.getString("title")){
                            f.put("chosenPlan",key).put("bpm",plan.getInt("bpm")).put("expression",plan.getJSONObject("expression")).put("instruction",plan.getString("title"))
                            chosenPlans.add(key);show(index)
                        }
                    }
                    return
                }
                if(f.has("bpm"))tempo=f.getInt("bpm")
                val countIn=f.optInt("countIn",3).coerceIn(0,8)
                val raw=method001Objects(f.getJSONArray("notes"))
                val back=f.optJSONArray("background")?.let{method001Objects(it)}?:emptyList()
                val demo=f.optJSONArray("demo")?.let{method001Objects(it)}?:raw+back
                var active=false;var pending=false;var heard=false;var attempt=0;var plays=0
                val exp=f.optJSONObject("expression")?:org.json.JSONObject()
                val pedalMode=exp.optString("pedal")
                val pedalRequired=exp.optBoolean("calibratePedal")
                val velocityRequired=exp.optBoolean("calibrate")
                var span:Double?=null
                var pedalReady=false
                var calibrating=false
                handsIdle={!active&&!pending&&!calibrating}
                var calibratedChannel:Int?=null
                val label=method001Plain("Темп: "+tempo+" BPM",16f)
                val meter=f.getJSONArray("meter")
                add(body,method001Plain("Фрагмент "+(index+1)+"/"+frames.size+if(f.optBoolean("unmetered"))"" else " · "+meter.getInt(0)+"/"+meter.getInt(1),18f),4)
                if(echo)add(body,method001Plain("Послушай мелодию и повтори её с отсчётом. Ноты скрыты.",14f),4)
                else{
                    if(control)add(body,method001Plain("Без предварительного звучания. Результат — отдельная диагностика, не зачёт.",14f),4)
                    for(s in method001Objects(f.getJSONArray("staves"))){
                        if(!f.optBoolean("unmetered"))s.put("meter",f.getJSONArray("meter"))
                        showStaff(s)
                    }
                }
                if(f.has("instruction"))add(body,method001Plain(f.getString("instruction"),17f),4)
                f.optJSONArray("chordLabels")?.let{a->for((j,v) in method001ObjectsForProgress(a).withIndex())add(body,method001Plain("Такт "+(j+1)+" · "+v,15f),4)}
                if(f.optBoolean("freeSequence")){
                    val cap=ru.keyquest.core.MethodTiming.Capture()
                    val expected=raw.map{it.getInt("pitch")}
                    var recording=false
                    var locked=false
                    handsIdle={!recording}
                    fun watch(){
                        if(!live()||!recording)return
                        if(!midi.ready||!hasWindowFocus()){cap.abort();recording=false;finish("Связь или окно потеряны. Попытка не оценена.","not_evaluated");return}
                        handler.postDelayed({watch()},100)
                    }
                    fun evaluateSequence(){
                        if(!recording||locked||!cap.complete){info.text="Начни игру и отпусти все клавиши.";return}
                        recording=false;locked=true;stopLab()
                        val actual=cap.snapshot()
                        val ok=actual.map{it.pitch}==expected&&actual.zipWithNext().all{(a,b)->a.off<=b.on}
                        reports.add("Фрагмент "+(index+1)+": "+if(ok)"Свободная последовательность верна." else "Повтори последовательность.")
                        if(index+1>=frames.size)finishScore(reports.joinToString("\n"))else show(index+1)
                    }
                    button(body,"Начать свободное исполнение",true){
                        if(recording||locked||!live())return@button
                        if(!midi.ready){info.text="Подключи синтезатор по USB-MIDI.";return@button}
                        stopLab();recording=true;info.text="Сыграй последовательность без таймера. Отпускай каждую клавишу."
                        pilotInput={event->
                            if(live()&&recording&&midi.ready&&hasWindowFocus()){
                                val now=System.nanoTime()/1_000_000L
                                when(event){is MidiEvent.NoteOn->cap.on(event.note,event.channel,event.velocity,now);is MidiEvent.NoteOff->cap.off(event.note,event.channel,now);is MidiEvent.Control->cap.control(event.number)}
                                if(cap.invalid){recording=false;stopLab();finish("Некорректные MIDI-события. Повтори задание.","not_evaluated")}
                                else if(!methodCourseUiFixture&&cap.complete&&cap.snapshot().size>=expected.size)evaluateSequence()
                            }
                        };watch()
                    }
                    button(body,"Зафиксировать ответ"){evaluateSequence()}
                    return
                }
                add(body,label,4)
                fun expInts(k:String)=exp.optJSONArray(k)?.let{method001Ints(it)}?:emptyList()
                val legato=expInts("legato");val staccato=expInts("staccato");val accents=expInts("accents")
                val trends=exp.optJSONArray("trends")?.let{method001Objects(it)}?:emptyList()
                val dynamics=exp.optJSONArray("dynamics")?.let{method001ObjectsForProgress(it)}?:emptyList()
                if(legato.isNotEmpty())add(body,method001Plain("Легато: "+legato.joinToString(", "){(it+1).toString()+"→"+(it+2)},14f),4)
                if(staccato.isNotEmpty())add(body,method001Plain("Стаккато: звуки "+staccato.joinToString(", "){(it+1).toString()},14f),4)
                if(accents.isNotEmpty())add(body,method001Plain("Акценты: звуки "+accents.joinToString(", "){(it+1).toString()},14f),4)
                if(dynamics.isNotEmpty())add(body,method001Plain("Динамика по тактам: "+dynamics.joinToString(" · "),15f),4)
                for(g in trends)add(body,method001Plain((if(g.getInt("direction")==1)"Усиление" else "Ослабление")+": звуки "+(g.getInt("start")+1)+"–"+(g.getInt("end")+1),14f),4)
                if(exp.optBoolean("balance"))add(body,method001Plain("Мелодия верхней партии должна выделяться над басом.",14f),4)
                if(pedalRequired){
                    add(body,method001Plain(if(pedalMode=="after")"После новой атаки отпусти педаль и снова нажми, пока новый аккорд удерживается. Отпусти педаль перед концом." else "Педаль по заданному плану; клавиши отпускай независимо.",15f),4)
                    val plan=exp.optJSONArray("pedalPlan")?.let{method001Objects(it)}?:emptyList()
                    if(plan.isNotEmpty())add(body,method001Plain(plan.joinToString(" · "){(if(it.getBoolean("down"))"Нажать " else "Отпустить ")+(1+it.getInt("tick")/480.0)},14f),4)
                    button(body,"Проверить реальную педаль: три цикла"){
                        if(active||pending||calibrating||!live())return@button
                        if(!midi.ready){info.text="Подключи инструмент по MIDI.";return@button}
                        stopLab();calibrating=true;pedalReady=false
                        var down=false;var held=false;var released=false;var count=0;var invalid=false
                        val started=System.nanoTime()/1_000_000L
                        info.text="Нажми педаль, нажми и отпусти До первой октавы, затем отпусти педаль."
                        pilotInput={event->
                            if(live()&&calibrating&&midi.ready&&hasWindowFocus()){
                                fun off(n:Int){if(n==60&&held){held=false;released=down}else invalid=true}
                                when(event){
                                    is MidiEvent.NoteOn->if(event.velocity==0)off(event.note)else if(event.note==60&&down&&!held){held=true;released=false}else invalid=true
                                    is MidiEvent.NoteOff->off(event.note)
                                    is MidiEvent.Control->if(event.number==64){
                                        val next=event.value>=64
                                        if(!down&&next){released=false;held=false}
                                        if(down&&!next){if(released&&!held)count++ else invalid=true}
                                        down=next
                                    }
                                }
                                if(invalid||count>=3){calibrating=false;pedalReady=!invalid;stopLab();info.text=if(pedalReady)"Три цикла подтверждены." else "Последовательность не подтверждена. Повтори."}
                                else info.text="Полных циклов: "+count+"/3"
                            }
                        }
                        fun monitorCal(){if(calibrating&&live()){if(!midi.ready||!hasWindowFocus()||System.nanoTime()/1_000_000L-started>60000L){calibrating=false;pedalReady=false;stopLab();info.text="Проверка прервана."}else handler.postDelayed({monitorCal()},100)}}
                        monitorCal()
                    }
                }
                if(velocityRequired){
                    val calLabels=listOf("Мягко","Увереннее","Снова мягко","Снова увереннее")
                    val series=mutableListOf<List<Int>>()
                    val cal=button(body,"Калибровка динамики: 4 группы по 4 До"){
                        if(active||pending||calibrating||!live())return@button
                        if(!midi.ready){info.text="Подключи инструмент по MIDI.";return@button}
                        if(span!=null){span=null;series.clear();calibratedChannel=null}
                        if(series.size>=4){series.clear();calibratedChannel=null}
                        stopLab();calibrating=true
                        val capture=ru.keyquest.core.MethodTiming.VelocityCapture(List(4){60},calibratedChannel)
                        val started=System.nanoTime()/1_000_000L
                        info.text=calLabels[series.size]+": сыграй четыре отдельных До, полностью отпуская клавишу."
                        pilotInput={event->
                            if(live()&&calibrating&&midi.ready&&hasWindowFocus()){
                                val now=System.nanoTime()/1_000_000L
                                when(event){is MidiEvent.NoteOn->capture.on(event.note,event.channel,event.velocity,now);is MidiEvent.NoteOff->capture.off(event.note,event.channel,now);is MidiEvent.Control->capture.control(event.number)}
                                if(capture.invalid){calibrating=false;capture.abort();series.clear();span=null;calibratedChannel=null;stopLab();info.text="Начни диагностику заново."}
                                else if(capture.complete){
                                    series.add(capture.values());calibratedChannel=capture.channel;calibrating=false;stopLab()
                                    if(series.size==4){span=timing.velocitySpan(series);info.text=if(span!=null)"Чувствительность подтверждена. Можно играть." else "Различие не подтверждено. Проверь Touch; не нажимай с чрезмерным усилием."}
                                    else info.text="Группа записана. Нажми кнопку калибровки для следующей."
                                }
                            }
                        }
                        fun monitorCal(){if(calibrating&&live()){if(!midi.ready||!hasWindowFocus()||System.nanoTime()/1_000_000L-started>60000L){capture.abort();calibrating=false;series.clear();span=null;stopLab();info.text="Проверка прервана."}else handler.postDelayed({monitorCal()},100)}}
                        monitorCal()
                    }
                    cal.tag="source-velocity-calibration"
                }
                fun ms(t:Int)=kotlin.math.round(t.toDouble()*60000.0/(tempo*pulseTicks)).toLong()
                fun model()=raw.map{n->val a=n.getInt("at");ru.keyquest.core.MethodTiming.Note(n.getInt("pitch"),ms(a),ms(a+n.getInt("duration"))-ms(a))}
                fun audioEvents(items:List<org.json.JSONObject>):org.json.JSONArray{
                    val arr=org.json.JSONArray()
                    for(n in items){val a=n.getInt("at");val d=n.getInt("duration")
                        val event=org.json.JSONObject().put("midi",n.getInt("pitch")).put("atMs",ms(a)).put("durationMs",(ms(a+d)-ms(a)-15L).coerceAtLeast(1L)).put("velocity",n.optInt("velocity",70))
                        for(k in listOf("voice","sound","gain"))if(n.has(k))event.put(k,n.get(k))
                        arr.put(event)
                    };return arr
                }
                fun next(){if(!live())return;if(choose)finishScore(reports.joinToString("\n"))else{position=index+1;show(position)}}
                if(!echo&&!f.has("bpm")&&(!control||!firstAttempt||!prefs.contains("shown_"+id+"_"+ref))){
                    button(body,"Медленнее"){if(!pending&&!active){tempo=(tempo-5).coerceAtLeast(30);label.text="Темп: "+tempo+" BPM"}}
                    button(body,"Быстрее"){if(!pending&&!active){tempo=(tempo+5).coerceAtMost(100);label.text="Темп: "+tempo+" BPM"}}
                }
                if(!control||echo)button(body,"Послушать пример",true){
                    if(!live()||active||pending||calibrating)return@button
                    if(echo&&plays>=w.optInt("maxPlays",2)){info.text="Лимит прослушиваний исчерпан.";return@button}
                    plays++;heard=false
                    var events=audioEvents(demo)
                    if(f.optBoolean("silentPractice")){
                        for(i in 0..(totalTicks/pulseTicks))events.put(org.json.JSONObject().put("midi",84).put("atMs",ms(i*pulseTicks)).put("durationMs",65).put("velocity",42))
                    }
                    if(f.optBoolean("demoCountIn")){
                        val withCount=org.json.JSONArray();for(i in 0 until countIn)withCount.put(org.json.JSONObject().put("midi",84).put("atMs",ms(i*pulseTicks)).put("durationMs",65).put("velocity",65))
                        for(i in 0 until events.length()){val ev=events.getJSONObject(i);withCount.put(org.json.JSONObject(ev.toString()).put("atMs",ev.getLong("atMs")+ms(countIn*pulseTicks)))};events=withCount
                    }
                    if(events.length()==0||demo.any{ms(it.getInt("at"))>60000||ms(it.getInt("duration"))>10000}){info.text="Этот пример слишком длинный для встроенного проигрывателя.";return@button}
                    pending=true
                    val request=++attempt
                    val sample=org.json.JSONObject().put("audio",org.json.JSONArray().put(org.json.JSONObject().put("id","workshop-score").put("events",events)))
                    ensureAudio(c){if(live()&&pending&&attempt==request)workshopAudio(sample,"workshop-score",onError={if(live()&&attempt==request){pending=false;info.text="Не удалось проиграть пример."}}){
                        if(live()&&attempt==request){pending=false;heard=true;info.text="Пример завершён."}
                    }}
                }
                if(demoOnly){
                    button(body,"Следующий пример"){if(heard&&!pending){reports.add("Фрагмент "+(index+1)+": прослушан.");next()}else info.text="Сначала дослушай пример."}
                    return
                }
                val beat=method001Plain("Приготовься",18f);add(body,beat,6)
                val start=button(body,"Играть с отсчётом",true){
                    if(!live()||pending||active||calibrating)return@button
                    if(velocityRequired&&span==null){info.text="Сначала закончи калибровку динамики.";return@button}
                    if(pedalRequired&&!pedalReady){info.text="Сначала проверь педаль.";return@button}
                    if(echo&&!heard){info.text="Сначала дослушай пример.";return@button}
                    if(back.any{it.has("sound")||it.has("voice")}&&!specialReady()){info.text="Звуки ещё не загружены или недоступны. Попробуй снова.";return@button}
                    if(control&&firstAttempt&&prefs.contains("shown_"+id+"_"+ref)){info.text="Этот вариант уже предъявлялся. Повтори материал в учебном режиме.";return@button}
                    if(!midi.ready){info.text="Подключи синтезатор по USB-MIDI.";return@button}
                    if(control&&firstAttempt&&!prefs.edit().putBoolean("shown_"+id+"_"+ref,true).commit()){info.text="Не удалось сохранить предъявление.";return@button}
                    pending=true;val request=++attempt
                    ensureAudio(c){
                        if(!live()||!pending||attempt!=request)return@ensureAudio
                        pending=false
                        if(!midi.ready||!hasWindowFocus()){finish("Попытка прервана, не оценена.","not_evaluated");return@ensureAudio}
                        stopLab();stopSpecial();active=true;val token=labToken;specialToken=token
                        val cap=ru.keyquest.core.MethodTiming.Capture(pedalRequired)
                        val pedals=ru.keyquest.core.MethodTiming.PedalCapture()
                        val velocities=mutableListOf<Triple<Int,Long,Int>>()
                        val notes=model();val pulse=ms(pulseTicks);val total=ms(totalTicks)
                        val origin=System.nanoTime()/1_000_000L+250L+countIn*pulse
                        fun fail(message:String){if(live()&&active){active=false;cap.abort();stopLab();finish(message)}}
                        for(k in -countIn until (if(f.optBoolean("backgroundOnlyPulse"))0 else (totalTicks+pulseTicks-1)/pulseTicks)){
                            val atMs=origin+ms(k*pulseTicks)
                            at(atMs*1_000_000L,token){if(live()&&active){val s=audio.note(84,42);if(s==0)fail("Отсчёт не воспроизведён.")else at((atMs+65L)*1_000_000L,token){audio.stop(s)}}}
                        }
                        for(n in back){
                            val a=origin+ms(n.getInt("at"));val end=origin+ms(n.getInt("at")+n.getInt("duration"))
                            at(a*1_000_000L,token){if(live()&&active){
                                val special=n.has("sound")||n.has("voice")
                                val stream=if(special)playSpecial(n,"pitch")else audio.note(n.getInt("pitch"),n.optInt("velocity",58))
                                if(stream==0)fail("Фон не воспроизведён.")else at(end*1_000_000L,token){if(special){specialPool?.stop(stream);specialStreams.remove(stream)}else audio.stop(stream)}
                            }}
                        }
                        pilotInput={event->
                            if(live()&&active&&midi.ready&&hasWindowFocus()){
                                val now=System.nanoTime()/1_000_000L-origin
                                when(event){
                                    is MidiEvent.NoteOn->{
                                        if(velocityRequired&&calibratedChannel!=event.channel){fail("MIDI-канал изменился. Повтори калибровку.")}
                                        else {cap.on(event.note,event.channel,event.velocity,now);if(event.velocity>0)velocities.add(Triple(event.note,now,event.velocity))}
                                    }
                                    is MidiEvent.NoteOff->cap.off(event.note,event.channel,now)
                                    is MidiEvent.Control->{cap.control(event.number);if(pedalRequired&&event.number==64)pedals.event(event.value,now)}
                                }
                                if(cap.invalid||pedals.invalid)fail("Некорректные MIDI-события. Попытка не оценена.")
                            }
                        }
                        fun monitor(){
                            if(!active||!live()){cap.abort();return}
                            if(!midi.ready||!hasWindowFocus()){fail("Связь или окно потеряны. Попытка прервана.");return}
                            val elapsed=System.nanoTime()/1_000_000L-origin
                            if(elapsed>=total+minOf(250L,pulse/5)+100L){
                                active=false;stopLab()
                                val r=if(f.optBoolean("silentPractice"))timing.evaluateSilence(cap.snapshot(),total,pulse,cap.complete) else timing.evaluate(notes,cap.snapshot(),total,pulse,cap.complete)
                                val report=if(!r.valid)"Не оценено: незавершённые MIDI-события." else if(f.optBoolean("silentPractice"))(if(r.goodPauses==1)"Весь такт выдержан без нажатий." else "Во время паузы получены MIDI-нажатия: "+r.extra) else "Высоты "+r.pitches+"/"+r.expected+" · атаки "+r.attacks+"/"+r.expected+(if(w.optBoolean("attackOnly"))"" else " · удержания "+r.holds+"/"+r.expected+" · паузы "+r.goodPauses+"/"+r.pauses)+" · лишние "+r.extra+" · пропущенные "+r.missing
                                val extraReport=mutableListOf<String>()
                                if(f.has("minAttackRatio")&&r.valid){
                                    val threshold=f.getDouble("minAttackRatio")
                                    val ok=r.expected>0&&r.pitches==r.expected&&r.attacks.toDouble()/r.expected>=threshold&&r.extra==0&&r.missing==0&&r.pauses==r.goodPauses
                                    extraReport.add(if(ok)"Пробные условия высот, атак и пауз соблюдены." else "Повтори: требуется не менее "+(threshold*100).toInt()+"% точных атак, все высоты и паузы без лишних нот.")
                                }
                                val requiredDurations=f.optJSONArray("requiredDurations")
                                if(requiredDurations!=null&&r.valid){
                                    val ds=method001Ints(requiredDurations).toSet()
                                    val targets=raw.indices.filter{raw[it].getInt("duration") in ds}.map{notes[it]}
                                    val remaining=cap.snapshot().toMutableList()
                                    var exact=0
                                    for(n in targets){
                                        val i=remaining.indices.filter{remaining[it].pitch==n.pitch&&kotlin.math.abs(remaining[it].on-n.at)<=minOf(250L,pulse/5)}.minByOrNull{kotlin.math.abs(remaining[it].on-n.at)}
                                        if(i!=null){val a=remaining.removeAt(i);val ratio=(a.off-a.on).toDouble()/n.duration;if(ratio in .65..1.20)exact++}
                                    }
                                    extraReport.add("Обязательные длинные ноты: "+exact+"/"+targets.size)
                                }
                                val holdRange=f.optJSONArray("holdRange")
                                if(holdRange!=null&&r.valid){
                                    val actual=cap.snapshot().toMutableList()
                                    var exactHolds=0
                                    for(n in notes){
                                        val j=actual.indices.filter{actual[it].pitch==n.pitch&&kotlin.math.abs(actual[it].on-n.at)<=minOf(250L,pulse/5)}.minByOrNull{kotlin.math.abs(actual[it].on-n.at)}
                                        if(j!=null){
                                            val a=actual.removeAt(j)
                                            val ratio=(a.off-a.on).toDouble()/n.duration
                                            if(ratio>=holdRange.getDouble(0)&&ratio<=holdRange.getDouble(1))exactHolds++
                                        }
                                    }
                                    extraReport.add("Удержание 75–100%: "+exactHolds+"/"+notes.size)
                                }
                                if(f.optBoolean("pairReport")&&r.valid){
                                    val actual=cap.snapshot();val paired=notes.groupBy{it.at}.values.filter{it.size>=2}
                                    val matched=paired.count{g->val found=g.map{n->actual.filter{it.pitch==n.pitch&&kotlin.math.abs(it.on-n.at)<=minOf(250L,pulse/5)}.minByOrNull{kotlin.math.abs(it.on-n.at)}};found.all{it!=null}&&found.filterNotNull().let{it.maxOf{n->n.on}-it.minOf{n->n.on}<=180L}}
                                    extraReport.add("Совместные атаки "+matched+"/"+paired.size)
                                    for(part in listOf("RH","LH")){val ns=raw.indices.filter{raw[it].optString("part")==part}.map{notes[it]};if(ns.isNotEmpty()){val hit=ns.count{n->actual.any{it.pitch==n.pitch&&kotlin.math.abs(it.on-n.at)<=minOf(250L,pulse/5)}};extraReport.add(part+": атаки "+hit+"/"+ns.size)}}
                                }
                                if(r.valid&&(legato.isNotEmpty()||staccato.isNotEmpty())){
                                    val a=timing.mixedArticulation(notes,cap.snapshot(),pulse,legato,staccato)
                                    extraReport.add(if(!a.aligned)"Штрихи: не оценены (высоты или атаки не совпали)." else "Легато "+a.legato+"/"+legato.size+" · стаккато "+a.staccato+"/"+staccato.size+" · обычные удержания "+a.ordinaryHolds+"/"+a.ordinaryExpected)
                                }
                                if(r.valid&&velocityRequired){
                                    val remaining=velocities.toMutableList()
                                    val mapped=notes.map{n->
                                        val i=remaining.indices.filter{remaining[it].first==n.pitch&&kotlin.math.abs(remaining[it].second-n.at)<=minOf(250L,pulse/5)}.minByOrNull{kotlin.math.abs(remaining[it].second-n.at)}
                                        if(i==null)null else remaining.removeAt(i).third
                                    }
                                    val s=span
                                    if(s==null||mapped.any{it==null}||remaining.isNotEmpty())extraReport.add("Динамика не оценена: атаки не совпали.")
                                    else{
                                        val vs=mapped.filterNotNull()
                                        extraReport.add("Velocity: "+vs.joinToString(", "))
                                        if(exp.optBoolean("balance")){
                                            val rh=raw.indices.filter{raw[it].optString("part")=="RH"}.map{vs[it]}
                                            val lh=raw.indices.filter{raw[it].optString("part")=="LH"}.map{vs[it]}
                                            val ok=rh.isNotEmpty()&&lh.isNotEmpty()&&timing.median(rh)-timing.median(lh)>=maxOf(5.0,kotlin.math.ceil(s*.25))
                                            extraReport.add(if(ok)"Мелодия выделена по velocity." else "Контраст партий требует работы.")
                                        }
                                        for(i in accents){
                                            val start=i/4*4
                                            if(start+4<=vs.size)extraReport.add("Акцент "+(i+1)+": "+if(timing.velocityAccent(vs.subList(start,start+4),i-start,s))"есть" else "нужен контраст")
                                        }
                                        for(g in trends){
                                            val a=g.getInt("start");val b=g.getInt("end")
                                            if(a>=0&&b<vs.size&&b-a==3)extraReport.add("Динамическая вилка "+(a+1)+"–"+(b+1)+": "+if(timing.velocityTrend(vs.subList(a,b+1),g.getInt("direction"),s))"есть" else "повтори")
                                        }
                                        val rank=mapOf("p" to 0,"mp" to 1,"mf" to 2,"f" to 3,"ff" to 4)
                                        for(i in 0 until dynamics.lastIndex){
                                            val a=rank[dynamics[i]];val b=rank[dynamics[i+1]]
                                            if(a==null||b==null||a==b)continue
                                            val groupA=raw.indices.filter{raw[it].getInt("at")/f.getInt("barTicks")==i&&it !in accents}.map{vs[it]}
                                            val groupB=raw.indices.filter{raw[it].getInt("at")/f.getInt("barTicks")==i+1&&it !in accents}.map{vs[it]}
                                            val good=timing.velocityContrast(listOf(groupA,groupB),listOf(if(b>a)1 else -1),s,.3,5)
                                            extraReport.add("Контраст тактов "+(i+1)+" и "+(i+2)+": "+if(good)"есть" else "повтори")
                                        }
                                    }
                                }
                                if(pedalRequired){
                                    val changes=pedals.snapshot()
                                    val plan=exp.optJSONArray("pedalPlan")?.let{method001Objects(it)}?:emptyList()
                                    val expected=plan.map{ru.keyquest.core.MethodTiming.PedalChange(ms(it.getInt("tick")),it.getBoolean("down"))}
                                    val ok=if(pedalMode=="after")timing.pedalAfter(notes,cap.snapshot(),changes,pulse,total,pedals.complete&&cap.complete)
                                    else timing.pedalMatches(expected,changes,pulse,pedals.complete)&&if(pedalMode=="before")timing.pedalBeforeAttacks(cap.snapshot(),changes) else cap.snapshot().all{n->changes.lastOrNull{it.at<=n.off}?.down==true}
                                    extraReport.add("CC64: "+if(ok)"план соблюдён" else "повтори моменты педали")
                                }
                                val line="Фрагмент "+(index+1)+", "+tempo+" BPM: "+report+if(extraReport.isEmpty())"" else "\n"+extraReport.joinToString("\n")
                                if(supplement)frameOutcomes[index]=logic.strictScoreOutcome(r.valid,r.expected,r.pitches,r.attacks,r.holds,r.extra,r.missing,r.pauses,r.goodPauses)
                                reports.add(line);info.text=line
                                if(projectKey!=null&&r.valid){
                                    val key="project_takes_"+projectKey
                                    val old=try{org.json.JSONArray(prefs.getString(key,"[]")?:"[]")}catch(_:Exception){org.json.JSONArray()}
                                    val item=org.json.JSONObject().put("task",id).put("ref",ref).put("bpm",tempo).put("report",line).put("time",System.currentTimeMillis()).put("pitch",r.pitches).put("expected",r.expected).put("timed",r.attacks).put("holds",r.holds).put("extra",r.extra).put("rests",r.pauses).put("restGood",r.goodPauses)
                                    val updated=org.json.JSONArray();for(j in maxOf(0,old.length()-49) until old.length())updated.put(old.get(j));updated.put(item)
                                    if(!prefs.edit().putString(key,updated.toString()).commit())info.text=line+"\nНе удалось сохранить дубль."
                                }
                                if(control){next()}
                                else if(!methodCourseUiFixture&&midi.ready&&supplement&&frameOutcomes[index]=="passed"){next()}
                                else{beat.text="Попытка завершена. Можно повторить или продолжить."}
                                return
                            }
                            beat.text=if(elapsed<0)"Отсчёт: "+((-elapsed+pulse-1)/pulse).coerceAtMost(countIn.toLong()) else if(elapsed<total)"Играй" else "Отпусти клавиши"
                            handler.postDelayed({monitor()},30)
                        };monitor()
                    }
                }
                start.tag="source-workshop-midi"
                if(!control)button(body,"Следующий фрагмент"){if(!active&&!pending&&reports.any{it.startsWith("Фрагмент "+(index+1)+",")})next() else info.text="Сначала сыграй фрагмент."}
                button(body,"Отменить"){if(active||pending||calibrating){attempt++;pending=false;active=false;calibrating=false;stopLab();finish("Попытка отменена, не оценена.","not_evaluated")}}
            }
            if(sets!=null&&sets.length()>0&&frames.size==8&&w.optJSONArray("choiceLabels")==null){
                add(body,method001Plain("Выбери тональность. Обе руки отдельно, вверх и вниз.",17f),4)
                for(i in 0 until sets.length())button(body,if(i==0)"Соль мажор" else "Фа мажор"){
                    val selected=method001Ints(sets.getJSONArray(i)).map{frames[it]}
                    val selectedCopy=selected.map{org.json.JSONObject(it.toString())}
                    scores(selectedCopy,initialTempo,projectKey)
                }
            }else if(w.has("choiceLabels")&&frames.size==w.getJSONArray("frames").length()){
                val options=w.getJSONArray("choiceLabels")
                val selectedSets=w.getJSONArray("choiceSets")
                add(body,method001Plain("Выбери вариант тренировки.",17f),4)
                for(i in 0 until options.length())button(body,options.getString(i)){
                    val selected=method001Ints(selectedSets.getJSONArray(i)).map{frames[it]}
                    scores(selected.map{org.json.JSONObject(it.toString())},initialTempo,projectKey)
                }
            }else if(choose){
                add(body,method001Plain("Выбери вариант до просмотра записи.",17f),4)
                for(i in frames.indices){
                    val ref=frames[i].getString("ref")
                    if(!control||!firstAttempt||!prefs.contains("shown_"+id+"_"+ref))button(body,"Вариант "+(i+1)){show(i)}
                }
            }else show(0)
        }
        fun reading(){
            val frames=method001Objects(w.getJSONArray("frames"));var index=0;var correct=0;var total=0
            fun show(){
                if(!live())return
                body.removeAllViews()
                if(index>=frames.size){finish("Чтение записи: "+correct+"/"+total+" верных ответов.",logic.localOutcome(correct,total,total));return}
                val f=frames[index];val qs=method001Objects(f.getJSONArray("questions"));var j=0
                add(body,method001Plain("Вариант "+(index+1)+"/"+frames.size,15f),4)
                if(f.has("instruction"))add(body,method001Plain(f.getString("instruction"),17f),4)
                if(f.has("meter")&&!f.optBoolean("unmetered"))for(s in method001Objects(f.getJSONArray("staves")))s.put("meter",f.getJSONArray("meter"))
                for(s in method001Objects(f.getJSONArray("staves")))showStaff(s)
                val questionBody=col();add(body,questionBody,4)
                fun render(){
                    questionBody.removeAllViews()
                    if(j>=qs.size){index++;show();return}
                    val step=j;val q=qs[j];val opts=q.getJSONArray("choices")
                    add(questionBody,method001Plain(q.getString("prompt"),18f),4)
                    for(k in (0 until opts.length()).shuffled())button(questionBody,opts.getString(k)){
                        if(live()&&j==step){total++;if(k==q.getInt("correct"))correct++;j++;render()}
                    }
                };render()
            };show()
        }
        fun listening(){
            val tracks=method001Objects(w.getJSONArray("tracks"))
            val questions=method001Objects(w.getJSONArray("questions"))
            val heard=mutableSetOf<Int>();var busy=false;var request=0
            handsIdle={!busy}
            fun showQuestions(){
                body.removeAllViews()
                var i=0;var correct=0
                fun render(){
                    if(!live())return
                    body.removeAllViews()
                    if(i>=questions.size){finish("Прослушано примеров: "+heard.size+". Верных ответов: "+correct+"/"+questions.size+".");return}
                    val index=i;val item=questions[i];val opts=item.getJSONArray("choices")
                    add(body,method001Plain(item.getString("prompt"),20f),4)
                    for(k in (0 until opts.length()).shuffled())button(body,opts.getString(k)){
                        if(live()&&i==index){if(k==item.getInt("correct"))correct++;i++;render()}
                    }
                };render()
            }
            val toneChoice=w.optBoolean("toneChoice")
            val status=method001Plain(if(toneChoice)"Выбери тембр после прослушивания." else "Прослушано 0/"+tracks.size,16f);add(body,status,4)
            for((i,track) in tracks.withIndex()){
                button(body,"▶ "+track.getString("title"),true){
                if(!live()||busy)return@button
                busy=true;val token=++request
                val sample=org.json.JSONObject().put("audio",org.json.JSONArray().put(org.json.JSONObject().put("id","source-listen").put("events",track.getJSONArray("events"))))
                info.text="Слушай до конца."
                ensureAudio(c){if(live()&&busy&&token==request)workshopAudio(sample,"source-listen",onError={if(live()&&token==request){busy=false;info.text="Не удалось проиграть. Повтори."}}){
                    if(live()&&token==request){busy=false;heard.add(i);status.text=if(toneChoice)"Прослушан: "+track.getString("title") else "Прослушано "+heard.size+"/"+tracks.size;info.text="Пример завершён."}
                }}
                }
                if(toneChoice)button(body,"Выбрать "+track.getString("title")){
                    if(busy||i !in heard){info.text="Сначала дослушай этот тембр.";return@button}
                    if(prefs.edit().putString("selected_workshop_voice",w.getJSONArray("voiceIds").getString(i)).commit())finish("Выбран внутренний тембр: "+track.getString("title"))else info.text="Не удалось сохранить выбор."
                }
            }
            if(!toneChoice)button(body,"Дальше"){if(!busy&&heard.size==tracks.size){if(questions.isEmpty())finish("Все примеры прослушаны.")else showQuestions()}else info.text="Сначала дослушай все примеры."}
        }
        fun builder(){
            val frames=method001Objects(w.getJSONArray("frames"));var step=0;val results=mutableListOf<Boolean>()
            fun show(){
                if(!live())return
                body.removeAllViews()
                if(step>=frames.size){finish("Верных конструкций: "+results.count{it}+"/"+results.size+".",logic.localOutcome(results.count{it},results.size,results.size));return}
                val f=frames[step];val selected=mutableListOf<String>();val opts=method001Objects(f.getJSONArray("options"))
                val labels=opts.associate{it.getString("value") to it.getString("label")}
                val target=f.optJSONArray("target")?.let{method001ObjectsForProgress(it)}
                val weights=f.optJSONObject("weights")
                val total=f.optInt("total",0)
                val display=method001Plain("",18f);val sum=method001Plain("",15f)
                var heard=!f.has("events");var pending=false;var locked=false
                handsIdle={!pending}
                fun used()=selected.sumOf{weights?.optInt(it,0)?:0}
                fun redraw(){display.text=if(selected.isEmpty())"Пока пусто" else selected.mapIndexed{i,v->(i+1).toString()+". "+labels[v]}.joinToString("\n");sum.text=if(total>0)"Доли: "+used()/480.0+" / "+total/480.0 else "Карточек: "+selected.size+(target?.let{" / "+it.size}?:"")}
                add(body,method001Plain("Конструкция "+(step+1)+"/"+frames.size,15f),4)
                add(body,method001Plain(f.getString("prompt"),18f),4)
                if(f.has("events"))button(body,"Послушать"){
                    if(pending||locked||!live())return@button
                    pending=true;heard=false
                    val sample=org.json.JSONObject().put("audio",org.json.JSONArray().put(org.json.JSONObject().put("id","source-builder").put("events",f.getJSONArray("events"))))
                    ensureAudio(c){if(live()&&pending)workshopAudio(sample,"source-builder",onError={pending=false;info.text="Не удалось проиграть."}){pending=false;heard=true;info.text="Заполни карту."}}
                }
                add(body,display,4);add(body,sum,4);redraw()
                for(opt in opts)button(body,opt.getString("label")){
                    if(locked||!live()||pending||!heard)return@button
                    val v=opt.getString("value")
                    if(total>0&&used()+(weights?.optInt(v,0)?:0)>total){info.text="Не помещается.";return@button}
                    if(target!=null&&selected.size>=target.size||selected.size>=64)return@button
                    selected.add(v);redraw()
                }
                button(body,"Убрать последнюю"){if(!locked&&selected.isNotEmpty()){selected.removeAt(selected.lastIndex);redraw()}}
                button(body,"Проверить",true){
                    if(locked||pending||!heard||selected.isEmpty()||!live())return@button
                    if(total>0&&used()!=total){info.text="Заполни все доли.";return@button}
                    val ok=target==null||selected==target
                    if(!ok&&!control){info.text="Проверь порядок карточек.";return@button}
                    locked=true;results.add(ok);step++;info.text=if(control)"Ответ сохранён." else "Верно.";show()
                }
            };show()
        }
        fun checklist(){
            val items=method001ObjectsForProgress(w.getJSONArray("items"));val checks=mutableListOf<android.widget.CheckBox>()
            for(s in items){
                val cb=android.widget.CheckBox(this);cb.text=s;cb.setTextColor(0xffe6eaf2.toInt());checks.add(cb);add(body,cb,4)
            }
            val comment=android.widget.EditText(this);comment.setTextColor(0xffe6eaf2.toInt());comment.setHintTextColor(0xffaeb9ca.toInt());comment.hint="Что получилось, что не получилось";comment.minLines=2;add(body,comment,4)
            button(body,"Сохранить наблюдение",true){finish(checks.mapIndexed{i,cb->(if(cb.isChecked)"Выполнено: " else "Не отмечено: ")+items[i]}.joinToString("\n")+"\n"+comment.text.toString())}
        }
        fun diagnostic(){
            val ns=method001Ints(w.getJSONArray("notes"));val pedal=w.optBoolean("pedal")
            add(body,method001Plain(if(pedal)"Нажми педаль, нажми и отпусти До, затем отпусти педаль. Повтори три раза." else "Сыграй указанные клавиши: "+ns.joinToString(" → "){noteName(it)+" (MIDI "+it+")"},18f),4)
            val actual=mutableListOf<Int>();var active=false;var down=false;var pairs=0;var noteHeld=false;var released=false;var bad=false
            handsIdle={!active}
            val handler=android.os.Handler(android.os.Looper.getMainLooper())
            button(body,"Начать диагностику",true){
                if(active||!live())return@button
                if(!midi.ready){info.text="Подключи инструмент по USB-MIDI.";return@button}
                stopLab();active=true;actual.clear();down=false;pairs=0;noteHeld=false;released=false;bad=false
                val start=System.nanoTime()/1_000_000L
                info.text="Ожидаю MIDI-события."
                pilotInput={e->
                    if(active&&live()&&midi.ready&&hasWindowFocus()){
                        fun off(n:Int){if(pedal&&n==ns.first()&&noteHeld){noteHeld=false;released=down}}
                        when(e){
                            is MidiEvent.NoteOn->if(e.velocity==0)off(e.note)else if(!pedal){actual.add(e.note);info.text="Получено: "+actual.joinToString(", ")}
                            else if(e.note==ns.first()&&down&&!noteHeld){noteHeld=true;released=false}else bad=true
                            is MidiEvent.NoteOff->off(e.note)
                            is MidiEvent.Control->if(pedal&&e.number==64){
                                val next=e.value>=64
                                if(!down&&next){released=false;noteHeld=false}
                                if(down&&!next){if(released&&!noteHeld)pairs++ else bad=true}
                                down=next;info.text="Педаль: "+(if(down)"нажата" else "отпущена")+" · полных циклов "+pairs
                            }
                        }
                        if(!pedal&&actual.size>=ns.size){active=false;stopLab();finish("Ожидалось: "+ns.joinToString(", ")+"\nПолучено: "+actual.joinToString(", ")+if(actual==ns)"\nВысоты совпадают." else "\nПроверь транспозицию, диапазон и MIDI-настройки.")}
                        else if(pedal&&pairs>=w.optInt("pairs",3)){active=false;stopLab();finish(if(bad)"Получены циклы, но есть лишние или неверные события. Повтори диагностику." else "Получены три полных цикла CC64 с независимым отпусканием клавиши.")}
                    }
                }
                fun monitor(){if(!active||!live())return;if(!midi.ready||!hasWindowFocus()||System.nanoTime()/1_000_000L-start>60000L){active=false;stopLab();finish("Диагностика прервана, не подтверждена.")}else handler.postDelayed({monitor()},100)};monitor()
            }
        }
        fun form(){
            val bars=method001ObjectsForProgress(w.getJSONArray("bars"));var i=0;var requested=false;var error=false
            fun show(){
                body.removeAllViews()
                if(i>=bars.size){finish(if(!error&&(requested||w.optBoolean("states")))"Модель формы пройдена." else "Проверь момент команды и повтори.");return}
                if(w.optBoolean("states")){
                    add(body,method001Plain("Состояние: "+bars[i],22f),4)
                    val wanted=listOf("Включить синхронное ожидание","Подать команду аккорда","Остановить","Завершить")[i]
                    for(cmd in listOf("Включить синхронное ожидание","Подать команду аккорда","Остановить","Завершить"))button(body,cmd){if(cmd==wanted){i++;show()}else{error=true;info.text="Команда не соответствует текущему состоянию."}}
                }else{
                    add(body,method001Plain("Такт "+(i+1)+"/"+bars.size+" · "+if(requested&&i+1==w.getInt("fill"))"Fill" else bars[i],22f),4)
                    button(body,"Запросить Fill"){if(i+1==w.getInt("request")&&!requested){requested=true;info.text="Следующий такт будет заменён вставкой."}else{error=true;info.text="Это не заданный момент запроса."}}
                    button(body,"Следующий такт"){i++;show()}
                }
            };show()
        }
        fun project(){
            val versions=method001Objects(w.getJSONArray("versions"))
            val phase=w.getString("phase")
            fun open(v:org.json.JSONObject){
                body.removeAllViews()
                val key=v.getString("id");val version=v.getString("scoreVersion")
                val frame=v.getJSONObject("frame");val bar=frame.getInt("barTicks");val bars=frame.getInt("totalTicks")/bar
                val range=v.getJSONArray("range");val tempoKey="project_tempo_"+key
                var tempo=prefs.getInt(tempoKey,v.getInt("bpm")).coerceIn(30,100)
                add(body,method001Plain(v.getString("title"),22f),4)
                add(body,method001Plain("Редакция "+version+" · "+bars+" тактов · диапазон "+noteName(range.getInt(0))+" – "+noteName(range.getInt(1)),14f),4)
                if(phase=="select"){
                    for(s in method001Objects(frame.getJSONArray("staves")))showStaff(s)
                    button(body,"Выбрать эту редакцию",true){
                        if(prefs.edit().putString("project_selected",key).commit())finish("Выбрана редакция: "+v.getString("title"))else info.text="Выбор не сохранён."
                    }
                    return
                }
                if(phase=="plan"||phase=="next"||phase=="bookmark"){
                    val tempoLabel=method001Plain("Темп: "+tempo+" BPM",16f);add(body,tempoLabel,4)
                    button(body,"Медленнее"){tempo=(tempo-5).coerceAtLeast(30);tempoLabel.text="Темп: "+tempo+" BPM"}
                    button(body,"Быстрее"){tempo=(tempo+5).coerceAtMost(100);tempoLabel.text="Темп: "+tempo+" BPM"}
                    val field=android.widget.EditText(this)
                    field.setTextColor(0xffe6eaf2.toInt());field.setHintTextColor(0xffaeb9ca.toInt())
                    val planKey="project_plan_"+key+"_"+phase
                    field.hint=if(phase=="bookmark")"Такты, с которых могу начать (например 1, 3, 5)" else "Цель, трудные такты, удобный режим и план следующего занятия"
                    field.setText(prefs.getString(planKey,""));field.minLines=3;add(body,field,4)
                    button(body,"Сохранить план",true){
                        val plan=field.text.toString().trim()
                        if(plan.isBlank()){info.text="Заполни план.";return@button}
                        if(prefs.edit().putInt(tempoKey,tempo).putString(planKey,plan).commit())finish("Сохранён личный план · "+tempo+" BPM.\n"+plan)else info.text="Не удалось сохранить."
                    }
                    return
                }
                if(phase=="report"){
                    val arr=try{org.json.JSONArray(prefs.getString("project_takes_"+key,"[]")?:"[]")}catch(_:Exception){org.json.JSONArray()}
                    val takes=method001Objects(arr)
                    val full=takes.filter{it.optString("ref")==frame.getString("ref")}
                    add(body,method001Plain("Сохранённые попытки этой редакции: "+takes.size+" · целиком: "+full.size,18f),4)
                    if(takes.isEmpty())add(body,method001Plain("Сначала выполни MIDI-репетицию или концертный дубль.",15f),4)
                    for(take in takes.takeLast(8).reversed())add(body,method001Plain(take.getString("task")+" · "+take.getString("report"),14f),4)
                    val last=full.lastOrNull()
                    if(last!=null){
                        val e=last.getInt("expected")
                        val p=e>0&&last.getInt("pitch")*10L>=e*9L&&last.getInt("timed")*5L>=e*4L&&last.getInt("holds")*5L>=e*4L&&last.getInt("extra")*10L<=e&&last.getInt("restGood")==last.getInt("rests")
                        add(body,method001Plain(if(p)"Последний полный дубль соответствует суммарным пробным ориентирам." else "Последнему полному дублю нужна дальнейшая работа.",16f),4)
                        add(body,method001Plain("Отдельная оценка каждой руки, финала, выразительности и вступления с фоном пока не подтверждена. Итоговый зачёт не выдаётся.",14f),4)
                    }
                    button(body,"К полной репетиции"){scores(listOf(frame),tempo,key)}
                    return
                }
                fun fragment(a:Int,b:Int,part:String?=null):org.json.JSONObject{
                    val from=(a-1)*bar;val to=b*bar
                    val result=org.json.JSONObject(frame.toString())
                    val all=method001Objects(frame.getJSONArray("notes")).filter{it.getInt("at")>=from&&it.getInt("at")+it.getInt("duration")<=to&&(part==null||it.optString("part")==part)}
                    val ns=org.json.JSONArray()
                    for(n in all)ns.put(org.json.JSONObject(n.toString()).put("at",n.getInt("at")-from))
                    val staves=org.json.JSONArray()
                    for(s in method001Objects(frame.getJSONArray("staves")).filter{part==null||it.optString("part")==part}){
                        val bb=org.json.JSONArray();val source=s.getJSONArray("bars")
                        for(i in a-1 until b)bb.put(source.getJSONObject(i))
                        staves.put(org.json.JSONObject(s.toString()).put("bars",bb))
                    }
                    return result.put("ref",key+"_"+a+"-"+b+"_"+(part?:"all")).put("totalTicks",to-from).put("notes",ns).put("demo",ns).put("background",org.json.JSONArray()).put("staves",staves)
                }
                if(phase=="trial"){button(body,"Первые два такта",true){scores(listOf(fragment(1,minOf(2,bars))),tempo,key)}}
                else if(phase=="take"){button(body,"Сыграть целиком",true){scores(listOf(frame),tempo,key)}}
                else{
                    button(body,"Сыграть целиком",true){scores(listOf(frame),tempo,key)}
                    for(i in 1..bars)button(body,"Такт "+i){scores(listOf(fragment(i,i)),tempo,key)}
                    for(i in 1 until bars)button(body,"Связка тактов "+i+"–"+(i+1)){scores(listOf(fragment(i,i+1)),tempo,key)}
                    if(phase=="parts")for(part in method001ObjectsForProgress(frame.optJSONArray("studentParts")?:org.json.JSONArray())){
                        button(body,if(part=="RH")"Правая партия отдельно" else "Левая партия отдельно"){scores(listOf(fragment(1,bars,part)),tempo,key)}
                    }
                }
            }
            if(phase=="select"){
                for(v in versions)button(body,v.getString("title")){open(v)}
            }else{
                val selected=prefs.getString("project_selected",null)
                val v=versions.firstOrNull{it.getString("id")==selected}
                if(v==null){add(body,method001Plain("Сначала выбери редакцию концертной пьесы.",16f),4)
                    for(item in versions)button(body,item.getString("title")){if(prefs.edit().putString("project_selected",item.getString("id")).commit())open(item)}
                }else open(v)
            }
        }
        fun pulseTap(){
            val bpm=w.getInt("bpm");val count=w.getInt("count");val pulse=60000L/bpm
            var active=false;var pending=false;var origin=0L
            handsIdle={!active&&!pending}
            val taps=mutableListOf<Long>()
            val handler=android.os.Handler(android.os.Looper.getMainLooper())
            val status=method001Plain("Нажми «Начать», затем нажимай любую клавишу на каждый щелчок. Без MIDI можно касаться кнопки.",18f);add(body,status,4)
            button(body,"Начать",true){
                if(active||pending||!live())return@button
                pending=true
                ensureAudio(c){
                    if(!live()||!pending)return@ensureAudio
                    pending=false;stopLab();active=true;taps.clear()
                    val token=labToken;origin=System.nanoTime()/1_000_000L+500
                    pilotInput={event->if(active&&live()&&midi.ready&&hasWindowFocus()&&event is MidiEvent.NoteOn&&event.velocity>0&&taps.size<128){taps.add(System.nanoTime()/1_000_000L-origin);status.text="Нажатий: "+taps.size}}
                    status.text="Слушай и нажимай."
                    for(i in 0 until count){
                        val whenMs=origin+i*pulse
                        at(whenMs*1_000_000L,token){if(active&&live()){val stream=audio.note(84,58);if(stream==0){active=false;finish("Щелчок не воспроизведён. Повтори.")}else at((whenMs+65)*1_000_000L,token){audio.stop(stream)}}}
                    }
                    handler.postDelayed({
                        if(active&&live()){
                            active=false;stopLab()
                            val remaining=taps.toMutableList()
                            var matched=0
                            for(i in 0 until count){
                                val target=i*pulse;val j=remaining.indices.filter{kotlin.math.abs(remaining[it]-target)<=pulse/4}.minByOrNull{kotlin.math.abs(remaining[it]-target)}
                                if(j!=null){remaining.removeAt(j);matched++}
                            }
                            finish("Касания около щелчков: "+matched+"/"+count+" · лишние: "+remaining.size+". Это знакомство с пульсом, не MIDI-проверка.")
                        }
                    },500+(count-1)*pulse+pulse/2)
                }
            }
            button(body,"● Доля",true){
                if(active&&live()&&taps.size<128){taps.add(System.nanoTime()/1_000_000L-origin);status.text="Касаний: "+taps.size}
            }
        }
        fun rhythmDictation(){
            val frames=method001Objects(w.getJSONArray("frames"));val ear=ru.keyquest.core.MethodEar
            val construction=w.optBoolean("construction")
            val names=mapOf(120 to "Шестнадцатая",160 to "Триольная восьмая",240 to "Восьмая",360 to "Восьмая с точкой",480 to "Четверть",720 to "Четверть с точкой",960 to "Половинная",1440 to "Половинная с точкой",1920 to "Целая")
            var position=0;val results=mutableListOf<Boolean>()
            fun render(){
                if(!live())return
                body.removeAllViews()
                if(position==frames.size){finish("Верных ритмических записей: "+results.count{it}+"/"+results.size+". Сравнены атаки, продолжения и паузы.",logic.localOutcome(results.count{it},results.size,results.size));return}
                val step=position;val f=frames[step];val total=f.getInt("total");val bar=f.getInt("bar")
                val actual=mutableListOf<ru.keyquest.core.MethodEar.Cell>()
                val expected=method001Objects(f.getJSONArray("cells")).map{ru.keyquest.core.MethodEar.Cell(if(it.isNull("pitch"))null else it.getInt("pitch"),it.getInt("ticks"),it.optBoolean("tie"))}
                var d=480;var heard=construction;var pending=false;var plays=0;var tie=false
                handsIdle={!pending}
                fun current()=live()&&position==step
                val ribbon=method001Plain("",16f);val label=method001Plain("",14f)
                fun used()=actual.sumOf{it.ticks}
                fun refresh(){
                    ribbon.text=actual.joinToString(" | "){(if(it.tie)"↪ " else "")+(if(it.pitch==null)"Пауза " else "")+names[it.ticks]}
                    label.text="Заполнено: "+used()+" / "+total+" · "+names[d]+if(tie)" · продолжение лиги" else ""
                }
                val meter=f.getJSONArray("meter");add(body,method001Plain("Диктант "+(step+1)+"/"+frames.size+" · "+meter.getInt(0)+"/"+meter.getInt(1)+" · "+total/bar+" такт(а)",18f),4)
                add(body,method001Plain(if(construction)"Создай два полных такта. Свяжи хотя бы одну ноту через тактовую черту." else "Запиши длительности. Лига продолжает предыдущий звук, не создавая новую атаку. Звуковая эквивалентность лиг учитывается.",15f),4)
                if(!construction)button(body,"Послушать",true){
                    if(!current()||pending)return@button
                    if(plays>=f.getInt("maxPlays")){info.text="Лимит прослушиваний исчерпан.";return@button}
                    plays++;pending=true;heard=false
                    val sample=org.json.JSONObject().put("audio",org.json.JSONArray().put(org.json.JSONObject().put("id","rhythm-workshop").put("events",f.getJSONArray("events"))))
                    ensureAudio(c){if(current()&&pending)workshopAudio(sample,"rhythm-workshop",onError={if(current()){pending=false;info.text="Не удалось воспроизвести."}}){if(current()){pending=false;heard=true;info.text="Запиши услышанное. Прослушиваний: "+plays}}}
                }
                add(body,label,4);add(body,ribbon,4)
                for((ticks,name) in names)button(body,name){if(current()&&!pending){d=ticks;refresh()}}
                button(body,"Следующий звук продолжает предыдущий"){if(current()&&actual.lastOrNull()?.pitch!=null){tie=!tie;refresh()}}
                fun append(p:Int?){
                    if(!current()||!heard||pending)return
                    if(!ear.fits(used(),d,total,bar)){info.text="Не помещается в текущий такт.";return}
                    if(tie&&(p==null||actual.lastOrNull()?.pitch!=p)){info.text="Лига соединяет одинаковые звуки.";return}
                    actual.add(ru.keyquest.core.MethodEar.Cell(p,d,tie));tie=false;refresh()
                }
                button(body,"Добавить звук",true){append(60)}
                button(body,"Добавить паузу"){append(null)}
                button(body,"Убрать последнюю"){if(current()&&!pending&&actual.isNotEmpty()){actual.removeAt(actual.lastIndex);tie=false;refresh()}}
                button(body,"Зафиксировать запись",true){
                    if(!current()||pending||!heard)return@button
                    if(!ear.complete(actual,total,bar)){info.text="Заполни все такты.";return@button}
                    var cursor=0;var crossing=false
                    for(cell in actual){if(cursor==bar&&cell.tie&&cell.pitch!=null)crossing=true;cursor+=cell.ticks}
                    val ok=if(construction)crossing&&ear.sounds(actual,total,bar,false)!=null else ear.controlDictation(expected,actual,total,bar,false,true)
                    if(construction&&!ok){info.text="Нужна лига от последней ноты первого такта к первой ноте второго.";return@button}
                    if(construction){
                        val saved=org.json.JSONArray(actual.map{cell->org.json.JSONObject().put("pitch",cell.pitch?:org.json.JSONObject.NULL).put("ticks",cell.ticks).put("tie",cell.tie)})
                        if(!prefs.edit().putString("constructed_"+id,saved.toString()).commit()){info.text="Не удалось сохранить запись.";return@button}
                    }
                    if(!control&&!ok){info.text="Проверь длительности, тишину и повторные атаки.";return@button}
                    results.add(ok);position++;info.text=if(control)"Ответ зафиксирован." else "Ритм верен.";render()
                };refresh()
            };render()
        }
        fun freeMidi(frames:List<org.json.JSONObject> = method001Objects(w.getJSONArray("frames")),saveKey:String?=null){
            var step=0
            val results=mutableListOf<String>();val handler=android.os.Handler(android.os.Looper.getMainLooper())
            fun render(){
                if(!live())return
                body.removeAllViews()
                if(step>=frames.size){finish(results.joinToString("\n"));return}
                val index=step;val f=frames[index];val bpm=f.getInt("bpm");val pulse=60000L/bpm;val total=f.getInt("beats")*pulse
                val allowed=method001Ints(f.getJSONArray("allowed")).toSet();val finals=method001Ints(f.getJSONArray("final")).toSet()
                var pending=false;var active=false;var locked=false
                handsIdle={!pending&&!active}
                val status=method001Plain("Приготовься",18f)
                add(body,method001Plain(f.getString("instruction"),18f),4);add(body,status,4)
                if(f.optBoolean("showAllowed",true)&&allowed.isNotEmpty())add(body,method001Plain("Клавиши: "+allowed.sorted().joinToString(" · "){noteName(it)},15f),4)
                val play=f.optJSONArray("promptEvents");var heard=play==null
                if(play!=null)button(body,"Послушать вопрос"){
                    if(pending||active||locked||!live())return@button
                    pending=true
                    val sample=org.json.JSONObject().put("audio",org.json.JSONArray().put(org.json.JSONObject().put("id","free-prompt").put("events",play)))
                    ensureAudio(c){if(live()&&pending)workshopAudio(sample,"free-prompt",onError={pending=false;info.text="Не удалось воспроизвести."}){pending=false;heard=true}}
                }
                button(body,"Играть с отсчётом",true){
                    if(!live()||pending||active||locked)return@button
                    if(!heard){info.text="Сначала дослушай вопрос.";return@button}
                    if(!midi.ready){info.text="Подключи синтезатор по USB-MIDI.";return@button}
                    pending=true
                    ensureAudio(c){
                        if(!live()||!pending)return@ensureAudio
                        pending=false
                        if(!midi.ready||!hasWindowFocus()){finish("Попытка прервана.");return@ensureAudio}
                        stopLab();active=true;val token=labToken
                        val cap=ru.keyquest.core.MethodTiming.Capture();val origin=System.nanoTime()/1_000_000L+250+4*pulse
                        fun fail(message:String){if(active&&live()){active=false;cap.abort();stopLab();finish(message)}}
                        for(i in -4 until f.getInt("beats")){
                            val whenMs=origin+i*pulse
                            at(whenMs*1_000_000L,token){if(active&&live()){val stream=audio.note(84,if(i%4==0)60 else 42);if(stream==0)fail("Отсчёт не воспроизведён.")else at((whenMs+65)*1_000_000L,token){audio.stop(stream)}}}
                        }
                        val bg=f.optJSONArray("background")?:org.json.JSONArray()
                        for(n in method001Objects(bg)){
                            val atMs=origin+n.getInt("at")*pulse/480;val off=atMs+n.getInt("duration")*pulse/480
                            at(atMs*1_000_000L,token){if(active&&live()){val stream=audio.note(n.getInt("pitch"),45);if(stream==0)fail("Фон не воспроизведён.")else at(off*1_000_000L,token){audio.stop(stream)}}}
                        }
                        pilotInput={event->
                            if(active&&live()&&midi.ready&&hasWindowFocus()){
                                val now=System.nanoTime()/1_000_000L-origin
                                when(event){is MidiEvent.NoteOn->cap.on(event.note,event.channel,event.velocity,now);is MidiEvent.NoteOff->cap.off(event.note,event.channel,now);is MidiEvent.Control->cap.control(event.number)}
                                if(cap.invalid)fail("Некорректные MIDI-события.")
                            }
                        }
                        fun monitor(){
                            if(!active||!live())return
                            if(!midi.ready||!hasWindowFocus()){fail("Связь или окно потеряны.");return}
                            val elapsed=System.nanoTime()/1_000_000L-origin
                            if(elapsed>=total+150){
                                active=false;stopLab();locked=true
                                val r=timing.evaluateFree(cap.snapshot(),total,allowed,finals,cap.complete)
                                val ok=r.valid&&r.pitchesOk&&r.finalOk&&r.timeOk&&r.monophonic&&r.attacks>=f.getInt("minAttacks")&&r.distinct>=f.getInt("minDistinct")&&r.longestSilence>=f.getInt("restBeats")*pulse
                                val captured=cap.snapshot()
                                val firstAllowed=f.optJSONArray("firstAllowed")?.let{method001Ints(it).toSet()}?:emptySet<Int>()
                                val extraOk=r.attacks<=f.optInt("maxAttacks",1024)&&(firstAllowed.isEmpty()||captured.firstOrNull()?.pitch in firstAllowed)
                                results.add("Фрагмент "+(index+1)+": "+if(!r.valid)"Не оценён." else (if(ok&&extraOk)"Технические условия соблюдены." else "Технические условия не все соблюдены.")+" Атак "+r.attacks+" · разных высот "+r.distinct+" · максимальная тишина "+r.longestSilence+" мс · допустимые высоты: "+(if(r.pitchesOk)"да" else "нет")+" · окончание: "+(if(r.finalOk)"да" else "нет")+" · время и одноголосие: "+(if(r.timeOk&&r.monophonic)"да" else "нет")+".")
                                if(saveKey!=null&&r.valid){
                                    val record=org.json.JSONObject().put("valid",ok&&extraOk).put("notes",org.json.JSONArray(captured.map{n->org.json.JSONObject().put("pitch",n.pitch).put("on",n.on).put("off",n.off)})).put("bpm",bpm).put("beats",f.getInt("beats"))
                                    if(!prefs.edit().putString(saveKey,record.toString()).commit()){finish("Не удалось сохранить результат.");return}
                                }
                                step++;render();return
                            }
                            status.text=if(elapsed<0)"Отсчёт: "+((-elapsed+pulse-1)/pulse) else if(elapsed<total)"Доля "+(elapsed/pulse+1)+" / "+f.getInt("beats") else "Отпусти клавиши"
                            handler.postDelayed({monitor()},30)
                        };monitor()
                    }
                }
            };render()
        }
        // KEYQUEST_RELEASE_STUDIO
        fun summary(){
            val entries=method001Objects(w.getJSONArray("entries"))
            for(e in entries){
                val task=e.getString("task")
                val status=prefs.getString("report_"+task,null)
                val scored=methodCoursePrefs().getString("state_"+task,null)
                val detail=status?:if(scored==null)"Нет сохранённого результата." else if(logic.trainingPassed(scored))"Учебная тренировка выполнена, независимый зачёт не подтверждён." else "Есть учебная попытка, независимый зачёт не подтверждён."
                add(body,method001Plain(e.getString("title"),18f),4);add(body,method001Plain(detail,14f),4)
            }
            button(body,"Сохранить обзор",true){finish("Просмотрены отдельные результаты. Сводный балл не вычисляется.")}
        }
        val needed=w.optJSONArray("requiresReports")?.let{method001ObjectsForProgress(it)}?:emptyList()
        if(needed.any{!prefs.contains("report_"+it)&&!methodCoursePrefs().contains("state_"+it)}){
            add(body,method001Plain("Сначала выполни предыдущий этап: "+needed.joinToString(", ")+". Затем вернись сюда.",17f),4)
            button(body,"К экрану"){methodCourseScreen(lesson,screenIndex)}
            return
        }
        val written=w.optString("writtenSource")
        if(written.isNotBlank()&&(!methodCoursePrefs().contains("dictation_cells_"+written+"_0")||methodCoursePrefs().getString("state_"+written,null)!="dictation_drill_ok")){
            add(body,method001Plain("Сначала запиши и сохрани верный диктант в предыдущем задании. Здесь ты сыграешь именно эту запись.",17f),4)
            button(body,"К экрану"){methodCourseScreen(lesson,screenIndex)}
            return
        }
        val prev=prefs.getString(if(supplement)"supplement_report_"+id else "report_"+id,null)
        if(prev!=null&&!control)add(c,method001Plain("Последняя запись: "+prev,13f),4)
        fun presentWorkshop(){
        when(w.getString("kind")){"quiz"->quiz();"cards"->cards();"aural"->aural();"project"->project();"builder"->builder();"checklist"->checklist();"diagnostic"->diagnostic();"form"->form();"listen"->listening();"reading"->reading();"pulseTap"->pulseTap();"rhythmDictation"->rhythmDictation();"freeMidi"->freeMidi();"summary"->summary();"studio"->studio();else->{
            val patternSource=w.optString("patternSource")
            val sameVariant=w.optString("variantReadKey")
            if(sameVariant.isNotBlank()){
                val chosen=prefs.getString(sameVariant,null)
                val f=method001Objects(w.getJSONArray("frames")).firstOrNull{it.getString("ref")==chosen}
                if(f!=null)scores(listOf(f))else{
                    add(body,method001Plain("Сначала зафиксируй ответ на высоты в предыдущем задании. Ритм будет проверяться на том же варианте.",17f),4)
                    button(body,"К экрану"){methodCourseScreen(lesson,screenIndex)}
                }
            }else if(patternSource.isBlank())scores()
            else{
                val saved=try{org.json.JSONArray(methodCoursePrefs().getString("rhythm_patterns_"+patternSource,"[]")?:"[]")}catch(_:Exception){org.json.JSONArray()}
                val frames=method001Objects(w.getJSONArray("frames"))
                val selected=(0 until saved.length()).mapNotNull{j->val pattern=method001Ints(saved.getJSONArray(j)).joinToString(",");frames.firstOrNull{it.optString("patternKey")==pattern}}
                if(saved.length()==4&&selected.size==4)scores(selected)
                else{
                    add(body,method001Plain("Сначала собери четыре ритмические дорожки в предыдущем задании. Здесь будут именно твои варианты.",17f),4)
                    button(body,"Открыть конструктор"){methodCourseScreen(lesson,screenIndex)}
                }
            }
        }}
        }
        if(!control){presentWorkshop()}
        else{
            val initial=history()
            val heading=when(initial){
                "unseen"->"Первое локальное предъявление. После начала оно будет отмечено даже при выходе или отключении MIDI."
                "incomplete"->"Первое предъявление уже началось, но отчёт не завершён. Повтор будет репетицией."
                "recorded"->"Первый локальный отчёт сохранён. Повтор знакомого материала будет репетицией."
                else->"Есть прежние предъявления или история не подтверждена. Доступна репетиция, не новый контроль."
            }
            add(body,method001Plain(heading,16f),4)
            val firstReport=prefs.getString(firstReportKey,null)
            if(firstReport!=null)button(body,"Первый отчёт"){
                android.app.AlertDialog.Builder(this@MainActivity).setTitle("Первый локальный отчёт").setMessage(firstReport).setPositiveButton("Закрыть",null).show()
            }
            val start=button(body,if(initial=="unseen")"Начать первую попытку" else "Повторить как репетицию",true){
                if(!live()||presented)return@button
                val current=history()
                if(current!=initial){info.text="История изменилась. Открой задание заново.";return@button}
                firstAttempt=current=="unseen"
                if(firstAttempt&&!prefs.edit().putString(firstKey,"started").commit()){
                    firstAttempt=false;info.text="Не удалось сохранить предъявление. Задание не открыто.";return@button
                }
                presented=true;body.removeAllViews();info.text=if(firstAttempt)"Первая локальная попытка" else "Репетиция знакомого материала"
                presentWorkshop()
            }
            start.tag="method-workshop-control-start"
            val reserves=w.optJSONArray("quizReserves")?.let{method001Objects(it)}?:emptyList()
            for((i,r) in reserves.withIndex()){
                val rid=r.getString("id")
                val result=prefs.getString("quiz_reserve_result_"+rid,null)
                if(prefs.contains("quiz_reserve_shown_"+rid)){
                    val label=if(result==null)"предъявлен, результат не сохранён" else logic.localOutcomeLabel(result)
                    add(body,method001Plain("Новый набор "+(i+1)+": "+label,14f),4)
                    val detail=prefs.getString("quiz_reserve_report_"+rid,null)
                    if(detail!=null)button(body,"Отчёт набора "+(i+1)){
                        android.app.AlertDialog.Builder(this@MainActivity).setTitle("Результат набора "+(i+1)).setMessage(detail).setPositiveButton("Закрыть",null).show()
                    }
                }else button(body,"Новый набор вопросов "+(i+1),true){
                    if(!live()||presented||prefs.contains("quiz_reserve_shown_"+rid))return@button
                    if(!prefs.edit().putBoolean("quiz_reserve_shown_"+rid,true).commit()){
                        info.text="Не удалось сохранить предъявление.";return@button
                    }
                    activeQuizReserve=r;presented=true;body.removeAllViews()
                    info.text="Новые вопросы на те же темы. Часть проверяет применение, часть — знание фиксированных правил."
                    presentWorkshop()
                }.tag="method-quiz-reserve-"+i
            }
        }
        if(methodCourseUiFixture||!midi.ready)button(c,"К экрану"){stopLab();methodCourseScreen(lesson,screenIndex)}
        if(!methodCourseUiFixture)methodHandsPanel(body,info,{finished||handsIdle()},{if(methodTaskEvidence(t))methodHandsAdvanceCourse(lesson,screenIndex)else methodCourseScreen(lesson,screenIndex)},{finished},w.getString("kind") !in setOf("quiz","cards","aural"))
    }
