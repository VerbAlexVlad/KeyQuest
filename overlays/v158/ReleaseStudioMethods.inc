        fun studio(){
            val phase=w.getString("phase")
            val creative=getSharedPreferences("methodcourse_creative_v1",MODE_PRIVATE)
            fun list(store:android.content.SharedPreferences,key:String):List<org.json.JSONObject> =
                try{method001Objects(org.json.JSONArray(store.getString(key,"[]")?:"[]"))}catch(_:Exception){emptyList()}
            fun append(store:android.content.SharedPreferences,key:String,item:org.json.JSONObject):Boolean{
                val all=list(store,key)
                if(all.size>=60){info.text="Предел сохранённых версий. Исходные данные не удалены.";return false}
                return store.edit().putString(key,org.json.JSONArray(all+item).toString()).commit()
            }
            fun preview(events:org.json.JSONArray,onDone:()->Unit={}){
                if(events.length()==0){info.text="Нет нот.";return}
                val sample=org.json.JSONObject().put("audio",org.json.JSONArray().put(org.json.JSONObject().put("id","studio").put("events",events)))
                ensureAudio(c){if(live())workshopAudio(sample,"studio",onError={if(live())info.text="Не удалось проиграть."}){if(live()){info.text="Прослушано.";onDone()}}}
            }
            fun ev(n:Int,at:Long,d:Long,v:Int=70)=org.json.JSONObject().put("midi",n).put("atMs",at).put("durationMs",d.coerceAtLeast(1)).put("velocity",v)
            fun input(hint:String,value:String=""):android.widget.EditText{
                val e=android.widget.EditText(this)
                e.setTextColor(0xffe6eaf2.toInt());e.setHintTextColor(0xffaeb9ca.toInt());e.hint=hint;e.setText(value);e.minLines=2
                return e
            }
            fun record(){
                val limit=w.getInt("takes");val bpm=w.getInt("bpm");val pulse=60000L/bpm;val total=w.getInt("bars")*4*pulse
                val handler=android.os.Handler(android.os.Looper.getMainLooper())
                val savedIds=mutableListOf<String>()
                var pending=false;var active=false;var draft:org.json.JSONObject?=null;var heard=false;var request=0
                fun render(){
                    if(!live())return
                    body.removeAllViews()
                    add(body,method001Plain("Дубль "+(savedIds.size+1)+"/"+limit+" · 4 такта · "+bpm+" BPM",20f),4)
                    add(body,method001Plain("Записываются высоты, моменты нажатия и отпускания, velocity. Без педали. Это MIDI, а не микрофон.",14f),4)
                    val value=draft
                    if(value!=null){
                        add(body,method001Plain("Записано атак: "+value.getJSONArray("notes").length(),16f),4)
                        if(!pending)button(body,"Прослушать дубль",true){
                            pending=true;heard=false
                            val es=org.json.JSONArray()
                            for(n in method001Objects(value.getJSONArray("notes")))es.put(ev(n.getInt("pitch"),n.getLong("on"),n.getLong("off")-n.getLong("on"),n.getInt("velocity")))
                            val sample=org.json.JSONObject().put("audio",org.json.JSONArray().put(org.json.JSONObject().put("id","take").put("events",es)))
                            ensureAudio(c){if(live()&&pending)workshopAudio(sample,"take",onError={pending=false;info.text="Не удалось проиграть.";render()}){pending=false;heard=true;render()}}
                        }
                        button(body,"Сохранить отдельный дубль"){
                            if(pending||!heard){info.text="Сначала дослушай дубль.";return@button}
                            if(!append(creative,"takes",value)){info.text="Не удалось сохранить дубль.";return@button}
                            savedIds.add(value.getString("take"));draft=null
                            if(savedIds.size>=limit)finish("Сохранено и прослушано дублей: "+savedIds.size+". Исходные MIDI-события сохранены отдельно.")else render()
                        }
                        button(body,"Отменить дубль"){if(!pending){draft=null;heard=false;render()}}
                        return
                    }
                    val frame=w.optJSONObject("frame")
                    if(frame!=null)for(s in method001Objects(frame.getJSONArray("staves"))){s.put("meter",frame.getJSONArray("meter"));showStaff(s)}
                    val status=method001Plain("Приготовься",18f);add(body,status,4)
                    button(body,"Начать запись с отсчётом",true){
                        if(active||pending||!live())return@button
                        if(!midi.ready){info.text="Подключи синтезатор по USB-MIDI.";return@button}
                        pending=true;val tokenRequest=++request
                        ensureAudio(c){
                            if(!live()||!pending||request!=tokenRequest)return@ensureAudio
                            pending=false
                            if(!midi.ready||!hasWindowFocus()){info.text="Нет MIDI-связи.";return@ensureAudio}
                            stopLab();active=true;val token=labToken
                            val cap=ru.keyquest.core.MethodTiming.Capture()
                            val velocities=mutableMapOf<Pair<Int,Long>,Int>()
                            val origin=System.nanoTime()/1_000_000L+250+4*pulse
                            fun fail(message:String){if(live()&&active){active=false;cap.abort();stopLab();info.text=message;render()}}
                            for(i in -4 until 16){
                                val atMs=origin+i*pulse
                                at(atMs*1_000_000L,token){if(live()&&active){val s=audio.note(84,if(i%4==0)60 else 42);if(s==0)fail("Отсчёт не воспроизведён.")else at((atMs+65)*1_000_000L,token){audio.stop(s)}}}
                            }
                            pilotInput={event->
                                if(live()&&active&&midi.ready&&hasWindowFocus()){
                                    val now=System.nanoTime()/1_000_000L-origin
                                    when(event){
                                        is MidiEvent.NoteOn->{cap.on(event.note,event.channel,event.velocity,now);if(event.velocity>0)velocities[event.note to now]=event.velocity}
                                        is MidiEvent.NoteOff->cap.off(event.note,event.channel,now)
                                        is MidiEvent.Control->cap.control(event.number)
                                    }
                                    if(cap.invalid)fail("Неполные или недопустимые MIDI-события.")
                                }
                            }
                            fun monitor(){
                                if(!live()||!active)return
                                if(!midi.ready||!hasWindowFocus()){fail("Связь или окно потеряны. Дубль не сохранён.");return}
                                val elapsed=System.nanoTime()/1_000_000L-origin
                                if(elapsed>=total+150){
                                    val ns=cap.snapshot()
                                    if(!cap.complete||ns.isEmpty()||ns.any{it.on<0||it.off>total+150}){fail("Дубль пустой, сыгран до отсчёта или не завершён вовремя.");return}
                                    active=false;stopLab();heard=false
                                    val raw=org.json.JSONArray(ns.map{n->org.json.JSONObject().put("pitch",n.pitch).put("on",n.on).put("off",n.off).put("velocity",velocities[n.pitch to n.on]?:70)})
                                    draft=org.json.JSONObject().put("take",java.util.UUID.randomUUID().toString()).put("group",if(id=="030.06-T01")"ensemble" else "workshop").put("version",frame?.optString("ref")?:"free").put("title","Учебный дубль").put("bpm",bpm).put("durationMs",total).put("attacks",ns.size).put("distinct",ns.map{it.pitch}.distinct().size).put("metricsOnly",false).put("notes",raw)
                                    render();return
                                }
                                status.text=if(elapsed<0)"Отсчёт: "+((-elapsed+pulse-1)/pulse) else if(elapsed<total)"Такт "+(elapsed/pulse/4+1)+" · доля "+(elapsed/pulse%4+1) else "Отпусти клавиши"
                                handler.postDelayed({monitor()},30)
                            };monitor()
                        }
                    }
                    button(body,"Отменить попытку"){if(active||pending){active=false;pending=false;request++;stopLab();render()}}
                    if(id=="030.06-T01")button(body,"Пропустить необязательную запись"){if(!active&&!pending)finish("Необязательная запись пропущена; результат исполнения не оценён.")}
                };render()
            }
            fun motif(){
                val values=mutableListOf<ru.keyquest.core.MethodCourseLogic.ScoreCell>()
                val scale=listOf(60,62,64,65,67,69,71,72)
                val names=mapOf(240 to "Восьмая",480 to "Четверть",960 to "Половинная")
                var d=480;var answer=false;var first:List<ru.keyquest.core.MethodCourseLogic.ScoreCell>?=null
                fun render(){
                    body.removeAllViews()
                    add(body,method001Plain(if(answer)"Перенеси каждую ноту на одну белую ступень вверх. Сохрани длительности и паузы." else "Сочини один такт 4/4 из ровно трёх нот, при желании добавь паузу.",18f),4)
                    first?.let{add(body,method001Plain("Исходник: "+it.joinToString(" | "){n->(n.pitch?.let{p0->noteName(p0)}?:"Пауза")+" "+names[n.ticks]},15f),4)}
                    val used=values.sumOf{it.ticks}
                    add(body,method001Plain("Заполнено "+used/480.0+"/4 · "+values.joinToString(" | "){n->(n.pitch?.let{p0->noteName(p0)}?:"Пауза")+" "+names[n.ticks]},16f),4)
                    for((ticks,name) in names)button(body,name+(if(ticks==d)" ✓" else "")){d=ticks;render()}
                    fun insert(n:Int?){if(used+d<=1920){values.add(ru.keyquest.core.MethodCourseLogic.ScoreCell(n,d));render()}else info.text="Не помещается в такт."}
                    for(n in if(answer)scale else scale.dropLast(1))button(body,noteName(n)){insert(n)}
                    button(body,"Пауза"){insert(null)}
                    button(body,"Удалить последний"){if(values.isNotEmpty()){values.removeAt(values.lastIndex);render()}}
                    button(body,"Послушать"){val es=org.json.JSONArray();var tick=0L;for(n in values){n.pitch?.let{es.put(ev(it,tick,n.ticks*1000L/480-20))};tick+=n.ticks*1000L/480};preview(es)}
                    button(body,"Зафиксировать",true){
                        if(!logic.validScore(values,1,scale,names.keys.toList(),3,3)){info.text="Нужен полный такт и ровно три атаки.";return@button}
                        if(!answer){first=values.toList();values.clear();answer=true;render();return@button}
                        val a=first?:return@button
                        val expected=a.map{n->n.copy(pitch=n.pitch?.let{scale[scale.indexOf(it)+1]})}
                        if(values!=expected){info.text="Проверь каждую ступень, длительность и паузы.";return@button}
                        fun encode(v:List<ru.keyquest.core.MethodCourseLogic.ScoreCell>)=org.json.JSONArray(v.map{n->org.json.JSONArray().put(n.pitch?:org.json.JSONObject.NULL).put(n.ticks)})
                        val obj=org.json.JSONObject().put("version",java.util.UUID.randomUUID().toString()).put("task",id).put("title","Мой мотив и перенос").put("bpm",60).put("bars",1).put("cells",encode(a)).put("transposed",encode(values)).put("chords",org.json.JSONArray())
                        if(append(creative,"scores",obj))finish("Мотив и точный перенос сохранены.")
                    }
                };render()
            }
            fun chordMaps(){
                val saved=list(creative,"scores").lastOrNull{it.optString("task")=="108A.3-T01"}
                if(saved==null){add(body,method001Plain("Сначала сохрани две карты аккордов в предыдущем задании.",17f),4);return}
                val a=saved.optJSONArray("chords");val b=saved.optJSONArray("alternateChords")
                if(a==null||b==null||a.length()!=4||b.length()!=4){info.text="В сохранённой работе нет двух полных карт.";return}
                val sets=mapOf("C" to listOf(60,64,67),"F" to listOf(60,65,69),"G" to listOf(59,62,67),"Am" to listOf(60,64,69))
                val cs=mutableListOf<org.json.JSONObject>()
                for((i,arr) in listOf(a,b).withIndex())for(j in 0 until arr.length()){
                    val symbol=arr.getString(j);val ns=sets[symbol]?:return
                    cs.add(org.json.JSONObject().put("notes",org.json.JSONArray(ns)).put("chord",true).put("classes",true).put("prompt","Карта "+(if(i==0)"A" else "B")+" · такт "+(j+1)+": сыграй "+symbol+" и полностью отпусти."))
                }
                w.put("ordered",true).put("minimum",cs.size).put("required",org.json.JSONArray())
                cards(cs)
            }
            fun quantize(){
                val raw=org.json.JSONArray().put(org.json.JSONArray(listOf(60,0,960))).put(org.json.JSONArray(listOf(62,1040,1940))).put(org.json.JSONArray(listOf(64,1990,3990)))
                val proposed=org.json.JSONArray()
                val originalEvents=org.json.JSONArray();val newEvents=org.json.JSONArray()
                for(i in 0 until raw.length()){
                    val n=raw.getJSONArray(i);val a=n.getLong(1);val b=n.getLong(2)
                    val q1=kotlin.math.round(a/1000.0).toLong()*1000;val q2=kotlin.math.round(b/1000.0).toLong()*1000
                    proposed.put(org.json.JSONArray().put(n.getInt(0)).put(q1).put(q2))
                    originalEvents.put(ev(n.getInt(0),a,b-a));newEvents.put(ev(n.getInt(0),q1,q2-q1))
                    add(body,method001Plain(noteName(n.getInt(0))+": "+a+"–"+b+" мс → "+q1+"–"+q2+" мс",15f),4)
                }
                var heardA=false;var heardB=false
                button(body,"Послушать оригинал"){heardA=false;preview(originalEvents){heardA=true}}
                button(body,"Послушать правку"){heardB=false;preview(newEvents){heardB=true}}
                button(body,"Принять как отдельную версию",true){
                    if(!heardA||!heardB){info.text="Сначала дослушай оба варианта.";return@button}
                    val item=org.json.JSONObject().put("version",java.util.UUID.randomUUID().toString()).put("task",id).put("raw",raw).put("quantized",proposed).put("gridMs",1000)
                    if(append(creative,"quantized_versions",item))finish("Отдельная версия сохранена, исходные времена не изменены.")
                }
                button(body,"Отменить правку"){stopLab();finish("Правка отменена, исходные времена не изменены.")}
            }
            fun projectChoice(){
                val old=prefs.getString("creative_project_choice",null)
                if(old!=null)add(body,method001Plain("Текущий выбор: "+old,15f),4)
                for((kind,title) in listOf("A" to "Разговор: четыре такта, вопрос и ответ","B" to "Форма ABA: шесть тактов","C" to "Блюз: двенадцать тактов импровизации")){
                    button(body,title,true){
                        if(prefs.edit().putString("creative_project_choice",kind).commit())finish("Выбрана форма "+kind+". Ранее сохранённые версии не удалены.")else info.text="Не удалось сохранить."
                    }
                }
            }
            fun projectControl(){
                val chosen=prefs.getString("creative_project_choice",null)
                if(chosen==null){add(body,method001Plain("Выбери форму на первом экране проекта.",17f),4);button(body,"Выбрать проект"){methodCourseOpenTraining("110","110.1-T01")};return}
                if(chosen=="C"){
                    val symbols=listOf("C","C","C","C","F","F","C","C","G","F","C","C")
                    val chords=mapOf("C" to listOf(48,52,55),"F" to listOf(41,45,48),"G" to listOf(43,47,50))
                    val bg=org.json.JSONArray()
                    for((i,s) in symbols.withIndex())for(n in chords.getValue(s))bg.put(org.json.JSONObject().put("pitch",n).put("at",i*1920).put("duration",1860))
                    val f=org.json.JSONObject().put("instruction","Блюз: 12 тактов. Сыграй не меньше восьми атак, используй три разные высоты и хотя бы четвертную паузу. Не нажимай педаль.").put("allowed",org.json.JSONArray(listOf(60,63,65,66,67,70,72))).put("final",org.json.JSONArray()).put("beats",48).put("bpm",55).put("minAttacks",8).put("minDistinct",3).put("restBeats",1).put("background",bg)
                    freeMidi(listOf(f),"creative_project_C_take");return
                }
                val bars=if(chosen=="B")6 else 4
                val values=mutableListOf<ru.keyquest.core.MethodCourseLogic.ScoreCell>()
                val names=mapOf(240 to "Восьмая",480 to "Четверть",960 to "Половинная",1440 to "Половинная с точкой",1920 to "Целая")
                var key="C";var meter=4;var d=480
                val old=list(creative,"scores").lastOrNull{it.optString("projectForm")==chosen&&it.optInt("bars")==bars}
                if(old!=null){key=old.optString("key","C");meter=old.optInt("meterTop",4)
                    for(i in 0 until old.getJSONArray("cells").length()){val n=old.getJSONArray("cells").getJSONArray(i);values.add(ru.keyquest.core.MethodCourseLogic.ScoreCell(if(n.isNull(0))null else n.getInt(0),n.getInt(1)))}
                }
                fun allowed()=when(key){"Am"->listOf(57,59,60,62,64,65,67,69);"G"->listOf(55,57,59,60,62,64,66,67);"F"->listOf(53,55,57,58,60,62,64,65);else->listOf(60,62,64,65,67,69,71,72)}
                fun render(){
                    body.removeAllViews();val bt=meter*480;val used=values.sumOf{it.ticks}
                    add(body,method001Plain("Проект "+chosen+" · "+bars+" тактов · "+meter+"/4 · "+key,20f),4)
                    add(body,method001Plain(if(chosen=="A")"Создай два такта вопроса и два ответа. Последний звук — тоника в конце четвёртого такта." else "Два такта A, два отличающихся B и точный повтор A.",16f),4)
                    if(values.isEmpty()){
                        for(k in if(chosen=="A")listOf("C","Am")else listOf("C","Am","G","F"))button(body,"Тональность "+k){key=k;render()}
                        if(chosen=="B")button(body,"Размер "+meter+"/4"){meter=if(meter==4)3 else 4;render()}
                    }
                    add(body,method001Plain("Заполнено: "+used/480.0+" / "+bars*meter+" долей",14f),4)
                    var tick=0
                    for(n in values){if(tick%bt==0)add(body,method001Plain("Такт "+(tick/bt+1),14f),3);add(body,method001Plain((n.pitch?.let{noteName(it)}?:"Пауза")+" · "+names[n.ticks],14f),1);tick+=n.ticks}
                    if(chosen=="B"&&used==4*bt)button(body,"Повторить A"){var sum=0;val a=values.takeWhile{if(sum<2*bt){sum+=it.ticks;true}else false};if(sum==2*bt){values.addAll(a);render()}}
                    for((dt,label) in names.filterKeys{it<=bt})button(body,label+(if(d==dt)" ✓" else "")){d=dt;render()}
                    fun insert(n:Int?){if(used+d<=bars*bt&&d<=bt-used%bt){values.add(ru.keyquest.core.MethodCourseLogic.ScoreCell(n,d));render()}else info.text="Не помещается в текущий такт."}
                    for(n in allowed())button(body,noteName(n)){insert(n)}
                    button(body,"Пауза"){insert(null)}
                    button(body,"Удалить последний"){if(values.isNotEmpty()){values.removeAt(values.lastIndex);render()}}
                    button(body,"Очистить черновик"){values.clear();render()}
                    button(body,"Послушать"){val es=org.json.JSONArray();var t0=0L;for(n in values){n.pitch?.let{es.put(ev(it,t0,n.ticks*1000L/480-20))};t0+=n.ticks*1000L/480};preview(es)}
                    button(body,"Проверить и сохранить",true){
                        if(used!=bars*bt||values.any{it.pitch!=null&&it.pitch !in allowed()}){info.text="Заполни все такты.";return@button}
                        val sections=List(bars/2){mutableListOf<ru.keyquest.core.MethodCourseLogic.ScoreCell>()};var t0=0
                        for(n in values){if(n.ticks>bt-t0%bt){info.text="Нота пересекает границу такта.";return@button};sections[t0/(2*bt)].add(n);t0+=n.ticks}
                        val final=values.lastOrNull()?.pitch
                        val tonic=allowed().first()%12
                        val ok=sections.all{a->a.any{it.pitch!=null}}&&(if(chosen=="A") final!=null&&final%12==tonic else sections[0]==sections[2]&&sections[0]!=sections[1])
                        if(!ok){info.text="Проверь окончание или структуру ABA.";return@button}
                        val encoded=org.json.JSONArray(values.map{n->org.json.JSONArray().put(n.pitch?:org.json.JSONObject.NULL).put(n.ticks)})
                        val obj=org.json.JSONObject().put("version",java.util.UUID.randomUUID().toString()).put("task",id).put("title","Мой проект "+chosen).put("bars",bars).put("bpm",60).put("cells",encoded).put("key",key).put("meterTop",meter).put("projectForm",chosen).put("chords",org.json.JSONArray())
                        if(append(creative,"scores",obj))finish("Технические условия формы "+chosen+" соблюдены. Работа сохранена отдельной версией. MIDI-исполнение и выразительность оцениваются отдельно.")
                    }
                };render()
            }
            fun workMap(){
                val versions=method001Objects(w.getJSONArray("versions"))
                val v=versions.firstOrNull{it.getString("id")==prefs.getString("project_selected",null)}
                if(v==null){add(body,method001Plain("Сначала выбери концертную редакцию.",16f),4);button(body,"Выбрать редакцию"){methodCourseOpenTraining("111","111.2-T01")};return}
                val f=v.getJSONObject("frame");val bars=f.getInt("totalTicks")/f.getInt("barTicks")
                add(body,method001Plain(v.getString("title")+" · "+v.getString("scoreVersion")+" · "+bars+" тактов",19f),4)
                val tempo=prefs.getInt("project_tempo_"+v.getString("id"),v.getInt("bpm"))
                add(body,method001Plain("Рабочий темп: "+tempo+" BPM",15f),4)
                val fields=(1..2).map{j->val a=input("Участок "+j+": номера тактов (например 2-3)");val b=input("Что конкретно отработать?");add(body,a,4);add(body,b,4);a to b}
                button(body,"Сохранить карту",true){
                    val ranges=fields.map{(a,_)->a.text.toString().trim().split(Regex("[\\s–-]+")).mapNotNull{it.toIntOrNull()}}
                    if(ranges.any{r->r.isEmpty()||r.size>2||r.any{it !in 1..bars}||r.first()>r.last()}||ranges.map{it.first() to it.last()}.distinct().size!=2||fields.any{it.second.text.isBlank()}){info.text="Укажи два разных участка в пределах пьесы и конкретное действие для каждого.";return@button}
                    val map=org.json.JSONArray(fields.mapIndexed{j,(_,b)->org.json.JSONObject().put("from",ranges[j].first()).put("to",ranges[j].last()).put("action",b.text.toString().trim())})
                    if(prefs.edit().putString("work_map_"+v.getString("id"),map.toString()).commit())finish("Паспорт и два рабочих участка сохранены.")else info.text="Не удалось сохранить."
                }
            }
            fun diagnosticMenu(){
                add(body,method001Plain("Выбери отдельную область. Помощь или повтор знакомой карточки — тренировка, не независимый контроль.",17f),4)
                for(e in method001Objects(w.getJSONArray("entries"))){
                    val task=e.getString("task")
                    val report=prefs.getString("report_"+task,null)
                    add(body,method001Plain(if(report==null)"Нет локального отчёта" else "Есть локальная попытка",13f),3)
                    button(body,e.getString("title"),true){methodCourseOpenTraining(e.getString("lesson"),task)}
                }
                button(body,"Сохранить обзор"){finish("Области диагностики доступны отдельно. Общий балл и независимое освоение не подтверждены.")}
            }
            when(phase){
                "record"->record();"motif"->motif();"chordMaps"->chordMaps();"quantize"->quantize();"projectChoice"->projectChoice();"projectControl"->projectControl();"workMap"->workMap();"diagnosticMenu"->diagnosticMenu()
                else->info.text="Неизвестный вид мастерской."
            }
        }
