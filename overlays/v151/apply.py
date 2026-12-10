from pathlib import Path
import re
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
tests=root/"app/src/androidTest/java/ru/keyquest/app"
def patch(p,old,new,count=1):
    s=p.read_text(encoding="utf-8")
    assert s.count(old)==count,(str(p),old[:150],s.count(old))
    p.write_text(s.replace(old,new),encoding="utf-8")
p=app/"MainActivity.kt"
# Stable ordinal mapping: replace the old slot, not append a second lesson.
patch(p,'    private fun pilotFourthReady()=', '''    private val currentCourseTitles get()=listOf("Твоя первая музыка","Пять нот — целый музыкальный мир","Музыкальные истории","Музыкальное время")
    private fun currentCourseSlot(skill:Skill):Int{
        val slot=Game.worlds.first().skills.indexOf(skill)
        return if(slot in currentCourseTitles.indices)slot else -1
    }
    private fun currentCourseOpen(slot:Int)=when(slot){
        0->true;1->pilotSecondReady();2->pilotThirdReady();3->pilotFourthReady();else->false
    }
    private fun currentCourseDone(slot:Int)=when(slot){
        0->pilotSecondReady();1->pilotThirdReady();2->pilotFourthReady()
        3->pilotFourthReady()&&pilotFourthCursor()==ru.keyquest.core.PilotFourth.stages.size
        else->false
    }
    private fun currentCourseStars(slot:Int):Int{
        if(currentCourseDone(slot))return 3
        val cursor=when(slot){0->pilotCursor();1->pilotSecondCursor();2->pilotThirdCursor();3->pilotFourthCursor();else->0}
        val total=when(slot){0->pilotStages.size;1->ru.keyquest.core.PilotSecond.stages.size;2->ru.keyquest.core.PilotThird.stages.size;3->ru.keyquest.core.PilotFourth.stages.size;else->1}
        return if(cursor==0)0 else if(cursor*2>=total)2 else 1
    }
    private fun openCurrentCourse(slot:Int){
        if(!currentCourseOpen(slot)){
            campaignHint(currentCourseTitles[slot],"Сначала закончи предыдущий урок нового курса и его самостоятельную проверку.",false)
            return
        }
        when(slot){0->pilotIntro();1->pilotSecondIntro();2->pilotThirdIntro();3->pilotFourthIntro()}
    }
    private fun pilotFourthReady()=''')

# Keep the visual ribbon and ordinal tags; replace lesson metadata and click
# targets from the same resolver used by other lesson entry points.
s=p.read_text(encoding="utf-8")
a=s.index("    private fun worldDetail(w:World){")
b=s.index("    private fun legacyWorldDetail(w:World){",a)
part=s[a:b]
def within(old,new):
    global part
    assert part.count(old)==1,(old,part.count(old))
    part=part.replace(old,new)
within('''                val open=Academy.open(a,skill)
                val done=Academy.completed(a,skill)
                val count=QuestHud.stars(done,Academy.theoryPassed(a,skill),
                    GuidedCourse.contains(skill)&&guidedCursor(skill)>=GuidedCourse.lessons.getValue(skill).size)
                val focus=open&&!done&&focusTarget==null''','''                val replacement=currentCourseSlot(skill)
                val lessonTitle=if(replacement>=0)currentCourseTitles[replacement] else skill.title
                val open=if(replacement>=0)currentCourseOpen(replacement) else Academy.open(a,skill)
                val done=if(replacement>=0)currentCourseDone(replacement) else Academy.completed(a,skill)
                val count=if(replacement>=0)currentCourseStars(replacement) else QuestHud.stars(done,Academy.theoryPassed(a,skill),
                    GuidedCourse.contains(skill)&&guidedCursor(skill)>=GuidedCourse.lessons.getValue(skill).size)
                val focus=open&&!done&&focusTarget==null&&(replacement>=0||currentCourseDone(3))''')
