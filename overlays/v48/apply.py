from pathlib import Path
root=Path("KeyQuest-v2.0")
tests=root/"app/src/androidTest/java/ru/keyquest/app"

def patch(path,old,new,count=1):
    s=path.read_text(encoding="utf-8")
    assert s.count(old)==count,(str(path),old[:150],s.count(old))
    path.write_text(s.replace(old,new),encoding="utf-8")

# Since v33 the world number is part of a combined progress label, not a
# standalone subtitle. Verify the actual screen on every arrow click.
patch(tests/"NavigationInstrumentedTest.kt",
      '                    title("Мир $number из 12")',
      '''                    assertTrue("World number: $number",views().filterIsInstance<TextView>().any{
                        it.text.toString().startsWith("Мир $number из 12 · ")
                    })''',2)

# A complete Android persistence scenario using the same recording APIs as the
# app. Evidence is intentionally simulated; no physical MIDI is claimed.
patch(tests/"ProgressInstrumentedTest.kt",'    @Test fun backupRoundTrip() {','''    @Test fun completeCampaignPersistsPracticeBossesAndUniqueRewards(){
        val order=Game.worlds.flatMap{it.skills}
        val pending=order.toMutableList()
        assertEquals(0,Game.xp(progress.academy,progress.game))
        val locked=BattleResult(Challenge.GUIDE,8,8,0,0,1000L)
        assertTrue("Locked boss must reject result",runCatching{progress.recordBattle(locked)}.isFailure)
        assertTrue(Progress(context).game.history.isEmpty())
        while(pending.isNotEmpty()){
            val s=pending.firstOrNull{Academy.open(progress.academy,it)}
                ?:error("Blocked lessons: "+pending.joinToString{it.name})
            val l=Academy.lesson(s)
            val items=GuidedCourse.exam(s,kotlin.random.Random(s.ordinal))
            assertTrue(progress.recordStudy(s,items,items.map{it.answer},1000L,false))
            if(l.practice!=null){
                val p=l.practice!!
                if(l.midiRequired){
                    assertTrue(progress.recordLab(p.title,"Экран",100,p))
                    assertFalse("Touch must not grant MIDI credit: "+s.name,Academy.completed(Progress(context).academy,s))
                }
                val source=if(l.midiRequired)"MIDI" else "Экран"
                val input=if(l.midiRequired)Input.MIDI else Input.TOUCH
                assertTrue(progress.recordLab(p.title,source,84,p))
                assertFalse("84 below threshold: "+s.name,Academy.completed(Progress(context).academy,s))
                assertTrue(progress.recordLab(p.title,source,85,p))
                assertTrue("85 grants credit: "+s.name,Academy.completed(Progress(context).academy,s))
                assertTrue(progress.recordLab(p.title,source,20,p))
                assertEquals("Best evidence survives retry: "+s.name,85,Progress(context).academy.practical[p]?.get(input)?.score?:-1)
            }
            assertTrue("Completed: "+s.name,Academy.completed(Progress(context).academy,s))
            pending.remove(s)
        }
        val a=Progress(context).academy
        assertEquals(120,Game.completed(a))
        assertEquals(6000,Game.xp(a,progress.game))
        assertFalse("Final locked before other bosses",Game.eligible(a,progress.game,Challenge.FINAL_MASTER))
        val remaining=Challenge.values().toMutableList()
        var stamp=10000L
        while(remaining.isNotEmpty()){
            val b=remaining.firstOrNull{Game.eligible(a,progress.game,it)}
                ?:error("Blocked bosses: "+remaining.joinToString{it.name})
            val total=Game.questions(b,kotlin.random.Random(b.ordinal)).size
            val before=Game.xp(a,progress.game)
            fun result(success:Boolean):BattleResult{
                stamp+=1000
                val score=if(success)100 else 0
                return BattleResult(b,if(success)total else 0,total,if(success)b.midiCount else 0,b.midiCount,stamp,
                    if(b.performanceRequired)score else null,
                    if(b==Challenge.FINAL_MASTER)List(3){score}else emptyList())
            }
            val fail=result(false)
            assertFalse("Failed battle: "+b.name,fail.won)
            assertTrue(progress.recordBattle(fail))
            assertFalse(Game.won(Progress(context).game,b))
            assertEquals(before,Game.xp(a,progress.game))
            val win=result(true)
            assertTrue("Successful battle: "+b.name,win.won)
            assertTrue(progress.recordBattle(win))
            assertTrue(Game.won(Progress(context).game,b))
            assertEquals(before+b.reward,Game.xp(a,progress.game))
            assertTrue(progress.recordBattle(result(true)))
            assertTrue(progress.recordBattle(result(false)))
            assertTrue("Failure must not erase victory",Game.won(Progress(context).game,b))
            assertEquals("No repeat reward: "+b.name,before+b.reward,Game.xp(a,progress.game))
            remaining.remove(b)
        }
        val finished=Progress(context)
        val g=finished.game
        assertEquals(36*4,g.history.size)
        assertEquals(Challenge.FINAL_MASTER,g.history.last().challenge)
        assertEquals(6000+Challenge.values().sumOf{it.reward},Game.xp(a,g))
        assertEquals(1+Game.xp(a,g)/100,Game.level(a,g))
        assertEquals("Самостоятельный музыкант",Game.rank(a,g))
        assertTrue(Game.achievements(a,g,3).all{it.unlocked})
        assertTrue(Game.worlds.all{QuestAppearance.status(it,a,g).label=="Мир пройден"})
        val snapshot=finished.backup()
        assertTrue(finished.restore("""{"format":"keyquest-progress","schema":1,"data":{}}"""))
        assertEquals(0,Game.xp(finished.academy,finished.game))
        assertTrue(finished.restore(snapshot))
        val restored=Progress(context)
        assertEquals(a,restored.academy)
        assertEquals(g,restored.game)
        assertEquals(Game.xp(a,g),Game.xp(restored.academy,restored.game))
    }

    @Test fun backupRoundTrip() {''')
gradle=root/"app/build.gradle.kts"
patch(gradle,'versionName = "3.8.21-progression-audit"','versionName = "3.8.22-campaign-audit"')
patch(gradle,"versionCode = 47","versionCode = 48")
print("3.8.22: current world label and Android campaign persistence audit.")
