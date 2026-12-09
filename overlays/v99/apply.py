from pathlib import Path
import shutil

root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
tests=root/"app/src/androidTest/java/ru/keyquest/app"
shutil.copyfile("overlays/v99/RibbonRoute.kt",app/"RibbonRoute.kt")

p=app/"MainActivity.kt"
s=p.read_text(encoding="utf-8")
anchor="    private fun worldDetail(w:World){"
assert s.count(anchor)==1
# Keep the old implementation for a safe, explicit rollback, but all normal map entry
# points now call the single continuous native renderer.
s=s.replace(anchor,'''    private fun worldDetail(w:World){
        val a=progress.academy;val g=progress.game
        val art=ReferenceCastleArt.load(this)
        val guardians=AcademyGuardianArt.load(this)
        page("world","","")
        val generation=pageGeneration
        val density=resources.displayMetrics.density
        body.removeAllViews()
        body.setPadding(0,0,0,0)
        body.tag="ribbon-campaign"
        val scroll=body.parent as android.widget.ScrollView
        scroll.tag="ribbon-scroll"
        scroll.isVerticalScrollBarEnabled=false
        var focusTarget:View?=null
        var lastTarget:View?=null
        var number=0
        var stageNumber=0
        fun nextSide():Int=if(++stageNumber%2==1)-1 else 1
        for(world in Game.worlds){
            val section=RibbonSection(this,world.number,null,null)
            val heading=text("МИР "+world.number+"  ·  "+world.title,17,RibbonStyle.accent(world.number),true).apply{
                gravity=Gravity.CENTER
                typeface=android.graphics.Typeface.create("serif",android.graphics.Typeface.BOLD)
                setPadding(dp(9),dp(9),dp(9),dp(9))
                background=CastleSkin.panel(panel,RibbonStyle.accent(world.number),radius=dp(17).toFloat())
                tag="ribbon-world-title-"+world.number
                if(android.os.Build.VERSION.SDK_INT>=28)isAccessibilityHeading=true
            }
            section.append(heading,0)
            val battles=Challenge.values().filter{it.world==world.number}
            // Place mini-bosses after their last required lesson in this world.
            // A world's final guardian always follows all ten lessons.
            fun bossPosition(b:Challenge):Int{
                if(BossGallery.identity(b).tier==3)return world.skills.lastIndex
                return world.skills.indexOfLast{it in b.required}.coerceIn(0,world.skills.lastIndex)
            }
            for((index,skill) in world.skills.withIndex()){
                number++
                val n=number
                val open=Academy.open(a,skill)
                val done=Academy.completed(a,skill)
                val count=QuestHud.stars(done,Academy.theoryPassed(a,skill),
                    GuidedCourse.contains(skill)&&guidedCursor(skill)>=GuidedCourse.lessons.getValue(skill).size)
                val focus=open&&!done&&focusTarget==null
                val node=col().apply{
                    gravity=Gravity.CENTER
                    tag="ribbon-lesson-"+n
                    isClickable=true;isFocusable=true
                    importantForAccessibility=View.IMPORTANT_FOR_ACCESSIBILITY_YES
                    contentDescription="Урок "+n+" · "+skill.title+", "+count+" из 3 звёзд"+
                        if(done)", освоено" else if(open)", доступно" else ", закрыто"
                    val gate=if(world.number==1&&art!=null)ReferenceGate(this@MainActivity,art,index+1,open,focus)
                        else RibbonEmblem(this@MainActivity,n,world.number,open,focus)
                    addView(gate,LinearLayout.LayoutParams(-1,dp(if(index==world.skills.lastIndex)94 else 82)))
                    addView(text(skill.title,13,if(focus)palette.primaryInk else white,true).apply{
                        gravity=Gravity.CENTER
                        minimumHeight=dp(40)
                        setPadding(dp(6),dp(5),dp(6),dp(5))
                        background=rounded(if(focus)gold else palette.button,13)
                        importantForAccessibility=View.IMPORTANT_FOR_ACCESSIBILITY_NO
                    },LinearLayout.LayoutParams(-1,-2))
                    addView(text("★".repeat(count)+"☆".repeat(3-count),17,
                        if(count>0||focus)gold else muted,true).apply{
                        gravity=Gravity.CENTER
                        tag="ribbon-stars"
                        background=rounded(panel,13)
                        setPadding(0,dp(1),0,dp(2))
                        importantForAccessibility=View.IMPORTANT_FOR_ACCESSIBILITY_NO
                    },LinearLayout.LayoutParams(-1,-2))
                    setOnClickListener{if(generation==pageGeneration){
                        if(Academy.open(progress.academy,skill))studyLesson(skill)
                        else AlertDialog.Builder(this@MainActivity).setTitle(skill.title)
                            .setMessage("Сначала изучи: "+Academy.lesson(skill).requires.filterNot{
                                Academy.theoryPassed(progress.academy,it)}.joinToString{it.title})
                            .setPositiveButton("Понятно",null).show()
                    }}
                }
                section.append(node,nextSide())
                if(focus)focusTarget=node
                lastTarget=node
                for(b in battles.filter{bossPosition(it)==index}){
                    val identity=BossGallery.identity(b)
                    val won=Game.won(g,b)
                    val ready=Game.eligible(a,g,b)
                    val bossFocus=ready&&!won&&focusTarget==null
                    val state=if(won)"Побеждён" else if(ready)"Доступно" else "Закрыто"
                    val boss=col().apply{
                        gravity=Gravity.CENTER
                        tag="ribbon-boss-"+b.name
                        isClickable=true;isFocusable=true
                        importantForAccessibility=View.IMPORTANT_FOR_ACCESSIBILITY_YES
                        contentDescription=identity.name+" · "+b.title+" · "+state
                        // Academy portraits are exclusive to world 1; other worlds use their own tinted emblem.
                        val portrait=if(world.number==1&&guardians!=null)AcademyGuardianBadge(this@MainActivity,guardians,b,
                            identity.tier,GuardianState.from(ready,won))
                            else RibbonEmblem(this@MainActivity,0,world.number,ready||won,bossFocus)
                        addView(portrait,LinearLayout.LayoutParams(dp(112),dp(100)))
                        val plaque=col().apply{
                            gravity=Gravity.CENTER
                            background=rounded(if(bossFocus)gold else panel,17)
                            setPadding(dp(7),dp(7),dp(7),dp(7))
                            importantForAccessibility=View.IMPORTANT_FOR_ACCESSIBILITY_NO_HIDE_DESCENDANTS
                        }
                        add(plaque,text(identity.name,15,if(bossFocus)palette.primaryInk else gold,true).apply{gravity=Gravity.CENTER},0)
                        add(plaque,text(if(identity.tier==3)"Страж мира" else "Мини-босс",12,if(bossFocus)palette.primaryInk else white).apply{gravity=Gravity.CENTER},2)
                        add(plaque,text(b.title,12,if(bossFocus)palette.primaryInk else muted).apply{gravity=Gravity.CENTER},2)
                        add(plaque,text((if(won)"✓ " else if(ready)"▶ " else "🔒 ")+state,12,
                            if(bossFocus)palette.primaryInk else if(ready||won)gold else muted,true).apply{gravity=Gravity.CENTER},2)
                        addView(plaque,LinearLayout.LayoutParams(-1,-2))
                        setOnClickListener{if(generation==pageGeneration){
                            if(Game.eligible(progress.academy,progress.game,b))illustratedBattleIntro(b)
                            else AlertDialog.Builder(this@MainActivity).setTitle(b.title)
                                .setMessage(if(Game.won(progress.game,b))"Испытание уже пройдено."
                                    else "Освой необходимые уроки и предыдущие испытания, чтобы открыть этот этап.")
                                .setPositiveButton("Понятно",null).show()
                        }}
                    }
                    section.append(boss,nextSide())
                    if(bossFocus)focusTarget=boss
                    lastTarget=boss
                }
            }
            add(body,section,0)
        }
        // Scroll once after native layout, then leave all manual scrolling alone.
        val target=focusTarget?:lastTarget
        if(target!=null){
            target.isSelected=true
            scroll.viewTreeObserver.addOnGlobalLayoutListener(object:android.view.ViewTreeObserver.OnGlobalLayoutListener{
                override fun onGlobalLayout(){
                    if(generation!=pageGeneration||scroll.height>0&&target.height>0){
                        if(scroll.viewTreeObserver.isAlive)scroll.viewTreeObserver.removeOnGlobalLayoutListener(this)
                        if(generation==pageGeneration){
                            val rect=android.graphics.Rect(0,0,target.width,target.height)
                            body.offsetDescendantRectToMyCoords(target,rect)
                            scroll.scrollTo(0,(rect.centerY()-scroll.height/2).coerceAtLeast(0))
                        }
                    }
                }
            })
        }
    }

    private fun legacyWorldDetail(w:World){''',1)
