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
shutil.copyfile("overlays/v134/RepertoirePractice.kt",core/"RepertoirePractice.kt")
p=app/"RepertoirePlayer.kt"
patch(p,"import ru.keyquest.core.RepertoireScore","import ru.keyquest.core.RepertoireScore\nimport ru.keyquest.core.RepertoireHand\nimport ru.keyquest.core.RepertoirePractice")
patch(p,"context:Context,private val score:RepertoireScore,private val ready:()->Boolean,",
    "context:Context,private val fullScore:RepertoireScore,private val ready:()->Boolean,")
patch(p,'''    private val key=score.source+"|"+score.title
    private var stage=preferences.getInt(key,1).coerceIn(1,score.onsets.size)''','''    private var hand=RepertoireHand.BOTH
    private var score=fullScore
    private var key=RepertoirePractice.progressKey(fullScore,hand)
    private var completed=preferences.getBoolean(key+"|completed",false)
    private var stage=if(completed)score.onsets.size else preferences.getInt(key,1).coerceIn(1,score.onsets.size)''')
patch(p,"    private val staff=RepertoireStaff(context,score)","    private var staff=RepertoireStaff(context,score)")
patch(p,'''    init{
        orientation=VERTICAL''','''    private val handButtons=mutableMapOf<RepertoireHand,Button>()
    private fun refreshHands(){
        for((mode,button) in handButtons){
            button.isSelected=mode==hand
            button.alpha=if(mode==hand)1f else if(button.isEnabled).75f else .35f
            button.setTextColor(if(mode==hand)0xffe6c27b.toInt() else Color.WHITE)
            button.contentDescription=mode.label+if(mode==hand)" · выбран режим" else ""
        }
    }
    private fun selectHand(mode:RepertoireHand){
        if(mode==hand||mode !in RepertoirePractice.available(fullScore))return
        stop()
        hand=mode
        score=RepertoirePractice.select(fullScore,mode)
        key=RepertoirePractice.progressKey(fullScore,mode)
        completed=preferences.getBoolean(key+"|completed",false)
        stage=if(completed)score.onsets.size else preferences.getInt(key,1).coerceIn(1,score.onsets.size)
        val index=indexOfChild(staff)
        removeView(staff)
        staff=RepertoireStaff(context,score)
        addView(staff,index,LayoutParams(-1,0,1.8f))
        val original=score.prefix(stage)
        target=RepertoireRepeat.atSpeed(original,speedPercent)
        staff.targetEnd=original.maxOf{it.end}
        refreshHands()
        message(if(completed)"Режим пройден. Старт начнёт его заново." else "Режим изменён. Отпусти клавиши и нажми Старт.")
    }
    init{
        orientation=VERTICAL''')
patch(p,'''        addView(row,LayoutParams(-1,-2))
        addView(status,LayoutParams(-1,-2))''','''        addView(row,LayoutParams(-1,-2))
        val handRow=LinearLayout(context).apply{orientation=HORIZONTAL;gravity=Gravity.CENTER_VERTICAL;tag="repertoire-hands"}
        val available=RepertoirePractice.available(fullScore)
        for(mode in listOf(RepertoireHand.LEFT,RepertoireHand.RIGHT,RepertoireHand.BOTH)){
            val button=Button(context).apply{
                isAllCaps=false;text=mode.label;tag="repertoire-hand-"+mode.name.lowercase()
                isEnabled=mode in available
                minHeight=0;minimumHeight=0;textSize=12f
                setOnClickListener{selectHand(mode)}
            }
            handButtons[mode]=button
            handRow.addView(button,LayoutParams(0,(38*resources.displayMetrics.density).toInt(),1f))
        }
        addView(handRow,LayoutParams(-1,-2))
        refreshHands()
        addView(status,LayoutParams(-1,-2))''')
patch(p,'''        message("Подключи MIDI. Нажми Старт.")''','''        staff.targetEnd=score.prefix(stage).maxOf{it.end}
        message(if(completed)"Режим пройден. Старт начнёт его заново." else "Подключи MIDI. Нажми Старт.")''')
