    private fun methodCourseData(file:String):org.json.JSONObject =
        assets.open("methodcourse/"+file+".json").bufferedReader(Charsets.UTF_8).use{org.json.JSONObject(it.readText())}
    private fun methodCoursePrefs()=getSharedPreferences("methodcourse_preview_v1",MODE_PRIVATE)
    private fun methodCourseName(n:Int)=listOf("До","До-диез","Ре","Ре-диез","Ми","Фа","Фа-диез","Соль","Соль-диез","Ля","Ля-диез","Си")[n%12]
    private fun methodCourseExplanation(s:org.json.JSONObject):android.widget.TextView{
        val value=s.getString("text")
        val view=method001Plain(value)
        val links=s.optJSONArray("links")?:return view
        val span=android.text.SpannableString(value)
        for(i in 0 until links.length()){
            val link=links.getJSONObject(i)
            val a=link.getInt("start");val b=link.getInt("end")
            if(a<0||b>value.length||a>=b)continue
            val title=link.getString("title");val definition=link.getString("definition")
            span.setSpan(object:android.text.style.ClickableSpan(){
                override fun onClick(widget:android.view.View){
                    android.app.AlertDialog.Builder(this@MainActivity).setTitle(title).setMessage(definition).setPositiveButton("Понятно",null).show()
                }
                override fun updateDrawState(ds:android.text.TextPaint){ds.color=gold;ds.isUnderlineText=true}
            },a,b,android.text.Spanned.SPAN_EXCLUSIVE_EXCLUSIVE)
        }
        view.text=span
        view.movementMethod=android.text.method.LinkMovementMethod.getInstance()
        return view
    }
    private fun methodCourseGlossary(){
        val terms=method001Objects(methodCourseData("glossary").getJSONArray("terms")).sortedBy{it.getString("title")}
        android.app.AlertDialog.Builder(this).setTitle("Музыкальный словарь")
            .setItems(terms.map{it.getString("title")}.toTypedArray()){_,which->
                val t=terms[which]
                android.app.AlertDialog.Builder(this).setTitle(t.getString("title")).setMessage(t.getString("definition")).setPositiveButton("Понятно",null).show()
            }.setNegativeButton("Закрыть",null).show()
    }
    private fun methodCourseIntro(){
        val data=methodCourseData("index")
        routedPage({methodCourseIntro()},false,"methodCourseIntro","Новый курс","Предварительная версия")
        val c=card()
        add(c,method001Plain("153 занятия · 660 экранов. В первом и втором уроках есть интерактивные задания; ещё "+data.getInt("pitchDrills")+" тренировок высоты доступны в других уроках. Остальные задания пока не подключены. Старый прогресс не изменяется."),8)
        button(c,"Музыкальный словарь · "+data.getInt("glossaryTerms")+" термина"){methodCourseGlossary()}
        val blocks=method001Objects(data.getJSONArray("blocks"))
        for((i,b) in blocks.withIndex())button(c,b.getString("title")+" · "+b.getJSONArray("lessons").length()){methodCourseWorld(i)}
        button(c,"В миры"){home()}
    }
    private fun methodCourseWorld(index:Int){
        val b=methodCourseData("index").getJSONArray("blocks").getJSONObject(index)
        routedPage({methodCourseWorld(index)},false,"methodCourseWorld",b.getString("title"),"Новый курс")
        val c=card()
        for(l in method001Objects(b.getJSONArray("lessons"))){
            val id=l.getString("id")
            val label=when(id){"001","002"->" · тренировка";else->if(l.optInt("pitchDrills")>0)" · упражнения: "+l.getInt("pitchDrills") else " · материалы"}
            button(c,l.getString("title")+label){if(id=="001")method001Intro()else methodCourseLesson(id)}
        }
        button(c,"Все миры"){methodCourseIntro()}
    }
    private fun methodCourseLesson(id:String){
        val l=methodCourseData(id)
        routedPage({methodCourseLesson(id)},false,"methodCourseLesson",l.getString("title"),"Новый курс")
        val c=card()
        val screens=method001Objects(l.getJSONArray("screens"))
        for((i,s) in screens.withIndex())button(c,(i+1).toString()+". "+s.getString("title")){methodCourseScreen(id,i)}
        button(c,"Все миры"){methodCourseIntro()}
    }
    private fun methodCourseScreen(id:String,index:Int){
        val l=methodCourseData(id)
        val screens=method001Objects(l.getJSONArray("screens"))
        val s=screens[index]
        routedPage({methodCourseScreen(id,index)},false,"methodCourseScreen",s.getString("title"),"Экран "+(index+1)+" из "+screens.size)
        val c=card()
        val copy=s.getString("text")
        if(copy.isNotBlank())add(c,methodCourseExplanation(s),8)
        else add(c,method001Plain("Здесь будет самостоятельное задание. Его интерактивная часть ещё не подключена."),8)
        if(id=="002"&&index in 0..3){
            val labels=if(index==0)setOf(0,2,4) else setOf(0,2,4,5,7,9,11)
            add(c,Method001Keys(this,60,83,labels),4,120)
        }
        val tasks=method001Objects(s.getJSONArray("tasks"))
        for((i,t) in tasks.withIndex()){
            if(t.getBoolean("ready")){
                val mode=t.getString("mode")
                val label=when{
                    mode.contains("listening")->"Слух"
                    mode.contains("demonstration")->"Послушать пример"
                    mode.contains("physical")->"Играть на синтезаторе"
                    else->"Проверить себя"
                }
                val state=methodCoursePrefs().getString("state_"+t.getString("id"),null)
                button(c,(i+1).toString()+". "+label+when(state){"practice_ok","quiz_ok","listened"->" · выполнено";"needs_review"->" · повторить";else->""}){methodCourseTask(id,index,i)}
            }else if(t.optString("adapter")=="pitch_drill"){
                val done=methodCoursePrefs().getString("state_"+t.getString("id"),null)=="pitch_drill_ok"
                button(c,(i+1).toString()+". Тренировка высоты"+if(done)" · выполнена" else ""){methodCourseTask(id,index,i)}
                add(c,method001Plain("Дополнительная практика; не полная проверка исходного задания.",13f),3)
            }else add(c,method001Plain("Задание "+(i+1)+" · интерактивная часть ещё не подключена",14f),4)
        }
        if(index+1<screens.size)button(c,"Следующий экран",true){methodCourseScreen(id,index+1)}
        if(index>0)button(c,"Предыдущий экран"){methodCourseScreen(id,index-1)}
        button(c,"К списку экранов"){methodCourseLesson(id)}
    }
    private fun methodCourseTask(lesson:String,screenIndex:Int,taskIndex:Int){
        val screen=methodCourseData(lesson).getJSONArray("screens").getJSONObject(screenIndex)
        val t=screen.getJSONArray("tasks").getJSONObject(taskIndex)
        val id=t.getString("id")
        if(!t.getBoolean("ready")&&t.optString("adapter")!="pitch_drill"){methodCourseScreen(lesson,screenIndex);return}
        val p=t.getJSONObject("payload")
        routedPage({methodCourseTask(lesson,screenIndex,taskIndex)},false,"methodCourseTask",screen.getString("title"),"Учебная практика · без зачёта")
        val gen=pageGeneration
        val c=card();val body=col();val info=method001Plain("",15f)
        add(c,body,6);add(c,info,8)
        var finished=false;var capture:ru.keyquest.core.Method001Logic.Capture?=null
        fun live()=gen==pageGeneration&&!isFinishing&&!finished
        fun finish(state:String,message:String){
            if(!live())return
            capture?.abort();capture=null
            if(!methodCoursePrefs().edit().putString("state_"+id,state).commit()){
                info.text="Не удалось сохранить результат.";return
            }
            finished=true;body.removeAllViews();info.text=message
        }
        fun play(notes:List<Int>,done:()->Unit){
            if(!live())return
            val events=org.json.JSONArray()
            for((i,n) in notes.withIndex())events.put(org.json.JSONObject().put("midi",n).put("velocity",70).put("atMs",i*500).put("durationMs",420))
            val audioData=org.json.JSONObject().put("audio",org.json.JSONArray().put(org.json.JSONObject().put("id","sample").put("events",events)))
            info.text="Слушай до конца."
            ensureAudio(c){method001Audio(audioData,"sample",onError={if(live())info.text="Не удалось воспроизвести. Попробуй снова."}){if(live())done()}}
        }
        fun seqs()=List(p.getJSONArray("sequences").length()){i->method001Ints(p.getJSONArray("sequences").getJSONArray(i))}
        fun receive(n:Int,onProgress:(List<Int>)->Boolean={true},done:(List<Int>)->Unit){
            if(!live()||capture!=null)return
            if(!midi.ready){info.text="Подключи синтезатор по MIDI.";return}
            stopLab()
            val cap=ru.keyquest.core.Method001Logic.Capture(n);capture=cap
            info.text="Нажимай и отпускай каждую клавишу отдельно."
            val handler=android.os.Handler(android.os.Looper.getMainLooper())
            fun monitor(){
                if(!live()||capture!==cap)return
                if(!midi.ready){cap.abort();capture=null;info.text="MIDI отключён. Попытка не проверена."}
                else handler.postDelayed({monitor()},150)
            }
            pilotInput={event->
                if(live()&&capture===cap&&midi.ready){
                    when(event){
                        is MidiEvent.NoteOn->cap.on(event.note,event.channel,event.velocity)
                        is MidiEvent.NoteOff->cap.off(event.note,event.channel)
                        is MidiEvent.Control->cap.control(event.number)
                    }
                    if(cap.invalid){cap.abort();capture=null;info.text="Отпусти все клавиши и начни заново. Не используй педаль."}
                    else if(!onProgress(cap.snapshot())){
                        cap.abort();capture=null;info.text="Не та клавиша. Отпусти клавиши и повтори фрагмент."
                    }else if(cap.complete){capture=null;done(cap.snapshot())}
                    else info.text="Отпущено "+cap.count+" из "+n
                }
            }
            monitor()
        }
        fun exercise(patterns:List<List<Int>>,policy:String,distinct:Boolean=false,echo:Boolean=false){
            var i=0;var first:List<Int>?=null
            fun render(){
                body.removeAllViews()
                if(i==patterns.size){finish("practice_ok","Все последовательности сыграны верно. Проверены высоты и порядок, не скорость или длительность.");return}
                val target=patterns[i]
                add(body,method001Plain("Фрагмент "+(i+1)+" из "+patterns.size),4)
                var heard=!echo
                if(echo){
                    add(body,method001Plain("Начальный звук: "+methodCourseName(target.first())+". Послушай и повтори в том же регистре."),4)
                    button(body,"Послушать"){if(capture==null){heard=false;play(target){heard=true;info.text="Теперь повтори."}}}
                }else add(body,method001Plain(target.joinToString(" · "){methodCourseName(it)},21f),6)
                button(body,"Начать игру",true){
                    if(!heard){info.text="Сначала дослушай пример.";return@button}
                    receive(target.size){actual->
                        val matched=ru.keyquest.core.MethodCourseLogic.phrase(actual,target,policy)
                        val other=!distinct||i==0||ru.keyquest.core.MethodCourseLogic.distinctRegister(first.orEmpty(),actual)
                        if(matched&&other){if(i==0)first=actual;i++;info.text="Верно.";render()}
                        else info.text=if(matched)"Найди такую же тройку в другой части клавиатуры." else "Проверь порядок звуков и попробуй снова."
                    }
                }
            }
            render()
        }
        fun question(prompt:String,choices:List<String>,correct:Int,answer:(Boolean)->Unit){
            add(body,method001Plain(prompt),6)
            var answered=false
            for(i in choices.indices.shuffled())button(body,choices[i]){
                if(live()&&!answered){answered=true;answer(i==correct)}
            }
        }
        fun quiz(items:List<Triple<String,List<String>,Int>>){
            var i=0;var score=0
            fun render(){
                body.removeAllViews()
                if(i==items.size){finish(if(score==items.size)"quiz_ok" else "needs_review","Верно "+score+" из "+items.size+". Можно повторить упражнение.");return}
                val item=items[i]
                question(item.first,item.second,item.third){correct->
                    if(correct)score++
                    body.removeAllViews()
                    add(body,method001Plain(if(correct)"Верно!" else "Правильный ответ: "+item.second[item.third]),8)
                    button(body,"Дальше",true){i++;render()}
                }
            }
            render()
        }
        fun guidedPitchDrill(){
            val frames=method001Objects(p.getJSONArray("patterns"))
            val policy=p.getString("policy")
            val sid=screen.getString("id")
            val names=listOf("C","","D","","E","F","","G","","A","","B")
            fun label(n:Int):String{
                if(lesson=="003"){
                    if(id=="003.01-T02")return "До / C"
                    return names[n%12]
                }
                if(sid=="004.02")return methodCourseName(n)
                if(sid=="004.03"){
                    val oct=when(n/12-1){2->"большой октавы";3->"малой октавы";4->"первой октавы";5->"второй октавы";else->"октавы "+(n/12-1)}
                    return methodCourseName(n)+" "+oct
                }
                val pc=n%12
                if(names[pc].isNotBlank())return methodCourseName(n)+" ("+names[pc]+(n/12-1)+")"
                // The highlighted physical key is the target, not its enharmonic spelling.
                return "чёрная после "+methodCourseName(n-1)+" · октава "+(n/12-1)
            }
            var i=0
            fun render(){
                body.removeAllViews()
                if(i==frames.size){finish("pitch_drill_ok","Высоты и порядок верны. Ритм, чтение с листа, аппликатура и другие критерии исходного задания здесь не проверялись.");return}
                val frame=frames[i];val target=method001Ints(frame.getJSONArray("notes"))
                val shown=if(policy=="pitch_class")target.map{it+60}else target
                val lo=(shown.minOrNull()!!/12)*12
                val hi=minOf(127,(shown.maxOrNull()!!/12)*12+11)
                val keys=Method001Keys(this,lo,hi,setOf(0,2,4,5,7,9,11))
                keys.marked=setOf(shown.first())
                add(body,method001Plain("Тренировка "+(i+1)+" из "+frames.size+" · без таймера",14f),4)
                val cardLabel=if(id=="003.01-T02")"До · C" else shown.joinToString(" · "){label(it)}
                add(body,method001Plain(cardLabel,18f),4)
                add(body,keys,6,120)
                if(policy!="exact")add(body,method001Plain("Можно выбрать другую октаву.",14f),4)
                if(p.optBoolean("noStretch"))add(body,method001Plain("Переноси кисть, не растягивай пальцы.",14f),4)
                val hand=frame.optString("hand")
                if(hand.isNotBlank())add(body,method001Plain(if(hand=="RH")"Правая рука" else "Левая рука"),3)
                frame.optJSONArray("fingers")?.let{a->add(body,method001Plain("Пальцы: "+method001Ints(a).joinToString(" · ")+" (самопроверка)",14f),3)}
                add(body,method001Plain("Проверяются только высоты и порядок отпусканий. Это подготовка к заданию, не его полный зачёт.",13f),4)
                button(body,"Послушать пример"){if(capture==null)play(shown){info.text="Пример закончился. Сыграй по подсветке."}}
                button(body,"Начать игру",true){
                    if(capture!=null)return@button
                    keys.marked=setOf(shown.first())
                    receive(target.size,onProgress={actual->
                        val matched=actual.isEmpty()||ru.keyquest.core.MethodCourseLogic.phrase(actual,target.take(actual.size),policy)
                        keys.marked=if(matched&&actual.size<shown.size)setOf(shown[actual.size])else if(!matched)setOf(shown.first())else emptySet()
                        matched
                    }){actual->
                        if(ru.keyquest.core.MethodCourseLogic.phrase(actual,target,policy)){i++;info.text="Верно.";render()}
                        else {keys.marked=setOf(shown.first());info.text="Повтори фрагмент."}
                    }
                }
            }
            render()
        }
        when(id){
            "002.01-T01","002.02-T01"->{
                val patterns=if(id=="002.01-T01")seqs() else listOf(listOf(65,67,69,71,72))
                var i=0
                fun render(){
                    body.removeAllViews()
                    if(i==patterns.size){finish("listened","Звуковые примеры прослушаны.");return}
                    val target=patterns[i]
                    if(i==0){
                        val labels=if(id=="002.01-T01")setOf(0,2,4) else setOf(0,2,4,5,7,9,11)
                        val keys=Method001Keys(this,60,83,labels);keys.marked=target.toSet();add(body,keys,4,120)
                        add(body,method001Plain(target.joinToString(" · "){methodCourseName(it)}),18f),4)
                    }else add(body,method001Plain("Те же имена, но выше. Слушай без подписей."),4)
                    var heard=false
                    var advanced=false
                    button(body,"Послушать",true){if(!advanced){heard=false;play(target){heard=true;info.text="Пример закончился."}}}
                    button(body,"Продолжить"){if(heard&&!advanced){advanced=true;i++;render()}else info.text="Сначала дослушай пример."}
                }
                render()
            }
            "002.01-T02"->exercise(listOf(listOf(60,62,64),listOf(60,62,64)),"octave_shift",distinct=true)
            "002.02-T02"->exercise(listOf(method001Ints(p.getJSONArray("pitchClasses"))),"pitch_class")
            "002.03-T01"->quiz(listOf(Triple("Какие две пары белых клавиш стоят рядом без чёрной между ними?",listOf("Ми–Фа и Си–До","До–Ре и Фа–Соль","Ми–Фа и Ре–Ми","Си–До и Соль–Ля"),0)))
            "002.03-T02","002.04-T02"->exercise(seqs(),"octave_shift")
            "002.04-T01"->{
                val answers=p.getJSONArray("answers")
                val names=listOf("До","Ре","Ми","Фа","Соль","Ля","Си")
                val items=List(answers.length()){i->
                    val a=answers.getJSONArray(i);val note=a.getString(0);val left=a.getString(1);val right=a.getString(2)
                    val wrong=names.filter{it!=note&&it!=left&&it!=right}
                    Triple("Какие соседи у "+note+"? Сначала слева, затем справа.",listOf(left+" и "+right,right+" и "+left,wrong[0]+" и "+right,left+" и "+wrong[1]),0)
                }
                quiz(items)
            }
            "002.05-T01"->{
                val items=method001Objects(p.getJSONArray("items")).shuffled()
                var i=0;var score=0
                fun render(){
                    body.removeAllViews()
                    if(i==items.size){finish(if(score==items.size)"quiz_ok" else "needs_review","Верно "+score+" из "+items.size+" слуховых примеров.");return}
                    val item=items[i];val notes=method001Ints(item.getJSONArray("notes"))
                    var heard=false;var answered=false
                    add(body,method001Plain("Пример "+(i+1)+" из "+items.size),4)
                    button(body,"Послушать",true){if(!answered){heard=false;play(notes){heard=true;info.text="Куда движется мелодия?"}}}
                    val options=listOf("up" to "Выше","down" to "Ниже","same" to "Одинаково")
                    for((key,label) in options)button(body,label){
                        if(!heard){info.text="Сначала дослушай пример.";return@button}
                        if(!live()||answered)return@button
                        answered=true;val right=key==item.getString("answer")
                        if(right)score++
                        body.removeAllViews()
                        val answer=options.first{it.first==item.getString("answer")}.second
                        add(body,method001Plain(if(right)"Верно!" else "Правильный ответ: "+answer),6)
                        button(body,"Дальше",true){i++;render()}
                    }
                }
                render()
            }
            "002.05-T02"->exercise(seqs(),"exact",echo=true)
            "002.06-T01"->{
                val all=listOf(0,2,4,5,7,9,11)
                val targets=(all+all.random()).shuffled()
                val answers=mutableListOf<Int>()
                fun render(){
                    body.removeAllViews()
                    if(answers.size==targets.size){
                        val r=ru.keyquest.core.MethodCourseLogic.names(targets,answers)
                        finish(if(r.passed)"practice_ok" else "needs_review","С первой попытки: "+r.correct+" из 8."+
                            if(r.missing.isEmpty())" Все семь имён проверены." else " Повтори: "+r.missing.sorted().joinToString(", "){methodCourseName(it)}+".")
                        return
                    }
                    add(body,method001Plain("Запрос "+(answers.size+1)+" из 8"),4)
                    add(body,method001Plain("Найди "+methodCourseName(targets[answers.size]),23f),8)
                    button(body,"Начать",true){receive(1){actual->answers.add(actual.single());info.text="Ответ записан.";render()}}
                }
                render()
            }
            "002.06-T02"->quiz(listOf(
                Triple("Какая белая клавиша находится слева от тройки чёрных?",listOf("Фа","Соль","Си"),0),
                Triple("Какое имя идёт после Си?",listOf("До","Ре","Ля"),0),
                Triple("В каких двух парах нет чёрной клавиши между белыми?",listOf("Ми–Фа и Си–До","До–Ре и Ре–Ми","Фа–Соль и Соль–Ля"),0)))
            else->if(t.optString("adapter")=="pitch_drill")guidedPitchDrill()else finish("not_checked","Этот тип задания ещё не подключён.")
        }
        button(c,"Подключение MIDI"){capture?.abort();capture=null;diagnostics()}
        button(c,"К экрану"){capture?.abort();capture=null;methodCourseScreen(lesson,screenIndex)}
    }
