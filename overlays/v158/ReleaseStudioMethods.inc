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
                val limit=w.getInt("takes");val bpm=w.getInt("bpm");val pulse=60000L/bpm
                val beats=w.getInt("bars")*w.optInt("meterTop",4);val total=beats*pulse
                val group=w.optString("recordGroup",if(id=="030.06-T01")"ensemble" else "workshop")
                val handler=android.os.Handler(android.os.Looper.getMainLooper())
                val savedIds=mutableListOf<String>()
                var pending=false;var active=false;var draft:org.json.JSONObject?=null;var heard=false;var request=0
                handsIdle={!pending&&!active}
                fun render(){
                    if(!live())return
                    body.removeAllViews()
                    add(body,method001Plain("Дубль "+(savedIds.size+1)+"/"+limit+" · "+w.getInt("bars")+" такт(а/ов) · "+bpm+" BPM",20f),4)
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
                            val top=w.optInt("meterTop",4)
                            for(i in -4 until beats){
                                val atMs=origin+i*pulse
                                at(atMs*1_000_000L,token){if(live()&&active){val s=audio.note(84,if(i%top==0)60 else 42);if(s==0)fail("Отсчёт не воспроизведён.")else at((atMs+65)*1_000_000L,token){audio.stop(s)}}}
                            }
                            for(n in method001Objects(w.optJSONArray("recordBackground")?:org.json.JSONArray())){
                                val a=origin+n.getInt("at")*pulse/480;val b=a+n.getInt("duration")*pulse/480
                                at(a*1_000_000L,token){if(live()&&active){val s=audio.note(n.getInt("pitch"),45);if(s==0)fail("Фон не воспроизведён.")else at(b*1_000_000L,token){audio.stop(s)}}}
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
                                    if(!cap.complete||ns.isEmpty()||ns.any{it.on<0||it.off>total+150||it.off-it.on>10000}){fail("Дубль пустой, сыгран до отсчёта, не завершён вовремя или содержит удержание дольше 10 секунд (предел учебного проигрывателя).");return}
                                    active=false;stopLab();heard=false
                                    val raw=org.json.JSONArray(ns.map{n->org.json.JSONObject().put("pitch",n.pitch).put("on",n.on).put("off",n.off).put("velocity",velocities[n.pitch to n.on]?:70)})
                                    draft=org.json.JSONObject().put("take",java.util.UUID.randomUUID().toString()).put("group",group).put("version",w.optString("recordVersion",frame?.optString("ref")?:"free")).put("title",w.optString("recordTitle","Учебный дубль")).put("bpm",bpm).put("durationMs",total).put("attacks",ns.size).put("distinct",ns.map{it.pitch}.distinct().size).put("metricsOnly",false).put("notes",raw)
                                    render();return
                                }
                                status.text=if(elapsed<0)"Отсчёт: "+((-elapsed+pulse-1)/pulse) else if(elapsed<total)"Такт "+(elapsed/pulse/top+1)+" · доля "+(elapsed/pulse%top+1) else "Отпусти клавиши"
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
                    button(body,"Ввести ноту с MIDI"){methodHandsEnterPitch{n->if(n in (if(answer)scale else scale.dropLast(1)))insert(n)else info.text="Выбери ноту в разрешённом диапазоне."}}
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
            fun chosenProject()=prefs.getString("creative_project_choice",null)
            fun chosenScore(kind:String)=list(creative,"scores").lastOrNull{it.optString("projectForm")==kind}
            fun decode(obj:org.json.JSONObject):List<ru.keyquest.core.MethodCourseLogic.ScoreCell>{
                val a=obj.getJSONArray("cells")
                return List(a.length()){i->val n=a.getJSONArray(i);ru.keyquest.core.MethodCourseLogic.ScoreCell(if(n.isNull(0))null else n.getInt(0),n.getInt(1))}
            }
            fun bluesBackground():org.json.JSONArray{
                val symbols=listOf("C","C","C","C","F","F","C","C","G","F","C","C")
                val chords=mapOf("C" to listOf(48,52,55),"F" to listOf(41,45,48),"G" to listOf(43,47,50))
                val bg=org.json.JSONArray()
                for((i,s) in symbols.withIndex())for(n in chords.getValue(s))bg.put(org.json.JSONObject().put("pitch",n).put("at",i*1920).put("duration",1860))
                return bg
            }
            fun bluesFrame()=org.json.JSONObject().put("instruction","Блюз: 12 тактов. Сыграй не меньше восьми атак, используй три разные высоты и хотя бы четвертную паузу. Не нажимай педаль.").put("allowed",org.json.JSONArray(listOf(60,63,65,66,67,70,72))).put("final",org.json.JSONArray()).put("beats",48).put("bpm",55).put("minAttacks",8).put("minDistinct",3).put("restBeats",1).put("background",bluesBackground())
            fun ownFrame(s:org.json.JSONObject):org.json.JSONObject{
                val top=s.getInt("meterTop");val bt=top*480;val all=decode(s)
                val notes=org.json.JSONArray();val bars=org.json.JSONArray();var tick=0;var events=org.json.JSONArray()
                val pcs=listOf(0,2,4,5,7,9,11)
                val key=s.getString("key")
                val signs=org.json.JSONObject()
                if(key=="G")signs.put("F","#")
                if(key=="F")signs.put("B","b")
                for(n in all){
                    val heads=org.json.JSONArray()
                    val pitch=n.pitch
                    if(pitch!=null){
                        val natural=if(key=="G"&&pitch%12==6)pitch-1 else if(key=="F"&&pitch%12==10)pitch+1 else pitch
                        heads.put(org.json.JSONObject().put("position",natural/12*7+pcs.indexOf(natural%12)-37).put("sign",""))
                        notes.put(org.json.JSONObject().put("pitch",pitch).put("at",tick).put("duration",n.ticks).put("part","solo"))
                    }
                    events.put(org.json.JSONObject().put("at",tick).put("ticks",n.ticks).put("heads",heads).put("tie",false))
                    tick+=n.ticks
                    if(tick%bt==0){bars.put(org.json.JSONObject().put("events",events).put("ticks",bt));events=org.json.JSONArray()}
                }
                val staff=org.json.JSONObject().put("part","solo").put("clef","treble").put("key",key).put("keySigns",signs).put("bars",bars)
                val f=org.json.JSONObject().put("ref",s.getString("version")).put("notes",notes).put("totalTicks",tick).put("pulseTicks",480).put("barTicks",bt).put("countIn",top).put("meter",org.json.JSONArray(listOf(top,4))).put("staves",org.json.JSONArray().put(staff))
                val plan=try{org.json.JSONObject(prefs.getString("creative_plan_"+s.getString("version"),"{}")?:"{}")}catch(_:Exception){org.json.JSONObject()}
                if(plan.optBoolean("background")){
                    val roots=mapOf("C" to listOf(48,52,55),"G" to listOf(43,47,50),"F" to listOf(41,45,48),"Am" to listOf(45,48,52))
                    val bg=org.json.JSONArray()
                    for(i in 0 until tick/bt)for(n in roots[key].orEmpty())bg.put(org.json.JSONObject().put("pitch",n).put("at",i*bt).put("duration",bt-30).put("velocity",42).put("part","back"))
                    f.put("background",bg)
                }
                return f
            }
            fun projectEditor(){
                val chosen=chosenProject()
                if(chosen==null){add(body,method001Plain("Выбери форму на первом экране проекта.",17f),4);button(body,"Выбрать проект"){methodCourseOpenTraining("110","110.1-T01")};return}
                if(chosen=="C"){
                    freeMidi(listOf(bluesFrame()),"creative_project_C_draft");return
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
                    button(body,"Ввести ноту с MIDI"){methodHandsEnterPitch{n->if(n in allowed())insert(n)else info.text="Выбери ноту в разрешённом диапазоне."}}
                    button(body,"Пауза"){insert(null)}
                    button(body,"Удалить последний"){if(values.isNotEmpty()){values.removeAt(values.lastIndex);render()}}
                    button(body,"Очистить черновик"){values.clear();render()}
                    button(body,"Послушать"){val es=org.json.JSONArray();var t0=0L;for(n in values){n.pitch?.let{es.put(ev(it,t0,n.ticks*1000L/480-20))};t0+=n.ticks*1000L/480};preview(es)}
                    button(body,"Проверить и сохранить",true){
                        if(used!=bars*bt||values.any{it.pitch!=null&&it.pitch !in allowed()}){info.text="Заполни все такты.";return@button}
                        val sections=List(bars/2){mutableListOf<ru.keyquest.core.MethodCourseLogic.ScoreCell>()};var t0=0
                        for(n in values){if(n.ticks>bt-t0%bt){info.text="Нота пересекает границу такта.";return@button};sections[t0/(2*bt)].add(n);t0+=n.ticks}
                        val ok=logic.projectFormValid(values,chosen,meter,key)
                        if(!ok){info.text="Проверь окончание или структуру ABA.";return@button}
                        val encoded=org.json.JSONArray(values.map{n->org.json.JSONArray().put(n.pitch?:org.json.JSONObject.NULL).put(n.ticks)})
                        val obj=org.json.JSONObject().put("version",java.util.UUID.randomUUID().toString()).put("task",id).put("title","Мой проект "+chosen).put("bars",bars).put("bpm",60).put("cells",encoded).put("key",key).put("meterTop",meter).put("projectForm",chosen).put("chords",org.json.JSONArray())
                        if(append(creative,"scores",obj))finish("Черновик формы "+chosen+" сохранён отдельной версией. Перейди к плану выразительности и репетиции.")
                    }
                };render()
            }
            fun projectExpression(){
                val kind=chosenProject()
                if(kind==null){button(body,"Выбрать проект"){methodCourseOpenTraining("110","110.1-T01")};return}
                val s=chosenScore(kind)
                val version=if(kind=="C")"C-live" else s?.optString("version")
                if(version==null){button(body,"Создать партитуру"){methodCourseOpenTraining("110","110.2-T01")};return}
                var dynamic="mf";var background=kind=="C"
                val label=method001Plain("",16f);add(body,label,4)
                fun redraw(){label.text="Динамика: "+dynamic+" · "+if(background)"с сопровождением" else "без сопровождения"}
                for(d in listOf("p","mf","f","crescendo"))button(body,d){dynamic=d;redraw()}
                if(kind!="C")button(body,"Включить / выключить тихий фон тоники"){background=!background;redraw()}
                val why=input("Какое выразительное решение ты выбрал и почему?");add(body,why,4);redraw()
                button(body,"Сохранить план",true){
                    if(why.text.isBlank()){info.text="Объясни решение.";return@button}
                    val plan=org.json.JSONObject().put("dynamic",dynamic).put("background",background).put("why",why.text.toString())
                    if(prefs.edit().putString("creative_plan_"+version,plan.toString()).commit())finish("План сохранён для этой версии. Акустическая выразительность не оценивается автоматически.")
                }
            }
            fun projectRehearsal(){
                val kind=chosenProject()
                if(kind=="C"){freeMidi(listOf(bluesFrame()),"creative_project_C_rehearsal");return}
                val s=kind?.let{chosenScore(it)}
                if(s==null){button(body,"Создать партитуру"){methodCourseOpenTraining("110","110.2-T01")};return}
                val plan=prefs.getString("creative_plan_"+s.getString("version"),null)
                if(plan!=null)add(body,method001Plain("Используй выбранный план выразительности. MIDI-отчёт проверяет высоты и время.",14f),4)
                scores(listOf(ownFrame(s)),s.getInt("bpm"))
            }
            fun projectRecord(){
                val kind=chosenProject()
                if(kind=="C"){
                    w.put("takes",1).put("bars",12).put("bpm",55).put("meterTop",4).put("recordVersion","C-live").put("recordTitle","Мой блюз").put("recordGroup","creative-project").put("recordBackground",bluesBackground())
                    record();return
                }
                val s=kind?.let{chosenScore(it)}
                if(s==null){button(body,"Создать партитуру"){methodCourseOpenTraining("110","110.2-T01")};return}
                val f=ownFrame(s)
                w.put("takes",1).put("bars",s.getInt("bars")).put("bpm",s.getInt("bpm")).put("meterTop",s.getInt("meterTop")).put("recordVersion",s.getString("version")).put("recordTitle",s.getString("title")).put("recordGroup","creative-project").put("frame",f)
                f.optJSONArray("background")?.let{w.put("recordBackground",it)}
                record()
            }
            fun projectControl(){
                val kind=chosenProject()
                if(kind=="C"){freeMidi(listOf(bluesFrame()),"creative_project_C_take");return}
                val s=kind?.let{chosenScore(it)}
                if(s==null){button(body,"Создать партитуру"){methodCourseOpenTraining("110","110.2-T01")};return}
                val valid=logic.projectFormValid(decode(s),kind!!,s.getInt("meterTop"),s.getString("key"))
                add(body,method001Plain(s.getString("title")+" · "+s.getInt("bars")+" тактов",20f),4)
                add(body,method001Plain(if(valid)"Структура выбранной формы соблюдена." else "Структура требует исправления.",17f),4)
                button(body,"Редактировать новую версию"){methodCourseOpenTraining("110","110.2-T01")}
                if(valid)button(body,"Зафиксировать техническую проверку",true){finish("Структура формы "+kind+" проверена. Сыгранный дубль и выразительность — отдельные результаты.")}
            }
            fun projectPortfolio(){
                val kind=chosenProject()
                val s=kind?.let{chosenScore(it)}
                val version=if(kind=="C")"C-live" else s?.optString("version")
                if(version==null){button(body,"Создать партитуру"){methodCourseOpenTraining("110","110.2-T01")};return}
                val take=list(creative,"takes").lastOrNull{it.optString("group")=="creative-project"&&it.optString("version")==version}
                val status=if(take==null)"Не проверено: сохранённого дубля нет" else "Есть сохранённый и прослушанный MIDI-дубль"
                add(body,method001Plain(status,16f),4)
                val title=input("Название работы",s?.optString("title")?:"Мой блюз");val why=input("Идея, изменение, окончание: что ты сделал?");add(body,title,4);add(body,why,4)
                button(body,"Сохранить в портфолио",true){
                    if(title.text.isBlank()||why.text.isBlank()){info.text="Заполни название и пояснение.";return@button}
                    val obj=org.json.JSONObject().put("project",kind).put("version",version).put("title",title.text.toString().trim()).put("explanation",why.text.toString().trim()).put("status",if(take==null)"not_verified" else "completed_take")
                    if(take!=null)obj.put("take",take.getString("take"))
                    if(append(creative,"project_portfolio",obj))finish("Работа сохранена. "+status+".")
                }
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
                "record"->record();"motif"->motif();"chordMaps"->chordMaps();"quantize"->quantize();"projectChoice"->projectChoice();"projectEditor"->projectEditor();"projectExpression"->projectExpression();"projectRehearsal"->projectRehearsal();"projectRecord"->projectRecord();"projectControl"->projectControl();"projectPortfolio"->projectPortfolio();"workMap"->workMap();"diagnosticMenu"->diagnosticMenu()
                else->info.text="Неизвестный вид мастерской."
            }
        }
