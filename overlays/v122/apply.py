from pathlib import Path
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
core=root/"core/src/main/kotlin/ru/keyquest/core"
tests=root/"app/src/androidTest/java/ru/keyquest/app"

def patch(p,old,new,count=1):
    s=p.read_text(encoding="utf-8")
    assert s.count(old)==count,(str(p),old[:150],s.count(old))
    p.write_text(s.replace(old,new),encoding="utf-8")

p=app/"MainActivity.kt"
# card() may already be attached to body. Use an explicit detached factory for
# the search result cards, which are owned by the results container.
patch(p,'        add(body,intro,0)\n        val all=runCatching{assets.open("repertoire.tsv")',
        '        if(intro.parent==null)add(body,intro,0)\n        val all=runCatching{assets.open("repertoire.tsv")')
patch(p,'''            for(entry in found.drop(repertoirePage*30).take(30)){
                val c=card()''','''            for(entry in found.drop(repertoirePage*30).take(30)){
                val c=col().apply{
                    tag="repertoire-entry"
                    background=CastleSkin.panel(panel,palette.outline,radius=dp(12).toFloat())
                    setPadding(dp(12),dp(10),dp(12),dp(10))
                }''')
patch(p,'''        button(c,"К библиотеке"){repertoire()}
        add(body,c,0)
        val generation=pageGeneration''','''        button(c,"К библиотеке"){repertoire()}
        if(c.parent==null)add(body,c,0)
        val generation=pageGeneration''')
# Index normalized metadata once per opening, not on every keystroke.
patch(p,'''        fun render(){
            list.removeAllViews()
            val q=normalize(repertoireSearch).trim()
            val found=if(q.isEmpty())all else all.filter{e->q.split(Regex("\\s+")).all{word->
                word in normalize(e.title+" "+e.composer+" "+e.collection)
            }}'''.replace('Regex("\\s+")','Regex("\\\\s+")'),
'''        val indexed=all.map{e->e to normalize(e.title+" "+e.composer+" "+e.collection)}
        fun render(){
            list.removeAllViews()
            val q=normalize(repertoireSearch).trim()
            val terms=q.split(Regex("\\\\s+")).filter{it.isNotBlank()}
            val found=if(terms.isEmpty())all else indexed.filter{(_,haystack)->terms.all{it in haystack}}.map{it.first}''')

# Overlay a compact horizontal row on the full-width content. There is no
# common fill. The scroll view extends underneath; end padding lets the last
# actionable item be brought above the floating buttons.
start='    private fun showCampaignFrame(){'
end='    private var campaignMidiStatus:TextView?=null'
s=p.read_text(encoding="utf-8")
a=s.index(start);b=s.index(end,a)
s=s[:a]+'''    private fun showCampaignFrame(){
        val frame=android.widget.FrameLayout(this).apply{
            tag="campaign-frame"
            setBackgroundColor(panel)
        }
        (root.parent as? android.view.ViewGroup)?.removeView(root)
        frame.addView(root,android.widget.FrameLayout.LayoutParams(-1,-1))
        (body.parent as? android.widget.ScrollView)?.apply{
            setPadding(paddingLeft,paddingTop,paddingRight,paddingBottom+dp(66))
            clipToPadding=false
        }
        campaignRail?.let{rail->
            (rail.parent as? android.view.ViewGroup)?.removeView(rail)
            frame.addView(rail,android.widget.FrameLayout.LayoutParams(-2,-2,
                Gravity.BOTTOM or Gravity.CENTER_HORIZONTAL).apply{bottomMargin=dp(6)})
            if(android.os.Build.VERSION.SDK_INT>=30){
                frame.setOnApplyWindowInsetsListener{_,insets->
                    rail.visibility=if(insets.isVisible(android.view.WindowInsets.Type.ime()))View.GONE else View.VISIBLE
                    insets
                }
            }
        }
        setContentView(frame)
    }
'''+s[b:]
p.write_text(s,encoding="utf-8")
patch(p,'''        val header=col().apply{
            tag="campaign-floating-nav"
            gravity=Gravity.CENTER
            setPadding(0,dp(2),0,dp(2))
            background=CastleSkin.panel(panel,palette.outline,radius=dp(12).toFloat())
        }''','''        val header=row().apply{
            tag="campaign-floating-nav"
            gravity=Gravity.CENTER
            setPadding(0,0,0,0)
            background=null
            clipChildren=false
            clipToPadding=false
        }''')
