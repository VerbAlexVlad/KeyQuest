from pathlib import Path
import shutil
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
tests=root/"app/src/androidTest/java/ru/keyquest/app"
shutil.copyfile("overlays/v95/QuestHud.kt",app/"QuestHud.kt")
def patch(path,old,new):
    s=path.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(path),old[:150],s.count(old))
    path.write_text(s.replace(old,new),encoding="utf-8")
p=app/"MainActivity.kt"
s=p.read_text(encoding="utf-8")
world=s.index("    private fun worldDetail(w:World){")
start=s.index("        val head=row();val prev=Button(this)",world)
end=s.index("        val routeStars=",start)
assert "Предыдущий мир" in s[start:end] and "Следующий мир" in s[start:end] and "QuestAppearance.status" in s[start:end]
s=s[:start]+'''        val density=resources.displayMetrics.density
        val light=appearance.theme==QuestAppearance.Theme.LIGHT
        val hudInk=if(light)0xff30251a.toInt() else QuestDesign.ink
        val hudAccent=if(light)0xff79521a.toInt() else QuestDesign.activeGold
        val state=QuestAppearance.status(w,a,g)
        val head=row().apply{
            tag="world-hud-title"
            gravity=Gravity.CENTER_VERTICAL
            background=QuestHud.frame(density,light)
            setPadding(dp(3),dp(3),dp(3),dp(3))
        }
        fun worldArrow(previous:Boolean):Button=Button(this).apply{
            text=if(previous)"‹" else "›"
            textSize=26f
            isAllCaps=false
            minWidth=0;minimumWidth=0;minHeight=dp(48);minimumHeight=dp(48)
            setPadding(0,0,0,0)
            isEnabled=if(previous)w.number>1 else w.number<12
            contentDescription=if(previous)"Предыдущий мир" else "Следующий мир"
            background=QuestHud.frame(density,light)
            setTextColor(hudAccent)
            alpha=if(isEnabled)1f else .45f
            setOnClickListener{if(isEnabled)worldDetail(Game.worlds[if(previous)w.number-2 else w.number])}
        }
        head.addView(worldArrow(true),LinearLayout.LayoutParams(dp(48),dp(48)))
        head.addView(text(w.title,18,hudAccent,true).apply{
            gravity=Gravity.CENTER
            typeface=android.graphics.Typeface.create("serif",android.graphics.Typeface.BOLD)
            setPadding(dp(4),dp(3),dp(4),dp(3))
        },LinearLayout.LayoutParams(0,-2,1f))
        head.addView(worldArrow(false),LinearLayout.LayoutParams(dp(48),dp(48)))
        add(body,head,0)
        val progressLabel=text("Мир "+w.number+" из 12 · "+state.mastered+"/"+state.total+" уроков · "+state.victories+"/"+state.challenges+" побед",12,hudInk).apply{
            tag="world-hud-progress"
            gravity=Gravity.CENTER
        }
        add(body,progressLabel,3)
'''+s[end:]
p.write_text(s,encoding="utf-8")
patch(p,'        val routeStars=w.skills.map{skill->if(Academy.completed(a,skill))3 else if(Academy.theoryPassed(a,skill))2 else if(GuidedCourse.contains(skill)&&guidedCursor(skill)>=GuidedCourse.lessons.getValue(skill).size)1 else 0}.sum()',
'''        val routeStars=w.skills.sumOf{skill->
            QuestHud.stars(Academy.completed(a,skill),Academy.theoryPassed(a,skill),
                GuidedCourse.contains(skill)&&guidedCursor(skill)>=GuidedCourse.lessons.getValue(skill).size)
        }''')
patch(p,'''        val route=card();val line=row()
        line.addView(text("Маршрут обучения",15,gold,true),LinearLayout.LayoutParams(0,-2,1f))
        line.addView(text(routeStars.toString()+" / "+(w.skills.size*3)+" ★",15,gold,true))
        add(route,line,0);bar(route,routeStars,w.skills.size*3)''',
'''        val route=col().apply{
            tag="world-hud-stats"
            background=QuestHud.frame(density,light)
            setPadding(dp(9),dp(6),dp(9),dp(6))
        }
        val xp=Game.xp(a,g)
        val line=row().apply{gravity=Gravity.CENTER_VERTICAL}
        line.addView(text("Уровень "+Game.level(a,g),14,hudAccent,true).apply{tag="world-hud-level"},LinearLayout.LayoutParams(0,-2,1f))
        line.addView(text(xp.toString()+" XP",13,hudInk,true).apply{tag="world-hud-xp"})
        add(route,line,0)
        add(route,QuestHudMeter(this,RewardPresentation.levelProgress(xp),100,QuestDesign.blueMagic,
            "До следующего уровня: "+RewardPresentation.toNextLevel(xp)+" XP").apply{tag="world-hud-xp-meter"},3,6)
        val starsLine=row().apply{gravity=Gravity.CENTER_VERTICAL}
        starsLine.addView(text("Звёзды мира",13,hudInk,true),LinearLayout.LayoutParams(0,-2,1f))
        starsLine.addView(text("★ "+routeStars+" / "+(w.skills.size*3),14,hudAccent,true).apply{tag="world-hud-stars"})
        add(route,starsLine,5)
        add(route,QuestHudMeter(this,routeStars,w.skills.size*3,QuestDesign.activeGold,
            "Звёзды мира: "+routeStars+" из "+(w.skills.size*3)).apply{tag="world-hud-stars-meter"},2,6)''')
