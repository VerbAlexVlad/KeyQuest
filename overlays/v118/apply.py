from pathlib import Path
import shutil
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
tests=root/"app/src/androidTest/java/ru/keyquest/app"

def patch(p,old,new):
    s=p.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(p),old[:150],s.count(old))
    p.write_text(s.replace(old,new),encoding="utf-8")

shutil.copyfile("overlays/v118/LessonModeMark.kt",app/"LessonModeMark.kt")
p=app/"RibbonRoute.kt"
patch(p,"private val mascot:Bitmap?):ViewGroup(context){","private val mascot:Bitmap?,private val interior:Boolean=false):ViewGroup(context){")
patch(p,"    val hasExitStairs=world<12","    val hasExitStairs=!interior&&world<12\n    val hasEntryStairs=!interior&&world>1")
patch(p,"val fraction=if(i==0).84f else if(centered).65f else .43f","val fraction=if(i==0&&!interior).84f else if(centered).65f else .43f")
patch(p,"            stairs(c,w/2,0f,first.x+first.w/2f,first.y+first.h/2f)\n            for(i in 0 until boxes.lastIndex){","            if(hasEntryStairs)stairs(c,w/2,0f,first.x+first.w/2f,first.y+first.h/2f)\n            for(i in (if(world==1&&!interior)1 else 0) until boxes.lastIndex){")

# Keep the saved resume cursor separate from the highest completed micro-step.
# The same profile/backup transaction covers both, with no format-version bump.
p=app/"GuidedResume.kt"
patch(p,'        const val KEY="guided_resume"','        const val KEY="guided_resume"\n        const val FRONTIER="guided_frontier"')
patch(p,'    fun active(s:Skill)=s in read()','''    fun active(s:Skill)=s in read()
    private fun readFrontier()=validate(prefs.getString(FRONTIER,"{}")?:"{}")
    fun frontier(s:Skill)=maxOf(cursor(s),readFrontier()[s]?:0)''')
patch(p,'        prefs.edit().putString(KEY,encode(read()+(s to n.coerceIn(0,size)))).apply()','''        val bounded=n.coerceIn(0,size)
        val highest=maxOf(frontier(s),bounded)
        prefs.edit().putString(KEY,encode(read()+(s to bounded)))
            .putString(FRONTIER,encode(readFrontier()+(s to highest))).apply()''')
p=app/"Progress.kt"
patch(p,'                k==GuidedResume.KEY->{','                k==GuidedResume.KEY||k==GuidedResume.FRONTIER->{')

p=app/"MainActivity.kt"
# New inner route reuses the native ribbon geometry and existing guided lesson logic.
patch(p,'        for((i,step) in steps.withIndex())add(c,text((i+1).toString()+". "+step.title,16))','''        val world=Game.worlds.first{ s in it.skills }.number
        val cursor=guidedCursor(s)
        val frontier=if(passed)steps.size else guidedResumeStore().frontier(s)
        val route=RibbonSection(this,world,null,null,true).apply{tag="guided-step-route"}
        for((i,step) in steps.withIndex()){
            val done=i<frontier
            val unlocked=i<=frontier
            val current=i==cursor&&!passed
            val tint=if(current)gold else if(unlocked)RibbonStyle.accent(world) else muted
            val tile=col().apply{
                tag="guided-step-"+(i+1)
                gravity=Gravity.CENTER
                minimumHeight=dp(104)
                setPadding(dp(7),dp(10),dp(7),dp(10))
                background=CastleSkin.panel(panel,tint,radius=dp(15).toFloat())
                isEnabled=unlocked
                isClickable=unlocked
                isFocusable=unlocked
                importantForAccessibility=View.IMPORTANT_FOR_ACCESSIBILITY_YES
                val state=if(current)"Продолжить" else if(done)"Пройдено" else if(unlocked)"Доступно" else "Закрыто"
                contentDescription="Шаг "+(i+1)+" · "+step.title+" · "+state
                add(this,text((i+1).toString(),22,tint,true).apply{gravity=Gravity.CENTER},0)
                add(this,text(step.title,15,if(unlocked)white else muted,true).apply{gravity=Gravity.CENTER},4)
                add(this,text(if(current)"▶ Продолжить" else if(done)"✓ Пройдено" else if(unlocked)"Открыть" else "🔒 Закрыто",12,tint,true).apply{gravity=Gravity.CENTER},6)
                if(unlocked)setOnClickListener{
                    if(Academy.open(progress.academy,s)&&
                        (Academy.theoryPassed(progress.academy,s)||i<=guidedResumeStore().frontier(s))){
                        guidedExplain(s,i)
                    }
                }
            }
            route.append(tile,if(i%2==0)-1 else 1)
        }
        add(c,route,8)''')
