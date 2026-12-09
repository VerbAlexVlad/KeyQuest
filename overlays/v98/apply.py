from pathlib import Path

root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
tests=root/"app/src/androidTest/java/ru/keyquest/app"

def patch(path,old,new,count=1):
    s=path.read_text(encoding="utf-8")
    assert s.count(old)==count,(str(path),old[:150],s.count(old))
    path.write_text(s.replace(old,new),encoding="utf-8")

p=app/"MainActivity.kt"
# Stable native semantic hooks; no additional visible decorations or artwork.
patch(p,'worldHead.addView(text(w.title+" · "+w.number+"/12",13,ReferenceCastleStyle.light,true).apply{gravity=Gravity.CENTER}',
        'worldHead.addView(text(w.title+" · "+w.number+"/12",13,ReferenceCastleStyle.light,true).apply{gravity=Gravity.CENTER;tag="reference-world-number";contentDescription="Мир "+w.number+" из 12 · "+w.title}')
patch(p,'title.addView(text(state.mastered.toString()+"/"+state.total+" уроков",11,ReferenceCastleStyle.light))',
        'title.addView(text(state.mastered.toString()+"/"+state.total+" уроков",11,ReferenceCastleStyle.light).apply{tag="reference-route-lessons"})')
patch(p,'"Освоено "+state.mastered+" из "+state.total+" уроков"),3,7)',
        '"Освоено "+state.mastered+" из "+state.total+" уроков").apply{tag="reference-route-meter"},3,7)')
patch(p,'add(reward,text(stars.toString()+"/"+(w.skills.size*3)+" ★",12,ReferenceCastleStyle.gold,true),0)',
        'add(reward,text(stars.toString()+"/"+(w.skills.size*3)+" ★",12,ReferenceCastleStyle.gold,true).apply{tag="reference-route-stars"},0)')
patch(p,'''                    background=ReferenceCastleStyle.panel(density)
                    setPadding(0,dp(1),0,dp(1))''',
        '''                    tag="reference-lesson-stars"
                    background=ReferenceCastleStyle.panel(density)
                    setPadding(0,dp(1),0,dp(1))''')
patch(p,'add(bosses,text("Уровень "+Game.level(a,g)+" · "+Game.xp(a,g)+" XP",13,muted),4)',
        'add(bosses,text("Уровень "+Game.level(a,g)+" · "+Game.xp(a,g)+" XP",13,muted).apply{tag="reference-route-level-xp"},4)')

p=tests/"NavigationInstrumentedTest.kt"
# Test both renderers, including both directions of world navigation.
patch(p,'''                    assertTrue("World number: $number",views().filterIsInstance<TextView>().any{
                        it.text.toString().startsWith("Мир $number из 12 · ")
                    })''',
'''                    if(number==1&&activity.assets.list("castle").orEmpty().contains("header.webp")){
                        val label=views().filterIsInstance<TextView>().single{it.tag=="reference-world-number"}
                        val world=ru.keyquest.core.Game.worlds[number-1]
                        assertEquals(world.title+" · "+number+"/12",label.text.toString())
                        assertEquals("Мир "+number+" из 12 · "+world.title,label.contentDescription.toString())
                    }else{
                        assertTrue("World number: $number",views().filterIsInstance<TextView>().any{
                            it.text.toString().startsWith("Мир $number из 12 · ")
                        })
                    }''',2)
patch(p,'''                        assertEquals(1,views().count{it.tag=="reference-route-progress"})
                        assertTrue(nodes.all{it.isClickable&&it.isFocusable})
                        for(i in 1 until castle.childCount){''',
'''                        assertEquals(1,views().count{it.tag=="reference-route-progress"})
                        assertEquals(1,views().count{it.tag=="world-hud-title"})
                        assertEquals(1,views().count{it.tag=="quest-hud-navigation"})
                        assertTrue(nodes.all{it.isClickable&&it.isFocusable})
                        val profile=Progress(activity)
                        val a=profile.academy;val g=profile.game
                        val world=ru.keyquest.core.Game.worlds[number-1]
                        val state=ru.keyquest.core.QuestAppearance.status(world,a,g)
                        val lessons=views().filterIsInstance<TextView>().single{it.tag=="reference-route-lessons"}
                        assertEquals(state.mastered.toString()+"/"+state.total+" уроков",lessons.text.toString())
                        val meter=views().filterIsInstance<QuestHudMeter>().single{it.tag=="reference-route-meter"}
                        assertEquals(state.mastered,meter.value)
                        assertEquals(state.total,meter.total)
                        val stars=nodes.sumOf{node->
                            val strip=node.findViewWithTag<TextView>("reference-lesson-stars")
                            val earned=strip.text.count{it=='★'}
                            assertEquals(3,strip.text.length)
                            assertTrue(node.contentDescription.toString().contains(", "+earned+" из 3 звёзд"))
                            earned
                        }
                        val starsLabel=views().filterIsInstance<TextView>().single{it.tag=="reference-route-stars"}
                        assertEquals(stars.toString()+"/"+(world.skills.size*3)+" ★",starsLabel.text.toString())
                        val levelXp=views().filterIsInstance<TextView>().single{it.tag=="reference-route-level-xp"}
                        assertEquals("Уровень "+ru.keyquest.core.Game.level(a,g)+" · "+ru.keyquest.core.Game.xp(a,g)+" XP",levelXp.text.toString())
                        // Arrow clicks can replace the route inside the same main-thread callback,
                        // before Android's next layout pass. Measure the actual native route then.
                        if(castle.width==0||castle.getChildAt(1).top==0){
                            val width=activity.resources.displayMetrics.widthPixels
                            castle.measure(android.view.View.MeasureSpec.makeMeasureSpec(width,android.view.View.MeasureSpec.EXACTLY),
                                android.view.View.MeasureSpec.makeMeasureSpec(0,android.view.View.MeasureSpec.UNSPECIFIED))
                            castle.layout(0,0,width,castle.measuredHeight)
                        }
                        for(i in 0 until castle.childCount){
                            val node=castle.getChildAt(i)
                            assertTrue(node.left>=0&&node.top>=0&&node.right<=castle.width&&node.bottom<=castle.height)
                            for(j in i+1 until castle.childCount){
                                val other=castle.getChildAt(j)
                                assertFalse(node.left<other.right&&node.right>other.left&&node.top<other.bottom&&node.bottom>other.top)
                            }
                        }
                        for(i in 1 until castle.childCount){''')

p=root/"app/build.gradle.kts"
patch(p,'versionName = "3.8.71-reference-castle"','versionName = "3.8.73-reference-castle"')
patch(p,'versionCode = 97','versionCode = 99')
print("3.8.73: reference castle native title, real progress, geometry and navigation regression checks.")