within('contentDescription="Урок "+n+" · "+skill.title+', 'contentDescription="Урок "+n+" · "+lessonTitle+')
within('val mode=LessonModeMark.mode(lesson.practice!=null,lesson.midiRequired)', 'val mode=if(replacement>=0)LessonModeMark.MIDI else LessonModeMark.mode(lesson.practice!=null,lesson.midiRequired)')
within('addView(text(skill.title,13,','addView(text(lessonTitle,13,')
within('if(Academy.open(progress.academy,skill))studyLesson(skill)', 'if(replacement>=0)openCurrentCourse(replacement)\n                        else if(Academy.open(progress.academy,skill))studyLesson(skill)')
within('val bossFocus=ready&&!won&&focusTarget==null','val bossFocus=ready&&!won&&focusTarget==null&&currentCourseDone(3)')
# Keep legacy nodes after replacement explicitly identified, without granting
# old course credit or deleting stored records.
s=s[:a]+part+s[b:]
p.write_text(s,encoding="utf-8")

# Redirect direct lesson entries too. The retained legacy implementation is
# still needed by historical records and old test fixtures, not the live route.
patch(p,'    private fun studyLesson(s:Skill){','''    private fun studyLesson(s:Skill){
        val replacement=currentCourseSlot(s)
        if(replacement>=0){openCurrentCourse(replacement);return}
        ''')
patch(p,'    private fun guidedStart(s:Skill){','''    private fun guidedStart(s:Skill){
        val replacement=currentCourseSlot(s)
        if(replacement>=0){openCurrentCourse(replacement);return}
        legacyGuidedStart(s)
    }
    private fun legacyGuidedStart(s:Skill){''')
patch(p,'        if(s==Skill.SETUP)button(body,"Новый урок 4.0",true){pilotPrefs().edit().putBoolean("enabled",true).apply();pilotIntro()}\n','')
patch(p,'        button(c,"Старый курс"){pilotPrefs().edit().putBoolean("enabled",false).apply();guidedStart(Skill.SETUP)}\n','')
patch(p,'        routedPage({pilotIntro()},true,"pilotIntro","Твоя первая музыка","KEY QUEST 4.0 · пробный урок")','        routedPage({pilotIntro()},true,"pilotIntro","Твоя первая музыка","KEY QUEST 4.0 · урок 1")')
# Any old review launched directly by a historical dashboard must resolve to
# the new lesson rather than to an old quiz. Detect the actual Kotlin signature.
s=p.read_text(encoding="utf-8")
match=re.search(r'(private fun beginStudy\(s:Skill[^\n]*?\)\s*\{)',s)
if match:
    s=s[:match.end()]+'\n        val replacement=currentCourseSlot(s)\n        if(replacement>=0){openCurrentCourse(replacement);return}\n'+s[match.end():]
p.write_text(s,encoding="utf-8")

# Preserve the old detailed navigation test via a legacy fixture, while
# validating the real replacement entry in a dedicated test.
nav=tests/"NavigationInstrumentedTest.kt"
patch(nav,'''                        val skill=skills[tag.substringAfterLast("-").toInt()-1]
                        ru.keyquest.core.Academy.open(a,skill)&&!ru.keyquest.core.Academy.completed(a,skill)''','''                        val ordinal=tag.substringAfterLast("-").toInt()
                        val skill=skills[ordinal-1]
                        if(ordinal<=4)stage.contentDescription.toString().contains(", доступно")
                        else ru.keyquest.core.Academy.open(a,skill)&&!ru.keyquest.core.Academy.completed(a,skill)''')
