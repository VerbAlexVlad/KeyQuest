        fun written(v:org.json.JSONObject){
            val frames=method001Objects(v.getJSONArray("cards"))
            val mode=plan.getString("dictationKind");val pitch=mode!="rhythm";val rhythm=mode!="pitch"
            val e=ru.keyquest.core.MethodEar
            val answers=mutableListOf<Boolean>();val playCounts=mutableListOf<Int>()
            val names=mapOf(120 to "Шестнадцатая",160 to "Триольная восьмая",240 to "Восьмая",360 to "Восьмая с точкой",480 to "Четверть",720 to "Четверть с точкой",960 to "Половинная",1440 to "Половинная с точкой",1920 to "Целая")
            val handler=android.os.Handler(android.os.Looper.getMainLooper())
            fun render(){
                if(!live())return
                body.removeAllViews()
                if(answers.size==frames.size){
                    val pass=answers.count{it}>=v.getInt("minimum")
                    finish(pass,"Верных записей: "+answers.count{it}+"/"+frames.size+" · прослушивания: "+playCounts.joinToString(", ")+". "+if(pass)"Звуковая структура верна." else "Повтори тренировочные диктанты.")
                    return
                }
                val step=answers.size;val frame=frames[step]
                val total=frame.getInt("total");val bar=frame.getInt("bar")
                val key=frame.getString("key");val bass=frame.getString("clef")=="bass";val bottom=if(bass)25 else 37
                val expected=method001Objects(frame.getJSONArray("cells")).map{ru.keyquest.core.MethodEar.Cell(if(it.isNull("pitch"))null else it.getInt("pitch"),it.getInt("ticks"),it.optBoolean("tie"))}
                val actual=mutableListOf<ru.keyquest.core.MethodEar.Cell>()
                val limit=frame.getInt("maxPlays")
                var started=0;var heard=false;var pending=false;var selectedDuration=480;var tieNext=false
                handsIdle={!pending}
                fun current()=live()&&answers.size==step
                fun used()=actual.sumOf{it.ticks}
                val status=method001Plain("",14f);val ribbon=method001Plain("",14f);val selection=method001Plain("",14f)
                val meter=frame.getJSONArray("meter")
                add(body,method001Plain("Диктант "+(step+1)+"/"+frames.size+" · "+meter.getInt(0)+"/"+meter.getInt(1)+" · "+total/bar+" такт(а)",18f),4)
                add(body,method001Plain(when(mode){"rhythm"->"Запиши длительности и паузы. Высота не оценивается.";"pitch"->"Запиши услышанные высоты на стане, по одной четверти." ;else->"Запиши высоты, длительности и паузы."},15f),4)
                if(pitch)add(body,method001Plain((if(bass)"Басовый ключ" else "Скрипичный ключ")+" · "+when(key){"G"->"Соль мажор, фа-диез";"F"->"Фа мажор, си-бемоль";else->"До мажор, без знаков"},14f),4)
                if(frame.optBoolean("firstNoteGiven")&&pitch)expected.firstOrNull()?.pitch?.let{add(body,method001Plain("Первый звук: "+methodCourseName(it)+" "+(it/12-1)),4)}
                fun label(n:Int)=if(key=="G"&&n%12==6)"Фа-диез" else if(key=="F"&&n%12==10)"Си-бемоль" else methodCourseName(n)
                fun describe(n:ru.keyquest.core.MethodEar.Cell)=(if(n.tie)"↪ " else "")+(n.pitch?.let{if(pitch)label(it)+(it/12-1) else "Звук"}?:"Пауза")+(if(rhythm)" · "+names[n.ticks].orEmpty() else "")
                val staff=object:android.view.View(this@MainActivity){
                    val pen=android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG)
                    fun dy()=height/18f
                    fun y(pos:Int)=height-4*dy()-(pos-bottom)*dy()
                    fun pos(n:Int)=e.naturalPosition(if(key=="G"&&n%12==6)n-1 else if(key=="F"&&n%12==10)n+1 else n)
                    override fun onDraw(canvas:android.graphics.Canvas){
                        val w=width.toFloat()
                        canvas.drawColor(0xfffaf7ed.toInt());pen.color=0xff252525.toInt();pen.strokeWidth=1.5f
                        for(l in 0..4)canvas.drawLine(8f,y(bottom+l*2),w-8f,y(bottom+l*2),pen)
                        pen.textSize=dy()*4
                        canvas.drawText(if(bass)"𝄢" else "𝄞",10f,y(bottom+2),pen)
                        val visible=actual.takeLast(7);val spacing=(w-60f)/8f
                        for((j,n) in visible.withIndex()){
                            val x=48f+(j+1)*spacing;val pp=n.pitch?.let{pos(it)}
                            pen.textSize=dy()*1.5f
                            if(pp==null){canvas.drawText("П",x,y(bottom+4),pen);continue}
                            val yy=y(pp)
                            var ledger=bottom-2
                            while(ledger>=pp){canvas.drawLine(x-dy(),y(ledger),x+dy(),y(ledger),pen);ledger-=2}
                            ledger=bottom+10
                            while(ledger<=pp){canvas.drawLine(x-dy(),y(ledger),x+dy(),y(ledger),pen);ledger+=2}
                            pen.style=if(n.ticks>=960)android.graphics.Paint.Style.STROKE else android.graphics.Paint.Style.FILL
                            canvas.drawOval(x-dy()*.7f,yy-dy()*.45f,x+dy()*.7f,yy+dy()*.45f,pen);pen.style=android.graphics.Paint.Style.FILL
                            if(n.ticks<1920)canvas.drawLine(x+dy()*.65f,yy,x+dy()*.65f,yy-dy()*3.5f,pen)
                            if(n.tie&&j>0){val path=android.graphics.Path();path.moveTo(x-spacing,yy+dy());path.quadTo(x-spacing/2,yy+dy()*2,x,yy+dy());pen.style=android.graphics.Paint.Style.STROKE;canvas.drawPath(path,pen);pen.style=android.graphics.Paint.Style.FILL}
                        }
                    }
                    override fun onTouchEvent(event:android.view.MotionEvent):Boolean{
                        if(event.action==android.view.MotionEvent.ACTION_UP&&current()){
                            if(!heard||pending){info.text="Сначала дослушай пример.";return true}
                            val position=bottom+kotlin.math.round((y(bottom)-event.y)/dy()).toInt()
                            if(position !in bottom-3..bottom+11)return true
                            val n=e.staffPitch(position,key)?:return true
                            val d=if(rhythm)selectedDuration else 480
                            if(!e.fits(used(),d,total,bar)){info.text="Длительность не помещается в такт.";return true}
                            if(tieNext&&actual.lastOrNull()?.pitch!=n){info.text="Лига продления соединяет одинаковые ноты.";return true}
                            actual.add(ru.keyquest.core.MethodEar.Cell(n,d,tieNext));tieNext=false;refresh();performClick()
                        }
                        return true
                    }
                    override fun performClick():Boolean{super.performClick();return true}
                    fun refresh(){invalidate();status.text="Заполнено: "+used()/480.0+" из "+total/480.0+" четвертей";ribbon.text=actual.joinToString(" | "){describe(it)};selection.text="Выбрано: "+names[selectedDuration]+if(tieNext)" · с лигой" else ""}
                }
                fun refresh(){staff.refresh()}
                fun append(n:Int?){
                    if(!current()||!heard||pending)return
                    if(!e.fits(used(),selectedDuration,total,bar)){info.text="Длительность не помещается в такт.";return}
                    if(tieNext&&(n==null||actual.lastOrNull()?.pitch!=n)){info.text="Лига продления соединяет одинаковые звуки.";return}
                    actual.add(ru.keyquest.core.MethodEar.Cell(n,selectedDuration,tieNext));tieNext=false;refresh()
                }
                button(body,"Послушать диктант",true){
                    if(!current()||pending)return@button
                    if(started>=limit){info.text="Лимит прослушиваний исчерпан.";return@button}
                    started++;pending=true;heard=false
                    info.text="Слушай до конца. "+started+"/"+limit
                    val sample=org.json.JSONObject().put("audio",org.json.JSONArray().put(org.json.JSONObject().put("id","control-written").put("events",frame.getJSONArray("events"))))
                    ensureAudio(c){if(current()&&pending)method001Audio(sample,"control-written",onError={if(current())finish(null,"Воспроизведение прервано. Вариант не оценён.")}){
                        handler.postDelayed({if(current()&&pending){pending=false;heard=true;info.text="Запиши услышанное."}},frame.optLong("tail",0L))
                    }}
                }
                if(pitch)button(body,"Ввести ноту с MIDI"){
                    if(current()&&heard&&!pending)methodHandsEnterPitch{n->
                        val natural=if(key=="G"&&n%12==6)n-1 else if(key=="F"&&n%12==10)n+1 else n
                        val pos=e.naturalPosition(natural)
                        if(pos!=null&&pos in bottom-3..bottom+11&&e.staffPitch(pos,key)==n)append(n)
                        else info.text="Нота не входит в доступные позиции этого стана."
                    }else info.text="Сначала дослушай пример."
                }
                if(pitch){add(body,method001Plain("Коснись линии или промежутка. Стан показывает высоты; длительности и паузы дополнительно указаны в твоей строке записи.",13f),3);add(body,staff,6,240)}
                if(rhythm){
                    add(body,selection,4)
                    val allowed=if(lesson.startsWith("088A"))listOf(240,480,960,1920) else listOf(120,160,240,360,480,720,960,1440,1920)
                    for(d in allowed)button(body,names.getValue(d)){if(current()&&!pending){selectedDuration=d;refresh()}}
                    if(!pitch)button(body,"Добавить звук",true){append(60)}
                    button(body,"Добавить паузу"){append(null)}
                    if(!lesson.startsWith("088A"))button(body,"Лига к следующей ноте"){if(current()&&heard&&!pending&&actual.lastOrNull()?.pitch!=null){tieNext=!tieNext;refresh()}}
                }
                add(body,status,4);add(body,ribbon,4)
                button(body,"Удалить последний знак"){if(current()&&!pending&&actual.isNotEmpty()){actual.removeAt(actual.lastIndex);tieNext=false;refresh()}}
                button(body,"Очистить запись"){if(current()&&!pending){actual.clear();tieNext=false;refresh()}}
                button(body,"Зафиксировать запись",true){
                    if(!current()||!heard||pending)return@button
                    if(!e.complete(actual,total,bar)){info.text="Заполни все такты или пропусти этот пример.";return@button}
                    answers.add(e.controlDictation(expected,actual,total,bar,pitch,rhythm));playCounts.add(started)
                    info.text="";render()
                }
                button(body,"Пропустить пример"){if(current()&&heard&&!pending){answers.add(false);playCounts.add(started);info.text="";render()}}
                refresh()
            }
            render()
        }
