from pathlib import Path
import shutil
root=Path("KeyQuest-v2.0")
core=root/"core/src/main/kotlin/ru/keyquest/core"
app=root/"app/src/main/java/ru/keyquest/app"
tests=root/"app/src/androidTest/java/ru/keyquest/app"
def patch(p,old,new,count=1):
    s=p.read_text(encoding="utf-8")
    assert s.count(old)==count,(str(p),old[:150],s.count(old))
    p.write_text(s.replace(old,new),encoding="utf-8")
shutil.copyfile("overlays/v135/RepertoireFragments.kt",core/"RepertoireFragments.kt")
p=app/"MainActivity.kt"
patch(p,'''                    val footer=row().apply{
                        gravity=Gravity.CENTER_VERTICAL
                        background=rounded(panel,13)
                    }''','''                    val footer=row().apply{
                        tag="ribbon-lesson-footer"
                        gravity=Gravity.CENTER
                        setPadding(dp(6),0,dp(6),0)
                        background=rounded(panel,13)
                    }''')
patch(p,'''                    },LinearLayout.LayoutParams(0,-2,1f))
                    footer.addView(LessonModeMark(this@MainActivity,mode,if(focus)gold else muted),
                        LinearLayout.LayoutParams(dp(35),dp(28)))''','''                    },LinearLayout.LayoutParams(-2,-2))
                    footer.addView(LessonModeMark(this@MainActivity,mode,if(focus)gold else muted),
                        LinearLayout.LayoutParams(dp(35),dp(28)).apply{marginStart=dp(12)})''')
patch(p,'''        body.tag="ribbon-campaign"
        val scroll=body.parent as android.widget.ScrollView
        scroll.tag="ribbon-scroll"''','''        body.tag="ribbon-campaign"
        val scroll=body.parent as android.widget.ScrollView
        // The tint lives inside each native world section. Remove only the
        // campaign's ancestor insets; normal pages retain their padding.
        var edge:View?=body
        while(edge!=null){
            val current=edge
            current.setPadding(0,0,0,0)
            val lp=current.layoutParams
            if(lp is android.view.ViewGroup.MarginLayoutParams){
                lp.setMargins(0,0,0,0);lp.marginStart=0;lp.marginEnd=0
                lp.width=android.view.ViewGroup.LayoutParams.MATCH_PARENT
                current.layoutParams=lp
            }
            if(current===root)break
            edge=current.parent as? View
        }
        scroll.clipToPadding=false
        scroll.tag="ribbon-scroll"''')
patch(p,'            add(body,section,0)','            body.addView(section,LinearLayout.LayoutParams(-1,-2))')
p=app/"RibbonRoute.kt"
patch(p,'''        setMeasuredDimension(w,max(leftBottom,rightBottom)+dp(if(mascot!=null)100 else if(hasExitStairs)38 else 18))''','''        // Keep the bottom clearance INSIDE the final world's tinted area.
        val tail=if(!interior&&world==12)84 else if(mascot!=null)100 else if(hasExitStairs)38 else 18
        setMeasuredDimension(w,max(leftBottom,rightBottom)+dp(tail))''')
p=app/"RepertoirePlayer.kt"
patch(p,"import ru.keyquest.core.RepertoirePractice","import ru.keyquest.core.RepertoirePractice\nimport ru.keyquest.core.RepertoireRange\nimport ru.keyquest.core.RepertoireFragments")
patch(p,"    private var hand=RepertoireHand.BOTH","    private var hand=RepertoireHand.BOTH\n    private var range:RepertoireRange?=null\n    private var scopedScore=fullScore")
patch(p,'''    private fun selectHand(mode:RepertoireHand){
        if(mode==hand||mode !in RepertoirePractice.available(fullScore))return
        stop()
        hand=mode
        score=RepertoirePractice.select(fullScore,mode)
        key=RepertoirePractice.progressKey(fullScore,mode)''','''    private fun selectHand(mode:RepertoireHand){
        if(mode==hand||mode !in RepertoirePractice.available(scopedScore))return
        selectExercise(mode,range)
    }
    private fun selectExercise(mode:RepertoireHand,selectedRange:RepertoireRange?){
        val scoped=runCatching{RepertoireFragments.select(fullScore,selectedRange)}.getOrElse{
            message(it.message?:"Недоступный фрагмент");return
        }
        if(mode !in RepertoirePractice.available(scoped)){
            message("В этом фрагменте нет нот выбранной руки. Выбери обе руки или другую партию.");return
        }
        stop()
        hand=mode;range=selectedRange;scopedScore=scoped
        score=RepertoirePractice.select(scoped,mode)
        key=RepertoireFragments.progressKey(fullScore,mode,range)''')