s=p.read_text(encoding="utf-8")
a=s.index('        val logo=text("♛",17,gold,true).apply{',s.index("    private fun campaignHeader"))
b=s.index('        fun destination(',a)
s=s[:a]+'''        // A decorative logo is not a navigation action; only five buttons.
        fun floatingButton(v:View,selected:Boolean=false){
            v.background=CastleSkin.panel(panel,if(selected)gold else palette.outline,radius=dp(14).toFloat())
            v.elevation=dp(3).toFloat()
            val params=LinearLayout.LayoutParams(dp(48),dp(48)).apply{
                marginStart=dp(3);marginEnd=dp(3)
            }
            header.addView(v,params)
        }
'''+s[b:]
p.write_text(s,encoding="utf-8")
patch(p,'            header.addView(icon,LinearLayout.LayoutParams(dp(48),dp(48)))','            floatingButton(icon,selected)')
patch(p,'        header.addView(badge,LinearLayout.LayoutParams(dp(48),dp(48)))','        floatingButton(badge,name=="midi")')
# Keep the existing action order, except the music library precedes profile.
patch(p,'''        destination(2,"campaign-profile","Профиль",name=="profileTab"){if(name!="profileTab")profileTab()}
        destination(3,"campaign-repertoire","Произведения",name=="repertoire"){if(name!="repertoire")repertoire()}''',
'''        destination(3,"campaign-repertoire","Произведения",name=="repertoire"){if(name!="repertoire")repertoire()}
        destination(2,"campaign-profile","Профиль",name=="profileTab"){if(name!="profileTab")profileTab()}''')

# One clock ratio for playback, note-release assessment and cursor rendering.
p=core/"RepertoireRepeat.kt"
patch(p,'    fun demo():RepertoireScore{','''    fun atSpeed(notes:List<RepertoireNote>,percent:Int):List<RepertoireNote>{
        require(percent in 25..150)
        fun scale(ms:Long)=(ms*100.0/percent).roundToLong()
        return notes.map{n->
            val start=scale(n.start)
            n.copy(start=start,end=maxOf(start+1,scale(n.end)))
        }
    }
    fun demo():RepertoireScore{''')
p=app/"RepertoirePlayer.kt"
patch(p,'    private var target=score.prefix(stage)','''    private var speedPercent=preferences.getInt("speed_percent",100).coerceIn(25,150)
    private var target=RepertoireRepeat.atSpeed(score.prefix(stage),speedPercent)''')
patch(p,'        row.addView(startButton,LayoutParams(-2,-2))','''        row.addView(Button(context).apply{
            isAllCaps=false
            text="$speedPercent%"
            contentDescription="Скорость произведения"
            setOnClickListener{
                val choices=intArrayOf(25,50,75,100,125,150)
                android.app.AlertDialog.Builder(context).setTitle("Скорость")
                    .setSingleChoiceItems(choices.map{"$it%"}.toTypedArray(),choices.indexOf(speedPercent)){dialog,which->
                        stop()
                        speedPercent=choices[which]
                        preferences.edit().putInt("speed_percent",speedPercent).apply()
                        text="$speedPercent%"
                        dialog.dismiss()
                        message("Скорость изменена. Нажми Старт.")
                    }.setNegativeButton("Отмена",null).show()
            }
        },LayoutParams(-2,-2))
        row.addView(startButton,LayoutParams(-2,-2))''')
patch(p,'''        target=score.prefix(stage)
        staff.targetEnd=target.maxOf{it.end}''','''        val original=score.prefix(stage)
        target=RepertoireRepeat.atSpeed(original,speedPercent)
        staff.targetEnd=original.maxOf{it.end}''')
