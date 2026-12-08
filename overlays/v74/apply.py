from pathlib import Path
import shutil
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
tests=root/"app/src/androidTest/java/ru/keyquest/app"
shutil.copyfile("overlays/v74/TrophyMedal.kt",app/"TrophyMedal.kt")
def patch(path,old,new):
    s=path.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(path),old[:150],s.count(old))
    path.write_text(s.replace(old,new),encoding="utf-8")
p=app/"MainActivity.kt"
patch(p,'add(c,text("Уровень "+Game.level(a,g)+" · "+Game.xp(a,g)+" XP"));bar(c,Game.completed(a),120)',
'''add(c,text("Уровень "+Game.level(a,g)+" · "+Game.xp(a,g)+" XP"))
        val xp=Game.xp(a,g)
        add(c,text("До следующего уровня: "+RewardPresentation.toNextLevel(xp)+" XP",14,muted),4)
        bar(c,RewardPresentation.levelProgress(xp),100)
        add(c,text("Освоено "+Game.completed(a)+" / 120 уроков",14,muted),6)
        bar(c,Game.completed(a),120)''')
patch(p,'button(c,"Достижения и награды"){gameProfile()};button(c,"История тренировок")',
'''button(c,"Достижения и награды"){gameProfile()};button(c,"Коллекция трофеев"){trophyGallery()};button(c,"История тренировок")''')
patch(p,'    private fun effectsMenu(){','''    private fun trophyGallery(){
        page("trophies","Коллекция трофеев","Только реальные учебные победы")
        val a=progress.academy;val g=progress.game
        val wins=Challenge.values().count{Game.won(g,it)}
        val worlds=Game.worlds.count{w->
            val bosses=Challenge.values().filter{it.world==w.number}
            RewardPresentation.worldMedal(w.skills.count{Academy.completed(a,it)},bosses.count{Game.won(g,it)},w.skills.size,bosses.size)
        }
        val summary=card()
        add(summary,text(Game.rank(a,g),22,gold,true),0)
        add(summary,text("Медали миров: "+worlds+" / 12",16),6)
        bar(summary,worlds,12)
        add(summary,text("Трофеи боссов: "+wins+" / 36",16),8)
        bar(summary,wins,36)
        add(summary,text("Медаль мира выдаётся за все уроки и победы над всеми его стражами. Трофеи не начисляют дополнительный XP.",13,muted),8)
        for(w in Game.worlds){
            val bosses=Challenge.values().filter{it.world==w.number}
            val mastered=w.skills.count{Academy.completed(a,it)}
            val won=bosses.count{Game.won(g,it)}
            val earned=RewardPresentation.worldMedal(mastered,won,w.skills.size,bosses.size)
            val group=card()
            group.tag="trophy-world-"+w.number
            val header=row().apply{gravity=Gravity.CENTER_VERTICAL}
            header.addView(TrophyMedal(this,w.number,earned),LinearLayout.LayoutParams(dp(78),dp(78)))
            val words=col().apply{setPadding(dp(8),0,0,0)}
            add(words,text(w.title,18,gold,true),0)
            add(words,text(if(earned)"Медаль получена" else "Медаль ещё закрыта",14,if(earned)green else muted),3)
            add(words,text("Уроки: "+mastered+"/"+w.skills.size+" · Стражи: "+won+"/"+bosses.size,13,muted),4)
            header.addView(words,LinearLayout.LayoutParams(0,-2,1f))
            add(group,header,0)
            for(b in bosses){
                val identity=BossGallery.identity(b)
                val victory=Game.won(g,b)
                val item=row().apply{gravity=Gravity.CENTER_VERTICAL;tag="trophy-boss-"+b.name}
                item.addView(TrophyMedal(this,w.number,victory,identity.tier),LinearLayout.LayoutParams(dp(52),dp(52)))
                val detail=col().apply{setPadding(dp(8),0,0,0)}
                add(detail,text(identity.name,15,white,true),0)
                add(detail,text(if(victory)"Трофей получен · "+b.reward+" XP за первую победу" else "Нужна победа · "+b.reward+" XP за первую победу",12,muted),3)
                item.addView(detail,LinearLayout.LayoutParams(0,-2,1f))
                add(group,item,5)
            }
        }
        button(body,"К профилю"){profileTab()}
    }
    private fun effectsMenu(){''')
patch(tests/"NavigationInstrumentedTest.kt",
      '            main{tab("Профиль");button("Мой Casio · справочник");title("Мой Casio WK-240");returnHome()}',
      '''            main{tab("Профиль");button("Мой Casio · справочник");title("Мой Casio WK-240");returnHome()}
            main{
                tab("Профиль");button("Коллекция трофеев");title("Коллекция трофеев")
                val medals=views().filterIsInstance<TrophyMedal>().toList()
                assertEquals(48,medals.size)
                assertEquals(12,medals.count{it.tier==0})
                assertEquals(36,medals.count{it.tier>0})
                assertEquals(48,medals.map{it.tag}.toSet().size)
                assertEquals(12,views().count{it.tag?.toString()?.startsWith("trophy-world-")==true})
                assertEquals(36,views().count{it.tag?.toString()?.startsWith("trophy-boss-")==true})
                button("К профилю");tab("Учиться")
            }''')
patch(tests/"ProgressInstrumentedTest.kt",
      '        assertEquals(0,Game.xp(progress.academy,progress.game))',
      '''        assertEquals(0,Game.xp(progress.academy,progress.game))
        assertEquals(0,RewardPresentation.levelProgress(0))
        assertEquals(100,RewardPresentation.toNextLevel(0))
        assertEquals(99,RewardPresentation.levelProgress(99))
        assertEquals(1,RewardPresentation.toNextLevel(99))
        assertEquals(0,RewardPresentation.levelProgress(100))
        assertFalse(RewardPresentation.worldMedal(9,3,10,3))
        assertFalse(RewardPresentation.worldMedal(10,2,10,3))
        assertTrue(RewardPresentation.worldMedal(10,3,10,3))''')
patch(tests/"ProgressInstrumentedTest.kt",
      '        assertTrue(Game.worlds.all{QuestAppearance.status(it,a,g).label=="Мир пройден"})',
      '''        assertTrue(Game.worlds.all{QuestAppearance.status(it,a,g).label=="Мир пройден"})
        assertTrue(Game.worlds.all{w->
            val bosses=Challenge.values().filter{it.world==w.number}
            RewardPresentation.worldMedal(w.skills.count{Academy.completed(a,it)},bosses.count{Game.won(g,it)},w.skills.size,bosses.size)
        })''')
p=root/"app/build.gradle.kts"
patch(p,'versionName = "3.8.47-quest-effects"','versionName = "3.8.48-trophy-gallery"')
patch(p,"versionCode = 73","versionCode = 74")
print("3.8.48: profile XP progress, 12 world medals and 36 boss trophies; no extra rewards.")