patch(p,'''        status.text="Этап "+stage+" / "+score.onsets.size+"  ·  "+value''','''        val hint=when(hand){
            RepertoireHand.BOTH->"Обе руки"
            RepertoireHand.RIGHT->"Правая · верхний стан"
            RepertoireHand.LEFT->"Левая · нижний стан"
        }
        status.text=hint+"  ·  Этап "+stage+" / "+score.onsets.size+"  ·  "+value''')
patch(p,'''    fun begin(){
        if(phase==Phase.COMPLETE)stage=1
        stop()
        if(!ready()){message("MIDI не подключено. Вернись в библиотеку и открой MIDI.");return}
        demo()
    }''','''    fun begin(){
        stop()
        if(!ready()){message("MIDI не подключено. Вернись в библиотеку и открой MIDI.");return}
        if(completed){
            completed=false;stage=1
            preferences.edit().remove(key).remove(key+"|completed").apply()
        }
        demo()
    }''')
patch(p,'''            phase=Phase.COMPLETE;preferences.edit().remove(key).apply()''','''            phase=Phase.COMPLETE;completed=true
            preferences.edit().putInt(key,stage).putBoolean(key+"|completed",true).apply()''')
# Retain the single selected bass staff rather than an empty treble staff.
p=app/"RepertoireStaff.kt"
patch(p,'    private val activeStaff=if(glyphs.any{it.staff==2})listOf(1,2) else listOf(1)',
    '    private val activeStaff=glyphs.map{it.staff}.distinct().sorted().ifEmpty{listOf(1)}')
p=root/"tests/CoreTest.kt"
patch(p,"    auditWrittenNotation { condition,message -> ok(condition,message) }",
    "    auditWrittenNotation { condition,message -> ok(condition,message) }\n    auditHandPractice { condition,message -> ok(condition,message) }")
with p.open("a",encoding="utf-8") as f:
    f.write(Path("overlays/v134/HandPracticeAudit.inc").read_text(encoding="utf-8"))
p=tests/"RepertoireInstrumentedTest.kt"
patch(p,"    @Test fun unsupportedScoreCannotSilentlyChangeMusic(){",'''    @Test fun handModeSwitchKeepsIndependentStages(){
        val context=androidx.test.platform.app.InstrumentationRegistry.getInstrumentation().targetContext
        val score=RepertoireXml.parse(fixture.toByteArray(),"fixture","KeyQuest","hand-mode-instrumentation")
        val prefs=context.getSharedPreferences("repertoire_learning_v1",android.content.Context.MODE_PRIVATE)
        val base=ru.keyquest.core.RepertoirePractice.progressKey(score,ru.keyquest.core.RepertoireHand.BOTH)
        val right=ru.keyquest.core.RepertoirePractice.progressKey(score,ru.keyquest.core.RepertoireHand.RIGHT)
        val left=ru.keyquest.core.RepertoirePractice.progressKey(score,ru.keyquest.core.RepertoireHand.LEFT)
        prefs.edit().putInt(base,2).putInt(right,1).putInt(left,1).putBoolean(left+"|completed",true).commit()
        try{
            androidx.test.platform.app.InstrumentationRegistry.getInstrumentation().runOnMainSync{
                val player=RepertoirePlayer(context,score,{false},{ { } },{},{})
                fun button(mode:String)=player.findViewWithTag<android.widget.Button>("repertoire-hand-"+mode)
                fun status():String=(player.getChildAt(2) as android.widget.TextView).text.toString()
                assertTrue(status().contains("2 / 2"))
                button("right").performClick()
                assertTrue(status().contains("1 / 2"))
                assertTrue(button("right").isSelected)
                button("left").performClick()
                assertTrue(status().contains("1 / 1")&&status().contains("Режим пройден"))
                button("both").performClick()
                assertTrue(status().contains("2 / 2"))
                assertEquals(2,prefs.getInt(base,0))
                assertTrue(prefs.getBoolean(left+"|completed",false))
                player.stop()
            }
        }finally{prefs.edit().remove(base).remove(right).remove(left).remove(left+"|completed").commit()}
    }
    @Test fun unsupportedScoreCannotSilentlyChangeMusic(){''')
p=root/"app/build.gradle.kts"
patch(p,'versionName = "3.8.109-written-notation"','versionName = "3.8.110-hand-practice"')
patch(p,"versionCode = 135","versionCode = 136")
print("3.8.110: staff-based separate-hand exercises, independent resume and completion, filtered notation.")
