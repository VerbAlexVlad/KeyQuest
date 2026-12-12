    private fun method001Prefs()=getSharedPreferences("method001_preview_0294",MODE_PRIVATE)
    private fun method001Data():org.json.JSONObject=assets.open("method001/content.json").bufferedReader(Charsets.UTF_8).use{org.json.JSONObject(it.readText())}
    private fun method001Objects(a:org.json.JSONArray)=List(a.length()){a.getJSONObject(it)}
    private fun method001Ints(a:org.json.JSONArray)=List(a.length()){a.getInt(it)}
    private fun method001Name(n:Int)=mapOf(0 to "До",2 to "Ре",4 to "Ми")[n%12]?:""
    private fun method001Intro(){
        methodCourseRememberLesson("001")
        routedPage({method001Intro()},false,"method001Intro","Первый урок нового курса","KEY QUEST · тестовая версия")
        val c=card()
        add(c,text("12 экранов · 22 задания. Здесь нет автоматического зачёта или изменения старого прогресса.",16),4)
        val data=method001Data()
        val tasks=method001Objects(data.getJSONArray("tasks"))
        val prefs=method001Prefs()
        val done=tasks.count{prefs.getString("state_"+it.getString("id"),null)?.let{v->v!="not_checked"}==true}
        add(c,method001Plain("Просмотрено или проверено: "+done+" из "+tasks.size+". Это не число освоенных заданий.",14f),4)
        bar(c,done,tasks.size)
        val cursor=prefs.getInt("cursor",0).coerceIn(0,tasks.lastIndex)
        button(c,"Начать / продолжить",true){method001Task(cursor)}
        for((index,s) in method001Objects(data.getJSONArray("screens")).withIndex()){
            val first=tasks.indexOfFirst{it.getString("screen")==s.getString("id")}
            button(c,(index+1).toString()+". "+s.getString("title")){method001Task(first)}
        }
        button(c,"К прежнему пробному курсу"){pilotIntro()}
        button(c,"В миры"){home()}
    }
    private fun method001Plain(value:String,sp:Float=16f):android.widget.TextView{
        return android.widget.TextView(this).apply{
            text=value;textSize=sp;setTextColor(white);setLineSpacing(3f,1.08f)
        }
    }
    private fun method001Explanation(value:String,screen:Int,data:org.json.JSONObject):android.widget.TextView{
        val view=method001Plain(value)
        val span=android.text.SpannableString(value)
        val terms=method001Objects(data.getJSONArray("terms")).filter{it.getInt("from")<=screen}
        val occupied=mutableListOf<IntRange>()
        for(t in terms.sortedByDescending{it.getString("title").length}){
            val word=t.getString("title")
            val regex=Regex("(?<![\\p{L}\\p{N}])"+Regex.escape(word)+"(?![\\p{L}\\p{N}])",RegexOption.IGNORE_CASE)
            for(m in regex.findAll(value)){
                if(occupied.any{it.first<=m.range.last&&m.range.first<=it.last})continue
                occupied.add(m.range)
                span.setSpan(object:android.text.style.ClickableSpan(){
                    override fun onClick(widget:android.view.View){
                        android.app.AlertDialog.Builder(this@MainActivity).setTitle(word).setMessage(t.getString("definition")).setPositiveButton("Понятно",null).show()
                    }
                    override fun updateDrawState(ds:android.text.TextPaint){ds.color=gold;ds.isUnderlineText=true}
                },m.range.first,m.range.last+1,android.text.Spanned.SPAN_EXCLUSIVE_EXCLUSIVE)
            }
        }
        view.text=span
        view.movementMethod=android.text.method.LinkMovementMethod.getInstance()
        return view
    }
    private fun method001Audio(data:org.json.JSONObject,id:String,
        onError:()->Unit={android.widget.Toast.makeText(this,"Не удалось воспроизвести пример. Попробуй ещё раз.",android.widget.Toast.LENGTH_SHORT).show()},
        onEnd:()->Unit={}){
        stopLab()
        val gen=pageGeneration
        val sample=method001Objects(data.getJSONArray("audio")).firstOrNull{it.getString("id")==id}
        val events=sample?.let{method001Objects(it.getJSONArray("events"))}.orEmpty()
        if(events.isEmpty()||events.any{it.optInt("midi",-1) !in 0..127||it.optInt("velocity",-1) !in 1..127||
                it.optLong("atMs",-1L) !in 0L..60000L||it.optLong("durationMs",-1L) !in 1L..10000L}){
            onError();return
        }
        val playback=ru.keyquest.core.Method001Logic.DemoPlayback(events.size)
        val token=labToken
        val origin=System.nanoTime()+150_000_000L
        var end=0L
        for((index,e) in events.withIndex()){
            val from=origin+e.getLong("atMs")*1_000_000L
            val until=from+e.getLong("durationMs")*1_000_000L
            end=maxOf(end,until)
            at(from,token){
                if(gen==pageGeneration&&!playback.failed){
                    val stream=audio.note(e.getInt("midi"),e.getInt("velocity"))
                    if(!playback.start(index,stream)){
                        playback.abort()
                        stopLab()
                        onError()
                    }else at(until,token){
                        audio.stop(stream)
                        playback.end(index)
                    }
                }
            }
        }
        at(end+50_000_000L,token){
            if(gen==pageGeneration){
                if(playback.complete)onEnd()
                else {stopLab();onError()}
            }
        }
    }
    private fun method001Task(index:Int){
        val data=method001Data()
        val tasks=method001Objects(data.getJSONArray("tasks"))
        if(index !in tasks.indices){method001Intro();return}
        val task=tasks[index];val id=task.getString("id");val sid=task.getString("screen")
        val screens=method001Objects(data.getJSONArray("screens"))
        val screen=screens.indexOfFirst{it.getString("id")==sid}+1
        val s=screens[screen-1]
        routedPage({method001Task(index)},false,"method001Task",s.getString("title"),"Первый урок · "+screen+"/12")
        val generation=pageGeneration
        val prefs=method001Prefs()
        val c=card()
        val activeContent=col()
        val feedback=method001Plain("",15f)
        var finished=false
        var active=false
        var capture:ru.keyquest.core.Method001Logic.Capture?=null
        fun live()=generation==pageGeneration&&!isFinishing
        fun save(status:String,message:String){
            if(!live()||finished)return
            active=false
            capture=null
            val edit=prefs.edit()
            if(status!="not_checked"||!prefs.contains("state_"+id))edit.putString("state_"+id,status)
            if(!prefs.contains("first_"+id))edit.putString("first_"+id,status)
            if(!edit.commit()){
                feedback.text="Не удалось сохранить результат. Повтори после проверки памяти телефона."
                return
            }
            finished=true
            feedback.text=message
            activeContent.visibility=View.GONE
        }
        add(c,method001Plain("Задание "+(index+1)+" из "+tasks.size,13f),0)
        var lessonExplanation:View?=null
        var lessonArtwork:View?=null
        if(screen!=11){
            val explanation=method001Explanation(s.getString("proposedCopy"),screen,data)
            lessonExplanation=explanation
            add(c,explanation,6)
            val web=object:android.webkit.WebView(this){
                private var disposed=false
                override fun onDetachedFromWindow(){
                    super.onDetachedFromWindow()
                    // View.post after detachment may queue work until a future attachment.
                    android.os.Handler(android.os.Looper.getMainLooper()).post {
                        if(!isAttachedToWindow&&!disposed){
                            disposed=true
                            stopLoading()
                            destroy()
                        }
                    }
                }
            }
            web.settings.javaScriptEnabled=false
            web.settings.allowFileAccess=false
            web.settings.allowContentAccess=false
            web.settings.blockNetworkLoads=true
            web.setBackgroundColor(android.graphics.Color.TRANSPARENT)
            val svg=assets.open("method001/"+s.getString("visual")).bufferedReader(Charsets.UTF_8).use{it.readText()}
            web.loadDataWithBaseURL(null,"<html><meta name='viewport' content='width=device-width, initial-scale=1'><body style='margin:0'>"+svg.replace("<svg ","<svg style='width:100%;height:auto' ")+"</body></html>","text/html","UTF-8",null)
            web.contentDescription=s.getString("title")
            lessonArtwork=web
            add(c,web,6,172)
        }else add(c,method001Plain("Проверка без подсветки. Результат пробный; история прежних версий пока неполная."),6)
        add(c,activeContent,6)
        add(c,feedback,8)
        fun finishQuiz(items:List<org.json.JSONObject>,answers:List<Int>){
            val n=items.indices.count{answers[it]==items[it].getInt("correctIndex")}
            val corrections=items.indices.filter{answers[it]!=items[it].getInt("correctIndex")}.map{
                val q=items[it];q.getString("prompt")+" "+q.getJSONArray("choices").getString(q.getInt("correctIndex"))
            }
            save(if(n==items.size)"correct" else "needs_review","Верно "+n+" из "+items.size+"."+if(corrections.isEmpty())"" else "\n"+corrections.joinToString("\n"))
        }
        fun quiz(items:List<org.json.JSONObject>){
            val answers=mutableListOf<Int>()
            fun render(){
                activeContent.removeAllViews()
                if(answers.size==items.size){finishQuiz(items,answers);return}
                val q=items[answers.size]
                add(activeContent,method001Plain(q.getString("prompt")),4)
                val choices=q.getJSONArray("choices")
                val order=(0 until choices.length()).toList().shuffled()
                for(original in order)button(activeContent,choices.getString(original)){
                    if(!live()||finished)return@button
                    answers.add(original);render()
                }
            }
            render()
        }
        // Local exposure only. Old versions, other tasks and family matches are not fully known.
        fun controlCandidate(type:String,show:(org.json.JSONObject)->Unit){
            val variants=method001Objects(data.getJSONArray("reserves")).filter{it.getString("task")==id&&it.getString("type")==type}
            val ids=variants.map{it.getString("id")}
            val seen=ids.filter{prefs.getBoolean("shown_"+it,false)}.toSet()
            val candidate=ru.keyquest.core.Method001Logic.unseenCandidate(ids,seen)
            if(variants.isEmpty()){
                feedback.text="Варианты пока отсутствуют. Проверка недоступна."
                return
            }
            val v=variants.first{it.getString("id")== (candidate?:ids.first())}
            add(activeContent,method001Plain(if(candidate==null)"Все локальные варианты уже предъявлялись. Можно повторить знакомый материал." else "Вариант ещё не предъявлялся в этой локальной истории. Его независимость не подтверждена."),4)
            var started=false
            button(activeContent,if(candidate==null)"Повторить знакомый вариант" else "Начать пробную проверку",true){
                if(!live()||finished||started)return@button
                val variantId=v.getString("id")
                if(!prefs.edit().putBoolean("shown_"+variantId,true).commit()){
                    feedback.text="Не удалось сохранить историю. Вариант не открыт."
                    return@button
                }
                started=true
                activeContent.removeAllViews()
                show(v)
            }
        }
        fun controlTheory(v:org.json.JSONObject){
            val variantId=v.getString("id")
            val items=method001Objects(v.getJSONObject("payload").getJSONArray("items"))
            val expected=items.map{it.getInt("correct")}
            if(items.size!=5||items.any{it.getInt("correct") !in 0 until it.getJSONArray("choices").length()}){
                feedback.text="Контрольный набор повреждён.";return
            }
            fun persist(phase:String,indices:List<Int>,answers:List<Int>):Boolean{
                val record=org.json.JSONObject().put("variant",variantId).put("phase",phase).put("credit",false)
                val entries=org.json.JSONArray()
                for((position,i) in indices.withIndex()){
                    val q=items[i]
                    entries.put(org.json.JSONObject().put("item",q.getString("id")).put("component",q.getString("component"))
                        .put("answer",answers[position]).put("correct",expected[i]).put("matched",answers[position]==expected[i]))
                }
                record.put("answers",entries).put("score",indices.indices.count{answers[it]==expected[indices[it]]})
                val edit=prefs.edit().putString("control_latest_"+id,record.toString())
                if(phase=="initial"||phase=="full_retry"){
                    edit.putString("control_last_full_"+id,record.toString())
                    // Until all required components are corrected, this attempt needs review.
                    edit.putString("state_"+id,"needs_review")
                }
                if(phase=="initial"){
                    if(!prefs.contains("control_first_"+id))edit.putString("control_first_"+id,record.toString())
                    if(!prefs.contains("control_first_"+variantId))edit.putString("control_first_"+variantId,record.toString())
                }
                if(!edit.commit()){
                    feedback.text="Не удалось сохранить ответы. Результат не засчитан даже как практика."
                    return false
                }
                return true
            }
            fun ask(i:Int,onAnswer:(Int)->Unit){
                val q=items[i]
                add(activeContent,method001Plain(q.getString("prompt")),4)
                val choices=q.getJSONArray("choices")
                var answered=false
                for(original in (0 until choices.length()).toList().shuffled())button(activeContent,choices.getString(original)){
                    if(live()&&!finished&&!answered){answered=true;onAnswer(original)}
                }
            }
            fun explain(indices:List<Int>){
                for(i in indices){
                    val q=items[i]
                    add(activeContent,method001Plain(q.getString("prompt")+"\nПравильный ответ: "+q.getJSONArray("choices").getString(expected[i]),15f),4)
                }
            }
            fun correction(i:Int){
                activeContent.removeAllViews()
                feedback.text="Исправь ответ. Это повтор, не новая независимая проверка."
                ask(i){answer->
                    if(!persist("correction",listOf(i),listOf(answer)))return@ask
                    if(answer==expected[i])save("correct","Первоначальный результат этого прохода: 4 из 5. Ошибка исправлена. Это учебная практика, а не новый независимый результат.")
                    else{
                        activeContent.removeAllViews();explain(listOf(i))
                        button(activeContent,"Исправить ответ",true){if(live()&&!finished)correction(i)}
                    }
                }
            }
            fun round(fullRetry:Boolean){
                val answers=mutableListOf<Int>()
                fun next(){
                    activeContent.removeAllViews()
                    if(answers.size<items.size){
                        add(activeContent,method001Plain((if(fullRetry)"Повтор всех вопросов" else "Текущий проход набора")+" · вопрос "+(answers.size+1)+" из 5",14f),4)
                        ask(answers.size){answer->answers.add(answer);next()}
                        return
                    }
                    val result=ru.keyquest.core.Method001Logic.theoryReview(expected,answers,fullRetry)?:return
                    if(!persist(if(fullRetry)"full_retry" else "initial",items.indices.toList(),answers))return
                    feedback.text="Верно "+result.correct+" из 5. Первоначальные ответы сохранены отдельно."
                    when(result.next){
                        "complete"->save("correct",if(fullRetry)"Повтор: 5 из 5. Учебная практика завершена, независимого зачёта нет." else "5 из 5. Все пять компонентов проверены в пробном режиме; независимого зачёта нет.")
                        "correct_missed"->{
                            explain(result.missed)
                            button(activeContent,"Исправить ответ",true){if(live()&&!finished)correction(result.missed.single())}
                        }
                        else->{
                            explain(result.missed)
                            button(activeContent,"Повторить все пять вопросов",true){if(live()&&!finished){feedback.text="";round(true)}}
                        }
                    }
                }
                next()
            }
            round(false)
        }
        fun audioButton(title:String,ref:String)=button(activeContent,title){
            if(!active&&!finished)ensureAudio(c){method001Audio(data,ref)}
        }
        fun midiPractice(expected:Int,phase:Int=0,target:List<Int> = emptyList(),hint:Boolean=false,readyToPlay:()->Boolean={true},after:((Boolean,String)->Unit)?=null){
            activeContent.removeAllViews()
            val practiceKeys=if(hint)Method001Keys(this,60,71,setOf(0,2,4)) else null
            val pattern=listOf(60,62,64,62,60)
            if(practiceKeys!=null){
                add(activeContent,method001Plain("Рисунок показывает одну группу клавиш. Начни с любой До и оставайся в этой группе.",14f),4)
                add(activeContent,practiceKeys,4,116)
                practiceKeys.marked=setOf(pattern.first())
            }
            val handler=android.os.Handler(android.os.Looper.getMainLooper())
            button(activeContent,"Начать игру",true){
                if(!live()||finished||active)return@button
                if(!readyToPlay()){feedback.text="Сначала дослушай образец до конца.";return@button}
                if(!midi.ready){feedback.text="MIDI не подключён. Можно продолжить теорию без проверки игры.";return@button}
                stopLab();active=true
                capture=ru.keyquest.core.Method001Logic.Capture(expected)
                feedback.text="Играй по одной клавише, отпуская её перед следующей."
                practiceKeys?.marked=setOf(60)
                val current=capture
                fun monitor(){
                    if(!live()||!active||capture!==current)return
                    if(!midi.ready){
                        current?.abort();active=false;capture=null
                        feedback.text="Связь потеряна. Попытка не проверена. Подключи инструмент и начни заново."
                    }else handler.postDelayed({monitor()},150)
                }
                monitor()
            }
            button(activeContent,"Подключение MIDI"){active=false;capture?.abort();diagnostics()}
            button(activeContent,"Пропустить игру"){save("not_checked","Игра не проверена. Это не ошибка и не зачёт.")}
            pilotInput={event->
                if(live()&&active&&!finished&&midi.ready){
                    val cap=capture
                    if(cap!=null){
                        when(event){
                            is MidiEvent.NoteOn->cap.on(event.note,event.channel,event.velocity)
                            is MidiEvent.NoteOff->cap.off(event.note,event.channel)
                            is MidiEvent.Control->cap.control(event.number)
                        }
                        if(cap.invalid){
                            active=false;capture=null;feedback.text="Лишнее нажатие, неполное отпускание или педаль. Отпусти клавиши и начни снова."
                        }else if(hint&&!ru.keyquest.core.Method001Logic.matchesPrefix(cap.snapshot(),pattern)){
                            active=false;capture=null;cap.abort()
                            practiceKeys?.marked=setOf(pattern.first())
                            feedback.text="Нажата не та клавиша. Отпусти её и начни проход заново. Подсветка не продвинулась."
                        }else if(cap.complete){
                            val r=ru.keyquest.core.Method001Logic.evaluate(id,cap.snapshot(),phase,target)
                            active=false;capture=null
                            val holdFeedback=if(r.passed&&id=="001.10-T01")when(ru.keyquest.core.Method001Logic.finalHoldLonger(cap.holdSnapshot())){
                                true->"Последний звук действительно удержан дольше остальных."
                                false->"Попробуй в следующий раз удержать последний звук дольше остальных. Порядок нот верный."
                                null->"Длительность не удалось надёжно сравнить."
                            }else ""
                            if(after!=null)after(r.passed,holdFeedback)
                            else if(r.passed)save(if(id=="001.04-T01")"diagnostic_ok" else if(screen==11)"practice_only" else "practice_ok",r.detail)
                            else if(id=="001.11-T03"){
                                val mismatch=ru.keyquest.core.Method001Logic.firstPhraseMismatch(cap.snapshot(),target)
                                feedback.text=if(mismatch!=null&&mismatch in target.indices)
                                    "Первое несовпадение: звук "+(mismatch+1)+". Нужно "+method001Name(target[mismatch])+" в той же группе клавиш. Повтори весь рисунок."
                                    else r.detail
                            }else feedback.text=r.detail
                        }else{
                            feedback.text="Отпущено клавиш: "+cap.count+" из "+expected
                            if(practiceKeys!=null){
                                practiceKeys.marked=setOf(pattern[cap.count.coerceAtMost(pattern.lastIndex)])
                            }
                        }
                    }
                }
            }
        }
        when(id){
            "001.01-T01"->{
                button(activeContent,"Послушать",true){ensureAudio(c){method001Audio(data,"first_light"){save("viewed","Образец прослушан. Играть будем позже.")}}}
            }
            "001.02-T01"->{
                add(activeContent,method001Plain("Ноги имеют опору? Плечи свободны? До клавиш удобно дотягиваться? Нет боли?"),4)
                button(activeContent,"Да, удобно"){save("self_report","Самооценка сохранена.")}
                button(activeContent,"Нужно изменить посадку"){feedback.text="Отрегулируй высоту и расстояние. При боли прекрати игру и отдохни."}
            }
            "001.03-T01","001.08-T02","001.09-T03"->{
                val refs=task.getJSONObject("payload").getJSONArray("quizRefs")
                val bank=method001Objects(data.getJSONObject("quiz").getJSONArray("practice"))
                quiz(List(refs.length()){i->bank.first{it.getString("id")==refs.getString(i)}})
                if(id=="001.03-T01")button(c,"Послушать пример звука"){
                    if(live()&&!finished)ensureAudio(c){method001Audio(data,"single_note")}
                }
            }
            "001.03-T02"->midiPractice(3)
            "001.04-T01"->midiPractice(1)
            "001.05-T01"->{
                val items=method001Objects(data.getJSONObject("quiz").getJSONArray("ear"))
                val answers=mutableListOf<Int>()
                fun ear(){
                    lessonArtwork?.visibility=View.GONE
                    lessonExplanation?.visibility=View.GONE
                    activeContent.removeAllViews()
                    if(answers.size==items.size){finishQuiz(items,answers);return}
                    val questionIndex=answers.size
                    val q=items[questionIndex];val ref=q.getString("audioRef")
                    add(activeContent,method001Plain("Сравнение "+(questionIndex+1)+" из "+items.size,14f),4)
                    add(activeContent,method001Plain(q.getString("prompt")),4)
                    var heard=false
                    var answered=false
                    button(activeContent,"Послушать два звука",true){
                        if(live()&&!finished&&answers.size==questionIndex&&!answered){
                            heard=false
                            feedback.text="Слушай оба звука до конца."
                            ensureAudio(c){method001Audio(data,ref,onError={
                                if(live()&&!finished&&answers.size==questionIndex&&!answered){
                                    heard=false
                                    feedback.text="Звуковой пример не воспроизведён. Нажми «Послушать два звука» ещё раз."
                                }
                            }){
                                if(live()&&!finished&&answers.size==questionIndex&&!answered){heard=true;feedback.text="Теперь выбери ответ."}
                            }}
                        }
                    }
                    for(i in 0..1)button(activeContent,q.getJSONArray("choices").getString(i)){
                        if(!live()||finished||answered||answers.size!=questionIndex)return@button
                        if(!heard){feedback.text="Сначала дослушай пример.";return@button}
                        answered=true
                        answers.add(i)
                        val correct=q.getInt("correctIndex")
                        activeContent.removeAllViews()
                        add(activeContent,method001Plain(if(i==correct)"Верно!" else "Выше звучал "+q.getJSONArray("choices").getString(correct).lowercase()+" звук."),4)
                        audioButton("Послушать ещё раз",ref)
                        button(activeContent,"Следующее сравнение",true){if(live()&&!finished&&answers.size==questionIndex+1){stopLab();feedback.text="";ear()}}
                    }
                }
                add(activeContent,method001Plain("Три примера: меняется высота, затем громкость, затем оба свойства. Обрати внимание на разницу."),4)
                audioButton("1. Низкий и высокий звук","pitch_demo")
                audioButton("2. Одна нота: тихо и громко","same_pitch_loudness")
                audioButton("3. Высокий тихий и низкий громкий","pitch_loudness")
                button(activeContent,"Начать сравнения",true){stopLab();ear()}
            }
            "001.05-T02"->{
                midiPractice(4)
                add(activeContent,method001Plain("Сыграй две разные клавиши слева направо, затем две справа налево."),4)
            }
            "001.06-T01"->{
                val items=method001Objects(data.getJSONArray("keyboardQuestions"));var i=0;var correct=0
                fun groups(){
                    activeContent.removeAllViews()
                    if(i==items.size){save(if(correct==i)"correct" else "needs_review","Верно "+correct+" из "+i+".");return}
                    val q=items[i];val range=method001Ints(q.getJSONArray("range"))
                    add(activeContent,method001Plain("Найди группу из "+q.getInt("groupSize")+" чёрных клавиш."),4)
                    for(k in 0..1){
                        val keys=Method001Keys(this,range[0],range[1]);keys.marked=method001Ints(q.getJSONArray("choices").getJSONArray(k)).toSet()
                        add(activeContent,keys,2,70)
                        button(activeContent,if(k==0)"Верхний вариант" else "Нижний вариант"){if(k==q.getInt("correctIndex"))correct++;i++;groups()}
                    }
                }
                groups()
            }
            "001.06-T02"->midiPractice(7)
            "001.07-T01"->{
                fun chooseRange(){
                    activeContent.removeAllViews()
                    add(activeContent,method001Plain("Первую До нашли. Теперь посмотри на всю клавиатуру: сколько таких клавиш доступно?"),4)
                    audioButton("Послушать разные До","three_c")
                    button(activeContent,"Три или больше",true){
                        midiPractice(3,after={pass,_->
                            if(pass)save("practice_ok","Три разные До найдены слева направо.")
                            else feedback.text="Нужны три разные До по возрастанию."
                        })
                        add(activeContent,method001Plain("Сыграй три разные До слева направо."),4)
                    }
                    button(activeContent,"Только две"){
                        midiPractice(2,1,after={pass,_->
                            if(pass)save("range_limited","Две До найдены. Диапазон указан тобой; полное упражнение на три До не проверено.")
                            else feedback.text="Нужны две разные До слева направо."
                        })
                        add(activeContent,method001Plain("Сыграй две разные До слева направо."),4)
                    }
                    button(activeContent,"Только одна"){
                        save("range_limited","Одна До найдена. По твоему сообщению диапазон ограничен; полное упражнение не проверено.")
                    }
                }
                midiPractice(1,phase=2,after={pass,_->
                    if(pass){chooseRange();feedback.text="Верно, это До."}
                    else feedback.text="Найди белую клавишу сразу слева от двух чёрных."
                })
                add(activeContent,method001Plain("Сначала найди одну До."),4)
                audioButton("Послушать разные До","three_c")
            }
            "001.07-T02"->{
                val items=method001Objects(data.getJSONArray("noteSearchQuestions"));var i=0;var correct=0
                fun search(){
                    activeContent.removeAllViews()
                    if(i==items.size){save(if(correct==i)"correct" else "needs_review","Найдено "+correct+" из "+i+". До находится слева от пары чёрных.");return}
                    val q=items[i];val range=method001Ints(q.getJSONArray("range"))
                    add(activeContent,method001Plain(q.getString("prompt")),4)
                    add(activeContent,Method001Keys(this,range[0],range[1],pick={n->
                        if(n==q.getInt("target"))correct++
                        i++;search()
                    }),3,132)
                }
                search()
            }
            "001.07-T03"->midiPractice(1)
            "001.08-T01"->{
                // Two successful guided passes precede one unassisted rehearsal.
                var passIndex=0
                fun renderPass(){
                    val guided=passIndex<2
                    val currentPass=passIndex
                    lessonArtwork?.visibility=if(guided)View.VISIBLE else View.GONE
                    lessonExplanation?.visibility=if(guided)View.VISIBLE else View.GONE
                    midiPractice(8,after={passed,_->
                        if(currentPass==passIndex){
                            if(passed){
                                passIndex++
                                if(passIndex==3)save("practice_ok","Два прохода с подсказками и один без подсказок выполнены. Это тренировочный результат.")
                                else {
                                    renderPass()
                                    feedback.text=if(passIndex==2)"Два прохода верны. Теперь попробуй без рисунка и имён нот." else "Первый проход верен. Повтори ещё раз с подсказкой."
                                }
                            }else feedback.text=if(guided)"Вспомни пару чёрных клавиш и повтори весь проход." else "Попробуй ещё раз без подсказки. Если трудно, начни тренировку заново."
                        }
                    })
                    add(activeContent,method001Plain(if(guided)"Проход "+(passIndex+1)+" из 3 · с подсказками" else "Проход 3 из 3 · без подсказок",14f),4)
                    if(guided){
                        add(activeContent,method001Plain("Сначала отдельно Ре и Ми. Затем До–Ре–Ми и Ми–Ре–До."),4)
                        audioButton("Послушать движение вверх","cde_up")
                        audioButton("Послушать движение вниз","cde_down")
                    }else{
                        add(activeContent,method001Plain("Повтори весь рисунок по памяти: два отдельных звука, затем три вверх и три обратно."),4)
                        button(activeContent,"Вернуться к тренировке с подсказками"){
                            if(live()&&!finished&&!active){stopLab();passIndex=0;feedback.text="";renderPass()}
                        }
                    }
                }
                renderPass()
            }
            "001.09-T01"->midiPractice(5,hint=true)
            "001.09-T02"->{
                button(activeContent,"Кисть свободна, боли нет"){save("self_report","Самооценка сохранена. MIDI не определяет пальцы.")}
                button(activeContent,"Есть напряжение"){feedback.text="Остановись, отдохни и измени посадку."}
            }
            "001.10-T01"->{
                audioButton("Послушать мелодию","first_light")
                var phase=0
                fun runPhase(){
                    val currentPhase=phase
                    // The initial artwork contains the full answer; do not retain it in practice phases.
                    lessonExplanation?.visibility=View.GONE
                    lessonArtwork?.visibility=View.GONE
                    var heard=false
                    val title=listOf("Проход 1 из 3. С подсказкой","Проход 2 из 3. По именам: До Ре Ми Ре До","Проход 3 из 3. Послушай и повтори без карточек")[currentPhase]
                    midiPractice(5,hint=currentPhase==0,readyToPlay={currentPhase!=2||heard},after={pass,holdFeedback->
                        if(pass){
                            phase++
                            if(phase==3)save("practice_ok","Три тренировочных прохода выполнены. "+holdFeedback+" Длительность не влияет на зачёт.")
                            else {
                                runPhase()
                                feedback.text="Порядок верный. "+holdFeedback
                            }
                        }else {
                            heard=false
                            feedback.text=if(currentPhase==2)"Повтори прослушивание и попробуй снова." else "Повтори этот проход. Полностью отпускай клавиши."
                        }
                    })
                    add(activeContent,method001Plain(title),4)
                    if(currentPhase==2)button(activeContent,"Прослушать образец",true){
                        if(!active&&!finished&&live()){
                            heard=false
                            feedback.text="Слушай до конца."
                            ensureAudio(c){method001Audio(data,"first_light",onError={
                                if(live()&&!finished&&phase==currentPhase){
                                    heard=false
                                    feedback.text="Не удалось воспроизвести мелодию. Прослушай образец заново."
                                }
                            }){
                                if(live()&&!finished&&phase==currentPhase){heard=true;feedback.text="Теперь можно сыграть самостоятельно."}
                            }}
                        }
                    }
                }
                button(activeContent,"Начать тренировку",true){runPhase()}
            }
            "001.11-T01"->{
                controlCandidate("quiz"){v->controlTheory(v)}
            }
            "001.11-T02"->{
                fun fullRange(){
                    midiPractice(2)
                    add(activeContent,method001Plain("Найди две разные До в любой последовательности. Рисунок с ответом не показывается."),4)
                    button(activeContent,"На инструменте только одна До"){
                        if(live()&&!finished&&!active){
                            midiPractice(1,phase=1,after={passed,_->
                                if(passed)save("range_limited","Одна До найдена. Ограничение диапазона указано тобой; проверка двух разных До не выполнена.")
                                else feedback.text="Это не До. Попробуй снова."
                            })
                            add(activeContent,method001Plain("Сыграй одну доступную До. Это проверка с ограничением, не полный результат."),4)
                            button(activeContent,"Вернуться к двум До"){
                                if(live()&&!finished&&!active)fullRange()
                            }
                        }
                    }
                }
                fullRange()
            }
            "001.11-T03"->{
                controlCandidate("sequence"){v->
                    val target=method001Ints(v.getJSONArray("notes"))
                    if(target.size!=4||!ru.keyquest.core.Method001Logic.valid(target)){
                        feedback.text="Вариант повреждён. Практика не проверена."
                    }else{
                        midiPractice(4,target=target)
                        add(activeContent,method001Plain(target.joinToString(" · "){method001Name(it)},22f),4)
                        add(activeContent,method001Plain("Сыграй четыре звука без подсветки. Это тренировка, не независимый зачёт."),4)
                    }
                }
            }
            "001.12-T01"->{
                lessonArtwork?.visibility=View.GONE
                fun states(modes:Set<String>)=tasks.filter{it.getString("mode") in modes}.map{prefs.getString("state_"+it.getString("id"),"")?:""}
                fun section(title:String,values:List<String>,success:Set<String>){
                    val result=ru.keyquest.core.Method001Logic.tally(values,success)
                    add(activeContent,method001Plain(title,18f),8)
                    add(activeContent,method001Plain("Выполнено: "+result.completed+" из "+values.size+". Требуют повторения: "+result.review+". Ограничен диапазон: "+result.limited+". Не проверено: "+result.unchecked,14f),4)
                }
                section("Теория и слух",states(setOf("guided_quiz","guided_listening","theory_control_candidate")),setOf("correct"))
                val practice=states(setOf("physical_practice","rehearsal","retention_control_candidate","independent_control_candidate"))
                section("Игра на синтезаторе",practice,setOf("practice_ok","practice_only"))
                if(practice.none{it in setOf("practice_ok","practice_only","range_limited")})add(activeContent,method001Plain("Игра пока не проверена или нет завершённых MIDI-упражнений."),4)
                section("Подключение MIDI",states(setOf("device_diagnostic")),setOf("diagnostic_ok","practice_ok"))
                section("Необязательная проба клавиш",states(setOf("optional_physical_practice")),setOf("practice_ok"))
                section("Самопроверка посадки и пальцев",states(setOf("self_check")),setOf("self_report"))
                add(activeContent,method001Plain("Это промежуточные результаты. Они не подтверждают освоение курса. Самопроверка и диагностика не заменяют игру на инструменте.",14f),6)
                button(activeContent,"Сохранить итог"){save("viewed","Итог сохранён отдельно от основного курса.")}
            }
        }
        button(c,if(index==tasks.lastIndex)"К списку экранов" else "Дальше"){
            if(!finished){active=false;capture?.abort();save("not_checked","Задание оставлено непроверенным.")}
            if(prefs.edit().putInt("cursor",(index+1).coerceAtMost(tasks.lastIndex)).commit()){
                if(index==tasks.lastIndex)method001Intro()else method001Task(index+1)
            }else feedback.text="Не удалось сохранить позицию."
        }
        button(c,"К списку экранов"){active=false;capture?.abort();method001Intro()}
    }
