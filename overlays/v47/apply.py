from pathlib import Path
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
tests=root/"app/src/androidTest/java/ru/keyquest/app"

def patch(path,old,new):
    s=path.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(path),old[:150],s.count(old))
    path.write_text(s.replace(old,new),encoding="utf-8")

# Check real persisted theory credits through Progress, not fabricated mastery.
p=tests/"ProgressInstrumentedTest.kt"
patch(p,'    @Test fun backupRoundTrip() {','''    @Test fun everyWorldAndLessonIsReachableWithoutForgingPractice(){
        val worlds=ru.keyquest.core.Game.worlds
        val order=worlds.flatMap{it.skills}
        assertEquals((1..12).toList(),worlds.map{it.number})
        assertEquals(120,order.size)
        assertEquals(120,order.toSet().size)
        assertEquals(GuidedCourse.lessons.keys,order.toSet())
        val pending=order.toMutableList()
        assertTrue("Fresh fixture must have no theory credits",order.none{Academy.theoryPassed(progress.academy,it)})
        while(pending.isNotEmpty()){
            val state=progress.academy
            val skill=pending.firstOrNull{Academy.open(state,it)}
            assertNotNull("Blocked course: "+pending.joinToString{it.name},skill)
            val s=skill!!
            val lesson=Academy.lesson(s)
            assertTrue("All prerequisites passed: "+s.name,lesson.requires.all{Academy.theoryPassed(state,it)})
            val items=GuidedCourse.exam(s,kotlin.random.Random(120+order.indexOf(s)))
            assertTrue("Save theory: "+s.name,progress.recordStudy(s,items,items.map{it.answer},1000L,false))
            val saved=Progress(context).academy
            assertTrue("Persisted theory: "+s.name,Academy.theoryPassed(saved,s))
            if(lesson.practice!=null){
                assertFalse("Theory must not award practice: "+s.name,Academy.practicalPassed(saved,s))
                assertFalse("Theory alone cannot complete: "+s.name,Academy.completed(saved,s))
            }else{
                assertTrue("Theory-only lesson must complete: "+s.name,Academy.completed(saved,s))
            }
            pending.remove(s)
        }
        val reopened=Progress(context)
        assertTrue(order.all{Academy.theoryPassed(reopened.academy,it)})
        for(b in ru.keyquest.core.Challenge.values()){
            assertFalse("Theory must not forge a boss victory: "+b.name,ru.keyquest.core.Game.won(reopened.game,b))
            val allowed=b.theorySkills.flatMap{GuidedCourse.bank(it)}.associateBy{it.id}
            for(seed in 0..3){
                val questions=ru.keyquest.core.Game.questions(b,kotlin.random.Random(seed))
                for(q in questions){
                    val original=allowed[q.id]
                    assertNotNull("Boss question outside taught material: "+b.name+" / "+q.id,original)
                    assertEquals(original!!.answer,q.answer)
                    assertEquals(original.options.toSet(),q.options.toSet())
                }
            }
        }
        val snapshot=reopened.backup()
        assertTrue(reopened.restore(snapshot))
        assertTrue(order.all{Academy.theoryPassed(Progress(context).academy,it)})
    }

    @Test fun backupRoundTrip() {''')
p=tests/"NavigationInstrumentedTest.kt"
patch(p,'                tab("Миры");title("Миры")','''                tab("Миры");title("Миры")
                fun arrow(label:String):View{
                    val v=views().firstOrNull{it.contentDescription?.toString()==label}
                    assertNotNull("World navigation: $label",v)
                    return v!!
                }
                repeat(11){
                    val prev=arrow("Предыдущий мир")
                    if(prev.isEnabled)assertTrue(prev.performClick())
                }
                for(number in 1..12){
                    title("Мир $number из 12")
                    assertEquals(number>1,arrow("Предыдущий мир").isEnabled)
                    val next=arrow("Следующий мир")
                    assertEquals(number<12,next.isEnabled)
                    if(number<12)assertTrue(next.performClick())
                }
                for(number in 12 downTo 1){
                    title("Мир $number из 12")
                    if(number>1)assertTrue(arrow("Предыдущий мир").performClick())
                }''')
gradle=root/"app/build.gradle.kts"
patch(gradle,'versionName = "3.8.20-navigation-score"','versionName = "3.8.21-progression-audit"')
patch(gradle,"versionCode = 46","versionCode = 47")
print("3.8.21: persisted 120-lesson theory traversal, practice separation, boss question provenance and 12-world UI navigation.")
