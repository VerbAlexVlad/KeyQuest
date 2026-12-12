    // Hands-free navigation is a separate input consumer. A navigation tap
    // consumes both edges; the next physical key can be musical input.
    private var methodHandsGeneration=-1L
    private var methodHandsIdle:(()->Boolean)?=null
    private var methodHandsAction:((Int)->Unit)?=null
    private val methodHandsTapGate=ru.keyquest.core.MethodCourseLogic.NavigationTap()
    private var methodHandsEntryGeneration=-1L
    private var methodHandsEntry:((Int)->Unit)?=null
    private var methodHandsAudioGeneration=-1L
    private var methodHandsAudioUntil=0L
    private val methodHandsRead=mutableSetOf<String>()
    private fun methodHandsAudioBusy()=methodHandsAudioGeneration==pageGeneration&&android.os.SystemClock.elapsedRealtime()<methodHandsAudioUntil
    private fun methodHandsInstall(idle:()->Boolean,action:(Int)->Unit){
        methodHandsGeneration=pageGeneration
        methodHandsIdle=idle;methodHandsAction=action
        methodHandsTapGate.reset()
        methodHandsEntry=null
    }
    private fun methodHandsMidi(event:MidiEvent):Boolean{
        if(methodCourseUiFixture||methodHandsGeneration!=pageGeneration)return false
        if(!midi.ready||!hasWindowFocus()){methodHandsTapGate.reset();methodHandsEntry=null;return false}
        val available=methodHandsIdle?.invoke()==true
        val audioBlocked=available&&methodHandsAudioBusy()
        val result=when(event){
            is MidiEvent.NoteOn->if(event.velocity>0)methodHandsTapGate.down(event.channel,event.note,available,available&&!audioBlocked)
                else methodHandsTapGate.up(event.channel,event.note,available&&!audioBlocked)
            is MidiEvent.NoteOff->methodHandsTapGate.up(event.channel,event.note,available&&!audioBlocked)
            is MidiEvent.Control->{if(event.number in listOf(120,123))methodHandsTapGate.reset();return available}
        }
        if(result.fire!=null&&available&&!audioBlocked){
            val entry=methodHandsEntry.takeIf{methodHandsEntryGeneration==pageGeneration}
            if(entry!=null){methodHandsEntry=null;entry(result.fire!!)}
            else methodHandsAction?.invoke(result.fire!!)
        }
        return result.consume||available
    }
    private fun methodHandsHint(parent:android.widget.LinearLayout,label:String,action:()->Unit):android.widget.TextView{
        val hint=method001Plain(label,14f).apply{
            setTextColor(gold);gravity=android.view.Gravity.CENTER
            setPadding(dp(6),dp(10),dp(6),dp(10))
            isClickable=true;isFocusable=true
            setOnClickListener{action()}
        }
        add(parent,hint,4);return hint
    }
    private fun methodAnswerKey(black:Boolean,label:String=""):android.graphics.drawable.Drawable{
        val mark=object:android.graphics.drawable.Drawable(){
            val pen=android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG)
            override fun draw(canvas:android.graphics.Canvas){
                val r=android.graphics.RectF(bounds)
                r.inset(dp(1).toFloat(),dp(1).toFloat())
                val rad=dp(4).toFloat()
                pen.style=android.graphics.Paint.Style.FILL
                pen.color=if(black)0xff101724.toInt() else 0xfffaf7ed.toInt()
                canvas.drawRoundRect(r,rad,rad,pen)
                pen.style=android.graphics.Paint.Style.STROKE
                pen.strokeWidth=dp(1).toFloat()
                pen.color=if(black)0xffa4b9d1.toInt() else 0xffa9afbd.toInt()
                canvas.drawRoundRect(r,rad,rad,pen)
                pen.style=android.graphics.Paint.Style.FILL
                pen.color=if(black)0xff43536c.toInt() else 0xffd5d9dd.toInt()
                canvas.drawRoundRect(android.graphics.RectF(r.left+dp(3),r.bottom-dp(6),r.right-dp(3),r.bottom-dp(3)),dp(1).toFloat(),dp(1).toFloat(),pen)
                if(label.isNotBlank()){
                    pen.color=if(black)0xfff5f2eb.toInt() else 0xff182438.toInt()
                    pen.textAlign=android.graphics.Paint.Align.CENTER
                    pen.textSize=dp(10).toFloat()
                    pen.typeface=android.graphics.Typeface.DEFAULT_BOLD
                    canvas.drawText(label,r.centerX(),r.centerY()-(pen.ascent()+pen.descent())/2,pen)
                }
            }
            override fun setAlpha(alpha:Int){pen.alpha=alpha}
            override fun setColorFilter(filter:android.graphics.ColorFilter?){pen.colorFilter=filter}
            override fun getOpacity()=android.graphics.PixelFormat.TRANSLUCENT
            override fun getIntrinsicWidth()=dp(32)
            override fun getIntrinsicHeight()=dp(44)
        }
        mark.setBounds(0,0,dp(32),dp(44))
        return mark
    }
    private fun methodHandsTop(parent:android.widget.LinearLayout,label:String,back:()->Unit){
        val crumb=method001Plain("‹ Миры / "+label,14f).apply{
            setTextColor(gold);setPadding(0,dp(6),0,dp(8))
            isClickable=true;isFocusable=true;setOnClickListener{back()}
        }
        parent.addView(crumb,0,android.widget.LinearLayout.LayoutParams(-1,-2))
    }
    private fun methodHandsTheory(parent:android.widget.LinearLayout,explanation:android.widget.TextView?,art:View?,exercise:android.widget.LinearLayout,readKey:String,ready:()->Unit){
        if(methodCourseUiFixture)return
        val generation=pageGeneration
        val original=explanation?.text
        val pages=mutableListOf<CharSequence>()
        var page=0
        var built=false
        var reading=true
        var hint:android.widget.TextView?=null
        exercise.visibility=View.GONE
        explanation?.visibility=View.GONE
        art?.visibility=View.GONE
        fun openExercise(){
            if(!reading||generation!=pageGeneration)return
            reading=false;methodHandsRead.add(readKey)
            explanation?.visibility=View.GONE;art?.visibility=View.GONE
            hint?.visibility=View.GONE;exercise.visibility=View.VISIBLE
            ready()
        }
        fun render(){
            if(!built||!reading||generation!=pageGeneration)return
            val showArt=page==pages.size&&art!=null
            explanation?.visibility=if(page<pages.size)View.VISIBLE else View.GONE
            if(page<pages.size)explanation?.text=pages[page]
            art?.visibility=if(showArt)View.VISIBLE else View.GONE
            val total=pages.size+if(art!=null)1 else 0
            hint?.text=if(page+1<total)"Теория "+(page+1)+"/"+total+" · нажми любую клавишу"
                else "Нажми любую клавишу, чтобы продолжить"
            (body.parent as? android.widget.ScrollView)?.scrollTo(0,0)
        }
        fun advance(){
            if(!built||!reading||generation!=pageGeneration)return
            val count=pages.size+if(art!=null)1 else 0
            if(page+1>=count)openExercise()else{page++;render()}
        }
        hint=methodHandsHint(parent,"Подготовка теории…"){advance()}
        hint?.tag="method-hands-theory"
        methodHandsInstall({reading}){advance()}
        parent.post{
            if(generation!=pageGeneration)return@post
            if(readKey in methodHandsRead){openExercise();return@post}
            if(original!=null&&original.isNotBlank()&&explanation!=null){
                val width=(parent.width-parent.paddingLeft-parent.paddingRight).coerceAtLeast(dp(120))
                val scrollHeight=(body.parent as? android.widget.ScrollView)?.height?:resources.displayMetrics.heightPixels
                // Leave room for title, breadcrumb, progress and the MIDI hint.
                val budget=(scrollHeight*.40f).toInt().coerceAtLeast(dp(80))
                val layout=android.text.StaticLayout.Builder.obtain(original,0,original.length,explanation.paint,width)
                    .setLineSpacing(explanation.lineSpacingExtra,explanation.lineSpacingMultiplier)
                    .setIncludePad(true).build()
                for((a,b) in ru.keyquest.core.MethodCourseLogic.pageLines(List(layout.lineCount){layout.getLineBottom(it)},budget)){
                    val start=layout.getLineStart(a)
                    val end=layout.getLineEnd(b-1)
                    if(end>start)pages.add(original.subSequence(start,end))
                }
            }
            built=true
            if(pages.isEmpty()&&art==null)openExercise()else render()
        }
    }
    private fun methodHandsEnterPitch(action:(Int)->Unit){
        methodHandsEntryGeneration=pageGeneration
        methodHandsEntry=action
    }
    private fun methodHandsEditorControls(panel:android.view.ViewGroup):List<android.widget.TextView>{
        val result=mutableListOf<android.widget.TextView>()
        fun walk(v:View){
            if(v.visibility!=View.VISIBLE||!v.isEnabled)return
            if(v is android.widget.EditText||v is android.widget.CheckBox||
                v is android.widget.TextView&&v.isClickable){
                result.add(v as android.widget.TextView)
            }else if(v is android.view.ViewGroup)for(i in 0 until v.childCount)walk(v.getChildAt(i))
        }
        walk(panel)
        return result.filterNot{it.text.toString() in setOf("Подключение MIDI","К экрану","К стражу","К списку экранов")}
    }
    private fun methodHandsButtons(panel:android.widget.LinearLayout):List<android.widget.TextView>{
        // Only direct, actionable controls in the task panel. Diagnostics,
        // destructive/skip and navigation actions are never selected by a note.
        return methodHandsEditorControls(panel).filterNot{it is android.widget.EditText||it is android.widget.CheckBox}
            .filterNot{v->val t=v.text.toString();t in setOf("Подключение MIDI","Пропустить игру","Пропустить","Отменить","Отменить попытку","К экрану","К стражу","К списку экранов")||t.startsWith("Вернуться к ")||t.startsWith("На инструменте только")}
    }
    private fun methodHandsPanel(panel:android.widget.LinearLayout,feedback:android.widget.TextView,idle:()->Boolean,onRetry:()->Unit,finished:()->Boolean,editor:Boolean=false){
        val gen=pageGeneration
        val hint=methodHandsHint(panel.parent as android.widget.LinearLayout,"Управление с синтезатора"){}
        hint.tag="method-hands-controls"
        if(editor){
            val parent=panel.parent as android.widget.LinearLayout
            parent.removeView(hint)
            parent.addView(hint,parent.indexOfChild(panel).coerceAtLeast(0))
        }
        var cursor=0
        var lastMenu=emptyList<String>()
        var showTouchControls=false
        val compact=java.util.WeakHashMap<android.widget.TextView,Pair<android.widget.LinearLayout.LayoutParams,android.widget.LinearLayout.LayoutParams>>()
        var field:android.widget.EditText?=null
        var letter=0
        val alphabet="абвгдеёжзийклмнопрстуфхцчшщъыьэюяabcdefghijklmnopqrstuvwxyz0123456789.,!?-".toList()
        fun title(v:android.widget.TextView):String=when(v){
            is android.widget.EditText->"Текст: "+(v.hint?.toString()?.takeIf{it.isNotBlank()}?:v.text.toString().take(40).ifBlank{"ввести"})
            is android.widget.CheckBox->(if(v.isChecked)"✓ " else "□ ")+v.text
            else->v.text.toString()
        }
        fun menu():List<android.widget.TextView>{
            val all=methodHandsEditorControls(panel)
            val labels=all.map{title(it)}
            if(labels!=lastMenu){cursor=cursor.coerceIn(0,(all.size-1).coerceAtLeast(0));lastMenu=labels}
            return all
        }
        fun compactControls(buttons:List<android.widget.TextView>){
            if(!editor)return
            val hide=midi.ready&&!showTouchControls
            for(v in buttons){
                if(v is android.widget.EditText||v is android.widget.CheckBox)continue
                val parent=v.parent as? android.widget.LinearLayout?:continue
                if(parent.orientation!=android.widget.LinearLayout.VERTICAL)continue
                val lp=v.layoutParams as? android.widget.LinearLayout.LayoutParams?:continue
                val before=compact[v]
                if(hide){
                    if(before==null||lp!==before.second){
                        val tiny=android.widget.LinearLayout.LayoutParams(lp.width,0)
                        compact[v]=lp to tiny
                        v.layoutParams=tiny
                    }
                }else if(before!=null){
                    if(lp===before.second)v.layoutParams=before.first
                    compact.remove(v)
                }
            }
        }
        if(editor){
            val parent=panel.parent as android.widget.LinearLayout
            var toggle:android.widget.TextView?=null
            val control=methodHandsHint(parent,"Показать экранные кнопки"){
                showTouchControls=!showTouchControls
                toggle?.text=if(showTouchControls)"Скрыть экранные кнопки" else "Показать экранные кнопки"
                compactControls(menu())
            }
            toggle=control
            parent.removeView(control)
            parent.addView(control,parent.indexOfChild(panel).coerceAtLeast(0))
        }
        fun activate(v:android.widget.TextView){
            if(v is android.widget.EditText){field=v;letter=0}
            else v.performClick()
        }
        fun editText(note:Int){
            val e=field?:return
            if(!e.isAttachedToWindow){field=null;return}
            val chars=e.text
            when(note%12){
                0->letter=ru.keyquest.core.MethodCourseLogic.menuMove(letter,alphabet.size,-1)
                2->letter=ru.keyquest.core.MethodCourseLogic.menuMove(letter,alphabet.size,1)
                4->chars.append(alphabet[letter])
                5->if(chars.isNotEmpty())chars.delete(chars.length-1,chars.length)
                7->chars.append(" ")
                9->field=null
                11->{letter=if(letter<33)33 else if(letter<59)59 else 0}
            }
        }
        val originalDrawables=java.util.WeakHashMap<android.widget.TextView,Array<android.graphics.drawable.Drawable?>>()
        val originalDescriptions=java.util.WeakHashMap<android.widget.TextView,CharSequence?>()
        val originalPadding=java.util.WeakHashMap<android.widget.TextView,Int>()
        val decorated=java.util.WeakHashMap<android.widget.TextView,String>()
        fun decorateAnswers(buttons:List<android.widget.TextView>,enabled:Boolean){
            val labels=listOf("До","Ре","Ми","Фа","Соль","Ля","Си")
            val wanted=if(!editor&&enabled&&buttons.size in 2..7)buttons else emptyList()
            for(v in decorated.keys.toList()){
                if(v !in wanted){
                    originalDrawables.remove(v)?.let{v.setCompoundDrawables(it[0],it[1],it[2],it[3])}
                    v.contentDescription=originalDescriptions.remove(v)
                    originalPadding.remove(v)?.let{v.compoundDrawablePadding=it}
                    decorated.remove(v)
                }
            }
            for((i,v) in wanted.withIndex()){
                val black=wanted.size==2&&i==1
                val label=if(wanted.size==2)"" else labels[i]
                val instruction=if(wanted.size==2)if(black)"Любая чёрная клавиша" else "Любая белая клавиша" else "Клавиша "+label
                val key=instruction+":"+v.text
                if(decorated[v]==key)continue
                if(!decorated.containsKey(v)){
                    originalDrawables[v]=v.compoundDrawables.map{it}.toTypedArray()
                    originalDescriptions[v]=v.contentDescription
                    originalPadding[v]=v.compoundDrawablePadding
                }
                val prior=originalDrawables[v]
                v.setCompoundDrawables(methodAnswerKey(black,label),prior?.get(1),prior?.get(2),prior?.get(3))
                v.compoundDrawablePadding=dp(12)
                v.contentDescription=instruction+": "+v.text
                decorated[v]=key
            }
        }
        val played=java.util.WeakHashMap<android.widget.TextView,Boolean>()
        fun options():List<android.widget.TextView>{
            val buttons=methodHandsButtons(panel)
            val continueExample=buttons.firstOrNull{it.text.toString()=="Продолжить обучение"}
            val optionalExample=buttons.firstOrNull{it.text.toString() in setOf("Послушать пример","Послушать пример звука","Послушать")}
            if(continueExample!=null&&optionalExample!=null)return listOf(optionalExample,continueExample)
            // Exposition adapters which require listening retain their existing
            // heard/completion guard, but both commands are visible together.
            val nextExample=buttons.firstOrNull{it.text.toString() in setOf("Дальше","Продолжить","Следующий пример")}
            if(buttons.size==2&&optionalExample!=null&&nextExample!=null)return listOf(optionalExample,nextExample)
            val starts=buttons.filter{it.text.toString() in setOf("Начать игру","Начать с отсчётом","Начать","Играть","Повторить на MIDI","Начать ответ на MIDI","Начать тренировку","Начать сравнения","Начать пробную проверку","Повторить знакомый вариант","Начать новую попытку","Следующее сравнение","Дальше","Продолжить","Исправить ответ","Повторить все пять вопросов","Повторить фразы","Проверить педаль")}
            val sample=buttons.firstOrNull{it.text.toString() in setOf("Прослушать образец","Послушать","Послушать два звука","Послушать диктант")}
            val message=feedback.text.toString()
            val readyToAnswer=message.contains("Теперь")||message.contains("Пример завершён")||message.contains("Пример закончился")||message.contains("Прослушано")
            if(sample!=null&&!readyToAnswer&&(played[sample]!=true||message.contains("Сначала дослушай")||message.contains("Повтори прослушивание")||message.contains("Не удалось воспроизвести")))return listOf(sample)
            val pedalCheck=starts.firstOrNull{it.text.toString()=="Проверить педаль"}
            if(pedalCheck!=null&&!message.contains("Педаль распознана"))return listOf(pedalCheck)
            val primary=starts.firstOrNull{it!==pedalCheck}
            if(primary!=null)return listOf(primary)
            val answers=buttons.filterNot{it.text.toString().startsWith("Послушать")||it.text.toString().startsWith("Прослушать")||it.text.toString().matches(Regex("[123]\\. .*звук.*"))||it.text.toString() in setOf("Медленнее","Быстрее","Начать с диагностики","Пропустить пример","Зафиксировать ответ","Завершить фрагмент")}
            if(answers.isNotEmpty())return answers
            return buttons.filterNot{it.text.toString() in setOf("Пропустить пример","Зафиксировать ответ","Завершить фрагмент")}
        }
        fun refresh(){
            if(gen!=pageGeneration||!hint.isAttachedToWindow)return
            val buttons=if(editor)menu()else options()
            if(editor)compactControls(buttons)
            if(!midi.ready){methodHandsTapGate.reset();methodHandsEntry=null}
            if(field?.isAttachedToWindow==false)field=null
            decorateAnswers(buttons,idle()&&!finished()&&!methodHandsAudioBusy())
            val label=when{
                !midi.ready->"MIDI отключён · используй экран или подключи синтезатор"
                methodHandsAudioBusy()->"Слушай пример до конца"
                !idle()->"Играй на синтезаторе"
                methodHandsEntry!=null&&methodHandsEntryGeneration==gen->"Сыграй нужную ноту и отпусти клавишу"
                field!=null->"Текст: "+field!!.text.toString().takeLast(70)+"\nБуква: "+alphabet[letter]+"\nДо/Ре — выбрать букву · Ми — добавить\nФа — стереть · Соль — пробел · Ля — готово · Си — сменить алфавит"
                finished()->"Нажми любую клавишу, чтобы продолжить или повторить"
                editor&&buttons.isNotEmpty()->"Команда "+(cursor+1)+"/"+buttons.size+": "+title(buttons[cursor])+"\nДо — назад · Ре — вперёд · Ми — выполнить"+(if(buttons.any{it.text.toString()=="Ввести ноту с MIDI"})"\nЧёрная — ввод ноты" else "")+"\nЛя/Си — прокрутка вверх/вниз"+(if(feedback.text.isNotBlank())"\n"+feedback.text.toString().take(180) else "")
                !editor&&buttons.size>7->"Команда "+(cursor.coerceAtMost(buttons.lastIndex)+1)+"/"+buttons.size+": "+title(buttons[cursor.coerceAtMost(buttons.lastIndex)])+"\nДо — назад · Ре — вперёд · Ми — выполнить"
                buttons.size==1->"Любая клавиша · "+buttons[0].text
                buttons.size==2->"Выбери ответ клавишей указанного цвета"
                buttons.size in 3..7->"Нажми клавишу, указанную рядом с ответом"
                else->"Для этого действия используй экран"
            }
            if(hint.text.toString()!=label)hint.text=label
            hint.postDelayed({refresh()},250)
        }
        methodHandsInstall(idle){
            if(field!=null){editText(it);return@methodHandsInstall}
            if(finished()){onRetry();return@methodHandsInstall}
            val buttons=if(editor)menu()else options()
            if(editor||buttons.size>7){
                if(buttons.isNotEmpty()){
                    cursor=cursor.coerceIn(0,buttons.lastIndex)
                    when(it%12){
                        0->cursor=ru.keyquest.core.MethodCourseLogic.menuMove(cursor,buttons.size,-1)
                        2->cursor=ru.keyquest.core.MethodCourseLogic.menuMove(cursor,buttons.size,1)
                        4->activate(buttons[cursor])
                        1,3,6,8,10->if(editor)buttons.firstOrNull{v->v.text.toString()=="Ввести ноту с MIDI"}?.let{activate(it)}
                        9,11->if(editor)(this@MainActivity.body.parent as? android.widget.ScrollView)?.let{scroll->scroll.smoothScrollBy(0,((scroll.height*.65f).toInt())*(if(it%12==9)-1 else 1))}
                    }
                }
            }else{
                val option=ru.keyquest.core.MethodCourseLogic.navigationChoice(it,buttons.size)
                if(option>=0){val selected=buttons[option];played[selected]=true;selected.performClick()}
            }
        }
        hint.setOnClickListener{if(idle()&&!methodHandsAudioBusy()){if(finished())onRetry()else if(editor)menu().getOrNull(cursor)?.let{activate(it)}else options().singleOrNull()?.let{played[it]=true;it.performClick()}}}
        hint.post{refresh()}
    }
    private fun methodHandsAdvanceGuardian(id:String){
        if(methodCourseUiFixture||!midi.ready)return
        val gen=pageGeneration
        body.postDelayed({
            if(gen!=pageGeneration||!midi.ready||!hasWindowFocus())return@postDelayed
            val g=methodGuardianData(id)?:return@postDelayed
            val tasks=method001Objects(g.getJSONArray("tasks"))
            val next=tasks.firstOrNull{!ru.keyquest.core.MethodCourseLogic.trainingPassed(methodGuardianState(id,it.getString("id")))}
            if(next!=null)methodCourseRunTask(next.getString("lesson"),next.getInt("screen"),next.getInt("task"),id)
            else if(tasks.isNotEmpty()){
                val route=methodRouteTokens()
                val following=route.getOrNull(route.indexOf("g:"+id)+1)
                if(following!=null)methodOpenRoute(following)else methodCourseIntro()
            }
        },850)
    }
    private fun methodHandsAdvanceCourse(lesson:String,screenIndex:Int){
        if(methodCourseUiFixture||!midi.ready)return
        val generation=pageGeneration
        body.postDelayed({
            if(generation!=pageGeneration||!midi.ready||!hasWindowFocus())return@postDelayed
            val screens=method001Objects(methodCourseData(lesson).getJSONArray("screens"))
            if(screenIndex !in screens.indices)return@postDelayed
            val tasks=method001Objects(screens[screenIndex].getJSONArray("tasks"))
            val next=tasks.indexOfFirst{!methodTaskEvidence(it)}
            if(next>=0){
                if(methodManualReviewAvailable(tasks[next]))methodCourseScreen(lesson,screenIndex)
                else methodCourseRunTask(lesson,screenIndex,next,null)
            }
            else if(methodMarkStage(lesson,screenIndex,screens.size)){
                if(screenIndex+1<screens.size)methodCourseScreen(lesson,screenIndex+1)
                else{
                    val route=methodRouteTokens()
                    val following=route.getOrNull(route.indexOf(lesson)+1)
                    if(following!=null)methodOpenRoute(following)else methodCourseIntro()
                }
            }
        },850)
    }