patch(nav,'val mode=LessonModeMark.mode(lesson.practice!=null,lesson.midiRequired)','val mode=if(node.tag.toString().substringAfterLast("-").toInt()<=4)LessonModeMark.MIDI else LessonModeMark.mode(lesson.practice!=null,lesson.midiRequired)')
s=nav.read_text(encoding="utf-8")
# Existing test exercises legacy inner screens; explicitly enter that fixture
# after verifying the real first tile opens the new lesson.
# The previous test may wrap performClick in assertTrue. Split the real
# new route check from the historical guided-route fixture explicitly.
start=s.index('                val first=views().first{it.tag=="ribbon-lesson-1"}')
pattern=r'(?m)^([ \t]*)(?:assertTrue\()?first\.(?:performClick|callOnClick)\(\)\)?[ \t]*;?[ \t]*$'
match=re.search(pattern,s[start:])
if match:
    indent=match.group(1)
    replacement=match.group(0)+'\n'+indent+'val pilotScreen=MainActivity::class.java.getDeclaredField("screen").apply{isAccessible=true}\n'+indent+'assertEquals("pilotIntro",pilotScreen.get(activity))\n'+indent+'val oldLesson=MainActivity::class.java.getDeclaredMethod("legacyGuidedStart",ru.keyquest.core.Skill::class.java).apply{isAccessible=true}\n'+indent+'oldLesson.invoke(activity,ru.keyquest.core.Skill.SETUP)'
    s=s[:start+match.start()]+replacement+s[start+match.end():]
    nav.write_text(s,encoding="utf-8")
else:
    print("NAVIGATION FIXTURE SOURCE:",s[start:start+3000])
# In the historical fixture the route factory must restore that fixture,
# rather than route Back to the new curriculum.
source=p.read_text(encoding="utf-8")
a=source.index("    private fun legacyGuidedStart(s:Skill){")
b=source.index("\n    private fun ",a+10)
part=source[a:b]
part=re.sub(r'(routedPage\(\{\s*)guidedStart\(s\)',r'\1legacyGuidedStart(s)',part)
p.write_text(source[:a]+part+source[b:],encoding="utf-8")
# Existing glossary check intentionally exercises the historical content.
glossary=tests/"GlossaryNavigationTest.kt"
patch(glossary,'getDeclaredMethod("guidedStart",Skill::class.java)','getDeclaredMethod("legacyGuidedStart",Skill::class.java)')
s=glossary.read_text(encoding="utf-8")
idx=s.rfind("}")
s=s[:idx]+r'''
    @Test fun replacementLessonsAreDirectlyOnTheRibbon(){
        ActivityScenario.launch(MainActivity::class.java).use{scenario->
            scenario.onActivity{activity->
                val root=activity.findViewById<View>(android.R.id.content)
                val titles=listOf("Твоя первая музыка","Пять нот — целый музыкальный мир","Музыкальные истории","Музыкальное время")
                for((i,title) in titles.withIndex()){
                    val node=root.findViewWithTag<View>("ribbon-lesson-"+(i+1))
                    assertNotNull(node)
                    assertTrue(node.contentDescription.toString().contains(title))
                    assertEquals(LessonModeMark.MIDI,node.findViewWithTag<LessonModeMark>("lesson-mode").mode)
                }
                root.findViewWithTag<View>("ribbon-lesson-1").performClick()
                val f=MainActivity::class.java.getDeclaredField("screen");f.isAccessible=true
                assertEquals("pilotIntro",f.get(activity))
                fun walk(v:View):Sequence<View> = sequence{
                    yield(v)
                    if(v is ViewGroup)for(i in 0 until v.childCount)yieldAll(walk(v.getChildAt(i)))
                }
                val current=activity.findViewById<View>(android.R.id.content)
                assertFalse(walk(current).filterIsInstance<android.widget.Button>().any{it.text.toString()=="Старый курс"})
            }
        }
    }
'''+s[idx:]
glossary.write_text(s,encoding="utf-8")
patch(root/"app/build.gradle.kts",'versionName = "4.0.8-pilot-rests"','versionName = "4.0.9-course-replacement"')
patch(root/"app/build.gradle.kts","versionCode = 152","versionCode = 153")
print("4.0.9: replace four legacy lesson slots on campaign ribbon, direct course routing, independent completion.")