patch(p,'''        refreshHands()
        message(if(completed)"Режим пройден. Старт начнёт его заново." else "Режим изменён. Отпусти клавиши и нажми Старт.")''','''        refreshHands()
        rangeButton.text=range?.let{it.first.toString()+"–"+it.last}?:if(RepertoireFragments.byBars(fullScore))"Такты" else "Фрагмент"
        message(if(completed)"Режим пройден. Старт начнёт его заново." else "Режим изменён. Отпусти клавиши и нажми Старт.")
        val boundary=score.warnings.filter{it.startsWith("Фрагмент:")}
        if(boundary.isNotEmpty())android.app.AlertDialog.Builder(context)
            .setTitle("Границы фрагмента").setMessage(boundary.joinToString(" ")).setPositiveButton("Понятно",null).show()
    }
    private val rangeButton=Button(context).apply{
        tag="repertoire-range";isAllCaps=false;minHeight=0;minimumHeight=0;textSize=12f
        text=if(RepertoireFragments.byBars(fullScore))"Такты" else "Фрагмент"
        contentDescription="Выбрать фрагмент произведения"
        setOnClickListener{chooseRange()}
    }
    private fun chooseRange(){
        stop()
        val count=RepertoireFragments.count(fullScore)
        val byBars=RepertoireFragments.byBars(fullScore)
        val wrap=LinearLayout(context).apply{
            orientation=VERTICAL
            val pad=(18*resources.displayMetrics.density).toInt()
            setPadding(pad,pad,pad,pad)
        }
        fun picker(label:String,value:Int):android.widget.NumberPicker{
            wrap.addView(TextView(context).apply{text=label})
            return android.widget.NumberPicker(context).apply{
                minValue=1;maxValue=count;wrapSelectorWheel=false
                this.value=value.coerceIn(1,count)
                setFormatter{RepertoireFragments.label(fullScore,it)}
                wrap.addView(this,LayoutParams(-1,-2))
            }
        }
        val from=picker("Начало",range?.first?:1)
        val to=picker("Конец",range?.last?:minOf(count,if(byBars)4 else 8))
        val hint=TextView(context).apply{
            text=if(byBars)"Такты в порядке исполнения, включая повторы." else "MIDI без тактов: позиции последовательных нот или аккордов."
        }
        wrap.addView(hint)
        val dialog=android.app.AlertDialog.Builder(context)
            .setTitle(if(byBars)"Разучивание по тактам" else "Разучивание по этапам")
            .setView(wrap)
            .setPositiveButton("Выбрать",null)
            .setNeutralButton("Всё произведение"){_,_->selectExercise(hand,null)}
            .setNegativeButton("Отмена",null).create()
        dialog.setOnShowListener{
            dialog.getButton(android.app.AlertDialog.BUTTON_POSITIVE).setOnClickListener{
                from.clearFocus();to.clearFocus()
                if(from.value>to.value){hint.text="Начало не может быть позже конца";return@setOnClickListener}
                val candidate=RepertoireRange(from.value,to.value)
                val result=runCatching{RepertoireFragments.select(fullScore,candidate)}
                val selected=result.getOrNull()
                if(selected==null){hint.text=result.exceptionOrNull()?.message?:"Нет нот";return@setOnClickListener}
                if(hand !in RepertoirePractice.available(selected)){
                    hint.text="Нет нот выбранной руки. Выбери другой фрагмент.";return@setOnClickListener
                }
                dialog.dismiss();selectExercise(hand,candidate)
            }
        }
        dialog.show()''')
patch(p,'''        for((mode,button) in handButtons){
            button.isSelected=mode==hand''','''        for((mode,button) in handButtons){
            button.isEnabled=mode in RepertoirePractice.available(scopedScore)
            button.isSelected=mode==hand''')
patch(p,'''        addView(handRow,LayoutParams(-1,-2))
        refreshHands()''','''        handRow.addView(rangeButton,LayoutParams(0,(38*resources.displayMetrics.density).toInt(),1f))
        addView(handRow,LayoutParams(-1,-2))
        refreshHands()''')
patch(p,'''        status.text=hint+"  ·  Этап "+stage+" / "+score.onsets.size+"  ·  "+value''','''        val fragment=range?.let{" · "+(if(RepertoireFragments.byBars(fullScore))"Такты " else "Позиции ")+it.first+"–"+it.last}.orEmpty()
        status.text=hint+fragment+"  ·  Этап "+stage+" / "+score.onsets.size+"  ·  "+value''')
p=tests/"NavigationInstrumentedTest.kt"
patch(p,'''                    assertNotNull(strip)
                    val skill=skills''','''                    assertNotNull(strip)
                    val footer=strip.parent as android.widget.LinearLayout
                    assertEquals("ribbon-lesson-footer",footer.tag)
                    assertEquals(android.view.Gravity.CENTER,footer.gravity and (android.view.Gravity.HORIZONTAL_GRAVITY_MASK or android.view.Gravity.VERTICAL_GRAVITY_MASK))
                    assertEquals(footer.paddingLeft,footer.paddingRight)
                    val markView=footer.getChildAt(1)
                    assertTrue((markView.layoutParams as android.widget.LinearLayout.LayoutParams).marginStart>0)
                    val skill=skills''')
patch(p,'''                val width=activity.resources.displayMetrics.widthPixels''','''                val campaign=views().single{it.tag=="ribbon-campaign"}
                val ribbonScroll=views().single{it.tag=="ribbon-scroll"}
                for(v in listOf(campaign,ribbonScroll)){
                    assertEquals(0,v.paddingLeft);assertEquals(0,v.paddingRight)
                    assertEquals(0,v.paddingTop);assertEquals(0,v.paddingBottom)
                }
                val width=activity.resources.displayMetrics.widthPixels''')
p=root/"tests/CoreTest.kt"
patch(p,"    auditHandPractice { condition,message -> ok(condition,message) }",
    "    auditHandPractice { condition,message -> ok(condition,message) }\n    auditRepertoireFragments { condition,message -> ok(condition,message) }")
with p.open("a",encoding="utf-8") as f:
    f.write(Path("overlays/v135/FragmentAudit.inc").read_text(encoding="utf-8"))
p=root/"app/build.gradle.kts"
patch(p,'versionName = "3.8.110-hand-practice"','versionName = "3.8.111-fragments-ribbon"')
patch(p,"versionCode = 136","versionCode = 137")
print("3.8.111: balanced lesson footer, full-width campaign tints, independently saved practice ranges.")
