from pathlib import Path
import shutil, base64
from PIL import Image

root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
tests=root/"app/src/androidTest/java/ru/keyquest/app"
shutil.copyfile("overlays/v99/RibbonRoute.kt",app/"RibbonRoute.kt")

# Only scenery from the edges of the approved mockup; no baked labels, buttons or lessons.
art=Path("overlays/v99/scenery.b64")
if art.exists():
    import io
    with Image.open(io.BytesIO(base64.b64decode(art.read_text(encoding="ascii")))) as source:
        im=source.convert("RGBA")
    w,h=im.size
    half=w//2
    for y in range(h):
        vertical=min(1.,y/30.,(h-1-y)/30.)
        for x in range(w):
            inner=(half-1-x) if x<half else (x-half)
            alpha=int(255*vertical*min(1.,inner/13.))
            im.putpixel((x,y),(*im.getpixel((x,y))[:3],alpha))
    dest=root/"app/src/main/assets/castle/ribbon_scenery.png"
    dest.parent.mkdir(parents=True,exist_ok=True)
    im.save(dest)

p=app/"MainActivity.kt"
s=p.read_text(encoding="utf-8")
anchor="    private fun worldDetail(w:World){"
assert s.count(anchor)==1
# Keep the old implementation for a safe, explicit rollback, but all normal map entry
# points now call the single continuous native renderer.
s=s.replace(anchor,'''    private fun worldDetail(w:World){
        val a=progress.academy;val g=progress.game
        val current=QuestAppearance.next(a)
        val currentBoss=if(current==null)Challenge.values().firstOrNull{Game.eligible(a,g,it)&&!Game.won(g,it)} else null
        val art=ReferenceCastleArt.load(this)
        val scenery=RibbonStyle.scenery(this)
        val guardians=AcademyGuardianArt.load(this)
        page("world","","")
        val generation=pageGeneration
        val density=resources.displayMetrics.density
        root.setPadding(0,0,0,dp(2))
        root.setBackgroundColor(RibbonStyle.color(1))
        val old=root.findViewWithTag<View>("quest-page-brand-row")
        if(old!=null)(old.parent as? android.view.ViewGroup)?.removeView(old)
        val header=col().apply{
            gravity=Gravity.CENTER
            setPadding(dp(6),dp(2),dp(6),dp(5))
            tag="ribbon-header"
        }
        val logo=text("♛  KEY QUEST",29,ReferenceCastleStyle.gold,true).apply{
            gravity=Gravity.CENTER
            typeface=android.graphics.Typeface.create("serif",android.graphics.Typeface.BOLD)
            setShadowLayer(dp(4).toFloat(),0f,dp(1).toFloat(),0xff78511d.toInt())
            contentDescription="KEY QUEST"
        }
        add(header,logo,0)
        // Reparent the existing live status TextView, not a disconnected copy.
        // MIDI callbacks continue updating this exact instance.
        (status.parent as? android.view.ViewGroup)?.removeView(status)
        val midiLine=row().apply{
            tag="ribbon-midi-line";gravity=Gravity.CENTER
            setPadding(dp(5),dp(1),dp(5),dp(1))
        }
        midiLine.addView(text("MIDI · ",12,ReferenceCastleStyle.light,true),LinearLayout.LayoutParams(-2,-2))
        status.gravity=Gravity.CENTER
        status.maxWidth=(resources.displayMetrics.widthPixels-dp(70)).coerceAtLeast(dp(60))
        status.tag="ribbon-live-midi"
        midiLine.addView(status,LinearLayout.LayoutParams(-2,-2))
        add(header,midiLine,1)
        root.addView(header,0,LinearLayout.LayoutParams(-1,-2))
        body.removeAllViews()
        body.setPadding(0,0,0,0)
        body.tag="ribbon-campaign"
        val scroll=body.parent as android.widget.ScrollView
        scroll.tag="ribbon-scroll"
        scroll.isVerticalScrollBarEnabled=false
        var focusTarget:View?=null
        var lastTarget:View?=null
        var number=0
        for(world in Game.worlds){
            val section=RibbonSection(this,world.number,scenery,
                if(world.number==1)art?.get("cat") else null)
            val heading=text("МИР "+world.number+"  ·  "+world.title,17,ReferenceCastleStyle.light,true).apply{
                gravity=Gravity.CENTER
                typeface=android.graphics.Typeface.create("serif",android.graphics.Typeface.BOLD)
                setPadding(dp(9),dp(9),dp(9),dp(9))
                background=ReferenceCastleStyle.panel(density)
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
                val focus=open&&skill==current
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
                    addView(text(skill.title,13,ReferenceCastleStyle.ink,true).apply{
                        gravity=Gravity.CENTER
                        minimumHeight=dp(40)
                        setPadding(dp(6),dp(5),dp(6),dp(5))
                        background=ReferenceCastleStyle.plaque(density,focus,!open)
                        importantForAccessibility=View.IMPORTANT_FOR_ACCESSIBILITY_NO
                    },LinearLayout.LayoutParams(-1,-2))
                    addView(text("★".repeat(count)+"☆".repeat(3-count),17,
                        if(count>0||focus)ReferenceCastleStyle.gold else 0xffc7cddd.toInt(),true).apply{
                        gravity=Gravity.CENTER
                        tag="ribbon-stars"
                        background=ReferenceCastleStyle.panel(density)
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
                section.append(node,if(n%2==1)-1 else 1)
                if(focus)focusTarget=node
                lastTarget=node
                for(b in battles.filter{bossPosition(it)==index}){
                    val identity=BossGallery.identity(b)
                    val won=Game.won(g,b)
                    val ready=Game.eligible(a,g,b)
                    val bossFocus=b==currentBoss
                    val state=if(won)"Побеждён" else if(ready)"Доступно" else "Закрыто"
                    val boss=col().apply{
                        gravity=Gravity.CENTER
                        tag="ribbon-boss-"+b.name
                        isClickable=true;isFocusable=true
                        importantForAccessibility=View.IMPORTANT_FOR_ACCESSIBILITY_YES
                        contentDescription=identity.name+" · "+b.title+" · "+state
                        val portrait=if(guardians!=null)AcademyGuardianBadge(this@MainActivity,guardians,b,
                            identity.tier,GuardianState.from(ready,won))
                            else RibbonEmblem(this@MainActivity,0,world.number,ready||won,bossFocus)
                        addView(portrait,LinearLayout.LayoutParams(dp(112),dp(100)))
                        val plaque=col().apply{
                            gravity=Gravity.CENTER
                            background=RibbonStyle.boss(density,bossFocus||ready&&!won)
                            setPadding(dp(7),dp(7),dp(7),dp(7))
                            importantForAccessibility=View.IMPORTANT_FOR_ACCESSIBILITY_NO_HIDE_DESCENDANTS
                        }
                        add(plaque,text(identity.name,15,ReferenceCastleStyle.gold,true).apply{gravity=Gravity.CENTER},0)
                        add(plaque,text(if(identity.tier==3)"Страж мира" else "Мини-босс",12,ReferenceCastleStyle.light).apply{gravity=Gravity.CENTER},2)
                        add(plaque,text(b.title,12,0xffe6d9f4.toInt()).apply{gravity=Gravity.CENTER},2)
                        add(plaque,text((if(won)"✓ " else if(ready)"▶ " else "🔒 ")+state,12,
                            if(ready||won)ReferenceCastleStyle.gold else 0xffc3bfd0.toInt(),true).apply{gravity=Gravity.CENTER},2)
                        addView(plaque,LinearLayout.LayoutParams(-1,-2))
                        setOnClickListener{if(generation==pageGeneration){
                            if(Game.eligible(progress.academy,progress.game,b))illustratedBattleIntro(b)
                            else AlertDialog.Builder(this@MainActivity).setTitle(b.title)
                                .setMessage(if(Game.won(progress.game,b))"Испытание уже пройдено."
                                    else "Освой необходимые уроки и предыдущие испытания, чтобы открыть этот этап.")
                                .setPositiveButton("Понятно",null).show()
                        }}
                    }
                    section.append(boss,0)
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
# Replace only the bottom navigation method; the routing and accessibility names stay identical.
start=s.index("    private fun bottomNavigation(name:String){")
end=s.index("\n    }\n",start)+len("\n    }")
assert "quest-hud-navigation" in s[start:end]
s=s[:start]+'''    private fun bottomNavigation(name:String){
        val items=listOf("home" to "Учиться","world" to "Миры","practiceTab" to "Практика","profileTab" to "Профиль")
        val density=resources.displayMetrics.density
        val generation=pageGeneration
        val dark=appearance.theme==QuestAppearance.Theme.DARK||name=="world"
        val bar=row().apply{
            tag="quest-hud-navigation"
            setPadding(dp(3),dp(3),dp(3),dp(3))
            background=if(dark)RibbonStyle.navFrame(density) else CastleSkin.panel(panel,palette.outline,radius=dp(17).toFloat())
        }
        for((i,item) in items.withIndex()){
            val (id,title)=item
            val active=name==id
            val tint=if(active)palette.primaryInk else if(dark)0xffc3cbe3.toInt() else muted
            val v=col().apply{
                gravity=Gravity.CENTER
                minimumHeight=dp(58)
                setPadding(dp(2),dp(3),dp(2),dp(3))
                background=if(dark)RibbonStyle.nav(density,active)
                    else if(active)rounded(gold,13) else null
                isFocusable=true
                contentDescription=title+if(active)", выбранный раздел" else ""
                importantForAccessibility=View.IMPORTANT_FOR_ACCESSIBILITY_YES
                addView(CastleNavIcon(this@MainActivity,i,tint).apply{
                    importantForAccessibility=View.IMPORTANT_FOR_ACCESSIBILITY_NO
                },LinearLayout.LayoutParams(dp(26),dp(26)))
                addView(text(title,12,tint,active).apply{
                    gravity=Gravity.CENTER
                    importantForAccessibility=View.IMPORTANT_FOR_ACCESSIBILITY_NO
                },LinearLayout.LayoutParams(-1,-2))
                setOnClickListener{if(generation==pageGeneration&&!active)when(id){
                    "home"->home();"world"->gameHome();"practiceTab"->practiceTab();else->profileTab()
                }}
            }
            bar.addView(v,LinearLayout.LayoutParams(0,-2,1f))
        }
        root.addView(bar,LinearLayout.LayoutParams(-1,-2).apply{
            leftMargin=dp(12);rightMargin=dp(12);topMargin=dp(5);bottomMargin=dp(5)
        })
    }'''+s[end:]
p.write_text(s,encoding="utf-8")

# Retire the obsolete tests that press world paging arrows. Keep the existing
# remaining tab/subscreen navigation checks and test all real campaign elements.
p=tests/"NavigationInstrumentedTest.kt"
s=p.read_text(encoding="utf-8")
start=s.index('                tab("Миры")')
end=s.index('                tab("Практика")',start)
assert "Предыдущий мир" in s[start:end] and "reference-route-progress" in s[start:end]
s=s[:start]+'''                tab("Миры")
                val lessons=views().filter{it.tag?.toString()?.startsWith("ribbon-lesson-")==true}.toList()
                assertEquals((1..120).toList(),lessons.map{it.tag.toString().substringAfterLast("-").toInt()})
                assertTrue(lessons.all{it.isClickable&&it.isFocusable})
                val bosses=views().filter{it.tag?.toString()?.startsWith("ribbon-boss-")==true}.toList()
                assertEquals(36,bosses.size)
                assertEquals(ru.keyquest.core.Challenge.values().map{"ribbon-boss-"+it.name}.toSet(),
                    bosses.map{it.tag.toString()}.toSet())
                assertTrue(bosses.all{it.isClickable&&it.isFocusable})
                val worlds=views().filterIsInstance<RibbonSection>().toList()
                assertEquals((1..12).toList(),worlds.map{it.world})
                assertEquals(1,views().count{it.tag=="ribbon-scroll"})
                assertEquals(1,views().count{it.tag=="ribbon-header"})
                assertEquals(1,views().count{it.tag=="ribbon-live-midi"})
                assertEquals(1,views().count{it.tag=="quest-hud-navigation"})
                assertFalse(views().any{it.contentDescription?.toString() in listOf("Предыдущий мир","Следующий мир")})
                assertFalse(views().filterIsInstance<TextView>().any{
                    it.text.toString().startsWith("Маршрут обучения")||it.text.toString().startsWith("Стражи мира")})
                val a=Progress(activity).academy
                val current=ru.keyquest.core.QuestAppearance.next(a)
                if(current!=null){
                    val expected=ru.keyquest.core.Game.worlds.flatMap{it.skills}.indexOf(current)+1
                    assertTrue(lessons.single{it.tag=="ribbon-lesson-"+expected}.isSelected)
                }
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
                        val ordered=children.filter{it.tag?.toString()?.startsWith("ribbon-lesson-")==true}
                        for(i in 1 until ordered.size){
                            assertTrue(ordered[i].top>ordered[i-1].top)
                            assertTrue(if(i%2==1)ordered[i].left>ordered[i-1].left else ordered[i].left<ordered[i-1].left)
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
p.write_text(s,encoding="utf-8")

p=root/"app/build.gradle.kts"
s=p.read_text(encoding="utf-8")
assert s.count('versionName = "3.8.73-reference-castle"')==1
assert s.count("versionCode = 99")==1
p.write_text(s.replace('versionName = "3.8.73-reference-castle"','versionName = "3.8.74-continuous-ribbon"')
    .replace("versionCode = 99","versionCode = 100"),encoding="utf-8")
print("3.8.74: twelve worlds, continuous native map, real guardians, live MIDI, unified navigation.")