# The top-level screens now share the same CastleBackdrop, theme, padding and header.
# Keep nested pages' existing back/recording safeguards. No bottom bar anywhere.
entry='        if(name in setOf("home","world","practiceTab","profileTab"))bottomNavigation(name)'
assert s.count(entry)==1
s=s.replace(entry,'        if(name in setOf("world","practiceTab","profileTab"))campaignHeader(name)')
start=s.index("    private fun bottomNavigation(name:String){")
end=s.index("\n    }\n",start)+len("\n    }")
s=s[:start]+'''    private fun campaignHeader(name:String){
        val generation=pageGeneration
        val old=root.findViewWithTag<View>("quest-page-brand-row")
        if(old!=null)(old.parent as? android.view.ViewGroup)?.removeView(old)
        // The original status instance continues to receive every MIDI update.
        status.visibility=View.GONE
        val header=row().apply{
            tag="campaign-header"
            gravity=Gravity.CENTER_VERTICAL
            setPadding(0,dp(2),0,dp(4))
        }
        fun destination(label:String,description:String,selected:Boolean,action:()->Unit):TextView=
            text(label,12,if(selected)palette.primaryInk else gold,true).apply{
                gravity=Gravity.CENTER
                minHeight=dp(48)
                setPadding(dp(4),dp(4),dp(4),dp(4))
                background=rounded(if(selected)gold else palette.button,12)
                isFocusable=true
                contentDescription=description+if(selected)", выбранный раздел" else ""
                setOnClickListener{if(generation==pageGeneration)action()}
            }
        val practice=destination("Практика","Практика",name=="practiceTab"){if(name!="practiceTab")practiceTab()}
        practice.tag="campaign-practice"
        header.addView(practice,LinearLayout.LayoutParams(0,-2,1.05f))
        val logo=text("♛ KEY QUEST",17,gold,true).apply{
            tag="campaign-logo"
            gravity=Gravity.CENTER
            typeface=android.graphics.Typeface.create("serif",android.graphics.Typeface.BOLD)
            setShadowLayer(dp(2).toFloat(),0f,dp(1).toFloat(),0x99000000.toInt())
            minHeight=dp(48)
            setPadding(dp(4),0,dp(4),0)
            isFocusable=true
            contentDescription="Миры"+if(name=="world")", выбранный раздел" else ""
            setOnClickListener{if(generation==pageGeneration)gameHome()}
        }
        header.addView(logo,LinearLayout.LayoutParams(0,-2,1.62f))
        val badge=text("MIDI",11,red,true).apply{
            tag="campaign-midi"
            gravity=Gravity.CENTER
            minHeight=dp(48)
            setPadding(dp(3),dp(4),dp(3),dp(4))
            isFocusable=true
            setOnClickListener{if(generation==pageGeneration)diagnostics()}
        }
        header.addView(badge,LinearLayout.LayoutParams(0,-2,.62f).apply{rightMargin=dp(4)})
        val profile=destination("Профиль","Профиль",name=="profileTab"){if(name!="profileTab")profileTab()}
        profile.tag="campaign-profile"
        header.addView(profile,LinearLayout.LayoutParams(0,-2,1.03f))
        root.addView(header,0,LinearLayout.LayoutParams(-1,-2))
        fun refresh(){
            val connected=midi.ready
            val color=if(connected)green else red
            badge.setTextColor(color)
            badge.background=CastleSkin.panel(panel,color,radius=dp(10).toFloat())
            badge.contentDescription="MIDI: "+if(connected)"подключено" else "не подключено"
        }
        refresh()
        status.addTextChangedListener(object:android.text.TextWatcher{
            override fun beforeTextChanged(s:CharSequence?,start:Int,count:Int,after:Int){}
            override fun onTextChanged(s:CharSequence?,start:Int,before:Int,count:Int){refresh()}
            override fun afterTextChanged(s:android.text.Editable?){}
        })
    }'''+s[end:]