# Keep the original accessible tabs and icons, add compact ornamental medallions in dark mode.
patch(p,'        val bar=row();bar.setPadding(0,dp(7),0,dp(2));bar.background=CastleSkin.panel(panel,palette.outline,radius=dp(14).toFloat())',
'''        val bar=row();bar.tag="quest-hud-navigation";bar.setPadding(0,dp(2),0,dp(2))
        bar.background=if(appearance.theme==QuestAppearance.Theme.DARK)
            QuestHud.frame(resources.displayMetrics.density) else CastleSkin.panel(panel,palette.outline,radius=dp(14).toFloat())''')
patch(p,'gravity=Gravity.CENTER;minimumHeight=dp(62);setPadding(dp(2),dp(5),dp(2),dp(5));background=if(fantasy)',
'''gravity=Gravity.CENTER;minimumHeight=dp(54);setPadding(dp(2),dp(3),dp(2),dp(3));background=if(fantasy)''')
patch(p,'                addView(CastleNavIcon(this@MainActivity,i,tint),LinearLayout.LayoutParams(dp(29),dp(29)))',
'''                val symbol=CastleNavIcon(this@MainActivity,i,tint).apply{
                    if(fantasy){
                        background=QuestHud.medallion(resources.displayMetrics.density,active)
                        setPadding(dp(5),dp(5),dp(5),dp(5))
                    }
                }
                addView(symbol,LinearLayout.LayoutParams(dp(30),dp(30)))''')
# CastleNavIcon draws to its full view bounds; use a container so artwork cannot overlap the medallion border.
patch(p,'''                val symbol=CastleNavIcon(this@MainActivity,i,tint).apply{
                    if(fantasy){
                        background=QuestHud.medallion(resources.displayMetrics.density,active)
                        setPadding(dp(5),dp(5),dp(5),dp(5))
                    }
                }
                addView(symbol,LinearLayout.LayoutParams(dp(30),dp(30)))''',
'''                val symbol=android.widget.FrameLayout(this@MainActivity).apply{
                    if(fantasy)background=QuestHud.medallion(resources.displayMetrics.density,active)
                    importantForAccessibility=View.IMPORTANT_FOR_ACCESSIBILITY_NO
                    addView(CastleNavIcon(this@MainActivity,i,tint),android.widget.FrameLayout.LayoutParams(dp(21),dp(21),Gravity.CENTER))
                }
                addView(symbol,LinearLayout.LayoutParams(dp(30),dp(30)))''')
p=tests/"NavigationInstrumentedTest.kt"
patch(p,'                    assertEquals(number>1,arrow("Предыдущий мир").isEnabled)',
'''                    assertEquals(1,views().count{it.tag=="world-hud-title"})
                    assertEquals(1,views().count{it.tag=="world-hud-stats"})
                    assertEquals(1,views().count{it.tag=="quest-hud-navigation"})
                    val currentProfile=Progress(activity)
                    val a=currentProfile.academy;val g=currentProfile.game
                    val expectedXp=Game.xp(a,g)
                    val xpLabel=views().filterIsInstance<TextView>().first{it.tag=="world-hud-xp"}
                    assertEquals(expectedXp.toString()+" XP",xpLabel.text.toString())
                    val levelLabel=views().filterIsInstance<TextView>().first{it.tag=="world-hud-level"}
                    assertEquals("Уровень "+Game.level(a,g),levelLabel.text.toString())
                    val meter=views().filterIsInstance<QuestHudMeter>().first{it.tag=="world-hud-stars-meter"}
                    assertEquals(30,meter.total)
                    assertTrue(meter.value in 0..30)
                    assertEquals(number>1,arrow("Предыдущий мир").isEnabled)'''.replace('                    val currentProfile=Progress(activity)\n                    val a=currentProfile.academy;val g=currentProfile.game\n                    val expectedXp=Game.xp(a,g)\n','                    val currentProfile=Progress(activity)\n                    val a=currentProfile.academy;val g=currentProfile.game\n                    val expectedXp=ru.keyquest.core.Game.xp(a,g)\n').replace('"+Game.level(a,g)','"+ru.keyquest.core.Game.level(a,g)'))
p=tests/"QuestDesignInstrumentedTest.kt"
patch(p,'    @Test fun sceneCoordinatesScaleTogetherAndAscend(){',
'''    @Test fun hudStarsAndMetersUseBoundedEvidence(){
        assertEquals(0,QuestHud.stars(false,false,false))
        assertEquals(1,QuestHud.stars(false,false,true))
        assertEquals(2,QuestHud.stars(false,true,false))
        assertEquals(3,QuestHud.stars(true,true,true))
        assertEquals(0f,QuestHud.fraction(-5,30),.001f)
        assertEquals(.5f,QuestHud.fraction(15,30),.001f)
        assertEquals(1f,QuestHud.fraction(40,30),.001f)
        assertEquals(0f,QuestHud.fraction(0,0),.001f)
    }
    @Test fun sceneCoordinatesScaleTogetherAndAscend(){''')
p=root/"app/build.gradle.kts"
patch(p,'versionName = "3.8.68-academy-reveals"','versionName = "3.8.69-world-hud"')
patch(p,'versionCode = 94','versionCode = 95')
print("3.8.69: compact world HUD, authoritative XP and stars, ornamental native navigation.")