patch(p,'''        staff.time=when(phase){
            Phase.DEMO->(now-demoStart).coerceAtLeast(0)
            Phase.ANSWER->answerStart?.let{now-it}?:0
            else->0
        }''','''        val elapsed=when(phase){
            Phase.DEMO->(now-demoStart).coerceAtLeast(0)
            Phase.ANSWER->answerStart?.let{now-it}?:0
            else->0
        }
        staff.time=(elapsed*speedPercent/100).coerceAtMost(staff.targetEnd)''')
# Do not leave a finished piece at the last stage on restart.
patch(p,'''        if(success&&stage==score.onsets.size){
            phase=Phase.COMPLETE;preferences.edit().remove(key).apply()
            message("Произведение пройдено!");return
        }''','''        if(success&&stage==score.onsets.size){
            phase=Phase.COMPLETE;preferences.edit().remove(key).apply()
            staff.time=staff.targetEnd
            message("Произведение пройдено!");return
        }''')
patch(p,'''    fun begin(){
        stop()''','''    fun begin(){
        if(phase==Phase.COMPLETE)stage=1
        stop()''')

p=tests/"NavigationInstrumentedTest.kt"
patch(p,'listOf("campaign-logo","campaign-home","campaign-practice","campaign-midi","campaign-profile","campaign-repertoire")',
        'listOf("campaign-home","campaign-practice","campaign-midi","campaign-repertoire","campaign-profile")',2)
patch(p,'                assertEquals(null,nav.getChildAt(3).background)',
'''                assertNull(nav.background)
                assertEquals(android.widget.LinearLayout.HORIZONTAL,(nav as android.widget.LinearLayout).orientation)
                assertEquals(Gravity.BOTTOM, (nav.layoutParams as android.widget.FrameLayout.LayoutParams).gravity and Gravity.VERTICAL_GRAVITY_MASK)
                for(i in 0 until nav.childCount){
                    val v=nav.getChildAt(i)
                    assertNotNull(v.background)
                    val lp=v.layoutParams as android.widget.LinearLayout.LayoutParams
                    assertTrue(lp.marginStart>0&&lp.marginEnd>0)
                }'''.replace("Gravity.","android.view.Gravity."))
patch(p,'''                assertTrue(views().any{it.tag=="repertoire-search"})''','''                val search=views().single{it.tag=="repertoire-search"} as android.widget.EditText
                search.setText("")
                val initial=views().count{it.tag=="repertoire-entry"}
                assertTrue(initial in 0..30)
                search.setText("zzzz-keyquest-no-match-98765")
                assertEquals(0,views().count{it.tag=="repertoire-entry"})
                search.setText("")
                assertEquals(initial,views().count{it.tag=="repertoire-entry"})
                search.setText("zzzz-keyquest-no-match-98765")
                assertEquals(0,views().count{it.tag=="repertoire-entry"})
                search.setText("")''')
p=root/"tests/CoreTest.kt"
patch(p,'    val demo=RepertoireRepeat.demo()\n    ok(demo.onsets.size==32',
'''    for(speed in listOf(25,50,75,100,125,150)){
        val scaled=RepertoireRepeat.atSpeed(expected,speed)
        val simulated=scaled.map{RepertoirePlayed(it.pitch,it.start+400,it.end+400)}
        ok(RepertoireRepeat.assess(scaled,simulated).ok,"repertoire clock at "+speed+" percent")
        ok(scaled.map{it.pitch}==expected.map{it.pitch},"tempo preserves pitch")
        ok(scaled[0].start==scaled[1].start,"tempo preserves simultaneous chord")
        ok(scaled.all{it.end>it.start},"tempo preserves positive note lengths")
    }
    ok(RepertoireRepeat.atSpeed(expected,50)[0].end==expected[0].end*2,"half speed doubles hold")
    val demo=RepertoireRepeat.demo()
    ok(demo.onsets.size==32''')
p=root/"app/build.gradle.kts"
patch(p,'versionName = "3.8.97-repertoire-alpha"','versionName = "3.8.98-floating-bottom"')
patch(p,"versionCode = 123","versionCode = 124")
print("3.8.98: transparent bottom floating buttons, detached repertoire cards, indexed search and tempo controls.")
