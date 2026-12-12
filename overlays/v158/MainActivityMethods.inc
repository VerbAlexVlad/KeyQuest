    private fun methodCourseData(file:String):org.json.JSONObject =
        assets.open("methodcourse/"+file+".json").bufferedReader(Charsets.UTF_8).use{org.json.JSONObject(it.readText())}
    private fun methodCoursePrefs()=getSharedPreferences("methodcourse_preview_v1",MODE_PRIVATE)
    private fun methodCourseNavigationPrefs()=getSharedPreferences("methodcourse_navigation_v1",MODE_PRIVATE)
    private fun method001ObjectsForProgress(a:org.json.JSONArray):List<String> = List(a.length()){a.getString(it)}
    private fun methodCourseProgress(id:String,taskIds:List<String>):ru.keyquest.core.MethodCourseLogic.Progress {
        val prefs=if(id=="001")method001Prefs() else methodCoursePrefs()
        return ru.keyquest.core.MethodCourseLogic.progress(taskIds.distinct().map{prefs.getString("state_"+it,null)})
    }
    private fun methodCourseScoredIds(lesson:String):List<String>{
        if(lesson=="001")return method001Objects(method001Data().getJSONArray("tasks"))
            .filter{it.getString("mode") in setOf("guided_quiz","guided_listening","physical_practice","rehearsal")}
            .map{it.getString("id")}
        val entry=method001Objects(methodCourseData("index").getJSONArray("blocks")).flatMap{method001Objects(it.getJSONArray("lessons"))}.first{it.getString("id")==lesson}
        return method001ObjectsForProgress(entry.getJSONArray("scoredTrainingIds"))
    }
    private fun methodCourseTrainingStates(lesson:String,ids:List<String>):Map<String,String?>{
        val prefs=if(lesson=="001")method001Prefs() else methodCoursePrefs()
        return ids.associateWith{prefs.getString("state_"+it,null)}
    }
    private fun methodCourseTrainingRating(lesson:String,ids:List<String>)=
        ru.keyquest.core.MethodCourseLogic.trainingRating(ids,methodCourseTrainingStates(lesson,ids))
    private fun methodCourseStarText(r:ru.keyquest.core.MethodCourseLogic.TrainingRating):String=
        if(r.available==0)"Тренировки ещё не подключены" else "★".repeat(r.stars)+"☆".repeat(3-r.stars)+" · "+r.passed+"/"+r.available+" тренировок"
    // The production route has no free-mode switch. This private fixture is only
    // set by instrumentation tests which exercise isolated historic task UIs.
    private var methodCourseUiFixture=false
    private fun methodStagePrefs()=getSharedPreferences("methodcourse_stage_order_v1",MODE_PRIVATE)
    private fun methodRouteTokens():List<String> = method001Objects(methodCourseData("index").getJSONArray("blocks")).flatMap{block->
        method001Objects(block.getJSONArray("lessons")).flatMap{l->
            val id=l.getString("id")
            if(l.optBoolean("guardian"))listOf(id,"g:"+id) else listOf(id)
        }
    }
    private fun methodRouteDone(token:String):Boolean{
        if(!token.startsWith("g:"))return methodStagePrefs().getBoolean("lesson_"+token,false)
        val id=token.removePrefix("g:")
        val tasks=methodGuardianData(id)?.let{method001Objects(it.getJSONArray("tasks"))}?:return false
        val ids=tasks.map{it.getString("id")}
        return ru.keyquest.core.MethodCourseLogic.guardianReady(ids,ids.associateWith{methodGuardianState(id,it)})
    }
    private fun methodRouteBlocker(token:String):String?{
        if(methodCourseUiFixture)return null
        val route=methodRouteTokens()
        return ru.keyquest.core.MethodCourseLogic.sequenceBlocker(token,route,route.filter{methodRouteDone(it)}.toSet())
    }
    private fun methodRouteTitle(token:String):String{
        val id=token.removePrefix("g:")
        val l=method001Objects(methodCourseData("index").getJSONArray("blocks")).flatMap{method001Objects(it.getJSONArray("lessons"))}.firstOrNull{it.getString("id")==id}
        return if(token.startsWith("g:"))"Страж мира" else l?.optString("title")?:id
    }
    private fun methodOpenRoute(token:String){
        if(!methodRequireRoute(token))return
        if(token.startsWith("g:"))methodGuardian(token.removePrefix("g:"))
        else if(token=="001")method001Intro() else methodCourseLesson(token)
    }
    private fun methodRequireRoute(token:String):Boolean{
        val blocker=methodRouteBlocker(token)?:return true
        android.app.AlertDialog.Builder(this).setTitle("Сначала пройди предыдущий уровень")
            .setMessage(methodRouteTitle(blocker)+". Уровни открываются строго по порядку.")
            .setPositiveButton("К открытому уровню"){_,_->methodOpenRoute(blocker)}
            .setNegativeButton("Закрыть",null).show()
        return false
    }
    private fun methodStageDone(id:String,index:Int)=methodStagePrefs().getBoolean("stage_"+id+"_"+index,false)
    private fun methodStageBlocker(id:String,index:Int):Int{
        if(methodCourseUiFixture)return -1
        return (0 until index).firstOrNull{!methodStageDone(id,it)}?:-1
    }
    private fun methodRequireStage(id:String,index:Int):Boolean{
        if(!methodRequireRoute(id))return false
        val missing=methodStageBlocker(id,index)
        if(missing<0)return true
        android.app.AlertDialog.Builder(this).setTitle("Этап закрыт")
            .setMessage("Сначала заверши этап "+(missing+1)+".")
            .setPositiveButton("К этапу "+(missing+1)){_,_->if(id=="001")method001OpenStage(missing) else methodCourseScreen(id,missing)}
            .setNegativeButton("Закрыть",null).show()
        return false
    }
    private fun methodMarkStage(id:String,index:Int,total:Int):Boolean{
        if(index !in 0 until total||!methodRequireStage(id,index))return false
        if(methodCourseUiFixture)return true
        val edit=methodStagePrefs().edit().putBoolean("stage_"+id+"_"+index,true)
        if((0 until total).all{it==index||methodStageDone(id,it)})edit.putBoolean("lesson_"+id,true)
        return edit.commit()
    }
    private fun methodStageTile(parent:android.widget.LinearLayout,number:Int,title:String,done:Boolean,open:Boolean,tagValue:String,action:()->Unit){
        val row=if(parent.childCount>0&&number%2==0)parent.getChildAt(parent.childCount-1) as? android.widget.LinearLayout else null
        val line=row?:android.widget.LinearLayout(this).apply{
            orientation=android.widget.LinearLayout.HORIZONTAL
            parent.addView(this,android.widget.LinearLayout.LayoutParams(-1,-2))
        }
        // Keep equal columns even when the last row has one tile.
        if(row!=null&&line.childCount==2)line.removeViewAt(1)
        val tile=android.widget.LinearLayout(this).apply{
            orientation=android.widget.LinearLayout.VERTICAL
            gravity=android.view.Gravity.CENTER
            minimumHeight=dp(106)
            setPadding(dp(9),dp(9),dp(9),dp(9))
            background=android.graphics.drawable.GradientDrawable(android.graphics.drawable.GradientDrawable.Orientation.TOP_BOTTOM,
                if(done||open)intArrayOf(0xff344762.toInt(),0xff152439.toInt()) else intArrayOf(0xff29384f.toInt(),0xff121c2d.toInt())).apply{
                cornerRadius=dp(15).toFloat();setStroke(dp(1),if(done||open)gold else 0xff668bb8.toInt())
            }
            tag=tagValue
            contentDescription="Этап "+number+" · "+title+" · "+(if(done)"пройден" else if(open)"доступен" else "закрыт")
            isClickable=true;isFocusable=true
            addView(text(number.toString(),18,if(open||done)gold else muted,true).apply{gravity=android.view.Gravity.CENTER},android.widget.LinearLayout.LayoutParams(-1,-2))
            addView(text(title,14,white,true).apply{gravity=android.view.Gravity.CENTER},android.widget.LinearLayout.LayoutParams(-1,-2))
            addView(text(if(done)"✓ Пройден" else if(open)"▶ Открыть" else "🔒 Закрыт",12,if(open||done)gold else muted,true).apply{gravity=android.view.Gravity.CENTER},android.widget.LinearLayout.LayoutParams(-1,-2))
            setOnClickListener{action()}
        }
        line.addView(tile,android.widget.LinearLayout.LayoutParams(0,-2,1f).apply{setMargins(dp(4),dp(4),dp(4),dp(4))})
        if(number%2==1)line.addView(View(this),android.widget.LinearLayout.LayoutParams(0,1,1f).apply{setMargins(dp(4),0,dp(4),0)})
    }
    private fun method001TaskDone(t:org.json.JSONObject):Boolean{
        val state=method001Prefs().getString("state_"+t.getString("id"),null)
        // Optional try-out can be skipped explicitly; never count that as MIDI success.
        return if(t.getString("mode")=="optional_physical_practice")state!=null
        else ru.keyquest.core.MethodCourseLogic.stageEvidence(state)
    }
    private fun method001OpenStage(index:Int){
        val data=method001Data()
        val screens=method001Objects(data.getJSONArray("screens"))
        if(index !in screens.indices||!methodRequireStage("001",index))return
        val tasks=method001Objects(data.getJSONArray("tasks"))
        val indices=tasks.indices.filter{tasks[it].getString("screen")==screens[index].getString("id")}
        if(indices.isNotEmpty())method001Task(indices.firstOrNull{!method001TaskDone(tasks[it])}?:indices.first())
    }
    private fun methodTaskEvidence(t:org.json.JSONObject):Boolean{
        val id=t.getString("id")
        val wp=getSharedPreferences("methodcourse_source_workshop_v1",MODE_PRIVATE)
        val cp=getSharedPreferences("methodcourse_control_preview_v1",MODE_PRIVATE)
        if(t.has("controlPreview")){
            val variants=method001Objects(t.getJSONObject("controlPreview").getJSONArray("variants"))
            return variants.any{cp.getString("result_"+it.getString("id"),null)=="passed"}||
                cp.getString("rehearsal_pass_"+id,null)=="passed"
        }
        if(t.has("workshop")){
            val w=t.getJSONObject("workshop")
            if(w.optBoolean("control")){
                val reserves=w.optJSONArray("quizReserves")?.let{method001Objects(it)}?:emptyList()
                if(reserves.any{wp.getString("quiz_reserve_result_"+it.getString("id"),null)=="passed"})return true
                if(wp.getString("first_control_outcome_"+id,null)=="passed"||wp.getString("last_control_outcome_"+id,null)=="passed")return true
            }
            val outcome=wp.getString("stage_workshop_outcome_"+id,null)
            return outcome=="passed"||((outcome==null||outcome=="report_only")&&wp.contains("report_"+id)&&methodStagePrefs().getBoolean("manual_"+id,false))
        }
        return ru.keyquest.core.MethodCourseLogic.stageEvidence(methodCoursePrefs().getString("state_"+id,null))
    }
    private fun methodManualReviewAvailable(t:org.json.JSONObject):Boolean{
        if(!t.has("workshop"))return false
        val wp=getSharedPreferences("methodcourse_source_workshop_v1",MODE_PRIVATE)
        val id=t.getString("id")
        val outcome=wp.getString("stage_workshop_outcome_"+id,null)
        return wp.contains("report_"+id)&&(outcome==null||outcome=="report_only")
    }
    private fun methodCourseSequential()=!methodCourseUiFixture
    private fun methodCourseRequireAccess(lesson:String)=methodRequireRoute(lesson)
    private fun methodGuardianPrefs()=getSharedPreferences("methodcourse_guardians_v1",MODE_PRIVATE)
    private fun methodGuardianData(id:String):org.json.JSONObject? =
        method001Objects(methodCourseData("index").getJSONArray("guardians")).firstOrNull{it.getString("id")==id}
    private fun methodGuardianState(guardian:String,task:String):String? =
        methodGuardianPrefs().getString(ru.keyquest.core.MethodCourseLogic.guardianResultKey(guardian,task),null)
    private fun methodGuardian(id:String){
        val g=methodGuardianData(id)?:return
        if(!methodRequireRoute("g:"+id))return
        methodCourseRememberLesson(id)
        routedPage({methodGuardian(id)},false,"methodGuardian","Страж мира",g.getString("block"))
        val c=card()
        add(c,method001Plain(g.getString("title"),22f),4)
        add(c,method001Plain("Повтори изученное. Здесь отдельные тренировочные результаты, без независимого зачёта.",15f),4)
        val tasks=method001Objects(g.getJSONArray("tasks"))
        val ids=tasks.map{it.getString("id")}
        val states=ids.associateWith{methodGuardianState(id,it)}
        val passed=ids.count{ru.keyquest.core.MethodCourseLogic.trainingPassed(states[it])}
        add(c,method001Plain("Выполнено "+passed+" из "+ids.size,16f),4)
        val ready=ru.keyquest.core.MethodCourseLogic.guardianReady(ids,states)
        val status=method001Plain(if(tasks.isEmpty())"Интерактивная репетиция ещё не подключена." else if(ready)"Репетиции выполнены. Итоговый контроль ещё не подключён." else "Выполни каждую тренировку на этом экране.",14f)
        status.tag="method-guardian-status"
        add(c,status,4)
        val grid=col();add(c,grid,4)
        for((i,task) in tasks.withIndex()){
            val taskId=task.getString("id")
            val kind=when(task.getString("kind")){"midi"->"MIDI";"ear"->"Слух и диктант";else->"Теория"}
            val done=ru.keyquest.core.MethodCourseLogic.trainingPassed(states[taskId])
            val open=ids.take(i).all{ru.keyquest.core.MethodCourseLogic.trainingPassed(states[it])}
            methodStageTile(grid,i+1,kind+" · "+task.getString("title"),done,open,"method-guardian-task-"+i){
                if(open||methodCourseUiFixture)methodCourseRunTask(task.getString("lesson"),task.getInt("screen"),task.getInt("task"),id)
                else android.app.AlertDialog.Builder(this).setTitle("Этап закрыт").setMessage("Сначала заверши предыдущую тренировку Стража.").setPositiveButton("Закрыть",null).show()
            }
        }
        button(c,"Итоговое занятие",true){methodCourseLesson(id)}.tag="method-guardian-lesson"
        button(c,"Все миры"){methodCourseIntro()}
        if(!methodCourseUiFixture){
            val hint=methodHandsHint(c,if(ready)"Нажми любую клавишу, чтобы продолжить" else "Нажми любую клавишу для следующей тренировки Стража"){methodHandsAdvanceGuardian(id)}
            methodHandsInstall({true}){hint.performClick()}
            if(midi.ready){val gen=pageGeneration;hint.postDelayed({if(gen==pageGeneration&&midi.ready&&hasWindowFocus())hint.performClick()},300)}
        }
    }
    private fun methodCourseOpenTraining(lesson:String,taskId:String){
        if(!methodCourseRequireAccess(lesson))return
        if(lesson=="001"){
            val tasks=method001Objects(method001Data().getJSONArray("tasks"))
            val i=tasks.indexOfFirst{it.getString("id")==taskId}
            if(i>=0){method001Intro();method001Task(i);return}
        }else{
            val screens=method001Objects(methodCourseData(lesson).getJSONArray("screens"))
            for((i,screen) in screens.withIndex()){
                val j=method001Objects(screen.getJSONArray("tasks")).indexOfFirst{it.getString("id")==taskId}
                if(j>=0){methodCourseLesson(lesson);methodCourseScreen(lesson,i);methodCourseTask(lesson,i,j);return}
            }
        }
        methodCourseIntro()
    }
    private fun methodCourseProgressText(p:ru.keyquest.core.MethodCourseLogic.Progress):String =
        "Тренировки: MIDI "+p.midi+" · теория и слух "+p.theory+" · ознакомление "+p.listening+" · повторить "+p.review
    private fun methodCourseRememberLesson(id:String){
        methodCourseNavigationPrefs().edit().putString("last_lesson",id).apply()
    }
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
        add(c,method001Plain("153 занятия · 660 экранов. В первом и втором уроках есть интерактивные задания; ещё "+data.getInt("pitchDrills")+" тренировок высоты, "+data.getInt("timedDrills")+" упражнений ритма и "+data.getInt("chordDrills")+" упражнений совместного нажатия. Слух, теория и диктанты: "+(data.getInt("theory_drill")+data.getInt("ear_drill")+data.getInt("echo_drill")+data.getInt("dictation_drill"))+" тренировок, "+data.getInt("audio_example")+" звуковых примеров. Это дополнительная практика, а не полный зачёт. Старый прогресс не изменяется."),8)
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
            val label=when(id){"001","002"->" · тренировка";else->{val n=l.optInt("pitchDrills")+l.optInt("timedDrills")+l.optInt("chordDrills")+listOf("theory_drill","ear_drill","echo_drill","dictation_drill","audio_example").sumOf{l.optInt(it)};if(n>0)" · упражнения: "+n else " · материалы"}}
            button(c,l.getString("title")+label){if(id=="001")method001Intro()else methodCourseLesson(id)}
        }
        button(c,"Все миры"){methodCourseIntro()}
    }
    private fun methodCourseLesson(id:String){
        if(!methodCourseRequireAccess(id))return
        val l=methodCourseData(id)
        methodCourseRememberLesson(id)
        routedPage({methodCourseLesson(id)},false,"methodCourseLesson",l.getString("title"),"Новый курс")
        val c=card()
        val screens=method001Objects(l.getJSONArray("screens"))
        val taskIds=screens.flatMap{method001Objects(it.getJSONArray("tasks"))}.map{it.getString("id")}
        add(c,method001Plain(methodCourseProgressText(methodCourseProgress(id,taskIds)),14f),4)
        val workshopPrefs=getSharedPreferences("methodcourse_source_workshop_v1",MODE_PRIVATE)
        val trainingPrefs=methodCoursePrefs()
        val followUps=screens.flatMapIndexed{si,s->method001Objects(s.getJSONArray("tasks")).mapIndexedNotNull{ti,t->
            val tid=t.getString("id")
            val recall=t.optBoolean("recallPractice")
            val score=t.has("supplement")
            if(recall||score)Triple(si,ti,t)else null
        }}
        val followDone=followUps.count{(_,_,t)->val tid=t.getString("id");if(t.optBoolean("recallPractice"))trainingPrefs.getString("recall_"+tid,null)=="pitch_drill_ok" else workshopPrefs.getString("supplement_state_"+tid,null)=="passed"}
        if(followUps.isNotEmpty()){
            add(c,method001Plain("Дополнительная практика: "+followDone+"/"+followUps.size+" · без подсветки и по нотам.",14f),4)
            val pending=followUps.firstOrNull{(_,_,t)->
                val tid=t.getString("id")
                val recall=t.optBoolean("recallPractice")
                methodStageBlocker(id,followUps.first{it.third==t}.first)<0&&ru.keyquest.core.MethodCourseLogic.trainingPassed(trainingPrefs.getString("state_"+tid,null))&&
                    if(recall)trainingPrefs.getString("recall_"+tid,null)!="pitch_drill_ok" else workshopPrefs.getString("supplement_state_"+tid,null)!="passed"
            }
            if(pending!=null)button(c,"Следующая самостоятельная тренировка",true){
                val(si,ti,t)=pending
                if(methodRequireStage(id,si)){methodCourseScreen(id,si);methodCourseRunTask(id,si,ti,null,t.has("supplement"),t.optBoolean("recallPractice"))}
            }.tag="method-next-followup"
        }
        val controls=screens.flatMap{method001Objects(it.getJSONArray("tasks"))}.filter{it.has("controlPreview")||it.optJSONObject("workshop")?.optBoolean("control")==true}
        if(controls.isNotEmpty()){
            val cp=getSharedPreferences("methodcourse_control_preview_v1",MODE_PRIVATE)
            val recorded=controls.count{t->
                if(t.has("controlPreview"))method001Objects(t.getJSONObject("controlPreview").getJSONArray("variants")).any{cp.contains("result_"+it.getString("id"))}
                else workshopPrefs.getString("first_control_"+t.getString("id"),null)=="recorded"
            }
            add(c,method001Plain("Контроль: локальные отчёты "+recorded+"/"+controls.size+". Это не итоговый зачёт.",14f),4)
        }
        val scoredIds=methodCourseScoredIds(id)
        val rating=methodCourseTrainingRating(id,scoredIds)
        add(c,method001Plain(methodCourseStarText(rating),16f),4)
        add(c,method001Plain("Звёзды относятся только к доступным тренировкам, не к полному прохождению урока.",13f),4)
        val currentStage=screens.indices.firstOrNull{!methodStageDone(id,it)}?:screens.lastIndex
        if(currentStage>=0)button(c,"Следующая тренировка",true){methodCourseScreen(id,currentStage)}.tag="method-next-training"
        if(screens.isNotEmpty()){
            val cursor=screens.indices.firstOrNull{!methodStageDone(id,it)}?:screens.lastIndex
            button(c,"Продолжить с этапа "+(cursor+1),true){methodCourseScreen(id,cursor)}.tag="method-resume-screen"
        }
        val grid=col();add(c,grid,4)
        for((i,s) in screens.withIndex()){
            methodStageTile(grid,i+1,s.getString("title"),methodStageDone(id,i),methodStageBlocker(id,i)<0,"method-screen-"+i){methodCourseScreen(id,i)}
        }
        button(c,"Все миры"){methodCourseIntro()}
        if(!methodCourseUiFixture&&currentStage>=0){
            val hint=methodHandsHint(c,"Нажми любую клавишу, чтобы начать этап "+(currentStage+1)){methodCourseScreen(id,currentStage)}
            methodHandsInstall({true}){hint.performClick()}
        }
    }
    private fun methodCourseScreen(id:String,index:Int){
        if(!methodRequireStage(id,index))return
        val l=methodCourseData(id)
        val screens=method001Objects(l.getJSONArray("screens"))
        if(index !in screens.indices)return
        val s=screens[index]
        methodCourseNavigationPrefs().edit().putString("last_lesson",id).putInt("screen_"+id,index).apply()
        routedPage({methodCourseScreen(id,index)},false,"methodCourseScreen",s.getString("title"),"Экран "+(index+1)+" из "+screens.size)
        val c=card()
        methodHandsTop(c,l.getString("title")+" / Этап "+(index+1)){methodCourseLesson(id)}
        val copy=s.getString("text")
        val explanation=if(copy.isNotBlank())methodCourseExplanation(s) else method001Plain("На этом этапе нет отдельного объяснения.",15f)
        add(c,explanation,8)
        val art=if(id=="002"&&index in 0..3){
            val labels=if(index==0)setOf(0,2,4) else setOf(0,2,4,5,7,9,11)
            Method001Keys(this,60,83,labels).also{add(c,it,4,120)}
        }else null
        val stagePanel=col();add(c,stagePanel,4)
        val tasks=method001Objects(s.getJSONArray("tasks"))
        for((i,t) in tasks.withIndex()){
            if(t.has("controlPreview")){
                val p=getSharedPreferences("methodcourse_control_preview_v1",MODE_PRIVATE)
                val variants=method001Objects(t.getJSONObject("controlPreview").getJSONArray("variants"))
                val done=variants.count{p.contains("result_"+it.getString("id"))}
                val shown=variants.count{p.contains("shown_"+it.getString("id"))}
                button(stagePanel,(i+1).toString()+". Самостоятельная проверка · "+done+" отчётов · "+(variants.size-shown)+" новых"){methodCourseTask(id,index,i)}
            }else if(t.has("workshop")){
                val w=t.getJSONObject("workshop")
                val label=when(w.getString("kind")){"score"->if(w.optBoolean("demoOnly"))"Нотный пример" else "Ноты и MIDI";"cards"->"MIDI-карточки";"aural"->"Слух и MIDI";"project"->"Концертная мастерская";"builder"->"Музыкальный конструктор";"checklist"->"Самопроверка";"diagnostic"->"MIDI-диагностика";"form"->"Симулятор формы";"listen"->"Слушай и сравнивай";"reading"->"Чтение нот";"pulseTap"->"Пульс и касания";"rhythmDictation"->"Ритмический диктант";"freeMidi"->"Свободная MIDI-практика";"summary"->"Отчёт по заданиям";"studio"->"Творческая мастерская";else->"Проверка теории"}
                val wp=getSharedPreferences("methodcourse_source_workshop_v1",MODE_PRIVATE)
                val taskId=t.getString("id")
                val hasReport=wp.contains("report_"+taskId)
                val outcome=wp.getString("first_control_outcome_"+taskId,null)
                val suffix=if(w.optBoolean("control")&&outcome!=null)" · первый: "+ru.keyquest.core.MethodCourseLogic.localOutcomeLabel(outcome) else if(hasReport)" · есть отчёт" else ""
                button(stagePanel,(i+1).toString()+". "+label+(if(w.optBoolean("control"))" · пробная" else "")+suffix){methodCourseTask(id,index,i)}
            }else if(t.getBoolean("ready")){
                val mode=t.getString("mode")
                val label=when{
                    mode.contains("listening")->"Слух"
                    mode.contains("demonstration")->"Послушать пример"
                    mode.contains("physical")->"Играть на синтезаторе"
                    else->"Проверить себя"
                }
                val state=methodCoursePrefs().getString("state_"+t.getString("id"),null)
                button(stagePanel,(i+1).toString()+". "+label+when(state){"practice_ok","quiz_ok","listened"->" · выполнено";"needs_review"->" · повторить";else->""}){methodCourseTask(id,index,i)}
            }else if(t.optString("adapter")=="pitch_drill"){
                val done=methodCoursePrefs().getString("state_"+t.getString("id"),null)=="pitch_drill_ok"
                button(stagePanel,(i+1).toString()+". Тренировка высоты"+if(done)" · выполнена" else ""){methodCourseTask(id,index,i)}
                add(stagePanel,method001Plain("Дополнительная практика; не полная проверка исходного задания.",13f),3)
            }else if(t.optString("adapter") in setOf("timed_drill","chord_drill")){
                val timed=t.getString("adapter")=="timed_drill"
                val done=methodCoursePrefs().getString("state_"+t.getString("id"),null)==(if(timed)"timed_drill_ok" else "chord_drill_ok")
                val label=if(timed)"Ритм и длительности" else "Одновременное нажатие"
                button(stagePanel,(i+1).toString()+". "+label+if(done)" · выполнено" else ""){methodCourseTask(id,index,i)}
                add(stagePanel,method001Plain("Дополнительная MIDI-практика, без зачёта исходного задания.",13f),3)
            }else if(t.optString("adapter") in setOf("creative_editor","creative_play","creative_record","creative_compare","creative_quantize","creative_portfolio")){
                val label=when(t.getString("adapter")){"creative_editor"->"Музыкальный редактор";"creative_play"->"Сыграть свою мелодию";"creative_record"->"Запись MIDI";"creative_compare"->"Сравнить дубли";"creative_quantize"->"Предпросмотр квантования";else->"Мои работы"}
                button(stagePanel,(i+1).toString()+". "+label){methodCourseTask(id,index,i)}
            }else if(t.optString("adapter") in setOf("staff_drill","rhythm_builder","manual_review")){
                val type=t.getString("adapter")
                val state=methodCoursePrefs().getString("state_"+t.getString("id"),null)
                val label=when(type){"staff_drill"->"Нотный стан";"rhythm_builder"->"Конструктор длительностей";else->"Самопроверка и заметка"}
                val suffix=if(type=="manual_review"){if(state=="self_report")" · заметка сохранена" else ""}else if(ru.keyquest.core.MethodCourseLogic.trainingPassed(state))" · выполнено" else ""
                button(stagePanel,(i+1).toString()+". "+label+suffix){methodCourseTask(id,index,i)}
            }else if(t.optString("adapter")=="pedal_drill"){
                val done=methodCoursePrefs().getString("state_"+t.getString("id"),null)=="pedal_drill_ok"
                button(stagePanel,(i+1).toString()+". Педаль сустейна"+if(done)" · выполнено" else ""){methodCourseTask(id,index,i)}
            }else if(t.optString("adapter")=="articulation_drill"){
                val done=methodCoursePrefs().getString("state_"+t.getString("id"),null)=="articulation_drill_ok"
                button(stagePanel,(i+1).toString()+". "+(if(t.getJSONObject("payload").getString("kind")=="legato")"Легато" else "Стаккато")+if(done)" · выполнено" else ""){methodCourseTask(id,index,i)}
            }else if(t.optString("adapter") in setOf("velocity_drill","velocity_calibration")){
                val type=t.getString("adapter")
                val label=if(type=="velocity_drill")"Динамика на синтезаторе" else "Проверка чувствительности клавиш"
                button(stagePanel,(i+1).toString()+". "+label){methodCourseTask(id,index,i)}
            }else if(t.optString("adapter") in setOf("theory_drill","ear_drill","echo_drill","dictation_drill","audio_example")){
                val type=t.getString("adapter")
                val label=when(type){"theory_drill"->"Теория";"ear_drill"->"Слух";"echo_drill"->"Повтори на синтезаторе";"audio_example"->"Послушать пример";else->"Музыкальный диктант"}
                val done=methodCoursePrefs().getString("state_"+t.getString("id"),null)==type+"_ok"
                button(stagePanel,(i+1).toString()+". "+label+if(done)" · выполнено" else ""){methodCourseTask(id,index,i)}
            }else add(stagePanel,method001Plain("Задание "+(i+1)+" · интерактивная часть ещё не подключена",14f),4)
            if(t.has("supplement")){
                val state=getSharedPreferences("methodcourse_source_workshop_v1",MODE_PRIVATE).getString("supplement_state_"+t.getString("id"),null)
                button(stagePanel,"По нотам · дополнительная практика "+(i+1)+(if(state==null)"" else " · "+ru.keyquest.core.MethodCourseLogic.localOutcomeLabel(state))){methodCourseRunTask(id,index,i,null,true)}
            }
            if(t.optBoolean("recallPractice")&&methodCoursePrefs().getString("state_"+t.getString("id"),null)=="pitch_drill_ok"){
                val recalled=methodCoursePrefs().getString("recall_"+t.getString("id"),null)=="pitch_drill_ok"
                button(stagePanel,"Без подсветки · упражнение "+(i+1)+(if(recalled)" · выполнено" else "")){methodCourseRunTask(id,index,i,null,false,true)}
            }
        }
        for(t in tasks.filter{!methodTaskEvidence(it)&&methodManualReviewAvailable(it)}){
            val tid=t.getString("id")
            button(stagePanel,"Самопроверка задания "+(tasks.indexOf(t)+1)){
                val wp=getSharedPreferences("methodcourse_source_workshop_v1",MODE_PRIVATE)
                android.app.AlertDialog.Builder(this).setTitle("Проверь результат")
                    .setMessage((wp.getString("report_"+tid,"")?:"")+"\n\nПодтверди только если выполнил исходные условия. Это личная самопроверка, а не автоматический зачёт.")
                    .setPositiveButton("Условия выполнены"){_,_->if(methodStagePrefs().edit().putBoolean("manual_"+tid,true).commit())methodCourseScreen(id,index)}
                    .setNegativeButton("Повторить",null).show()
            }
        }
        val incomplete=tasks.indices.filter{!methodTaskEvidence(tasks[it])}
        add(stagePanel,method001Plain(if(incomplete.isEmpty())"Все обязательные задания этапа выполнены или проверены самостоятельно." else "Осталось выполнить задания: "+incomplete.joinToString(", "){(it+1).toString()}+".",14f),4)
        button(stagePanel,if(index+1<screens.size)"Завершить этап и продолжить" else "Завершить уровень",true){
            if(!methodCourseUiFixture&&tasks.any{!methodTaskEvidence(it)}){
                android.app.AlertDialog.Builder(this).setTitle("Этап ещё не пройден").setMessage("Сначала выполни все задания этого этапа.").setPositiveButton("Понятно",null).show()
            }else if(methodMarkStage(id,index,screens.size)){
                if(index+1<screens.size)methodCourseScreen(id,index+1)else methodCourseIntro()
            }
        }.tag="method-complete-stage"
        if(methodCourseUiFixture){
            if(index>0)button(stagePanel,"Предыдущий экран"){methodCourseScreen(id,index-1)}
            button(stagePanel,"К списку экранов"){methodCourseLesson(id)}
        }else methodHandsTheory(c,explanation,art,stagePanel,id+":"+index){
            val pending=tasks.indexOfFirst{!methodTaskEvidence(it)}
            if(pending>=0&&methodManualReviewAvailable(tasks[pending])){
                val t=tasks[pending];val tid=t.getString("id")
                val wp=getSharedPreferences("methodcourse_source_workshop_v1",MODE_PRIVATE)
                stagePanel.visibility=View.GONE
                val reviewPanel=col();add(c,reviewPanel,6)
                add(reviewPanel,method001Plain("Самопроверка задания "+(pending+1),18f),4)
                add(reviewPanel,method001Plain(wp.getString("report_"+tid,"")?:"",15f),4)
                add(reviewPanel,method001Plain("Подтверди только если выполнил исходные условия. Это личная самопроверка, а не автоматический зачёт.",14f),4)
                fun confirm(){
                    if(methodStagePrefs().edit().putBoolean("manual_"+tid,true).commit())methodCourseScreen(id,index)
                }
                val yes=button(reviewPanel,"Условия выполнены"){confirm()}
                val repeat=button(reviewPanel,"Повторить задание"){methodCourseTask(id,index,pending)}
                yes.setCompoundDrawables(methodAnswerKey(false),null,null,null);yes.compoundDrawablePadding=dp(12)
                repeat.setCompoundDrawables(methodAnswerKey(true),null,null,null);repeat.compoundDrawablePadding=dp(12)
                methodHandsHint(c,"Выбери ответ клавишей указанного цвета"){}
                methodHandsInstall({true}){note->if(ru.keyquest.core.MethodCourseLogic.navigationChoice(note,2)==0)confirm()else methodCourseTask(id,index,pending)}
            }else{
                val hint=methodHandsHint(c,"Нажми любую клавишу, чтобы продолжить обучение"){
                    val next=tasks.indexOfFirst{!methodTaskEvidence(it)}
                    if(next>=0)methodCourseTask(id,index,next)
                    else if(methodMarkStage(id,index,screens.size)){
                        if(index+1<screens.size)methodCourseScreen(id,index+1)else methodCourseIntro()
                    }
                }
                methodHandsInstall({true}){hint.performClick()}
                // The next task opens only on an explicit key/touch after reading.
            }
        }
    }
    private fun methodCourseTask(lesson:String,screenIndex:Int,taskIndex:Int){
        methodCourseRunTask(lesson,screenIndex,taskIndex,null)
    }
    private fun methodCourseRunTask(lesson:String,screenIndex:Int,taskIndex:Int,guardian:String?,supplement:Boolean=false,pitchRecall:Boolean=false){
        if(!methodRequireStage(lesson,screenIndex))return
        if(guardian!=null){
            val g=methodGuardianData(guardian)?:return
            if(!methodRequireRoute("g:"+guardian))return
            val list=method001Objects(g.getJSONArray("tasks"))
            val i=list.indexOfFirst{it.getString("lesson")==lesson&&it.getInt("screen")==screenIndex&&it.getInt("task")==taskIndex}
            if(i<0||(!methodCourseUiFixture&&list.take(i).any{!ru.keyquest.core.MethodCourseLogic.trainingPassed(methodGuardianState(guardian,it.getString("id")))}))return
        }
        val screen=methodCourseData(lesson).getJSONArray("screens").getJSONObject(screenIndex)
        val t=screen.getJSONArray("tasks").getJSONObject(taskIndex)
        val id=t.getString("id")
        if(supplement){
            if(guardian==null&&t.has("supplement"))methodSourceWorkshop(lesson,screenIndex,taskIndex,t,true)
            return
        }
        if(pitchRecall&&(guardian!=null||!t.optBoolean("recallPractice")||methodCoursePrefs().getString("state_"+id,null)!="pitch_drill_ok"))return
        if(t.has("controlPreview")&&guardian==null){methodControlPreview(lesson,screenIndex,taskIndex,t);return}
        if(t.has("workshop")&&guardian==null){methodSourceWorkshop(lesson,screenIndex,taskIndex,t);return}
        if(!t.getBoolean("ready")&&t.optString("adapter") !in setOf("pitch_drill","timed_drill","chord_drill","theory_drill","ear_drill","echo_drill","dictation_drill","audio_example","velocity_drill","velocity_calibration","articulation_drill","pedal_drill","staff_drill","rhythm_builder","manual_review","creative_editor","creative_play","creative_record","creative_compare","creative_quantize","creative_portfolio")){methodCourseScreen(lesson,screenIndex);return}
        var p=t.getJSONObject("payload")
        routedPage({methodCourseRunTask(lesson,screenIndex,taskIndex,guardian,false,pitchRecall)},false,"methodCourseTask",screen.getString("title"),if(pitchRecall)"Без подсветки · учебная практика" else if(guardian==null)"Учебная практика · без зачёта" else "Страж · повторная тренировка")
        val gen=pageGeneration
        val c=card();val body=col();val info=method001Plain("",15f)
        if(!methodCourseUiFixture)methodHandsTop(c,screen.getString("title")){if(guardian==null)methodCourseLesson(lesson)else methodGuardian(guardian)}
        if(t.has("bulkScope"))add(c,method001Plain(t.getString("bulkScope"),13f),4)
        add(c,body,6);add(c,info,8)
        var finished=false;var capture:ru.keyquest.core.Method001Logic.Capture?=null
        var specializedIdle:(()->Boolean)?=null
        var handsEditor=false
        fun live()=gen==pageGeneration&&!isFinishing&&!finished
        fun finish(state:String,message:String){
            if(!live())return
            capture?.abort();capture=null
            val prefs=if(guardian==null)methodCoursePrefs() else methodGuardianPrefs()
            val key=if(pitchRecall)"recall_"+id else if(guardian==null)"state_"+id else ru.keyquest.core.MethodCourseLogic.guardianResultKey(guardian,id)
            if(!prefs.edit().putString(key,state).commit()){
                info.text="Не удалось сохранить результат.";return
            }
            finished=true;body.removeAllViews();info.text=message
            if(guardian==null){
                t.optJSONObject("sourceReview")?.let{review->
                    val goal=review.optString("criterion");val feedback=review.optString("feedback")
                    if(goal.isNotBlank()||feedback.isNotBlank())button(body,"Что ещё проверить по исходному заданию"){
                        android.app.AlertDialog.Builder(this@MainActivity).setTitle("Критерии исходного задания")
                            .setMessage(listOf(goal,feedback,"Это исходные учебные условия, а не автоматически подтверждённый результат.").filter{it.isNotBlank()}.joinToString("\n\n")).setPositiveButton("Закрыть",null).show()
                    }
                }
                if(t.has("supplement"))button(body,"Сыграть по нотному стану"){methodCourseRunTask(lesson,screenIndex,taskIndex,null,true)}
                if(!pitchRecall&&t.optBoolean("recallPractice")&&state=="pitch_drill_ok")button(body,"Повторить без подсветки и аудио",true){methodCourseRunTask(lesson,screenIndex,taskIndex,null,false,true)}
                if(!pitchRecall&&methodTaskEvidence(t)&&midi.ready)methodHandsAdvanceCourse(lesson,screenIndex)
            }else if(ru.keyquest.core.MethodCourseLogic.trainingPassed(state)&&midi.ready)methodHandsAdvanceGuardian(guardian)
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
            val startedAt=System.nanoTime()/1_000_000L
            fun monitor(){
                if(!live()||capture!==cap){cap.abort();return}
                if(!midi.ready||!hasWindowFocus()||System.nanoTime()/1_000_000L-startedAt>90000L){
                    cap.abort();capture=null;stopLab();info.text="Связь, окно или время попытки потеряны. Результат не оценён."
                }else handler.postDelayed({monitor()},100)
            }
            pilotInput={event->
                if(live()&&capture===cap&&midi.ready&&hasWindowFocus()){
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
                if(i==frames.size){finish("pitch_drill_ok",if(pitchRecall)"Высоты и порядок верны без подсветки и звукового примера. Это повтор знакомого материала, не независимый контроль." else "Высоты и порядок верны. Ритм, чтение с листа, аппликатура и другие критерии исходного задания здесь не проверялись.");return}
                val frame=frames[i];val target=method001Ints(frame.getJSONArray("notes"))
                val shown=if(policy=="pitch_class")target.map{it+60}else target
                val lo=(shown.minOrNull()!!/12)*12
                val hi=minOf(127,(shown.maxOrNull()!!/12)*12+11)
                val keys=Method001Keys(this,lo,hi,setOf(0,2,4,5,7,9,11))
                keys.marked=setOf(shown.first())
                add(body,method001Plain("Тренировка "+(i+1)+" из "+frames.size+" · без таймера",14f),4)
                val cardLabel=if(frame.has("label"))frame.getString("label") else if(id=="003.01-T02")"До · C" else shown.joinToString(" · "){label(it)}
                add(body,method001Plain(cardLabel,18f),4)
                if(!pitchRecall)add(body,keys,6,120)
                if(policy!="exact")add(body,method001Plain("Можно выбрать другую октаву.",14f),4)
                if(p.optBoolean("noStretch"))add(body,method001Plain("Переноси кисть, не растягивай пальцы.",14f),4)
                val hand=frame.optString("hand")
                if(hand.isNotBlank())add(body,method001Plain(if(hand=="RH")"Правая рука" else "Левая рука"),3)
                frame.optJSONArray("fingers")?.let{a->add(body,method001Plain("Пальцы: "+method001Ints(a).joinToString(" · ")+" (самопроверка)",14f),3)}
                add(body,method001Plain("Проверяются только высоты и порядок отпусканий. Это подготовка к заданию, не его полный зачёт.",13f),4)
                if(!pitchRecall)button(body,"Послушать пример"){if(capture==null)play(shown){info.text="Пример закончился. Сыграй по подсветке."}}
                button(body,"Начать игру",true){
                    if(capture!=null)return@button
                    keys.marked=setOf(shown.first())
                    receive(target.size,onProgress={actual->
                        val matched=actual.isEmpty()||ru.keyquest.core.MethodCourseLogic.phrase(actual,target.take(actual.size),policy)
                        keys.marked=if(matched&&actual.size<shown.size)setOf(shown[actual.size])else if(!matched)setOf(shown.first())else emptySet()
                        pitchRecall||matched
                    }){actual->
                        if(ru.keyquest.core.MethodCourseLogic.phrase(actual,target,policy)){i++;info.text="Верно.";render()}
                        else {keys.marked=setOf(shown.first());info.text="Повтори фрагмент."}
                    }
                }
            }
            render()
        }
        fun velocityDrill(){
            val evaluator=ru.keyquest.core.MethodTiming
            val patterns=List(p.getJSONArray("patterns").length()){i->method001Ints(p.getJSONArray("patterns").getJSONArray(i))}
            val calLabels=listOf("Мягко","Увереннее","Снова мягко","Снова увереннее")
            val series=mutableListOf<List<Int>>()
            val performed=mutableListOf<List<Int>>()
            var channel:Int?=null
            var span:Double?=null
            var current:ru.keyquest.core.MethodTiming.VelocityCapture?=null
            specializedIdle={current==null}
            fun restart(){
                current?.abort();current=null;series.clear();performed.clear();channel=null;span=null
            }
            fun render(){
                body.removeAllViews()
                add(body,method001Plain("MIDI передаёт скорость нажатия (число 1–127), а не громкость в децибелах. Не дави на уже нажатую клавишу и не бей по ней. Не меняй тембр и чувствительность в ходе задания.",14f),4)
                val calibration=span==null
                if(calibration&&series.size==4){
                    span=evaluator.velocitySpan(series)
                    if(span==null){
                        add(body,method001Plain("Чувствительность не подтверждена. Проверь Touch и режим инструмента; не пытайся нажимать с чрезмерным усилием.",16f),4)
                        button(body,"Повторить диагностику",true){restart();render()}
                        return
                    }
                    if(p.getString("kind")=="calibration"){finish("diagnostic_ok","Две серии подтвердили различия скорости нажатия. При смене устройства, тембра или Touch повтори проверку.");return}
                    render();return
                }
                if(!calibration&&performed.size==patterns.size){
                    val directions=method001Ints(p.getJSONArray("directions"))
                    val good=if(p.getString("kind")=="trend")performed.indices.all{i->evaluator.velocityTrend(performed[i],directions[i],span!!)}
                    else if(p.getString("kind")=="accent")performed.indices.all{i->evaluator.velocityAccent(performed[i],directions[i],span!!)}
                    else directions.indices.filter{directions[it]!=0}.all{i->evaluator.velocityContrast(listOf(performed[i],performed[i+1]),listOf(directions[i]),span!!,p.getDouble("factor"),p.getInt("minimum"))}
                    add(body,method001Plain("Скорость атак: "+performed.joinToString(" | "){it.joinToString(", ")},14f),4)
                    if(good){finish("velocity_drill_ok","Ноты, порядок и относительная динамика выполнены. Ритм и реальная громкость здесь не измерялись.");return}
                    add(body,method001Plain("Контраст пока не получился. Повтори спокойно; не увеличивай усилие до дискомфорта.",16f),4)
                    button(body,"Повторить фразы",true){performed.clear();render()}
                    button(body,"Начать с диагностики"){restart();render()}
                    return
                }
                val target=if(calibration)List(4){60} else patterns[performed.size]
                val instruction=if(calibration)calLabels[series.size] else p.getJSONArray("labels").getString(performed.size)
                add(body,method001Plain(if(calibration)"Проверка "+(series.size+1)+"/4 · "+instruction else "Фраза "+(performed.size+1)+"/"+patterns.size+" · "+instruction,20f),6)
                add(body,method001Plain(target.joinToString(" · "){methodCourseName(it)},18f),4)
                val lo=(target.minOrNull()!!/12)*12;val hi=minOf(127,(target.maxOrNull()!!/12)*12+11)
                val keys=Method001Keys(this,lo,hi,setOf(0,2,4,5,7,9,11));keys.marked=setOf(target.first())
                add(body,keys,4,120)
                add(body,method001Plain("Играй без педали в удобном темпе, полностью отпуская каждую клавишу. Следуй порядку нот.",14f),4)
                button(body,"Начать игру",true){
                    if(!live()||current!=null)return@button
                    if(!midi.ready){info.text="Подключи синтезатор по MIDI.";return@button}
                    stopLab()
                    val cap=ru.keyquest.core.MethodTiming.VelocityCapture(target,channel)
                    current=cap
                    val start=System.nanoTime()/1_000_000L
                    val handler=android.os.Handler(android.os.Looper.getMainLooper())
                    info.text="Сыграй всю группу."
                    fun fail(message:String){cap.abort();current=null;restart();info.text=message;render()}
                    fun monitor(){
                        if(!live()||current!==cap){cap.abort();return}
                        if(!midi.ready||!hasWindowFocus()||System.nanoTime()/1_000_000L-start>60000L)fail("Попытка прервана. Диагностика начинается заново.")
                        else handler.postDelayed({monitor()},100)
                    }
                    pilotInput={event->
                        if(live()&&current===cap&&midi.ready&&hasWindowFocus()){
                            val now=System.nanoTime()/1_000_000L
                            when(event){
                                is MidiEvent.NoteOn->cap.on(event.note,event.channel,event.velocity,now)
                                is MidiEvent.NoteOff->cap.off(event.note,event.channel,now)
                                is MidiEvent.Control->cap.control(event.number)
                            }
                            if(cap.invalid){cap.abort();current=null;info.text="Неверная клавиша, канал или отпускание. Повтори группу."}
                            else if(cap.complete){
                                channel=cap.channel;current=null
                                val values=cap.values()
                                if(calibration)series.add(values) else performed.add(values)
                                info.text="Группа записана.";render()
                            }
                        }
                    }
                    monitor()
                }
                button(body,"Начать с диагностики"){restart();render()}
            }
            render()
        }
        fun simultaneousDrill(){
            val sets=p.getJSONArray("sets")
            var position=0
            var current:ru.keyquest.core.MethodTiming.Capture?=null
            specializedIdle={current==null}
            fun render(){
                body.removeAllViews()
                if(position==sets.length()){finish("chord_drill_ok",if(p.optBoolean("ensembleExample"))"Все показанные группы сыграны. Автоаккомпанемент, распознавание аккордов инструментом и самостоятельный выбор обращения не проверены." else "Все группы нажаты вместе и отпущены. Физическая рука и пальцы не оцениваются.");return}
                val target=method001Ints(sets.getJSONArray(position))
                val lo=(target.minOrNull()!!/12)*12;val hi=minOf(127,(target.maxOrNull()!!/12)*12+11)
                val keys=Method001Keys(this,lo,hi,setOf(0,2,4,5,7,9,11));keys.marked=target.toSet()
                add(body,method001Plain("Группа "+(position+1)+" из "+sets.length()),4)
                add(body,keys,6,130)
                if(p.optBoolean("ensembleExample"))add(body,method001Plain("Выключи автоаккомпанемент. Это пример расположения звуков, а не проверка режима синтезатора.",14f),4)
                add(body,method001Plain(if(target.size==1)"Нажми выделенную клавишу и отпусти её." else "Нажми выделенные клавиши вместе, затем отпусти все. Не используй педаль. Если неудобно, не растягивай руку."),6)
                button(body,"Начать игру",true){
                    if(!live()||current!=null)return@button
                    if(!midi.ready){info.text="Подключи синтезатор по MIDI.";return@button}
                    stopLab()
                    val cap=ru.keyquest.core.MethodTiming.Capture();current=cap
                    info.text="Сыграй группу."
                    val handler=android.os.Handler(android.os.Looper.getMainLooper())
                    val start=System.nanoTime()/1_000_000L
                    fun fail(message:String){cap.abort();current=null;info.text=message}
                    fun monitor(){
                        if(!live()||current!==cap){cap.abort();return}
                        if(!midi.ready||!hasWindowFocus()||System.nanoTime()/1_000_000L-start>30000L)fail("Попытка прервана. Отпусти клавиши и начни заново.")
                        else handler.postDelayed({monitor()},60)
                    }
                    pilotInput={event->
                        if(live()&&current===cap&&midi.ready&&hasWindowFocus()){
                            val now=System.nanoTime()/1_000_000L
                            when(event){
                                is MidiEvent.NoteOn->cap.on(event.note,event.channel,event.velocity,now)
                                is MidiEvent.NoteOff->cap.off(event.note,event.channel,now)
                                is MidiEvent.Control->cap.control(event.number)
                            }
                            if(cap.invalid)fail("Лишнее нажатие, педаль или неверное отпускание. Повтори.")
                            else if(cap.complete&&cap.snapshot().isNotEmpty()){
                                val ok=ru.keyquest.core.MethodTiming.chord(target,cap.snapshot(),true,p.getLong("syncMs"),p.optBoolean("allowSingle"))
                                current=null
                                if(ok){position++;info.text="Верно.";render()}
                                else info.text="Нужно нажать все выделенные клавиши вместе, не по очереди, и отпустить."
                            }
                        }
                    }
                    monitor()
                }
                button(body,"Отменить попытку"){current?.abort();current=null;info.text="Попытка отменена."}
            }
            render()
        }
        fun timedDrill(){
            val own=t.optString("adapter")=="creative_play"
            val articulation=t.optString("adapter")=="articulation_drill"
            val pedal=t.optString("adapter")=="pedal_drill"
            val kind=if(articulation||pedal)p.getString("kind") else ""
            val frames=method001Objects(p.getJSONArray("frames"))
            var position=0
            var tempo=p.getInt("bpm")
            var current:ru.keyquest.core.MethodTiming.Capture?=null
            var pending=false
            var request=0L
            specializedIdle={current==null&&!pending}
            fun render(){
                body.removeAllViews()
                if(position==frames.size){finish(if(own)"creative_play_ok" else if(pedal)"pedal_drill_ok" else if(articulation)"articulation_drill_ok" else "timed_drill_ok",if(own)"Собственная мелодия сыграна по временной сетке. Это репетиция, не концертный зачёт." else if(pedal)"Ноты, отпускания клавиш и моменты педали выполнены. Акустическое звучание не измерялось." else if(articulation)"Тренировка артикуляции выполнена. Проверены моменты нажатия и отпускания, не акустическое звучание." else "Все фрагменты сыграны по тренировочной сетке. Это не независимое чтение или подтверждённое освоение.");return}
                val frame=frames[position]
                val totalTicks=frame.getInt("totalTicks")
                val pulseTicks=frame.getInt("pulseTicks")
                val ticks=method001Objects(frame.getJSONArray("notes"))
                val pitches=ticks.map{it.getInt("pitch")}.distinct().sortedDescending()
                val pedalPlan=if(pedal)method001Objects(frame.getJSONArray("pedal")) else emptyList()
                var pedalChecked=false
                var pedalChecking=false
                specializedIdle={current==null&&!pending&&!pedalChecking}
                var cursorTick=-1f
                val grid=object:android.view.View(this@MainActivity){
                    val pen=android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG)
                    override fun onDraw(canvas:android.graphics.Canvas){
                        val w=width.toFloat();val h=height.toFloat()
                        val left=8f;val right=w-8f
                        fun x(t:Float)=left+(right-left)*t/totalTicks.toFloat()
                        val row=h/pitches.size.coerceAtLeast(1)
                        for(i in pitches.indices){
                            pen.color=if(i%2==0)0xff243a64.toInt() else 0xff1b2a47.toInt()
                            canvas.drawRect(left,i*row,right,(i+1)*row,pen)
                        }
                        var beat=0
                        pen.color=0xff8795a9.toInt();pen.strokeWidth=1f
                        while(beat<=totalTicks){canvas.drawLine(x(beat.toFloat()),0f,x(beat.toFloat()),h,pen);beat+=pulseTicks}
                        for(n in ticks){
                            val y=pitches.indexOf(n.getInt("pitch"))*row
                            pen.color=0xffe6c57f.toInt()
                            canvas.drawRect(x(n.getInt("at").toFloat()),y+1f,x((n.getInt("at")+n.getInt("duration")).toFloat())-1f,(y+row-1f).coerceAtLeast(y+1f),pen)
                        }
                        if(cursorTick>=0f){pen.color=0xff50d2e7.toInt();pen.strokeWidth=3f;canvas.drawLine(x(cursorTick.coerceAtMost(totalTicks.toFloat())),0f,x(cursorTick.coerceAtMost(totalTicks.toFloat())),h,pen)}
                    }
                }
                add(body,method001Plain("Фрагмент "+(position+1)+" из "+frames.size+" · темп "+tempo,16f),4)
                add(body,method001Plain(if(kind=="legato")"Соединяй соседние звуки внутри дуг почти без промежутка. После каждой дуги отпускай клавиши. Связать нужно переходы: "+method001Ints(p.getJSONArray("indices")).joinToString(", "){(it+1).toString()+"→"+(it+2)} else if(kind=="staccato")"Нажимай коротко: примерно половину длительности, затем оставляй тишину до следующей доли." else "Полоски: когда нажимать и сколько держать. Пустое место между ними означает тишину. Это тренировочная сетка, не нотный стан.",14f),4)
                add(body,grid,6,150)
                if(pedal){
                    add(body,method001Plain(frame.getString("label"),18f),4)
                    add(body,method001Plain(if(pedalPlan.isEmpty())"Играй без педали." else pedalPlan.joinToString(" · "){(if(it.getBoolean("down"))"Нажать" else "Отпустить")+" на доле "+(1+it.getInt("tick")/480.0)},14f),4)
                    add(body,method001Plain("Отпусти клавишу вовремя, даже если педаль ещё нажата. Проверяется CC64, а не длительность звучания.",14f),4)
                    button(body,"Проверить педаль"){
                        if(!live()||current!=null||pending||!midi.ready)return@button
                        stopLab();pedalChecked=false;pedalChecking=true
                        var pressed=false
                        info.text="Нажми и отпусти педаль."
                        val handler=android.os.Handler(android.os.Looper.getMainLooper())
                        val start=System.nanoTime()/1_000_000L
                        pilotInput={event->
                            if(live()&&pedalChecking&&midi.ready&&hasWindowFocus()&&event is MidiEvent.Control&&event.number==64){
                                if(event.value>=64)pressed=true
                                else if(pressed){pedalChecked=true;pedalChecking=false;info.text="Педаль распознана и отпущена. Можно начинать."}
                            }
                        }
                        fun monitor(){
                            if(!live()||!pedalChecking)return
                            if(!midi.ready||!hasWindowFocus()||System.nanoTime()/1_000_000L-start>30000L){pedalChecking=false;pedalChecked=false;info.text="Проверка прервана. Повтори."}
                            else handler.postDelayed({monitor()},100)
                        }
                        monitor()
                    }
                }
                val lo=(pitches.minOrNull()!!/12)*12;val hi=minOf(127,(pitches.maxOrNull()!!/12)*12+11)
                val keys=Method001Keys(this,lo,hi,setOf(0,2,4,5,7,9,11));keys.marked=emptySet()
                add(body,keys,4,110)
                val beatText=method001Plain("Приготовься",18f);add(body,beatText,6)
                add(body,method001Plain(if(pedal)"Проверь педаль перед попыткой. Следи за отсчётом и указанными долями; допуски пробные." else if(articulation)"Проверяются высоты, начало звуков и артикуляция. Не используй педаль. Временные допуски пробные." else "Проверяются высоты, начало, удержание и общие паузы. Не используй педаль. Временные допуски пробные, без калибровки задержки.",13f),4)
                fun ms(t:Int)=kotlin.math.round(t.toDouble()*60000.0/(tempo*pulseTicks)).toLong()
                fun model()=ticks.map{n->
                    val at=n.getInt("at");val duration=n.getInt("duration")
                    ru.keyquest.core.MethodTiming.Note(n.getInt("pitch"),ms(at),ms(at+duration)-ms(at))
                }
                button(body,"Медленнее"){
                    if(current==null&&!pending){tempo=(tempo-5).coerceAtLeast(30);render()}
                }
                button(body,"Быстрее"){
                    if(current==null&&!pending){tempo=(tempo+5).coerceAtMost(100);render()}
                }
                button(body,"Послушать пример"){
                    if(current!=null||pending)return@button
                    val notes=model()
                    if(notes.any{it.at>60000L||it.duration>10000L}){info.text="Этот фрагмент слишком длинный для звукового примера.";return@button}
                    val events=org.json.JSONArray()
                    for((i,n) in notes.withIndex()){
                        val duration=if(kind=="staccato")n.duration/2 else if(kind=="legato"&&i in method001Ints(p.getJSONArray("indices")))n.duration else n.duration
                        events.put(org.json.JSONObject().put("midi",n.pitch).put("velocity",70).put("atMs",n.at).put("durationMs",duration))
                    }
                    val sample=org.json.JSONObject().put("audio",org.json.JSONArray().put(org.json.JSONObject().put("id","timed").put("events",events)))
                    ensureAudio(c){if(live()&&current==null&&!pending)method001Audio(sample,"timed"){if(live())info.text="Пример завершён."}}
                }
                button(body,"Начать с отсчётом",true){
                    if(!live()||current!=null||pending)return@button
                    if(!midi.ready){info.text="Подключи синтезатор по MIDI.";return@button}
                    if(pedal&&!pedalChecked){info.text="Сначала проверь педаль.";return@button}
                    pedalChecking=false;pedalChecked=false
                    pending=true
                    val requestId=++request
                    ensureAudio(c){
                        if(!live()||!pending||requestId!=request)return@ensureAudio
                        pending=false
                        if(!midi.ready||!hasWindowFocus()){info.text="MIDI не готов. Начни заново.";return@ensureAudio}
                        stopLab()
                        val token=labToken
                        val cap=ru.keyquest.core.MethodTiming.Capture(pedal);current=cap
                        val pedalCapture=ru.keyquest.core.MethodTiming.PedalCapture()
                        val pedalTarget=pedalPlan.map{ru.keyquest.core.MethodTiming.PedalChange(ms(it.getInt("tick")),it.getBoolean("down"))}
                        val notes=model();val pulse=ms(pulseTicks);val total=ms(totalTicks)
                        val origin=System.nanoTime()/1_000_000L+250L+3*pulse
                        val handler=android.os.Handler(android.os.Looper.getMainLooper())
                        fun active()=live()&&current===cap
                        fun fail(message:String){
                            if(!active())return
                            cap.abort();current=null;stopLab();keys.marked=emptySet();cursorTick=-1f;grid.invalidate();info.text=message
                        }
                        var tick=-3*pulseTicks
                        while(tick<totalTicks){
                            val moment=origin+ms(tick)
                            at(moment*1_000_000L,token){
                                if(active()){
                                    val stream=audio.note(84,48)
                                    if(stream==0)fail("Не удалось воспроизвести отсчёт. Повтори попытку.")
                                    else at((moment+65L)*1_000_000L,token){audio.stop(stream)}
                                }
                            }
                            tick+=pulseTicks
                        }
                        if(own)for(n in frame.optJSONArray("background")?.let{method001Objects(it)}?:emptyList()){
                            val moment=origin+ms(n.getInt("at"));val end=origin+ms(n.getInt("at")+n.getInt("duration"))
                            at(moment*1_000_000L,token){if(active()){
                                val stream=audio.note(n.getInt("pitch"),45)
                                if(stream==0)fail("Фон не воспроизведён. Повтори попытку.") else at(end*1_000_000L,token){audio.stop(stream)}
                            }}
                        }
                        pilotInput={event->
                            if(active()&&midi.ready&&hasWindowFocus()){
                                val now=System.nanoTime()/1_000_000L-origin
                                when(event){
                                    is MidiEvent.NoteOn->cap.on(event.note,event.channel,event.velocity,now)
                                    is MidiEvent.NoteOff->cap.off(event.note,event.channel,now)
                                    is MidiEvent.Control->{
                                        cap.control(event.number)
                                        if(pedal&&event.number==64)pedalCapture.event(event.value,now)
                                    }
                                }
                                if(cap.invalid||pedalCapture.invalid)fail("Лишнее нажатие, педаль или неверное отпускание. Попытка не проверена.")
                            }
                        }
                        fun monitor(){
                            if(!active()){cap.abort();return}
                            if(!midi.ready||!hasWindowFocus()){fail("Связь или окно потеряны. Попытка не проверена.");return}
                            val elapsed=System.nanoTime()/1_000_000L-origin
                            if(elapsed>=total+minOf(250L,pulse/5)+100L){
                                if(articulation){
                                    val result=ru.keyquest.core.MethodTiming.articulation(notes,cap.snapshot(),total,pulse,cap.complete,kind,method001Ints(p.getJSONArray("indices")),p.getInt("required"))
                                    current=null;stopLab();keys.marked=emptySet();cursorTick=totalTicks.toFloat();grid.invalidate()
                                    val message=if(!result.pitchesAndAttacks)"Сначала проверь ноты и равномерность нажатий." else "Артикуляция: "+result.good+" из "+result.expected+" · нужно "+result.required
                                    info.text=message
                                    if(result.passed){position++;render();if(!finished)info.text=message}else beatText.text="Повтори фрагмент"
                                    return
                                }
                                val r=ru.keyquest.core.MethodTiming.evaluate(notes,cap.snapshot(),total,pulse,cap.complete)
                                current=null;stopLab();keys.marked=emptySet()
                                cursorTick=totalTicks.toFloat();grid.invalidate()
                                if(!r.valid){info.text="Не все клавиши отпущены. Попытка не проверена.";return}
                                val result="Высоты: "+r.pitches+"/"+r.expected+" · вовремя: "+r.attacks+"/"+r.expected+
                                    " · удержания: "+r.holds+"/"+r.expected+" · паузы: "+r.goodPauses+"/"+r.pauses+
                                    " · лишних: "+r.extra+" · пропущено: "+r.missing
                                info.text=result
                                val pedalOk=!pedal||(ru.keyquest.core.MethodTiming.pedalMatches(pedalTarget,pedalCapture.snapshot(),pulse,pedalCapture.complete)&&
                                    (kind!="before"||ru.keyquest.core.MethodTiming.pedalBeforeAttacks(cap.snapshot(),pedalCapture.snapshot())))
                                val report=result+if(pedal)if(pedalOk)" · педаль: верно" else " · педаль: повтори моменты нажатия и отпускания" else ""
                                info.text=report
                                if(r.passed&&pedalOk){position++;render();if(!finished)info.text=report}
                                else beatText.text="Повтори фрагмент"
                                return
                            }
                            if(elapsed<0){beatText.text="Отсчёт: "+((-elapsed+pulse-1)/pulse).coerceAtMost(3L);keys.marked=emptySet();cursorTick=-1f}
                            else {
                                val t=elapsed.toDouble()*pulseTicks/pulse
                                cursorTick=t.toFloat()
                                beatText.text=if(elapsed<total)"Доля "+(elapsed/pulse+1) else "Отпусти клавиши"
                                keys.marked=notes.filter{elapsed>=it.at&&elapsed<it.at+it.duration}.map{it.pitch}.toSet()
                            }
                            grid.invalidate()
                            handler.postDelayed({monitor()},30)
                        }
                        monitor()
                    }
                }
                button(body,"Отменить попытку"){
                    pending=false;request++;current?.abort();current=null;stopLab();cursorTick=-1f;grid.invalidate();keys.marked=emptySet();info.text="Попытка отменена."
                }
            }
            render()
        }
        fun audioEvents(events:org.json.JSONArray,tail:Long=0L,guard:()->Boolean={true},onEnd:()->Unit){
            val sample=org.json.JSONObject().put("audio",org.json.JSONArray().put(org.json.JSONObject().put("id","ear").put("events",events)))
            ensureAudio(c){if(live()&&guard())method001Audio(sample,"ear",onError={if(live()&&guard())info.text="Не удалось воспроизвести. Нажми «Послушать» ещё раз."}){
                if(tail<=0L){if(live()&&guard())onEnd()}
                else android.os.Handler(android.os.Looper.getMainLooper()).postDelayed({if(live()&&guard())onEnd()},tail)
            }}
        }
        fun theoryDrill(){
            val items=method001Objects(p.getJSONArray("items"))
            var i=0;var score=0
            fun render(){
                body.removeAllViews()
                if(i==items.size){finish(if(score==items.size)"theory_drill_ok" else "needs_review","Верно "+score+" из "+items.size+". Это закрепление, не независимый контроль.");return}
                val item=items[i];val a=item.getJSONArray("choices")
                val choices=List(a.length()){a.getString(it)}
                question(item.getString("prompt"),choices,item.getInt("correct")){ok->
                    if(ok)score++
                    body.removeAllViews()
                    add(body,method001Plain(if(ok)"Верно!" else "Правильный ответ: "+choices[item.getInt("correct")]),6)
                    var advanced=false
                    button(body,"Дальше",true){if(!advanced&&live()){advanced=true;i++;render()}}
                }
            }
            render()
        }
        fun earDrill(){
            val items=method001Objects(p.getJSONArray("items")).shuffled()
            var i=0;var score=0;var playback=0L
            fun render(){
                body.removeAllViews()
                if(i==items.size){finish(if(score==items.size)"ear_drill_ok" else "needs_review","Слух: "+score+" из "+items.size+".");return}
                val item=items[i];val a=item.getJSONArray("choices")
                var heard=false;var answered=false
                add(body,method001Plain("Пример "+(i+1)+" из "+items.size),4)
                add(body,method001Plain(item.getString("prompt")),6)
                button(body,"Послушать",true){
                    if(!live()||answered)return@button
                    heard=false;val request=++playback
                    info.text="Слушай до конца."
                    audioEvents(item.getJSONArray("events"),guard={!answered&&request==playback}){if(live()&&!answered&&request==playback){heard=true;info.text="Выбери ответ."}}
                }
                for(k in (0 until a.length()).shuffled())button(body,a.getString(k)){
                    if(!live()||answered)return@button
                    if(!heard){info.text="Сначала дослушай пример.";return@button}
                    answered=true;playback++;stopLab()
                    val ok=k==item.getInt("correct");if(ok)score++
                    body.removeAllViews()
                    add(body,method001Plain(if(ok)"Верно!" else "Ответ: "+a.getString(item.getInt("correct"))),6)
                    var advanced=false
                    button(body,"Дальше",true){if(!advanced&&live()){advanced=true;i++;render()}}
                }
            }
            render()
        }
        fun echoDrill(){
            val a=p.getJSONArray("patterns")
            var i=0;var playback=0L
            fun render(){
                body.removeAllViews()
                if(i==a.length()){finish("echo_drill_ok","Все мелодии повторены на инструменте. Проверены высоты и порядок, не ритм.");return}
                val target=method001Ints(a.getJSONArray(i))
                var heard=false;var done=false
                add(body,method001Plain("Повтори услышанное · "+(i+1)+" из "+a.length()),4)
                if(p.optBoolean("firstNoteGiven")){
                    val n=target.first();val lo=n/12*12
                    val key=Method001Keys(this,lo,lo+11);key.marked=setOf(n);add(body,key,4,100)
                    add(body,method001Plain("Показана только первая клавиша.",14f),4)
                }
                button(body,"Послушать",true){
                    if(capture!=null||done||!live())return@button
                    heard=false;val request=++playback
                    val ev=org.json.JSONArray()
                    for((j,n) in target.withIndex())ev.put(org.json.JSONObject().put("midi",n).put("atMs",j*500).put("durationMs",470).put("velocity",70))
                    audioEvents(ev,guard={!done&&request==playback}){if(live()&&!done&&request==playback){heard=true;info.text="Теперь повтори на инструменте."}}
                }
                button(body,"Повторить на MIDI"){
                    if(!heard||done){info.text="Сначала дослушай пример.";return@button}
                    receive(target.size){actual->
                        if(actual==target){done=true;playback++;i++;info.text="Верно.";render()}
                        else {heard=false;info.text="Порядок или высота отличаются. Послушай ещё раз."}
                    }
                }
            }
            render()
        }
        fun dictationDrill(){
            handsEditor=true
            val frames=method001Objects(p.getJSONArray("frames"));val kind=p.getString("kind")
            val rhythm=kind!="pitch";val pitch=kind!="rhythm"
            val e=ru.keyquest.core.MethodEar
            var i=0;var playback=0L
            val durationNames=mapOf(120 to "Шестнадцатая",160 to "Триольная восьмая",240 to "Восьмая",360 to "Восьмая с точкой",480 to "Четверть",720 to "Четверть с точкой",960 to "Половинная",1440 to "Половинная с точкой",1920 to "Целая")
            fun render(){
                body.removeAllViews()
                if(i==frames.size){finish("dictation_drill_ok","Все фрагменты диктанта записаны правильно. Это учебная практика.");return}
                val frame=frames[i];val total=frame.getInt("total");val bar=frame.getInt("bar");val pulse=frame.getInt("pulse")
                val key=frame.getString("key");val bass=frame.getString("clef")=="bass"
                val expected=method001Objects(frame.getJSONArray("cells")).map{ru.keyquest.core.MethodEar.Cell(if(it.isNull("pitch"))null else it.getInt("pitch"),it.getInt("ticks"))}
                val actual=mutableListOf<ru.keyquest.core.MethodEar.Cell>()
                var selected=480;var heard=false;var answered=false
                specializedIdle={true}
                val bottom=if(bass)25 else 37
                val status=method001Plain("",14f)
                val ribbon=method001Plain("",14f)
                val selection=method001Plain("",14f)
                fun used()=actual.sumOf{it.ticks}
                fun ms(t:Int)=kotlin.math.round(t.toDouble()*1000.0/pulse).toLong()
                fun events(cells:List<ru.keyquest.core.MethodEar.Cell>):Pair<org.json.JSONArray,Long>{
                    val a=org.json.JSONArray()
                    var cursor=0;var last=0L
                    for(cell in cells){
                        if(cell.pitch!=null){
                            val from=ms(cursor);val d=(ms(cursor+cell.ticks)-from-20L).coerceAtLeast(1L)
                            a.put(org.json.JSONObject().put("midi",cell.pitch).put("atMs",from).put("durationMs",d).put("velocity",70));last=from+d
                        }
                        cursor+=cell.ticks
                    }
                    return a to (ms(cursor)-last).coerceAtLeast(0L)
                }
                fun noteLabel(n:Int)=if(key=="F"&&n%12==10)"Си-бемоль" else methodCourseName(n)
                fun describe(n:ru.keyquest.core.MethodEar.Cell):String=(n.pitch?.let{if(!pitch)"Звук" else noteLabel(it)}?:"Пауза")+(if(rhythm)" · "+durationNames[n.ticks].orEmpty() else "")
                add(body,method001Plain("Диктант "+(i+1)+" из "+frames.size+" · "+frame.getJSONArray("meter").getInt(0)+"/"+frame.getJSONArray("meter").getInt(1)),4)
                add(body,method001Plain(when(kind){"rhythm"->"Запиши длительности и паузы. Высота здесь не оценивается.";"pitch"->"Запиши высоты на стане, по одной четверти." ;else->"Выбери длительность, затем нажми нужную позицию на стане или добавь паузу."}),6)
                if(pitch)add(body,method001Plain((if(bass)"Басовый ключ" else "Скрипичный ключ")+" · "+when(key){"G"->"Соль мажор, фа-диез";"F"->"Фа мажор, си-бемоль";else->"До мажор, без знаков"},14f),4)
                if(frame.optBoolean("firstNoteGiven")&&pitch)expected.firstOrNull()?.pitch?.let{add(body,method001Plain("Первый звук: "+noteLabel(it)+" (октава "+(it/12-1)+")"),4)}
                val staff=object:android.view.View(this@MainActivity){
                    val pen=android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG)
                    fun step()=height/16f
                    fun y(pos:Int)=height-3*step()-(pos-bottom)*step()
                    fun pos(n:Int):Int?{
                        val natural=if(key=="G"&&n%12==6)n-1 else if(key=="F"&&n%12==10)n+1 else n
                        return e.naturalPosition(natural)
                    }
                    override fun onDraw(canvas:android.graphics.Canvas){
                        val w=width.toFloat();val h=height.toFloat()
                        canvas.drawColor(0xfff5f2eb.toInt())
                        pen.color=0xff152036.toInt();pen.strokeWidth=2f
                        for(l in 0..4)canvas.drawLine(8f,y(bottom+l*2),w-8f,y(bottom+l*2),pen)
                        pen.textSize=step()*2.5f
                        canvas.drawText(if(bass)"F" else "G",12f,y(bottom+4),pen)
                        val visible=actual.takeLast(8)
                        val spacing=(w-48f)/9f
                        for((j,n) in visible.withIndex()){
                            val x=40f+(j+1)*spacing
                            val pp=n.pitch?.let{pos(it)}
                            if(pp==null){pen.textSize=step()*1.5f;canvas.drawText("П",x,y(bottom+4),pen);continue}
                            val yy=y(pp);pen.color=0xff152036.toInt()
                            var ledger=bottom-2
                            while(ledger>=pp){canvas.drawLine(x-step(),y(ledger),x+step(),y(ledger),pen);ledger-=2}
                            ledger=bottom+10
                            while(ledger<=pp){canvas.drawLine(x-step(),y(ledger),x+step(),y(ledger),pen);ledger+=2}
                            pen.style=if(n.ticks>=960)android.graphics.Paint.Style.STROKE else android.graphics.Paint.Style.FILL
                            canvas.drawOval(x-step()*.75f,yy-step()*.47f,x+step()*.75f,yy+step()*.47f,pen)
                            pen.style=android.graphics.Paint.Style.FILL
                            if(n.ticks<1920)canvas.drawLine(x+step()*.70f,yy,x+step()*.70f,yy-step()*4,pen)
                        }
                        pen.color=0xff506070.toInt();pen.textSize=step()
                        canvas.drawText("Нажми линию или промежуток",8f,h-3f,pen)
                    }
                    override fun onTouchEvent(event:android.view.MotionEvent):Boolean{
                        if(event.action==android.view.MotionEvent.ACTION_UP){
                            if(!heard||answered){info.text="Сначала дослушай пример.";return true}
                            val position=bottom+kotlin.math.round((y(bottom)-event.y)/step()).toInt()
                            if(position !in bottom-3..bottom+11)return true
                            val note=e.staffPitch(position,key)?:return true
                            val d=if(rhythm)selected else 480
                            if(!e.fits(used(),d,total,bar)){info.text="Эта длительность не помещается в текущий такт.";return true}
                            actual.add(ru.keyquest.core.MethodEar.Cell(note,d));refresh()
                            performClick()
                        }
                        return true
                    }
                    override fun performClick():Boolean{super.performClick();return true}
                    fun refresh(){invalidate();status.text="Заполнено: "+used().toDouble()/480+" из "+total.toDouble()/480+" четвертей";ribbon.text=actual.joinToString(" | "){describe(it)}}
                }
                fun refresh(){staff.refresh();selection.text="Выбрано: "+durationNames[selected].orEmpty()}
                fun append(note:Int?){
                    if(!heard||answered){info.text="Сначала дослушай пример.";return}
                    if(!e.fits(used(),selected,total,bar)){info.text="Эта длительность не помещается в текущий такт.";return}
                    actual.add(ru.keyquest.core.MethodEar.Cell(note,selected));refresh()
                }
                button(body,"Послушать диктант",true){
                    if(answered||!live())return@button
                    heard=false;val request=++playback
                    val (audio,tail)=events(expected)
                    val combined=org.json.JSONArray()
                    val offset=if(rhythm)ms(bar) else 0L
                    if(rhythm){var t0=0;while(t0<bar){combined.put(org.json.JSONObject().put("midi",84).put("atMs",ms(t0)).put("durationMs",65).put("velocity",48));t0+=pulse}}
                    for(j in 0 until audio.length()){val ev=audio.getJSONObject(j);ev.put("atMs",ev.getLong("atMs")+offset);combined.put(ev)}
                    info.text=if(rhythm)"Сначала отсчёт, затем диктант." else "Слушай до конца."
                    audioEvents(combined,tail,guard={!answered&&request==playback}){if(live()&&!answered&&request==playback){heard=true;info.text="Запиши услышанное."}}
                }
                if(pitch)button(body,"Ввести ноту с MIDI"){
                    if(heard&&!answered)methodHandsEnterPitch{n->
                        val natural=if(key=="G"&&n%12==6)n-1 else if(key=="F"&&n%12==10)n+1 else n
                        val pos=e.naturalPosition(natural)
                        if(pos!=null&&pos in bottom-3..bottom+11&&e.staffPitch(pos,key)==n)append(n)
                        else info.text="Нота не входит в доступные позиции этого стана."
                    }else info.text="Сначала дослушай пример."
                }
                if(pitch){add(body,method001Plain("Схема нотного стана: высота головки. Длительности и паузы также показаны в строке записи.",13f),3);add(body,staff,6,220)}
                if(rhythm){
                    add(body,selection,4)
                    // All durations allowed by the already taught curriculum, not only those in the answer.
                    val allowed=if(lesson.startsWith("088A"))listOf(240,480,960,1920) else listOf(120,160,240,360,480,720,960,1440,1920)
                    for(d in allowed)button(body,durationNames.getValue(d)){if(!answered){selected=d;refresh()}}
                    if(!pitch)button(body,"Добавить звук",true){append(60)}
                    button(body,"Добавить паузу"){append(null)}
                }
                add(body,status,4);add(body,ribbon,4)
                button(body,"Удалить последний знак"){if(!answered&&actual.isNotEmpty()){actual.removeAt(actual.lastIndex);refresh()}}
                button(body,"Очистить запись"){if(!answered){actual.clear();refresh()}}
                button(body,"Проверить запись",true){
                    if(!heard||answered)return@button
                    if(!e.complete(actual,total,bar)){info.text="Сначала заполни все такты.";return@button}
                    val mismatch=e.mismatch(expected,actual,pitch,rhythm)
                    if(mismatch==null){
                        val saved=org.json.JSONArray(actual.map{cell->org.json.JSONObject().put("pitch",cell.pitch?:org.json.JSONObject.NULL).put("ticks",cell.ticks)})
                        if(!methodCoursePrefs().edit().putString("dictation_cells_"+id+"_"+i,saved.toString()).commit()){info.text="Не удалось сохранить запись.";return@button}
                        answered=true;playback++;i++;info.text="Верно.";render()
                    }
                    else info.text="Первое отличие: знак "+(mismatch+1)+". Послушай и исправь запись. Ответ пока скрыт."
                }
                refresh()
            }
            render()
        }
        fun manualReview(){
            handsEditor=true
            val prefs=methodCoursePrefs()
            val key="manual_note_"+id
            val previous=try{org.json.JSONObject(prefs.getString(key,"{}")?:"{}")}catch(_:Exception){org.json.JSONObject()}
            add(body,method001Plain(p.getString("title"),20f),4)
            add(body,method001Plain("Отмечай только то, что действительно сделал. Можно сохранить частичную заметку, без оценки навыка и звёзд.",14f),4)
            val items=p.getJSONArray("items")
            val checks=mutableListOf<android.widget.CheckBox>()
            for(i in 0 until items.length()){
                val cb=android.widget.CheckBox(this)
                cb.text=items.getString(i)
                cb.setTextColor(0xffe6eaf2.toInt())
                cb.isChecked=previous.optJSONArray("checked")?.optBoolean(i,false)==true
                checks.add(cb);add(body,cb,4)
            }
            add(body,method001Plain(p.getString("prompt"),15f),4)
            val note=android.widget.EditText(this)
            note.setTextColor(0xffe6eaf2.toInt());note.setHintTextColor(0xffacb7c8.toInt())
            note.hint="Твоя заметка";note.minLines=3
            note.filters=arrayOf(android.text.InputFilter.LengthFilter(1500))
            note.setText(previous.optString("note",""));add(body,note,4)
            button(body,"Сохранить заметку",true){
                if(!live())return@button
                val value=org.json.JSONObject().put("checked",org.json.JSONArray(checks.map{it.isChecked})).put("note",note.text.toString())
                if(!prefs.edit().putString(key,value.toString()).commit()){info.text="Не удалось сохранить заметку.";return@button}
                finish("self_report","Заметка сохранена. Навык не проверен автоматически.")
            }
        }
        fun staffDrill(){
            handsEditor=true
            val positions=method001Ints(p.getJSONArray("positions"))
            val kind=p.getString("kind")
            val clef=p.getString("clef")
            val notes=p.optJSONArray("notes")?.let{method001Ints(it)}?:emptyList()
            var i=0
            fun render(){
                body.removeAllViews()
                if(i==positions.size){finish(if(kind=="midi")"staff_midi_ok" else "staff_entry_ok",if(kind=="midi")"Все показанные высоты сыграны. Темп и длительности не оценивались." else "Все позиции нотного стана найдены.");return}
                val target=positions[i]
                val placement=kind!="midi"
                var marked:Int?=if(placement)null else target
                var correct=false
                add(body,method001Plain("Нотный стан · "+(i+1)+" из "+positions.size,18f),4)
                val clefName=when(clef){"bass"->"Басовый ключ · нижняя линия Соль большой октавы (G2)";"treble"->"Скрипичный ключ · нижняя линия Ми первой октавы (E4)";else->"Без ключа · считаем линии снизу"}
                add(body,method001Plain(clefName,14f),4)
                val prompt=when(kind){"location"->p.getJSONArray("prompts").getString(i);"place"->"Поставь "+methodCourseName(notes[i])+" · октава "+(notes[i]/12-1);else->"Сыграй показанную ноту на синтезаторе без подсказки клавиатуры."}
                add(body,method001Plain(prompt,18f),4)
                val staff=object:android.view.View(this@MainActivity){
                    val pen=android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG)
                    fun step()=height/24f
                    fun y(pos:Int)=height*.75f-pos*step()
                    override fun onDraw(canvas:android.graphics.Canvas){
                        val w=width.toFloat()
                        canvas.drawColor(0xfff5f2eb.toInt())
                        pen.color=0xff152036.toInt();pen.strokeWidth=2f
                        for(l in 0..4){
                            canvas.drawLine(18f,y(l*2),w-18f,y(l*2),pen)
                            if(clef=="none"){pen.textSize=step();canvas.drawText((l+1).toString(),4f,y(l*2)-3f,pen)}
                        }
                        if(clef!="none"){pen.textSize=step()*2f;canvas.drawText(if(clef=="bass")"F" else "G",22f,y(4),pen)}
                        marked?.let{pos->
                            val x=w*.55f
                            pen.color=if(correct)0xff25815b.toInt() else 0xff152036.toInt()
                            var ledger=-2;while(ledger>=pos){canvas.drawLine(x-step(),y(ledger),x+step(),y(ledger),pen);ledger-=2}
                            ledger=10;while(ledger<=pos){canvas.drawLine(x-step(),y(ledger),x+step(),y(ledger),pen);ledger+=2}
                            val yy=y(pos)
                            canvas.drawOval(x-step()*.8f,yy-step()*.48f,x+step()*.8f,yy+step()*.48f,pen)
                        }
                    }
                    override fun onTouchEvent(event:android.view.MotionEvent):Boolean{
                        if(!placement)return false
                        if(event.action==android.view.MotionEvent.ACTION_UP&&live()&&!correct){
                            val pos=kotlin.math.round((y(0)-event.y)/step()).toInt()
                            if(pos in -6..14){
                                marked=pos;correct=pos==target
                                info.text=if(correct)"Верно. Нажми «Дальше»." else "Проверь место головки: линии считаются снизу. Попробуй ещё раз."
                                invalidate();performClick()
                            }
                        }
                        return true
                    }
                    override fun performClick():Boolean{super.performClick();return true}
                }
                add(body,staff,6,300)
                if(placement){
                    add(body,method001Plain("Выбери линию, промежуток или место добавочной линии.",14f),4)
                    if(!methodCourseUiFixture){
                        var candidate=0
                        val label=method001Plain("Позиция: нижняя линия",14f)
                        add(body,label,4)
                        fun choose(delta:Int){
                            candidate=(candidate+delta).coerceIn(-6,14);marked=candidate
                            label.text="Позиция относительно нижней линии: "+candidate+" (шаг — половина межлинейного расстояния)"
                            staff.invalidate()
                        }
                        button(body,"Позиция ниже"){if(!correct)choose(-1)}
                        button(body,"Позиция выше"){if(!correct)choose(1)}
                        button(body,"Подтвердить позицию"){
                            if(!correct){marked=candidate;correct=candidate==target;staff.invalidate()
                                if(correct){i++;render()}else info.text="Проверь позицию и попробуй снова."
                            }
                        }
                    }
                    if(kind=="place")button(body,"Послушать поставленную ноту"){
                        if(correct)play(listOf(notes[i])){info.text="Верно."}else info.text="Сначала найди правильную позицию."
                    }
                    button(body,"Дальше",true){if(correct){i++;render()}else info.text="Сначала поставь головку верно."}
                }else{
                    button(body,"Играть",true){
                        receive(1){actual->
                            if(actual.singleOrNull()==notes[i]){i++;info.text="Верно.";render()}
                            else info.text="Не та высота. Обрати внимание на ключ и октаву."
                        }
                    }
                }
            }
            render()
        }
        fun rhythmBuilder(){
            handsEditor=true
            val required=p.getJSONArray("required")
            val patterns=List(required.length()){method001Ints(required.getJSONArray(it))}
            val extra=p.getJSONArray("extra")
            val extras=List(extra.length()){method001Ints(extra.getJSONArray(it))}
            val values=mutableListOf<Int>()
            val completedPatterns=mutableListOf<List<Int>>()
            var position=0
            val names=mapOf(1 to "Четверть",2 to "Половинная",4 to "Целая")
            fun render(){
                body.removeAllViews()
                if(position==patterns.size+1){
                    val arr=org.json.JSONArray();for(a in completedPatterns)arr.put(org.json.JSONArray(a))
                    if(!methodCoursePrefs().edit().putString("rhythm_patterns_"+id,arr.toString()).commit()){info.text="Не удалось сохранить ритм.";return}
                    finish("rhythm_builder_ok","Все четыре дорожки собраны. Это проверка длительностей, не игры на MIDI.");return
                }
                val allowed=if(position<patterns.size)listOf(patterns[position])else extras
                add(body,method001Plain("Ритмическая мозаика "+(position+1)+"/"+(patterns.size+1),18f),4)
                add(body,method001Plain(if(position<patterns.size)"Собери: "+patterns[position].joinToString(" + "){names.getValue(it)} else "Собери ещё один вариант из четырёх долей.",16f),4)
                val row=android.widget.LinearLayout(this);row.orientation=android.widget.LinearLayout.HORIZONTAL
                for(n in values){
                    val cell=method001Plain(n.toString()+" дол.",14f)
                    cell.setBackgroundColor(0xff314c68.toInt())
                    row.addView(cell,android.widget.LinearLayout.LayoutParams(0,dp(44),n.toFloat()))
                }
                if(values.sum()<4){val empty=method001Plain("Свободно "+(4-values.sum()),14f);row.addView(empty,android.widget.LinearLayout.LayoutParams(0,dp(44),(4-values.sum()).toFloat()))}
                add(body,row,6)
                for((n,name) in names)button(body,name+" · "+n){if(values.sum()+n<=4){values.add(n);render()}else info.text="Не помещается в четыре доли."}
                button(body,"Убрать последнюю"){if(values.isNotEmpty()){values.removeAt(values.lastIndex);render()}}
                button(body,"Послушать дорожку"){
                    if(values.sum()!=4){info.text="Сначала заполни четыре доли.";return@button}
                    val events=org.json.JSONArray();var tick=0
                    for(n in values){events.put(org.json.JSONObject().put("midi",60).put("atMs",tick*1000).put("durationMs",n*1000-30).put("velocity",70));tick+=n}
                    audioEvents(events,30){info.text="Пример завершён."}
                }
                button(body,"Проверить",true){
                    if(ru.keyquest.core.MethodCourseLogic.rhythmPatternAllowed(values,allowed)){completedPatterns.add(values.toList());position++;values.clear();info.text="Верно.";render()}
                    else info.text="Проверь порядок и сумму длительностей."
                }
            }
            render()
        }
        // KEYQUEST_CREATIVE_METHODS
        fun audioExample(){
            val frames=method001Objects(p.getJSONArray("frames"))
            var i=0;var request=0L
            fun render(){
                body.removeAllViews()
                if(i==frames.size){finish("audio_example_ok","Все звуковые примеры прослушаны. Это знакомство с материалом, не проверка навыка.");return}
                val frame=frames[i];var heard=false;var advanced=false
                add(body,method001Plain("Звуковой пример "+(i+1)+" из "+frames.size),4)
                val label=frame.optString("label")
                if(label.isNotBlank())add(body,method001Plain(label),6)
                button(body,"Послушать",true){
                    if(!live()||advanced)return@button
                    heard=false;val token=++request
                    info.text="Слушай до конца."
                    audioEvents(frame.getJSONArray("events"),frame.optLong("tail",0L),guard={!advanced&&token==request}){heard=true;info.text="Пример завершён."}
                }
                button(body,"Дальше"){if(!advanced&&heard&&live()){advanced=true;request++;i++;render()}else if(!heard)info.text="Сначала дослушай пример."}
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
                        add(body,method001Plain(target.joinToString(" · "){methodCourseName(it)},18f),4)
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
            else->when(t.optString("adapter")){"pitch_drill"->guidedPitchDrill();"chord_drill"->simultaneousDrill();"timed_drill"->timedDrill();"theory_drill"->theoryDrill();"ear_drill"->earDrill();"echo_drill"->echoDrill();"dictation_drill"->dictationDrill();"audio_example"->audioExample();"velocity_drill","velocity_calibration"->velocityDrill();"articulation_drill","pedal_drill"->timedDrill();"staff_drill"->staffDrill();"rhythm_builder"->rhythmBuilder();"manual_review"->manualReview();"creative_editor","creative_play","creative_record","creative_compare","creative_quantize","creative_portfolio"->creativeWorkshop();else->finish("not_checked","Этот тип задания ещё не подключён.")}
        }
        button(c,"Подключение MIDI"){capture?.abort();capture=null;diagnostics()}
        if(methodCourseUiFixture||!midi.ready)button(c,if(guardian==null)"К экрану" else "К стражу"){capture?.abort();capture=null;if(guardian==null)methodCourseScreen(lesson,screenIndex) else methodGuardian(guardian)}
        // For simple adapters all musical capture is owned by receive(); do
        // not intercept specialized timed/velocity/studio state machines.
        val safeAdapter=t.optString("adapter") in setOf("pitch_drill","theory_drill","ear_drill","echo_drill","audio_example")||
            id in setOf("002.01-T01","002.01-T02","002.02-T01","002.02-T02","002.03-T01","002.03-T02","002.04-T01","002.04-T02","002.05-T01","002.05-T02","002.06-T01","002.06-T02")
        if(!methodCourseUiFixture)methodHandsPanel(body,info,{capture==null&&(specializedIdle?.invoke()!=false)},{if(finished&&guardian!=null&&ru.keyquest.core.MethodCourseLogic.trainingPassed(methodGuardianState(guardian,id)))methodHandsAdvanceGuardian(guardian)
            else if(finished&&methodTaskEvidence(t)&&guardian==null)methodHandsAdvanceCourse(lesson,screenIndex)
            else methodCourseRunTask(lesson,screenIndex,taskIndex,guardian,supplement,pitchRecall)},{finished},handsEditor||(!safeAdapter&&specializedIdle==null))
    }
