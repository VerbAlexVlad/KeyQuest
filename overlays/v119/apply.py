from pathlib import Path
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
tests=root/"app/src/androidTest/java/ru/keyquest/app"

def patch(p,old,new):
    s=p.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(p),old[:150],s.count(old))
    p.write_text(s.replace(old,new),encoding="utf-8")

p=app/"MainActivity.kt"
# Kotlin does not inherit Java nested classes through subclass qualification.
patch(p,"android.widget.ScrollView.LayoutParams(-1,-2)","android.widget.FrameLayout.LayoutParams(-1,-2)")
# Opening a previously unlocked tile explicitly moves the resume pointer but
# does not reduce the independently stored completed frontier.
patch(p,'''                        (Academy.theoryPassed(progress.academy,s)||i<=guidedResumeStore().frontier(s))){
                        guidedExplain(s,i)''','''                        (Academy.theoryPassed(progress.academy,s)||i<=guidedResumeStore().frontier(s))){
                        guidedSave(s,i)
                        guidedExplain(s,i)''')
# Completed lessons also support resuming an in-progress review.
patch(p,'            val current=i==cursor&&!passed','            val current=i==cursor&&(!passed||guidedResumeStore().active(s))')
# Performance-based guardian checks also require an instrument for full credit.
patch(p,'val mode=LessonModeMark.mode(b.midiCount>0,b.midiCount>0)','val requiresMidi=b.midiCount>0||b.performanceRequired\n                        val mode=LessonModeMark.mode(requiresMidi,requiresMidi)')

# Exercise the new route using actual native views and the existing navigation
# test. Inspect the saved state instead of assuming every profile is fresh.
p=tests/"NavigationInstrumentedTest.kt"
patch(p,'''                val width=activity.resources.displayMetrics.widthPixels''','''                val width=activity.resources.displayMetrics.widthPixels''')
s=p.read_text(encoding="utf-8")
needle='                tab("Практика")'
assert s.count(needle)>=1
index=s.index(needle)
s=s[:index]+'''                val first=lessons.first()
                assertTrue(first.performClick())
                val firstSkill=skills.first()
                val micro=ru.keyquest.core.GuidedCourse.lessons.getValue(firstSkill)
                val route=views().single{it.tag=="guided-step-route"} as RibbonSection
                assertFalse(route.hasEntryStairs)
                assertFalse(route.hasExitStairs)
                assertEquals(micro.size,route.childCount)
                val frontier=if(ru.keyquest.core.Academy.theoryPassed(saved.academy,firstSkill))micro.size
                    else saved.guidedResume.frontier(firstSkill)
                for(i in micro.indices){
                    val tile=route.getChildAt(i)
                    assertEquals("guided-step-"+(i+1),tile.tag)
                    assertEquals(i<=frontier,tile.isEnabled)
                    assertEquals(i<=frontier,tile.isClickable)
                }
                tab("Миры")
'''+s[index:]
p.write_text(s,encoding="utf-8")

p=tests/"ProgressInstrumentedTest.kt"
patch(p,'    @Test fun backupRoundTrip() {','''    @Test fun backupKeepsCompletedFrontierSeparateFromReviewCursor(){
        val skill=Skill.SETUP
        progress.guidedResume.save(skill,3)
        progress.guidedResume.save(skill,1)
        val snapshot=progress.backup()
        assertTrue(JSONObject(snapshot).getJSONObject("data").has(GuidedResume.FRONTIER))
        assertTrue(progress.restore("""{"format":"keyquest-progress","schema":1,"data":{}}"""))
        assertEquals(0,Progress(context).guidedResume.frontier(skill))
        assertTrue(progress.restore(snapshot))
        val restored=Progress(context)
        assertEquals(1,restored.guidedResume.cursor(skill))
        assertEquals(3,restored.guidedResume.frontier(skill))
        val invalid=JSONObject(snapshot)
        invalid.getJSONObject("data").getJSONObject(GuidedResume.FRONTIER).put("value","""{"SETUP":99}""")
        assertTrue(runCatching{progress.restore(invalid.toString())}.isFailure)
        assertEquals(3,Progress(context).guidedResume.frontier(skill))
    }
    @Test fun backupRoundTrip() {''')

p=root/"app/build.gradle.kts"
patch(p,'versionName = "3.8.94-floating-route"','versionName = "3.8.95-route-fix"')
patch(p,"versionCode = 120","versionCode = 121")
print("3.8.95: fix ScrollView params, resume tile selection, guardian mode and route/backup regression tests.")