# Never allow a future micro-step through another caller.
patch(p,'        if(!guidedResumeStore().active(s))guidedSave(s,index)','''        if(!Academy.theoryPassed(progress.academy,s)&&index>guidedResumeStore().frontier(s)){
            guidedStart(s);return
        }
        if(!guidedResumeStore().active(s))guidedSave(s,index)''')
# The map labels describe the full credit path, not whether theory can be read offline.
patch(p,'                    val gate=RoyalArch(this@MainActivity,n,world.number,open,done,focus)','''                    val lesson=Academy.lesson(skill)
                    val mode=LessonModeMark.mode(lesson.practice!=null,lesson.midiRequired)
                    contentDescription=contentDescription.toString()+", "+LessonModeMark.label(mode)
                    val gate=RoyalArch(this@MainActivity,n,world.number,open,done,focus)''')
patch(p,'''                    addView(text("★".repeat(count)+"☆".repeat(3-count),17,
                        if(count>0||focus)gold else muted,true).apply{
                        gravity=Gravity.CENTER
                        tag="ribbon-stars"
                        background=rounded(panel,13)
                        setPadding(0,dp(1),0,dp(2))
                        importantForAccessibility=View.IMPORTANT_FOR_ACCESSIBILITY_NO
                    },LinearLayout.LayoutParams(-1,-2))''','''                    val footer=row().apply{
                        gravity=Gravity.CENTER_VERTICAL
                        background=rounded(panel,13)
                    }
                    footer.addView(text("★".repeat(count)+"☆".repeat(3-count),17,
                        if(count>0||focus)gold else muted,true).apply{
                        gravity=Gravity.CENTER
                        tag="ribbon-stars"
                        setPadding(0,dp(1),0,dp(2))
                        importantForAccessibility=View.IMPORTANT_FOR_ACCESSIBILITY_NO
                    },LinearLayout.LayoutParams(0,-2,1f))
                    footer.addView(LessonModeMark(this@MainActivity,mode,if(focus)gold else muted),
                        LinearLayout.LayoutParams(dp(35),dp(28)))
                    addView(footer,LinearLayout.LayoutParams(-1,-2))''')
patch(p,'                        addView(plaque,LinearLayout.LayoutParams(-1,-2))\n                        setOnClickListener{if(generation==pageGeneration){','''                        val mode=LessonModeMark.mode(b.midiCount>0,b.midiCount>0)
                        contentDescription=contentDescription.toString()+", "+LessonModeMark.label(mode)
                        add(plaque,LessonModeMark(this@MainActivity,mode,if(bossFocus)palette.primaryInk else muted),4,28)
                        addView(plaque,LinearLayout.LayoutParams(-1,-2))
                        setOnClickListener{if(generation==pageGeneration){''')

# Replace the fixed top row by a slim independent side rail. Keep a separate
# gutter so buttons never cover score, piano, answer choices or lesson text.
patch(p,'        campaignHeader(name)\n        setContentView(root)','        campaignHeader(name)\n        showCampaignFrame()')
patch(p,'    private var campaignMidiStatus:TextView?=null','''    private var campaignRail:View?=null
    private fun showCampaignFrame(){
        val frame=android.widget.FrameLayout(this).apply{
            tag="campaign-frame"
            setBackgroundColor(panel)
        }
        val content=android.widget.FrameLayout.LayoutParams(-1,-1).apply{
            gravity=Gravity.TOP or Gravity.START
            marginEnd=dp(52)
        }
        frame.addView(root,content)
        campaignRail?.let{rail->
            val scroll=android.widget.ScrollView(this).apply{
                tag="campaign-rail-scroll"
                isVerticalScrollBarEnabled=false
                addView(rail,android.widget.ScrollView.LayoutParams(-1,-2))
            }
            frame.addView(scroll,android.widget.FrameLayout.LayoutParams(dp(50),-2,
                Gravity.END or Gravity.CENTER_VERTICAL).apply{marginEnd=dp(1)})
        }
        setContentView(frame)
    }
    private var campaignMidiStatus:TextView?=null''')
