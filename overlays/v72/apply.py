from pathlib import Path
import shutil
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
tests=root/"app/src/androidTest/java/ru/keyquest/app"
shutil.copyfile("overlays/v72/BossGallery.kt",app/"BossGallery.kt")
def patch(path,old,new):
    s=path.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(path),old[:150],s.count(old))
    path.write_text(s.replace(old,new),encoding="utf-8")
p=app/"MainActivity.kt"
patch(p,'''            button(bosses,(if(Game.won(g,b))"✓ " else if(!ready)"🔒 " else "")+b.title,enabled=ready){battleIntro(b)}''',
'''            val won=Game.won(g,b)
            val identity=BossGallery.identity(b)
            val encounter=col().apply{
                tag="boss-card-"+b.name
                background=WorldAtmosphere.forWorld(w.number).backdrop(dp(12).toFloat())
                setPadding(dp(9),dp(8),dp(9),dp(8))
            }
            val info=row().apply{gravity=Gravity.CENTER_VERTICAL}
            info.addView(BossPortrait(this,b,ready,won),LinearLayout.LayoutParams(dp(82),dp(82)))
            val words=col().apply{setPadding(dp(8),0,0,0)}
            add(words,text(identity.name,16,0xfff0d7a2.toInt(),true),0)
            add(words,text(b.title,13,0xffeee8dc.toInt()),3)
            add(words,text(if(won)"Побеждён" else if(ready)"Испытание доступно" else "Испытание закрыто",12,0xffeee8dc.toInt()),3)
            info.addView(words,LinearLayout.LayoutParams(0,-2,1f))
            add(encounter,info,0)
            button(encounter,(if(won)"✓ " else if(!ready)"🔒 " else "")+b.title,enabled=ready){illustratedBattleIntro(b)}
            add(bosses,encounter,7)''')
patch(p,'    private fun worldDetail(w:World){','''    private fun illustratedBattleIntro(b:Challenge){
        battleIntro(b)
        val identity=BossGallery.identity(b)
        val encounter=col().apply{
            tag="boss-intro-"+b.name
            background=WorldAtmosphere.forWorld(identity.world).backdrop(dp(14).toFloat())
            setPadding(dp(12),dp(10),dp(12),dp(12))
        }
        add(encounter,BossPortrait(this,b,true,Game.won(progress.game,b)),0,144)
        add(encounter,text(identity.name,20,0xfff0d7a2.toInt(),true).apply{gravity=Gravity.CENTER},5)
        add(encounter,text(identity.greeting,15,0xffeee8dc.toInt()),6)
        body.addView(encounter,0,LinearLayout.LayoutParams(-1,-2))
    }
    private fun worldDetail(w:World){''')
patch(tests/"NavigationInstrumentedTest.kt",
      '                    assertEquals(0,mentors.first().mood)',
      '''                    assertEquals(0,mentors.first().mood)
                    val bosses=views().filterIsInstance<BossPortrait>().toList()
                    assertEquals(3,bosses.size)
                    assertTrue(bosses.all{it.challenge.world==number})
                    assertEquals(3,bosses.map{it.challenge}.toSet().size)
                    assertEquals(setOf(1,2,3),bosses.map{BossGallery.identity(it.challenge).tier}.toSet())
                    assertEquals(3,bosses.map{BossGallery.identity(it.challenge).name}.toSet().size)
                    assertEquals(3,views().count{it.tag?.toString()?.startsWith("boss-card-")==true})''')
p=root/"app/build.gradle.kts"
patch(p,'versionName = "3.8.45-world-mentors"','versionName = "3.8.46-boss-gallery"')
patch(p,"versionCode = 71","versionCode = 72")
print("3.8.46: 36 boss aliases, portraits and introductory panels; fixed duplicate mentor attachment.")
