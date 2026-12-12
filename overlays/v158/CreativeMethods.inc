        fun creativeWorkshop(){
            val model=ru.keyquest.core.MethodCourseLogic
            val prefs=getSharedPreferences("methodcourse_creative_v1",MODE_PRIVATE)
            val adapter=t.getString("adapter")
            fun list(key:String):List<org.json.JSONObject> = try{method001Objects(org.json.JSONArray(prefs.getString(key,"[]")?:"[]"))}catch(_:Exception){emptyList()}
            fun cells(a:org.json.JSONArray):List<ru.keyquest.core.MethodCourseLogic.ScoreCell> = List(a.length()){i->
                val v=a.getJSONArray(i)
                ru.keyquest.core.MethodCourseLogic.ScoreCell(if(v.isNull(0))null else v.getInt(0),v.getInt(1))
            }
            fun encode(a:List<ru.keyquest.core.MethodCourseLogic.ScoreCell>):org.json.JSONArray{
                val out=org.json.JSONArray()
                for(cell in a)out.put(org.json.JSONArray().put(cell.pitch?:org.json.JSONObject.NULL).put(cell.ticks))
                return out
            }
            fun append(key:String,value:org.json.JSONObject):Boolean{
                val old=list(key)
                if(old.size>=40){info.text="Достигнут предел 40 версий. Старые версии не удалены.";return false}
                return prefs.edit().putString(key,org.json.JSONArray(old+value).toString()).commit()
            }
            fun scoreEvents(a:List<ru.keyquest.core.MethodCourseLogic.ScoreCell>,bpm:Int,chords:List<String> = emptyList()):org.json.JSONArray{
                val out=org.json.JSONArray()
                fun ms(tick:Int)=kotlin.math.round(tick*60000.0/(480*bpm)).toLong()
                var cursor=0
                for(cell in a){
                    cell.pitch?.let{out.put(org.json.JSONObject().put("midi",it).put("atMs",ms(cursor)).put("durationMs",(ms(cursor+cell.ticks)-ms(cursor)-20).coerceAtLeast(1)).put("velocity",70))}
                    cursor+=cell.ticks
                }
                val voicings=mapOf("C" to listOf(48,52,55),"F" to listOf(41,45,48),"G" to listOf(43,47,50),"Am" to listOf(45,48,52))
                for((i,chord) in chords.withIndex())for(n in voicings[chord].orEmpty())out.put(org.json.JSONObject().put("midi",n).put("atMs",ms(i*1920)).put("durationMs",ms(1920)-30).put("velocity",45))
                return out
            }
            fun latest(source:String)=list("scores").lastOrNull{it.optString("task")==source}
            fun preview(events:org.json.JSONArray){
                if(events.length()==0){info.text="Нет звуков для воспроизведения.";return}
                stopLab();audioEvents(events){info.text="Прослушивание закончено."}
            }
            fun takeEvents(a:org.json.JSONArray):org.json.JSONArray{
                val out=org.json.JSONArray()
                for(i in 0 until a.length()){
                    val n=a.getJSONObject(i)
                    out.put(org.json.JSONObject().put("midi",n.getInt("pitch")).put("atMs",n.getLong("on")).put("durationMs",n.getLong("off")-n.getLong("on")).put("velocity",n.getInt("velocity")))
                }
                return out
            }
            if(adapter=="creative_editor"){
                val bars=p.getInt("bars");val rule=p.getString("rule")
                val allowed=method001Ints(p.getJSONArray("notes"));val durations=method001Ints(p.getJSONArray("durations"))
                val values=mutableListOf<ru.keyquest.core.MethodCourseLogic.ScoreCell>()
                val original=latest(p.optString("source"))?.let{cells(it.getJSONArray("cells"))}?:p.optJSONArray("fallback")?.let{cells(it)}?:emptyList()
                val chords=p.optJSONArray("chords")?.let{a->List(a.length()){a.getString(it)}.toMutableList()}?:mutableListOf()
                if(rule=="variation"||rule=="aba"||rule=="harmony"&&original.sumOf{it.ticks}==bars*1920)values.addAll(original)
                val names=mapOf(240 to "Восьмая",480 to "Четверть",960 to "Половинная",1440 to "Половинная с точкой",1920 to "Целая")
                var duration=480
                var bpm=60
                val name=android.widget.EditText(this)
                name.setTextColor(0xffe6eaf2.toInt());name.setSingleLine(true);name.filters=arrayOf(android.text.InputFilter.LengthFilter(80));name.setText("Моя мелодия")
                fun render(){
                    body.removeAllViews()
                    (name.parent as? android.view.ViewGroup)?.removeView(name)
                    add(body,method001Plain("Мастерская · "+bars+" такт(а/ов) 4/4",20f),4)
                    add(body,method001Plain(when(rule){"motif"->"Сочини один такт из 3–4 звуков. Можно вставлять паузы.";"black"->"Сочини один такт из 3–5 звуков на чёрных клавишах.";"variation"->"Измени только ритм или одну внутреннюю высоту.";"aba"->"Первые два такта — A. Добавь два отличающихся такта B, затем скопируй A.";"period"->"Сочини четыре такта: попробуй сходное начало и разные окончания.";"harmony"->"Сочини мелодию и выбери один аккорд для каждого такта.";else->"Собери четырёхтактовый учебный проект."},15f),4)
                    add(body,name,4)
                    val used=values.sumOf{it.ticks}
                    add(body,method001Plain("Заполнено "+used/480.0+" / "+bars*4+" долей · темп "+bpm,14f),4)
                    var tick=0
                    for((i,cell) in values.withIndex()){
                        if(tick%1920==0)add(body,method001Plain("Такт "+(tick/1920+1),14f),4)
                        val label=(cell.pitch?.let{methodCourseName(it)}?:"Пауза")+" · "+names[cell.ticks]
                        add(body,method001Plain((i+1).toString()+". "+label,14f),2)
                        tick+=cell.ticks
                    }
                    if(rule=="variation")button(body,"Вернуть исходный мотив"){values.clear();values.addAll(original);render()}
                    if(rule=="aba"&&used==7680)button(body,"Повторить A в конце",true){
                        val a=mutableListOf<ru.keyquest.core.MethodCourseLogic.ScoreCell>();var sum=0
                        for(cell in values){if(sum>=3840)break;a.add(cell);sum+=cell.ticks}
                        if(sum==3840){values.addAll(a);render()}
                    }
                    if(chords.isNotEmpty()){
                        add(body,method001Plain("Аккорды для прослушивания",14f),4)
                        for(i in chords.indices)button(body,"Такт "+(i+1)+": "+chords[i]){
                            val opts=listOf("C","F","G","Am");chords[i]=opts[(opts.indexOf(chords[i])+1)%opts.size];render()
                        }
                    }
                    add(body,method001Plain("Длительность: "+names[duration],15f),4)
                    for(d in durations)button(body,names[d]?:d.toString()){duration=d;render()}
                    fun insert(n:Int?){
                        val now=values.sumOf{it.ticks}
                        if(now>=bars*1920||duration>1920-now%1920){info.text="Длительность не помещается в текущий такт.";return}
                        values.add(ru.keyquest.core.MethodCourseLogic.ScoreCell(n,duration));render()
                    }
                    for(n in allowed)button(body,methodCourseName(n)+" · MIDI "+n){insert(n)}
                    button(body,"Добавить паузу"){insert(null)}
                    button(body,"Ввести ноту с MIDI"){receive(1){a->val n=a.singleOrNull();if(n!=null&&n in allowed)insert(n)else info.text="Выбери звук из разрешённого набора."}}
                    button(body,"Удалить последний знак"){if(values.isNotEmpty()){values.removeAt(values.lastIndex);render()}}
                    button(body,"Очистить"){values.clear();render()}
                    button(body,"Темп −5"){bpm=(bpm-5).coerceAtLeast(40);render()}
                    button(body,"Темп +5"){bpm=(bpm+5).coerceAtMost(90);render()}
                    button(body,"Послушать мелодию"){preview(scoreEvents(values,bpm))}
                    if(chords.isNotEmpty()&&used==bars*1920)button(body,"Послушать с фоном"){preview(scoreEvents(values,bpm,chords))}
                    if(rule=="variation")button(body,"Послушать исходник"){preview(scoreEvents(original,bpm))}
                    button(body,"Сохранить новую версию",true){
                        val ok=model.validScore(values,bars,allowed,durations,p.getInt("minA"),p.getInt("maxA"))&&(rule!="variation"||model.validVariation(original,values))&&(rule!="aba"||model.validAba(values))
                        if(!ok){info.text="Проверь заполнение тактов, число атак и условия упражнения.";return@button}
                        val title=name.text.toString().trim()
                        if(title.isEmpty()){info.text="Дай мелодии название.";return@button}
                        val saved=org.json.JSONObject().put("version",java.util.UUID.randomUUID().toString()).put("task",id).put("title",title).put("bpm",bpm).put("bars",bars).put("cells",encode(values)).put("chords",org.json.JSONArray(chords))
                        if(append("scores",saved))finish("creative_saved","Новая версия сохранена. Исходные мелодии не изменены.")
                    }
                }
                render()
            }else if(adapter=="creative_play"){
                val saved=latest(p.getString("source"))
                if(saved==null){add(body,method001Plain("Сначала сохрани собственную мелодию в задании "+p.getString("source")+"."),4);return}
                val a=List(p.optInt("repeat",1)){cells(saved.getJSONArray("cells"))}.flatten()
                add(body,method001Plain("Твоя мелодия: "+saved.getString("title"),18f),4)
                button(body,"Начать репетицию",true){
                    val notes=org.json.JSONArray();var tick=0
                    for(cell in a){cell.pitch?.let{notes.put(org.json.JSONObject().put("pitch",it).put("at",tick).put("duration",cell.ticks))};tick+=cell.ticks}
                    if(notes.length()==0){info.text="Нет нот.";return@button}
                    p=org.json.JSONObject().put("bpm",saved.getInt("bpm")).put("frames",org.json.JSONArray().put(org.json.JSONObject().put("notes",notes).put("totalTicks",tick).put("pulseTicks",480)))
                    timedDrill()
                }
            }else if(adapter=="creative_record"){
                val group=p.getString("group")
                val choices=listOf<org.json.JSONObject?>(null)+list("scores")
                var selected=choices.lastIndex;var metricsOnly=false;var bpm=p.optInt("bpm",55).coerceIn(40,90)
                var active=false;var start=0L;var channel:Int?=null;var invalid=false
                val held=mutableMapOf<Int,Pair<Long,Int>>()
                val notes=mutableListOf<org.json.JSONObject>()
                var draft:org.json.JSONObject?=null
                fun render(){
                    body.removeAllViews()
                    add(body,method001Plain("Запись исполнения · только MIDI",20f),4)
                    add(body,method001Plain("Играй без педали и автоаккомпанемента. Записываются нажатия, отпускания и velocity; максимум 120 секунд. Это не микрофон.",14f),4)
                    if(active){
                        button(body,"Остановить запись",true){
                            if(!active)return@button
                            active=false;stopLab()
                            val duration=(System.nanoTime()/1_000_000L-start).coerceAtLeast(0)
                            if(invalid||held.isNotEmpty()||notes.isEmpty()){held.clear();notes.clear();info.text="Попытка неполная или без нот. Не сохранена.";render();return@button}
                            val chosen=choices[selected]
                            val result=org.json.JSONObject().put("take",java.util.UUID.randomUUID().toString()).put("group",group).put("version",chosen?.optString("version")?:"free").put("title",chosen?.optString("title")?:"Свободное исполнение").put("bpm",bpm).put("durationMs",duration).put("attacks",notes.size).put("distinct",notes.map{it.getInt("pitch")}.distinct().size).put("metricsOnly",metricsOnly)
                            if(!metricsOnly)result.put("notes",org.json.JSONArray(notes.sortedBy{it.getLong("on")}))
                            draft=result;notes.clear();render()
                        }
                        return
                    }
                    val result=draft
                    if(result!=null){
                        add(body,method001Plain("Записано: "+result.getInt("attacks")+" атак · "+result.getLong("durationMs")/1000.0+" сек · разных высот "+result.getInt("distinct"),16f),4)
                        if(!result.getBoolean("metricsOnly"))button(body,"Прослушать MIDI-дубль"){preview(takeEvents(result.getJSONArray("notes")))}
                        else add(body,method001Plain("Ноты и времена не сохраняются.",14f),4)
                        button(body,"Сохранить отдельный дубль",true){if(append("takes",result))finish("creative_recorded","Дубль сохранён отдельно. Точность относительно партитуры пока не оценивалась.")}
                        button(body,"Отменить этот дубль"){draft=null;render()}
                        return
                    }
                    button(body,"Версия: "+(choices[selected]?.optString("title")?:"Свободное исполнение")){selected=(selected+1)%choices.size;render()}
                    button(body,if(metricsOnly)"Режим: только числовые показатели" else "Режим: сохранить MIDI-события"){metricsOnly=!metricsOnly;render()}
                    button(body,"Темп-метка: "+bpm+" BPM"){bpm=if(bpm>=90)40 else bpm+5;render()}
                    add(body,method001Plain("Темп сохраняется как выбранная метка, без метронома.",13f),4)
                    button(body,"Начать запись",true){
                        if(!live()||!midi.ready){info.text="Подключи синтезатор по MIDI.";return@button}
                        stopLab();held.clear();notes.clear();invalid=false;channel=null
                        start=System.nanoTime()/1_000_000L;active=true;render()
                        val handler=android.os.Handler(android.os.Looper.getMainLooper())
                        fun off(n:Int,ch:Int,now:Long){
                            val v=held.remove(n)
                            if(v==null||ch!=channel||now<=v.first){invalid=true;return}
                            notes.add(org.json.JSONObject().put("pitch",n).put("on",v.first).put("off",now).put("velocity",v.second))
                        }
                        fun monitor(){
                            if(!live()||!active){held.clear();return}
                            if(!midi.ready||!hasWindowFocus()||System.nanoTime()/1_000_000L-start>120000L||invalid||notes.size>=512){
                                active=false;held.clear();notes.clear();stopLab();info.text="Запись прервана. Неполная попытка не сохранена.";render();return
                            }
                            handler.postDelayed({monitor()},100)
                        }
                        pilotInput={event->
                            if(live()&&active&&!invalid){
                                val now=System.nanoTime()/1_000_000L-start
                                when(event){
                                    is MidiEvent.NoteOn->{
                                        if(event.velocity==0)off(event.note,event.channel,now)
                                        else if(event.note !in 0..127||event.velocity !in 1..127||channel!=null&&channel!=event.channel||held.containsKey(event.note))invalid=true
                                        else{channel=event.channel;held[event.note]=now to event.velocity}
                                    }
                                    is MidiEvent.NoteOff->off(event.note,event.channel,now)
                                    is MidiEvent.Control->if(event.number in listOf(64,120,121,123))invalid=true
                                }
                            }
                        }
                        monitor()
                    }
                }
                render()
            }else if(adapter=="creative_compare"){
                val takes=list("takes").filter{it.optString("group")==p.getString("group")&&it.optString("version")!="free"}
                val pair=takes.groupBy{it.getString("version")}.values.filter{it.size>=2}.maxByOrNull{takes.indexOf(it.last())}?.takeLast(2)
                if(pair==null){add(body,method001Plain("Сохрани два дубля одной и той же версии мелодии.",16f),4);return}
                add(body,method001Plain("Сравнение двух последних дублей одной версии",18f),4)
                for((i,a) in pair.withIndex()){
                    add(body,method001Plain("Дубль "+(i+1)+" · "+a.getInt("attacks")+" атак · "+a.getLong("durationMs")/1000.0+" сек · темп-метка "+a.getInt("bpm"),15f),4)
                    if(!a.getBoolean("metricsOnly"))button(body,"Послушать дубль "+(i+1)){preview(takeEvents(a.getJSONArray("notes")))}
                }
                add(body,method001Plain("Это сравнение количества атак и продолжительности, не точности нот. Разные метки темпа не дают оснований сравнивать качество ритма.",13f),4)
                button(body,"Сравнение завершено",true){finish("creative_compared","Дубли сохранены без изменений.")}
            }else if(adapter=="creative_quantize"){
                val raw=p.getJSONArray("raw")
                fun events(grid:Boolean):org.json.JSONArray{
                    val out=org.json.JSONArray()
                    for(i in 0 until raw.length()){
                        val row=raw.getJSONArray(i)
                        fun q(ms:Long)=if(grid)kotlin.math.round(ms/1000.0).toLong()*1000 else ms
                        val on=q(row.getLong(1));val off=q(row.getLong(2))
                        out.put(org.json.JSONObject().put("midi",row.getInt(0)).put("atMs",on).put("durationMs",(off-on).coerceAtLeast(1)).put("velocity",70))
                    }
                    return out
                }
                add(body,method001Plain("Учебный пример: исходные времена и сетка четвертей при 60 BPM.",16f),4)
                for(i in 0 until raw.length()){
                    val row=raw.getJSONArray(i)
                    add(body,method001Plain(methodCourseName(row.getInt(0))+": "+row.getLong(1)+"–"+row.getLong(2)+" мс → "+events(true).getJSONObject(i).getLong("atMs")+" мс",14f),4)
                }
                button(body,"Послушать исходник"){preview(events(false))}
                button(body,"Послушать предложенную версию"){preview(events(true))}
                button(body,"Сохранить пример как отдельную версию"){
                    val a=listOf(ru.keyquest.core.MethodCourseLogic.ScoreCell(60,480),ru.keyquest.core.MethodCourseLogic.ScoreCell(62,480),ru.keyquest.core.MethodCourseLogic.ScoreCell(64,960))
                    val saved=org.json.JSONObject().put("version",java.util.UUID.randomUUID().toString()).put("task",id).put("title","Учебный пример квантования").put("bpm",60).put("bars",1).put("cells",encode(a)).put("chords",org.json.JSONArray())
                    if(append("scores",saved))finish("creative_saved","Пример сохранён отдельно, исходник неизменен.")
                }
            }else{
                val scores=list("scores")
                add(body,method001Plain("Мои сохранённые работы",20f),4)
                if(scores.isEmpty())add(body,method001Plain("Сначала создай мелодию в мастерской.",14f),4)
                for(a in scores.reversed()){
                    add(body,method001Plain(a.getString("title")+" · "+a.getInt("bars")+" такт(а/ов)",16f),4)
                    button(body,"Послушать"){preview(scoreEvents(cells(a.getJSONArray("cells")),a.getInt("bpm")))}
                    button(body,"Выбрать для портфолио"){
                        if(prefs.edit().putString("portfolio",a.getString("version")).commit())finish("creative_saved","Работа выбрана. Концертное исполнение отдельно.")
                    }
                }
            }
        }