# Preserve all callers that previously routed to the learning dashboard.
assert s.count("    private fun home() {")==1
s=s.replace("    private fun home() {","    private fun home(){gameHome()}\n    private fun legacyLearningHome() {",1)
# The world ribbon is the root screen. Android Back exits it rather than rebuilding it.
s=s.replace('if(screen=="home")super.onBackPressed()', 'if(screen=="home"||screen=="world")super.onBackPressed()')
p.write_text(s,encoding="utf-8")

# Retire the obsolete tests that press world paging arrows. Keep the existing
# remaining tab/subscreen navigation checks and test all real campaign elements.
p=tests/"NavigationInstrumentedTest.kt"
s=p.read_text(encoding="utf-8")
start=s.index('                tab("Миры")')
end=s.index('                tab("Практика")',start)
assert "Предыдущий мир" in s[start:end] and "reference-route-progress" in s[start:end]
s=s[:start]+'''                assertTrue(selected("Миры"))
                val lessons=views().filter{it.tag?.toString()?.startsWith("ribbon-lesson-")==true}.toList()
                assertEquals((1..120).toList(),lessons.map{it.tag.toString().substringAfterLast("-").toInt()})
                assertTrue(lessons.all{it.isClickable&&it.isFocusable})
                val bosses=views().filter{it.tag?.toString()?.startsWith("ribbon-boss-")==true}.toList()
                assertEquals(36,bosses.size)
                assertEquals(ru.keyquest.core.Challenge.values().map{"ribbon-boss-"+it.name}.toSet(),
                    bosses.map{it.tag.toString()}.toSet())
                assertTrue(bosses.all{it.isClickable&&it.isFocusable})
                // A guardian from a later world must never construct the academy-only badge.
                for(b in ru.keyquest.core.Challenge.values()){
                    val node=bosses.single{it.tag=="ribbon-boss-"+b.name} as android.view.ViewGroup
                    val portrait=node.getChildAt(0)
                    assertTrue(if(b.world==1)portrait is AcademyGuardianBadge||portrait is RibbonEmblem
                        else portrait is RibbonEmblem)
                }
                assertTrue(views().filterIsInstance<AcademyGuardianBadge>().all{it.challenge.world==1})

                val worlds=views().filterIsInstance<RibbonSection>().toList()
                assertEquals((1..12).toList(),worlds.map{it.world})
                assertEquals(1,views().count{it.tag=="ribbon-scroll"})
                assertEquals(1,views().count{it.tag=="campaign-header"})
                assertEquals(1,views().count{it.tag=="campaign-midi"})
                assertEquals(0,views().count{it.tag=="quest-hud-navigation"})
                assertFalse(views().any{it.contentDescription?.toString() in listOf("Предыдущий мир","Следующий мир")})
                assertFalse(views().filterIsInstance<TextView>().any{
                    it.text.toString().startsWith("Маршрут обучения")||it.text.toString().startsWith("Стражи мира")})
                val saved=Progress(activity)
                val a=saved.academy;val g=saved.game
                val skills=ru.keyquest.core.Game.worlds.flatMap{it.skills}
                val stages=views().filter{it.tag?.toString()?.let{tag->
                    tag.startsWith("ribbon-lesson-")||tag.startsWith("ribbon-boss-")}==true}.toList()
                val expected=stages.firstOrNull{stage->
                    val tag=stage.tag.toString()
                    if(tag.startsWith("ribbon-lesson-")){
                        val skill=skills[tag.substringAfterLast("-").toInt()-1]
                        ru.keyquest.core.Academy.open(a,skill)&&!ru.keyquest.core.Academy.completed(a,skill)
                    }else{
                        val b=ru.keyquest.core.Challenge.valueOf(tag.removePrefix("ribbon-boss-"))
                        ru.keyquest.core.Game.eligible(a,g,b)&&!ru.keyquest.core.Game.won(g,b)
                    }
                }?:stages.last()
                assertEquals(1,stages.count{it.isSelected})
                assertTrue(expected.isSelected)
                assertFalse(views().any{it.contentDescription?.toString()=="Учиться"||
                    it.contentDescription?.toString()=="Учиться, выбранный раздел"})
                for(node in lessons){
                    val strip=node.findViewWithTag<TextView>("ribbon-stars")
                    assertNotNull(strip)
                    val earned=strip.text.count{it=='★'}
                    assertTrue(earned in 0..3)
                    assertTrue(node.contentDescription.toString().contains(", "+earned+" из 3 звёзд"))
                }
                // Validate stage order, width and separation at multiple screen sizes.
                val width=activity.resources.displayMetrics.widthPixels
                for(section in worlds){
                    assertEquals(14,section.childCount)
                    val children=(0 until section.childCount).map{section.getChildAt(it)}
                    val world=ru.keyquest.core.Game.worlds[section.world-1]
                    for(b in ru.keyquest.core.Challenge.values().filter{it.world==section.world}){
                        val bossIndex=children.indexOfFirst{it.tag=="ribbon-boss-"+b.name}
                        assertTrue(bossIndex>0)
                        val needed=world.skills.withIndex().filter{it.value in b.required}
                        for((i,_) in needed){
                            val lessonId=(section.world-1)*10+i+1
                            assertTrue(children.indexOfFirst{it.tag=="ribbon-lesson-"+lessonId} in 1 until bossIndex)
                        }
                    }
                    for(w in listOf(width,(320*activity.resources.displayMetrics.density).toInt())){
                        section.measure(View.MeasureSpec.makeMeasureSpec(w,View.MeasureSpec.EXACTLY),
                            View.MeasureSpec.makeMeasureSpec(0,View.MeasureSpec.UNSPECIFIED))
                        section.layout(0,0,w,section.measuredHeight)
                        val ordered=children.drop(1)
                        for(i in ordered.indices){
                            if(i>0)assertTrue(ordered[i].top>ordered[i-1].top)
                            val stage=(section.world-1)*13+i
                            assertTrue(if(stage%2==0)ordered[i].left<w/2 else ordered[i].left>w/2)
                        }
                        for(i in children.indices){
                            val x=children[i]
                            assertTrue(x.left>=0&&x.top>=0&&x.right<=w&&x.bottom<=section.height)
                            for(j in i+1 until children.size){
                                val y=children[j]
                                assertFalse(x.left<y.right&&x.right>y.left&&x.top<y.bottom&&x.bottom>y.top)
                            }
                        }
                    }
                }
'''+s[end:]
# Start directly in worlds, and navigate to it with the logo.
s=s.replace('selected("Учиться")','selected("Миры")')
s=s.replace('tab("Учиться");title("Учиться")','tab("Миры")')
s=s.replace('tab("Учиться")','tab("Миры")')
# Any earlier assert checking the old learning title is obsolete.
s=s.replace('title("Учиться")','assertTrue(selected("Миры"))')
p.write_text(s,encoding="utf-8")

p=root/"app/build.gradle.kts"
s=p.read_text(encoding="utf-8")
assert s.count('versionName = "3.8.73-reference-castle"')==1
assert s.count("versionCode = 99")==1
p.write_text(s.replace('versionName = "3.8.73-reference-castle"','versionName = "3.8.74-worlds-home"')
    .replace("versionCode = 99","versionCode = 100"),encoding="utf-8")
print("3.8.74: twelve worlds, continuous native map, alternating lessons and guardians, shared practice backdrop, header navigation and live MIDI.")