patch(p,'''        val header=row().apply{
            tag="campaign-header"
            gravity=Gravity.CENTER_VERTICAL
            setPadding(0,dp(2),0,dp(4))''','''        val header=col().apply{
            tag="campaign-floating-nav"
            gravity=Gravity.CENTER
            setPadding(0,dp(2),0,dp(2))''')
patch(p,'        val logo=text("♛ KEY QUEST",17,gold,true).apply{','        val logo=text("♛",17,gold,true).apply{')
patch(p,'            gravity=Gravity.CENTER_VERTICAL or Gravity.START\n            typeface=android.graphics.Typeface.create("serif",android.graphics.Typeface.BOLD)','            gravity=Gravity.CENTER\n            typeface=android.graphics.Typeface.create("serif",android.graphics.Typeface.BOLD)')
patch(p,'            minHeight=dp(48)\n            setPadding(dp(7),0,dp(2),0)','            minHeight=dp(36)\n            setPadding(0,0,0,0)')
patch(p,'        header.addView(logo,LinearLayout.LayoutParams(0,dp(52),1f))','        header.addView(logo,LinearLayout.LayoutParams(dp(48),dp(36)))')
patch(p,'            header.addView(icon,LinearLayout.LayoutParams(dp(48),dp(52)))','            header.addView(icon,LinearLayout.LayoutParams(dp(48),dp(48)))')
patch(p,'        header.addView(badge,LinearLayout.LayoutParams(dp(48),dp(52)))','        header.addView(badge,LinearLayout.LayoutParams(dp(48),dp(48)))')
patch(p,'        root.addView(header,0,LinearLayout.LayoutParams(-1,-2))','        campaignRail=header')

# Existing navigation tests must inspect the new rail, not the removed row.
p=tests/"NavigationInstrumentedTest.kt"
s=p.read_text(encoding="utf-8")
assert s.count('"campaign-header"')>=2
s=s.replace('"campaign-header"','"campaign-floating-nav"')
p.write_text(s,encoding="utf-8")
patch(p,'                assertFalse(worlds.last().hasExitStairs)','''                assertFalse(worlds.last().hasExitStairs)
                assertFalse(worlds.first().hasEntryStairs)
                assertTrue(worlds.drop(1).all{it.hasEntryStairs})
                assertEquals(156,views().filterIsInstance<LessonModeMark>().size)
                assertEquals(1,views().count{it.tag=="campaign-frame"})
                assertEquals(0,views().count{it.tag=="campaign-header"})''')
patch(p,'                    assertNotNull(strip)','''                    assertNotNull(strip)
                    val skill=skills[node.tag.toString().substringAfterLast("-").toInt()-1]
                    val lesson=ru.keyquest.core.Academy.lesson(skill)
                    val mode=LessonModeMark.mode(lesson.practice!=null,lesson.midiRequired)
                    val mark=node.findViewWithTag<LessonModeMark>("lesson-mode")
                    assertNotNull(mark)
                    assertEquals(mode,mark.mode)
                    assertTrue(node.contentDescription.toString().contains(LessonModeMark.label(mode)))''')
p=tests/"GuidedResumeTest.kt"
s=p.read_text(encoding="utf-8")
at=s.rfind("}")
assert at>=0
s=s[:at]+'''
    @Test fun revisitingDoesNotEraseCompletedMicroSteps(){
        val context=androidx.test.platform.app.InstrumentationRegistry.getInstrumentation().targetContext
        val prefs=context.getSharedPreferences("guided_frontier_v118_test",android.content.Context.MODE_PRIVATE)
        prefs.edit().clear().commit()
        try{
            val store=GuidedResume(prefs)
            assertEquals(0,store.frontier(Skill.SETUP))
            store.save(Skill.SETUP,3)
            store.save(Skill.SETUP,1)
            assertEquals(1,store.cursor(Skill.SETUP))
            assertEquals(3,store.frontier(Skill.SETUP))
            assertEquals(3,GuidedResume(prefs).frontier(Skill.SETUP))
            assertEquals(0,store.frontier(Skill.POSTURE))
        }finally{prefs.edit().clear().commit()}
    }
'''.replace("Skill.POSTURE","GuidedCourse.lessons.keys.first{it!=Skill.SETUP}")+s[at:]
p.write_text(s,encoding="utf-8")

p=root/"app/build.gradle.kts"
patch(p,'versionName = "3.8.93-expression-audit"','versionName = "3.8.94-floating-route"')
patch(p,"versionCode = 119","versionCode = 120")
print("3.8.94: first stairs removed, sequential inner lesson route, mode icons, side navigation and persistent step frontier.")
