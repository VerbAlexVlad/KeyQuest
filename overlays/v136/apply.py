from pathlib import Path
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
core=root/"core/src/main/kotlin/ru/keyquest/core"
tests=root/"app/src/androidTest/java/ru/keyquest/app"
def patch(p,old,new,count=1):
    s=p.read_text(encoding="utf-8")
    assert s.count(old)==count,(str(p),old[:150],s.count(old))
    p.write_text(s.replace(old,new),encoding="utf-8")
# The footer tag must not match the ribbon-lesson-N discovery prefix.
p=app/"MainActivity.kt"
patch(p,'tag="ribbon-lesson-footer"','tag="ribbon-mode-footer"')
patch(p,'''            setPadding(0,0,0,0)
            background=null
            clipChildren=false
            clipToPadding=false''','''            setPadding(dp(6),dp(4),dp(6),dp(4))
            background=android.graphics.drawable.GradientDrawable().apply{
                setColor(0xf0222d3e.toInt())
                cornerRadius=dp(18).toFloat()
                setStroke(dp(1),0xff526074.toInt())
            }
            elevation=dp(5).toFloat()
            clipChildren=false
            clipToPadding=false''')
patch(p,'''            v.background=CastleSkin.panel(panel,if(selected)gold else palette.outline,radius=dp(14).toFloat())
            v.elevation=dp(3).toFloat()
            val params=LinearLayout.LayoutParams(dp(48),dp(48)).apply{
                marginStart=dp(3);marginEnd=dp(3)
            }''','''            v.background=if(selected)android.graphics.drawable.GradientDrawable().apply{
                setColor(0x304f7796)
                cornerRadius=dp(12).toFloat()
            } else null
            v.elevation=0f
            val params=LinearLayout.LayoutParams(dp(48),dp(48)).apply{
                marginStart=dp(2);marginEnd=dp(2)
            }''')
patch(p,'setPadding(paddingLeft,paddingTop,paddingRight,paddingBottom+dp(66))',
    'setPadding(paddingLeft,paddingTop,paddingRight,paddingBottom+dp(76))')
p=app/"RibbonRoute.kt"
patch(p,'val tail=if(!interior&&world==12)84','val tail=if(!interior&&world==12)96')
p=tests/"NavigationInstrumentedTest.kt"
patch(p,'"ribbon-lesson-footer"','"ribbon-mode-footer"')
patch(p,'                assertNull(nav.background)','                assertNotNull(nav.background)')
patch(p,'''                    assertNotNull(v.background)
                    val lp=v.layoutParams as android.widget.LinearLayout.LayoutParams''','''                    if(i==0)assertNotNull(v.background) else assertNull(v.background)
                    assertEquals(0f,v.elevation)
                    val lp=v.layoutParams as android.widget.LinearLayout.LayoutParams''')
# Only permit the pinned second source; original OpenScore access unchanged.
p=core/"RepertoireXml.kt"
patch(p,'u.path.startsWith("/OpenScore/Lieder/")',
    '(u.path.startsWith("/OpenScore/Lieder/")||u.path.startsWith("/musetrainer/library/9128876f6164d96997c877a2be843349a32bdabb/scores/"))')
p=root/"app/build.gradle.kts"
patch(p,'versionName = "3.8.111-fragments-ribbon"','versionName = "3.8.112-floating-panel"')
patch(p,'versionCode = 137','versionCode = 138')
print("3.8.112: fix lesson tag collision; one floating navigation panel; allow pinned classical catalogue.")
