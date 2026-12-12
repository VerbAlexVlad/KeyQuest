from pathlib import Path
import shutil, runpy
root=Path("KeyQuest-v2.0")
src=Path("overlays/v158")
runpy.run_path(str(src/"catalog.py"))
runpy.run_path(str(src/"make_workshop_sounds.py"))["generate"](root/"app/src/main/assets/workshop_sounds")
app=root/"app/src/main/java/ru/keyquest/app"
core=root/"core/src/main/kotlin/ru/keyquest/core"
shutil.copyfile(src/"MethodCourseLogic.kt",core/"MethodCourseLogic.kt")
shutil.copyfile(src/"MethodTiming.kt",core/"MethodTiming.kt")
shutil.copyfile(src/"MethodEar.kt",core/"MethodEar.kt")
shutil.copyfile(src/"MethodCourseAssetsTest.kt",root/"app/src/androidTest/java/ru/keyquest/app/MethodCourseAssetsTest.kt")
p=app/"MainActivity.kt"
s=p.read_text(encoding="utf-8")
def patch(old,new):
    global s
    assert s.count(old)==1,(old[:150],s.count(old))
    s=s.replace(old,new)
anchor='        button(c,"Новый курс · урок 001 (тест)",true){method001Intro()}'
patch(anchor,anchor+'\n        button(c,"Новый курс · все занятия (предпросмотр)"){methodCourseIntro()}')
anchor='        button(c,"К прежнему пробному курсу"){pilotIntro()}'
patch(anchor,'        button(c,"Все занятия нового курса"){methodCourseIntro()}\n'+anchor)
patch('screen=="method001Task"){','screen=="method001Task"||screen=="methodCourseTask"){')
patch('    private fun pilotIntro(){',(src/"MainActivityMethods.inc").read_text(encoding="utf-8").replace("        // KEYQUEST_CREATIVE_METHODS",(src/"CreativeMethods.inc").read_text(encoding="utf-8"))+(src/"ControlMethods.inc").read_text(encoding="utf-8").replace("        // KEYQUEST_DICTATION_CONTROL",(src/"DictationControlMethods.inc").read_text(encoding="utf-8"))+"\n"+(src/"SourceWorkshopMethods.inc").read_text(encoding="utf-8").replace("        // KEYQUEST_RELEASE_STUDIO",(src/"ReleaseStudioMethods.inc").read_text(encoding="utf-8"))+'\n    private fun pilotIntro(){')
p.write_text(s,encoding="utf-8")
p=app/"Method001Keys.kt"
s=p.read_text(encoding="utf-8")
old='mapOf(0 to "До",2 to "Ре",4 to "Ми")'
assert s.count(old)==1
p.write_text(s.replace(old,'mapOf(0 to "До",2 to "Ре",4 to "Ми",5 to "Фа",7 to "Соль",9 to "Ля",11 to "Си")'),encoding="utf-8")
g=root/"app/build.gradle.kts"
v=g.read_text(encoding="utf-8")
assert 'versionName = "4.0.15-method001-preview"' in v and "versionCode = 159" in v
g.write_text(v.replace('versionName = "4.0.15-method001-preview"','versionName = "4.0.18-methodcourse-preview"').replace("versionCode = 159","versionCode = 162"),encoding="utf-8")
test=root/"tests/CoreTest.kt"
t=test.read_text(encoding="utf-8")
anchor='    auditMethod001 { condition,message -> ok(condition,message) }'
assert t.count(anchor)==1
t=t.replace(anchor,anchor+'\n    auditMethodCourse { condition,message -> ok(condition,message) }')
t=t.replace(anchor,anchor+'\n    auditMethodTiming { condition,message -> ok(condition,message) }')
t=t.replace(anchor,anchor+'\n    auditMethodEar { condition,message -> ok(condition,message) }')
t+="\n"+(src/"MethodCourseChecks.inc").read_text(encoding="utf-8")+"\n"+(src/"MethodTimingChecks.inc").read_text(encoding="utf-8")+"\n"+(src/"MethodEarChecks.inc").read_text(encoding="utf-8")
test.write_text(t,encoding="utf-8")
print("4.0.18 preview: ear, theory and dictation practice, no course credit.")


# 4.0.19: the methodology catalogue is the only learner-facing curriculum.
# Historical code/data stay available for migration and explicit Android test fixtures;
# there is no UI switch back to the historical course.
import re
p=app/"MainActivity.kt"
s=p.read_text(encoding="utf-8")
def once(old,new):
    global s
    assert s.count(old)==1,(old[:160],s.count(old))
    s=s.replace(old,new)
a=s.index("    private fun methodCourseIntro(){")
b=s.index("\n    private fun ",a+10)
s=s[:a]+'''    private fun methodCourseIntro(){
        val data=methodCourseData("index")
        routedPage({methodCourseIntro()},true,"methodCourseIntro","Обучение","KEY QUEST")
        val intro=card()
        add(intro,method001Plain("Твой курс · "+data.getInt("lessons")+" занятия",20f),4)
        val coverage=data.getJSONObject("coverage")
        add(intro,method001Plain("Подключено полностью или частично "+coverage.getInt("connected")+" из "+coverage.getInt("total")+" заданий, в том числе "+coverage.getInt("manualSupport")+" экранов самопроверки. Это готовность учебных материалов, не твой личный прогресс.",14f),4)
        add(intro,method001Plain("Начни с первого урока. Часть упражнений пока доступна только как учебный материал; самостоятельный зачёт ещё не подключён.",14f),4)
        val allLessons=method001Objects(data.getJSONArray("blocks")).flatMap{method001Objects(it.getJSONArray("lessons"))}
        val firstTaskIds=method001Objects(method001Data().getJSONArray("tasks")).map{it.getString("id")}
        val progressByLesson=allLessons.associate{lesson->
            val id=lesson.getString("id")
            val ids=if(id=="001")firstTaskIds else method001ObjectsForProgress(lesson.getJSONArray("taskIds"))
            id to methodCourseProgress(id,ids)
        }
        val totalProgress=progressByLesson.values.fold(ru.keyquest.core.MethodCourseLogic.Progress()){a,b->a+b}
        add(intro,method001Plain(methodCourseProgressText(totalProgress),14f),4)
        val scoredByLesson=allLessons.associate{lesson->
            val id=lesson.getString("id")
            id to if(id=="001")methodCourseScoredIds(id) else method001ObjectsForProgress(lesson.getJSONArray("scoredTrainingIds"))
        }
        val ratings=scoredByLesson.mapValues{(id,ids)->methodCourseTrainingRating(id,ids)}
        val sequential=methodCourseSequential()
        val trainingOrder=allLessons.map{val id=it.getString("id");id to ratings.getValue(id)}
        val modeButton=button(intro,if(sequential)"Режим: по порядку" else "Режим: свободный"){
            android.app.AlertDialog.Builder(this).setTitle("Порядок обучения")
                .setItems(arrayOf("Свободный просмотр всех занятий","Последовательные тренировки")){_,which->
                    getSharedPreferences("methodcourse_settings_v1",MODE_PRIVATE).edit().putBoolean("sequential_training",which==1).apply()
                    methodCourseIntro()
                }.setNegativeButton("Отмена",null).show()
        }
        modeButton.tag="method-training-mode"
        add(intro,method001Plain("Тренировочные звёзды: "+ratings.values.sumOf{it.stars}+" · выполнены доступные тренировки в "+ratings.values.count{it.completed}+" занятиях",14f),4)
        add(intro,method001Plain("Звёзды оценивают только доступные упражнения. Полное освоение и независимый контроль не засчитываются.",13f),4)
        val upcoming=allLessons.firstNotNullOfOrNull{lesson->
            val id=lesson.getString("id")
            val ids=scoredByLesson.getValue(id)
            ru.keyquest.core.MethodCourseLogic.nextTraining(ids,methodCourseTrainingStates(id,ids))?.let{id to it}
        }
        if(upcoming!=null)button(intro,"Следующая тренировка",true){methodCourseOpenTraining(upcoming.first,upcoming.second)}.tag="method-next-training"
        val savedId=methodCourseNavigationPrefs().getString("last_lesson","001")
        val resume=allLessons.firstOrNull{it.getString("id")==savedId}?:allLessons.first()
        val resumeId=resume.getString("id")
        val resumeButton=button(intro,"Продолжить: "+resume.getString("title"),true){
            if(resumeId=="001")method001Intro() else if(resume.optBoolean("guardian"))methodGuardian(resumeId) else methodCourseLesson(resumeId)
        }
        resumeButton.tag="method-resume"
        button(intro,"Музыкальный словарь"){methodCourseGlossary()}
        var ordinal=0
        val palette=listOf(0xff243a64.toInt(),0xff23483e.toInt(),0xff4a345d.toInt(),0xff51402e.toInt(),0xff234b58.toInt(),0xff513440.toInt())
        for((blockIndex,b) in method001Objects(data.getJSONArray("blocks")).withIndex()){
            val c=card()
            val density=resources.displayMetrics.density
            val blockBackground=android.graphics.drawable.GradientDrawable().apply{
                setColor(palette[blockIndex%palette.size])
                cornerRadius=16f*density
                setStroke((density).toInt().coerceAtLeast(1),gold)
            }
            c.background=blockBackground
            add(c,method001Plain(b.getString("title"),20f),4)
            for(l in method001Objects(b.getJSONArray("lessons"))){
                if(ordinal>0){
                    val previousOnLeft=ordinal%2==1
                    val stairs=object:android.view.View(this@MainActivity){
                        private val ink=android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG).apply{
                            color=0xffe6c57f.toInt()
                            strokeWidth=2f*density
                            style=android.graphics.Paint.Style.STROKE
                            strokeJoin=android.graphics.Paint.Join.ROUND
                            strokeCap=android.graphics.Paint.Cap.ROUND
                        }
                        override fun onDraw(canvas:android.graphics.Canvas){
                            super.onDraw(canvas)
                            val from=width*(if(previousOnLeft)0.25f else 0.75f)
                            val to=width-from
                            val path=android.graphics.Path()
                            path.moveTo(from,0f)
                            for(i in 0 until 4){
                                val y=height*(i+0.5f)/4f
                                path.lineTo(from+(to-from)*i/4f,y)
                                path.lineTo(from+(to-from)*(i+1)/4f,y)
                            }
                            path.lineTo(to,height.toFloat())
                            canvas.drawPath(path,ink)
                        }
                    }
                    stairs.tag="method-stairs-"+ordinal
                    stairs.importantForAccessibility=android.view.View.IMPORTANT_FOR_ACCESSIBILITY_NO
                    add(c,stairs,0,28)
                }
                ordinal++
                val id=l.getString("id")
                val n=l.optInt("pitchDrills")+l.optInt("timedDrills")+l.optInt("chordDrills")+listOf("theory_drill","ear_drill","echo_drill","dictation_drill","audio_example","velocity_drill","velocity_calibration","articulation_drill","pedal_drill","staff_drill","rhythm_builder","manual_review","creative_editor","creative_play","creative_record","creative_compare","creative_quantize","creative_portfolio").sumOf{l.optInt(it)}
                val suffix=if(id=="001"||id=="002"||n>0)"" else " · материалы"
                val row=android.widget.LinearLayout(this@MainActivity).apply{
                    orientation=android.widget.LinearLayout.HORIZONTAL
                }
                val left=col()
                val right=col()
                left.tag="method-slot-left"
                right.tag="method-slot-right"
                row.addView(left,android.widget.LinearLayout.LayoutParams(0,-2,1f))
                row.addView(right,android.widget.LinearLayout.LayoutParams(0,-2,1f))
                val target=if(ordinal%2==1)left else right
                val rating=ratings.getValue(id)
                val resultSuffix=if(rating.available>0)" · "+"★".repeat(rating.stars)+"☆".repeat(3-rating.stars)+" "+rating.passed+"/"+rating.available else ""
                val locked=sequential&&ru.keyquest.core.MethodCourseLogic.trainingBlocker(id,trainingOrder)!=null
                val lockSuffix=if(locked)" · закрыто" else ""
                val guardian=l.optBoolean("guardian")
                val item=button(target,ordinal.toString()+". "+(if(guardian)"⚔ " else "")+l.getString("title")+suffix+resultSuffix+lockSuffix){
                    if(id=="001")method001Intro() else if(guardian)methodGuardian(id) else methodCourseLesson(id)
                }
                item.tag="method-lesson-"+id
                if(guardian)item.contentDescription="Страж мира, "+item.text.toString()
                if(id==resumeId){
                    item.contentDescription=(if(guardian)"Страж мира, " else "")+item.text.toString()+", последнее открытое занятие"
                    if(resumeId!="001"){
                        val generation=pageGeneration
                        item.post{
                            if(generation==pageGeneration&&item.isAttachedToWindow){
                                item.requestRectangleOnScreen(android.graphics.Rect(0,0,item.width,item.height),true)
                            }
                        }
                    }
                }
                add(c,row,0)
            }
        }
    }
'''+s[b:]
once('        button(c,"К прежнему пробному курсу"){pilotIntro()}\n','')
once('        button(c,"Все занятия нового курса"){methodCourseIntro()}\n','')
once('routedPage({method001Intro()},false,"method001Intro","Первый урок нового курса","KEY QUEST · тестовая версия")',
     'routedPage({method001Intro()},false,"method001Intro","Первый урок","KEY QUEST")')
# Production routes cannot launch a legacy lesson. Keep their implementation
# for historical records, and expose it only to explicit instrumentation fixtures.
once('    private fun worldDetail(w:World){','''    private var legacyCourseFixture=false
    private fun worldDetail(w:World){
        if(!legacyCourseFixture){methodCourseIntro();return}''')
def protect(name,required=True):
    global s
    pattern=r'(?m)^    private fun '+name+r'\([^{}\n]*\)\s*\{'
    hits=list(re.finditer(pattern,s))
    if not hits and not required: return
    assert len(hits)==1,(name,len(hits))
    i=hits[0].end()
    s=s[:i]+'\n        if(!legacyCourseFixture){methodCourseIntro();return}\n        '+s[i:]
for name in ("home","studyLesson","guidedStart","legacyGuidedStart","pilotIntro"):
    protect(name)
for name in ("gameHome","legacyLearningHome","legacyWorldDetail","academyHome","beginStudy","reviewRoute","pilotSecondIntro","pilotThirdIntro","pilotFourthIntro","pilotFifthIntro","pilotSixthIntro","pilotSeventhIntro"):
    protect(name,False)
# Home selection must follow the actual new route, not only the old world screen.
nav='destination(0,"campaign-home","Миры",name=="world"){if(name!="world")gameHome()}'
once(nav,'destination(0,"campaign-home","Миры",name=="world"||name=="methodCourseIntro"){if(name!="world"&&name!="methodCourseIntro")home()}')
p.write_text(s,encoding="utf-8")

tests=root/"app/src/androidTest/java/ru/keyquest/app"
# Retain the former ribbon/lesson tests as explicit historical fixtures, not
# as assertions about the new default launch route.
for f in tests.glob("*.kt"):
    t=f.read_text(encoding="utf-8")
    if not any(k in t for k in ('ribbon-lesson-','"legacyGuidedStart"','"pilotIntro"','"worldDetail"','"guidedStart"')):
        continue
    pattern=r'(\.onActivity\s*\{\s*(\w+)\s*->)'
    t,n=re.subn(pattern,lambda m:m.group(1)+'\n                enableHistoricalCourseFixture('+m.group(2)+')',t)
    if n: f.write_text(t,encoding="utf-8")
# This smoke test uses startActivitySync/runOnMainSync, not onActivity.
nav_test=tests/"NavigationInstrumentedTest.kt"
nt=nav_test.read_text(encoding="utf-8")
needle='            main{'
assert needle in nt
nt=nt.replace(needle,needle+'\n                enableHistoricalCourseFixture(activity)',1)
nav_test.write_text(nt,encoding="utf-8")
(tests/"HistoricalCourseFixture.kt").write_text('''package ru.keyquest.app

internal fun enableHistoricalCourseFixture(activity:MainActivity){
    val flag=MainActivity::class.java.getDeclaredField("legacyCourseFixture").apply{isAccessible=true}
    if(flag.getBoolean(activity))return
    flag.setBoolean(activity,true)
    MainActivity::class.java.getDeclaredMethod("home").apply{isAccessible=true}.invoke(activity)
}
''',encoding="utf-8")
(tests/"MethodPrimaryCourseTest.kt").write_text('''package ru.keyquest.app

import androidx.test.core.app.ActivityScenario
import androidx.test.ext.junit.runners.AndroidJUnit4
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith
import android.view.View
import android.view.ViewGroup
import android.widget.TextView
import ru.keyquest.core.Skill

@RunWith(AndroidJUnit4::class)
class MethodPrimaryCourseTest {
    private fun walk(v:View):Sequence<View> = sequence{
        yield(v)
        if(v is ViewGroup)for(i in 0 until v.childCount)yieldAll(walk(v.getChildAt(i)))
    }
    private fun screen(a:MainActivity)=MainActivity::class.java.getDeclaredField("screen").apply{isAccessible=true}.get(a)
    private fun views(a:MainActivity)=walk(a.findViewById<View>(android.R.id.content)).toList()
    @Test fun startupShowsOnlyTheNewCatalogueAndFirstLesson(){
        ActivityScenario.launch(MainActivity::class.java).use{scenario->
            scenario.onActivity{a->
                assertEquals("methodCourseIntro",screen(a))
                assertTrue("New home tab is selected",views(a).any{it.contentDescription?.toString()=="Миры, выбранный раздел"})
                val nodes=views(a).filter{it.tag?.toString()?.startsWith("method-lesson-")==true}
                assertEquals(153,nodes.size)
                assertEquals(153,nodes.map{it.tag}.toSet().size)
                nodes.forEachIndexed{i,node->
                    assertEquals(if(i%2==0)"method-slot-left" else "method-slot-right",(node.parent as View).tag)
                }
                assertEquals(152,views(a).count{it.tag?.toString()?.startsWith("method-stairs-")==true})
                assertFalse(views(a).any{it.tag?.toString()?.startsWith("ribbon-lesson-")==true})
                assertTrue(nodes.first{it.tag=="method-lesson-001"}.performClick())
                assertEquals("method001Intro",screen(a))
                assertFalse(views(a).filterIsInstance<TextView>().any{it.text.toString().contains("прежнему пробному курсу")})
                a.onBackPressed()
                assertEquals("methodCourseIntro",screen(a))
                assertTrue(views(a).first{it.tag=="method-lesson-002"}.performClick())
                assertEquals("methodCourseLesson",screen(a))
            }
        }
    }
    @Test fun retiredDistributionCannotOpenHistoricalPilotEvenWithFixtureFlag(){
        org.junit.Assume.assumeTrue(androidx.test.platform.app.InstrumentationRegistry.getArguments().getString("keyquestPruned")=="true")
        ActivityScenario.launch(MainActivity::class.java).use{scenario->
            scenario.onActivity{a->
                MainActivity::class.java.getDeclaredField("legacyCourseFixture").apply{isAccessible=true}.setBoolean(a,true)
                try{
                    for(name in listOf("pilotIntro","pilotSecondIntro","pilotThirdIntro","pilotFourthIntro","pilotFifthIntro","pilotSixthIntro","pilotSeventhIntro","pilotCompose")){
                        MainActivity::class.java.getDeclaredMethod(name).apply{isAccessible=true}.invoke(a)
                        assertEquals(name,"methodCourseIntro",screen(a))
                    }
                    MainActivity::class.java.getDeclaredMethod("pilotStage",Int::class.javaPrimitiveType!!,Int::class.javaPrimitiveType!!,Int::class.javaPrimitiveType!!).apply{isAccessible=true}.invoke(a,0,60,-1)
                    assertEquals("methodCourseIntro",screen(a))
                    for(name in listOf("studyLesson","guidedStart","legacyGuidedStart")){
                        MainActivity::class.java.getDeclaredMethod(name,Skill::class.java).apply{isAccessible=true}.invoke(a,Skill.SETUP)
                        assertEquals(name,"methodCourseIntro",screen(a))
                    }
                }finally{
                    MainActivity::class.java.getDeclaredField("legacyCourseFixture").apply{isAccessible=true}.setBoolean(a,false)
                }
            }
        }
    }
    @Test fun sequentialModeGuardsLaterLessonsAndFreeModeRestoresAccess(){
        ActivityScenario.launch(MainActivity::class.java).use{scenario->
            scenario.onActivity{a->
                val settings=a.getSharedPreferences("methodcourse_settings_v1",android.content.Context.MODE_PRIVATE)
                val first=a.getSharedPreferences("method001_preview_0294",android.content.Context.MODE_PRIVATE)
                val had=settings.contains("sequential_training")
                val original=settings.getBoolean("sequential_training",false)
                val key="state_001.03-T01"
                val previous=first.getString(key,null)
                try{
                    assertTrue(first.edit().remove(key).commit())
                    assertTrue(settings.edit().putBoolean("sequential_training",true).commit())
                    MainActivity::class.java.getDeclaredMethod("methodCourseIntro").apply{isAccessible=true}.invoke(a)
                    val node=views(a).first{it.tag=="method-lesson-002"} as TextView
                    assertTrue(node.text.toString().contains("закрыто"))
                    // The guard returns false before navigating. Test the actual guard
                    // through its dialog, then dismiss using Android Back.
                    node.performClick()
                    assertEquals("methodCourseIntro",screen(a))
                    // Dialog window receives Back from the instrumentation thread below.
                }finally{
                    val edit=settings.edit()
                    if(had)edit.putBoolean("sequential_training",original)else edit.remove("sequential_training")
                    edit.commit()
                    val restore=first.edit()
                    if(previous==null)restore.remove(key)else restore.putString(key,previous)
                    restore.commit()
                }
            }
            androidx.test.platform.app.InstrumentationRegistry.getInstrumentation().sendKeyDownUpSync(android.view.KeyEvent.KEYCODE_BACK)
            scenario.onActivity{a->
                assertEquals("methodCourseIntro",screen(a))
                val settings=a.getSharedPreferences("methodcourse_settings_v1",android.content.Context.MODE_PRIVATE)
                val old=settings.getBoolean("sequential_training",false)
                val had=settings.contains("sequential_training")
                try{
                    settings.edit().putBoolean("sequential_training",false).commit()
                    views(a).first{it.tag=="method-lesson-002"}.performClick()
                    assertEquals("methodCourseLesson",screen(a))
                }finally{
                    val edit=settings.edit()
                    if(had)edit.putBoolean("sequential_training",old)else edit.remove("sequential_training")
                    edit.commit()
                }
            }
        }
    }
    @Test fun guardianNodeOpensRehearsalWithoutDuplicatingLesson(){
        ActivityScenario.launch(MainActivity::class.java).use{scenario->
            scenario.onActivity{a->
                val node=views(a).first{it.tag=="method-lesson-010"}
                assertTrue(node.contentDescription.toString().contains("Страж мира"))
                assertEquals(13,views(a).count{it.tag?.toString()?.startsWith("method-lesson-")==true&&it.contentDescription?.toString()?.contains("Страж мира")==true})
                assertTrue(node.performClick())
                assertEquals("methodGuardian",screen(a))
                val task=views(a).first{it.tag=="method-guardian-task-0"}
                assertTrue(task.performClick())
                assertEquals("methodCourseTask",screen(a))
                a.onBackPressed()
                assertEquals("methodGuardian",screen(a))
                assertTrue(views(a).first{it.tag=="method-guardian-lesson"}.performClick())
                assertEquals("methodCourseLesson",screen(a))
            }
        }
    }
    @Test fun nextTrainingOpensARealTask(){
        ActivityScenario.launch(MainActivity::class.java).use{scenario->
            scenario.onActivity{a->
                views(a).first{it.tag=="method-lesson-002"}.performClick()
                val next=views(a).firstOrNull{it.tag=="method-next-training"}
                assertNotNull(next)
                assertTrue(next!!.performClick())
                assertEquals("methodCourseTask",screen(a))
                a.onBackPressed()
                assertEquals("methodCourseScreen",screen(a))
            }
        }
    }
    @Test fun resumeReturnsToLastOpenedLessonAndScreen(){
        ActivityScenario.launch(MainActivity::class.java).use{scenario->
            scenario.onActivity{a->
                val prefs=a.getSharedPreferences("methodcourse_navigation_v1",android.content.Context.MODE_PRIVATE)
                val before=prefs.all
                try{
                    assertTrue(prefs.edit().clear().commit())
                    views(a).first{it.tag=="method-lesson-002"}.performClick()
                    assertEquals("002",prefs.getString("last_lesson",null))
                    views(a).first{it.tag=="method-screen-1"}.performClick()
                    assertEquals(1,prefs.getInt("screen_002",-1))
                    a.onBackPressed()
                    a.onBackPressed()
                    assertEquals("methodCourseIntro",screen(a))
                    views(a).first{it.tag=="method-resume"}.performClick()
                    assertEquals("methodCourseLesson",screen(a))
                    val resume=views(a).first{it.tag=="method-resume-screen"} as TextView
                    assertTrue(resume.text.toString().startsWith("Продолжить с экрана 2"))
                    resume.performClick()
                    assertEquals("methodCourseScreen",screen(a))
                    assertEquals(1,prefs.getInt("screen_002",-1))
                }finally{
                    val edit=prefs.edit().clear()
                    for((k,v) in before)when(v){
                        is String->edit.putString(k,v)
                        is Int->edit.putInt(k,v)
                        else->throw AssertionError("Unexpected navigation preference: "+k)
                    }
                    edit.commit()
                }
            }
        }
    }
    @Test fun formerLessonEntryCannotOpenLegacyCourse(){
        ActivityScenario.launch(MainActivity::class.java).use{scenario->
            scenario.onActivity{a->
                for(name in listOf("studyLesson","guidedStart","legacyGuidedStart")){
                    MainActivity::class.java.getDeclaredMethod(name,Skill::class.java).apply{isAccessible=true}.invoke(a,Skill.SETUP)
                    assertEquals("methodCourseIntro",screen(a))
                }
            }
        }
    }
}
''',encoding="utf-8")
runpy.run_path(str(src/"ribbon_order.py"))
runpy.run_path(str(src/"handsfree.py"))
runpy.run_path(str(src/"midi_polish.py"))

# 4.0.74: visual hierarchy for question screens, after all earlier overlays.
p=app/"MainActivity.kt"
s=p.read_text(encoding="utf-8")
def question_replace(source,old,new,count=1):
    assert source.count(old)==count,(old[:120],source.count(old),count)
    return source.replace(old,new)
a=s.index("    private fun method001Task(index:Int){")
b=s.index("\n    private fun ",a+10)
part=s[a:b]
part=question_replace(part,'add(c,method001Plain("Задание "+(index+1)+" из "+tasks.size,13f),0)',
    'add(c,methodTaskLabel("Задание "+(index+1)+" из "+tasks.size),0)')
part=question_replace(part,'add(activeContent,method001Plain("Сравнение "+(questionIndex+1)+" из "+items.size,14f),4)',
    'methodQuestionCounter(activeContent,"Сравнение",questionIndex+1,items.size)')
part=question_replace(part,'val q=items[answers.size]\n                add(activeContent,method001Plain(q.getString("prompt")),4)',
    'val q=items[answers.size]\n                methodQuestionCounter(activeContent,"Вопрос",answers.size+1,items.size)\n                add(activeContent,methodQuestionTitle(q.getString("prompt")),10)')
part=question_replace(part,'val q=items[i]\n                add(activeContent,method001Plain(q.getString("prompt")),4)',
    'val q=items[i]\n                methodQuestionCounter(activeContent,"Вопрос",i+1,items.size)\n                add(activeContent,methodQuestionTitle(q.getString("prompt")),10)')
part=question_replace(part,'add(activeContent,method001Plain(q.getString("prompt")),4)',
    'add(activeContent,methodQuestionTitle(q.getString("prompt")),10)',2)
s=s[:a]+part+s[b:]
a=s.index("    private fun methodCourseRunTask(")
b=s.index("\n    private fun ",a+10)
part=s[a:b]
part=question_replace(part,'        if(t.has("bulkScope"))add(c,method001Plain(t.getString("bulkScope"),13f),4)',
    '        add(c,methodTaskLabel("Задание "+(taskIndex+1)+" из "+screen.getJSONArray("tasks").length()),0)\n        if(t.has("bulkScope"))add(c,method001Plain(t.getString("bulkScope"),13f),4)')
part=question_replace(part,'add(body,method001Plain(prompt),6)','add(body,methodQuestionTitle(prompt),10)')
part=question_replace(part,'question(item.first,item.second,item.third){correct->',
    'methodQuestionCounter(body,"Вопрос",i+1,items.size)\n                question(item.first,item.second,item.third){correct->')
part=question_replace(part,'question(item.getString("prompt"),choices,item.getInt("correct")){ok->',
    'methodQuestionCounter(body,"Вопрос",i+1,items.size)\n                question(item.getString("prompt"),choices,item.getInt("correct")){ok->')
part=question_replace(part,'add(body,method001Plain("Пример "+(i+1)+" из "+items.size),4)\n                add(body,method001Plain(item.getString("prompt")),6)',
    'methodQuestionCounter(body,"Пример",i+1,items.size)\n                add(body,methodQuestionTitle(item.getString("prompt")),10)')
s=s[:a]+part+s[b:]
# Shared quiz screens in source workshops and control previews.
s=question_replace(s,'add(body,method001Plain("Вопрос "+(i+1)+"/"+items.size,16f),4)\n                add(body,method001Plain(item.getString("prompt"),20f),6)',
    'methodQuestionCounter(body,"Вопрос",i+1,items.size)\n                add(body,methodQuestionTitle(item.getString("prompt")),10)')
s=question_replace(s,'add(body,method001Plain("Вопрос "+(index+1)+" из "+items.size,14f),4)\n                add(body,method001Plain(item.getString("prompt"),20f),6)',
    'methodQuestionCounter(body,"Вопрос",index+1,items.size)\n                add(body,methodQuestionTitle(item.getString("prompt")),10)')
helper=r'''
    private fun methodTaskLabel(value:String):android.widget.TextView=method001Plain(value,12f).apply{
        tag="method-task-label"
        setTextColor(0xffe6c58c.toInt())
        typeface=android.graphics.Typeface.DEFAULT_BOLD
        letterSpacing=.045f
        setPadding(dp(2),dp(2),dp(2),dp(8))
    }
    private fun methodQuestionCounter(parent:android.widget.LinearLayout,label:String,current:Int,total:Int){
        val block=android.widget.LinearLayout(this).apply{
            orientation=android.widget.LinearLayout.VERTICAL
            setPadding(0,dp(8),0,dp(3))
        }
        val count=method001Plain(label+" "+current+" из "+total,14f).apply{
            tag="method-question-counter"
            setTextColor(0xffb5c5db.toInt())
        }
        block.addView(count,android.widget.LinearLayout.LayoutParams(-1,-2))
        val progress=android.widget.ProgressBar(this,null,android.R.attr.progressBarStyleHorizontal).apply{
            tag="method-question-progress"
            max=total.coerceAtLeast(1)
            this.progress=current.coerceIn(0,max)
            progressTintList=android.content.res.ColorStateList.valueOf(0xffa4bddf.toInt())
            progressBackgroundTintList=android.content.res.ColorStateList.valueOf(0xff38465b.toInt())
            importantForAccessibility=android.view.View.IMPORTANT_FOR_ACCESSIBILITY_NO
        }
        block.addView(progress,android.widget.LinearLayout.LayoutParams(-1,dp(4)).apply{topMargin=dp(6)})
        add(parent,block,4)
    }
    private fun methodQuestionTitle(value:String):android.widget.TextView=method001Plain(value,23f).apply{
        tag="method-question-title"
        typeface=android.graphics.Typeface.DEFAULT_BOLD
        setTextColor(0xfffff8ec.toInt())
        setLineSpacing(dp(3).toFloat(),1.12f)
        setPadding(dp(12),dp(12),dp(12),dp(12))
        background=android.graphics.drawable.GradientDrawable().apply{
            setColor(0xff25354e.toInt())
            cornerRadius=dp(12).toFloat()
        }
        if(android.os.Build.VERSION.SDK_INT>=28)isAccessibilityHeading=true
    }
'''
s=question_replace(s,"    private fun method001Plain(value:String,sp:Float=16f)",helper+"\n    private fun method001Plain(value:String,sp:Float=16f)")
p.write_text(s,encoding="utf-8")


# 4.0.75: separate stimulus actions from answers, preserving button labels,
# callbacks, and recursive MIDI discovery. Run after question hierarchy patch.
a=s.index("    private fun method001Task(index:Int){")
b=s.index("\n    private fun ",a+10)
part=s[a:b]
part=question_replace(part,
    'add(activeContent,methodQuestionTitle(q.getString("prompt")),10)\n                    var heard=false',
    'val questionPanel=methodQuestionBlock(activeContent,q.getString("prompt"))\n                    var heard=false')
part=question_replace(part,'val listen=button(activeContent,"Послушать два звука",true){',
    'val listen=button(questionPanel,"Послушать два звука",true){')
part=question_replace(part,'for(i in 0..1)button(activeContent,q.getJSONArray("choices").getString(i)){',
    'val answerPanel=methodAnswerBlock(activeContent)\n                    for(i in 0..1)button(answerPanel,q.getJSONArray("choices").getString(i)){')
# Ordinary quizzes and control questions have a question block without audio.
part=question_replace(part,
    'add(activeContent,methodQuestionTitle(q.getString("prompt")),10)\n                val choices=q.getJSONArray("choices")',
    'methodQuestionBlock(activeContent,q.getString("prompt"))\n                val answerPanel=methodAnswerBlock(activeContent)\n                val choices=q.getJSONArray("choices")',2)
part=question_replace(part,'for(original in order)button(activeContent,choices.getString(original)){',
    'for(original in order)button(answerPanel,choices.getString(original)){')
part=question_replace(part,'for(original in (0 until choices.length()).toList().shuffled())button(activeContent,choices.getString(original)){',
    'for(original in (0 until choices.length()).toList().shuffled())button(answerPanel,choices.getString(original)){')
s=s[:a]+part+s[b:]
a=s.index("    private fun methodCourseRunTask(")
b=s.index("\n    private fun ",a+10)
part=s[a:b]
part=question_replace(part,'add(body,methodQuestionTitle(prompt),10)\n            var answered=false\n            for(i in choices.indices.shuffled())button(body,choices[i]){',
    'methodQuestionBlock(body,prompt)\n            val answerPanel=methodAnswerBlock(body)\n            var answered=false\n            for(i in choices.indices.shuffled())button(answerPanel,choices[i]){')
part=question_replace(part,'add(body,methodQuestionTitle(item.getString("prompt")),10)\n                button(body,"Послушать",true){',
    'val questionPanel=methodQuestionBlock(body,item.getString("prompt"))\n                button(questionPanel,"Послушать",true){')
part=question_replace(part,'for(k in (0 until a.length()).shuffled())button(body,a.getString(k)){',
    'val answerPanel=methodAnswerBlock(body)\n                for(k in (0 until a.length()).shuffled())button(answerPanel,a.getString(k)){')
s=s[:a]+part+s[b:]
# Source-workshop and control-preview multiple choice.
s=question_replace(s,
    'add(body,methodQuestionTitle(item.getString("prompt")),10)\n                for(k in (0 until options.length()).shuffled())button(body,options.getString(k)){',
    'methodQuestionBlock(body,item.getString("prompt"))\n                val answerPanel=methodAnswerBlock(body)\n                for(k in (0 until options.length()).shuffled())button(answerPanel,options.getString(k)){')
s=question_replace(s,
    'add(body,methodQuestionTitle(item.getString("prompt")),10)\n                for(i in (0 until choices.length()).shuffled()){\n                    button(body,choices.getString(i)){',
    'methodQuestionBlock(body,item.getString("prompt"))\n                val answerPanel=methodAnswerBlock(body)\n                for(i in (0 until choices.length()).shuffled()){\n                    button(answerPanel,choices.getString(i)){')
s=question_replace(s,
    'add(questionBody,method001Plain(q.getString("prompt"),18f),4)\n                    for(k in (0 until opts.length()).shuffled())button(questionBody,opts.getString(k)){',
    'methodQuestionCounter(questionBody,"Вопрос",j+1,qs.size)\n                    methodQuestionBlock(questionBody,q.getString("prompt"))\n                    val answerPanel=methodAnswerBlock(questionBody)\n                    for(k in (0 until opts.length()).shuffled())button(answerPanel,opts.getString(k)){')
s=question_replace(s,
    'add(body,method001Plain(item.getString("prompt"),20f),4)\n                    for(k in (0 until opts.length()).shuffled())button(body,opts.getString(k)){',
    'methodQuestionCounter(body,"Вопрос",i+1,questions.size)\n                    methodQuestionBlock(body,item.getString("prompt"))\n                    val answerPanel=methodAnswerBlock(body)\n                    for(k in (0 until opts.length()).shuffled())button(answerPanel,opts.getString(k)){')
helper=r'''
    private fun methodQuestionBlock(parent:android.widget.LinearLayout,prompt:String):android.widget.LinearLayout{
        val panel=android.widget.LinearLayout(this).apply{
            orientation=android.widget.LinearLayout.VERTICAL
            tag="method-question-block"
            setPadding(dp(10),dp(10),dp(10),dp(10))
            background=android.graphics.drawable.GradientDrawable().apply{
                setColor(0xff25354e.toInt())
                setStroke(dp(1),0xff43536c.toInt())
                cornerRadius=dp(14).toFloat()
            }
        }
        val label=method001Plain("ВОПРОС",11f).apply{
            setTextColor(0xffb5c5db.toInt())
            letterSpacing=.08f
            setPadding(dp(4),0,dp(4),0)
        }
        add(panel,label,0)
        val question=methodQuestionTitle(prompt).apply{setPadding(dp(4),dp(6),dp(4),dp(6))}
        add(panel,question,4)
        add(parent,panel,6)
        return panel
    }
    private fun methodAnswerBlock(parent:android.widget.LinearLayout):android.widget.LinearLayout{
        val panel=android.widget.LinearLayout(this).apply{
            orientation=android.widget.LinearLayout.VERTICAL
            tag="method-answer-block"
            setPadding(0,dp(12),0,0)
        }
        val line=android.view.View(this).apply{setBackgroundColor(0xff52647c.toInt())}
        panel.addView(line,android.widget.LinearLayout.LayoutParams(-1,dp(1)))
        val label=method001Plain("ВЫБЕРИ ОТВЕТ",13f).apply{
            setTextColor(0xffe6c58c.toInt())
            typeface=android.graphics.Typeface.DEFAULT_BOLD
            letterSpacing=.06f
            setPadding(dp(2),dp(10),dp(2),dp(4))
            if(android.os.Build.VERSION.SDK_INT>=28)isAccessibilityHeading=true
        }
        add(panel,label,4)
        add(parent,panel,8)
        return panel
    }
'''
s=question_replace(s,"    private fun methodTaskLabel(value:String)",helper+"\n    private fun methodTaskLabel(value:String)")
p.write_text(s,encoding="utf-8")

# Instrumentation checks the actual first-lesson comparison screen, not a mock.
(tests/"MethodQuestionHierarchyTest.kt").write_text(r'''package ru.keyquest.app

import androidx.test.core.app.ActivityScenario
import androidx.test.ext.junit.runners.AndroidJUnit4
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith
import android.view.View
import android.view.ViewGroup
import android.widget.TextView
import android.widget.ProgressBar

@RunWith(AndroidJUnit4::class)
class MethodQuestionHierarchyTest {
    private fun walk(v:View):Sequence<View> = sequence {
        yield(v)
        if(v is ViewGroup)for(i in 0 until v.childCount)yieldAll(walk(v.getChildAt(i)))
    }
    @Test fun comparisonSeparatesTaskCounterAndQuestion(){
        ActivityScenario.launch(MainActivity::class.java).use{scenario->
            scenario.onActivity{a->
                MainActivity::class.java.getDeclaredField("methodCourseUiFixture").apply{isAccessible=true}.setBoolean(a,true)
                val data=MainActivity::class.java.getDeclaredMethod("method001Data").apply{isAccessible=true}.invoke(a) as org.json.JSONObject
                val tasks=data.getJSONArray("tasks")
                val index=(0 until tasks.length()).first{tasks.getJSONObject(it).getString("id")=="001.05-T01"}
                MainActivity::class.java.getDeclaredMethod("method001Task",Int::class.javaPrimitiveType!!).apply{isAccessible=true}.invoke(a,index)
                fun views()=walk(a.findViewById<View>(android.R.id.content)).toList()
                val start=views().filterIsInstance<TextView>().first{it.text.toString()=="Начать сравнения"}
                assertTrue(start.performClick())
                val all=views()
                val task=all.first{it.tag=="method-task-label"} as TextView
                val count=all.first{it.tag=="method-question-counter"} as TextView
                val question=all.first{it.tag=="method-question-title"} as TextView
                val progress=all.first{it.tag=="method-question-progress"} as ProgressBar
                assertTrue(task.text.toString().startsWith("Задание "))
                assertTrue(count.text.toString().startsWith("Сравнение 1 из "))
                assertTrue(question.text.isNotBlank())
                assertTrue(task.textSize<count.textSize && count.textSize<question.textSize)
                assertTrue(task.currentTextColor!=count.currentTextColor)
                assertTrue(count.currentTextColor!=question.currentTextColor)
                assertTrue(question.typeface.isBold)
                assertNotNull(question.background)
                assertEquals(1,progress.progress)
                assertEquals(data.getJSONObject("quiz").getJSONArray("ear").length(),progress.max)
                assertTrue(all.indexOf(task)<all.indexOf(count) && all.indexOf(count)<all.indexOf(question))
                val questionPanel=all.first{it.tag=="method-question-block"} as android.widget.LinearLayout
                val answerPanel=all.first{it.tag=="method-answer-block"} as android.widget.LinearLayout
                assertSame(questionPanel,question.parent)
                assertSame(questionPanel.parent,answerPanel.parent)
                val questionButtons=walk(questionPanel).filterIsInstance<TextView>().filter{it.isClickable}.toList()
                val answerButtons=walk(answerPanel).filterIsInstance<TextView>().filter{it.isClickable}.toList()
                assertEquals(listOf("Послушать два звука"),questionButtons.map{it.text.toString()})
                assertEquals(2,answerButtons.size)
                assertTrue(walk(answerPanel).filterIsInstance<TextView>().any{it.text.toString()=="ВЫБЕРИ ОТВЕТ"&&!it.isClickable})
                val discovered=MainActivity::class.java.getDeclaredMethod("methodHandsButtons",android.widget.LinearLayout::class.java).apply{isAccessible=true}
                    .invoke(a,questionPanel.parent as android.widget.LinearLayout) as List<*>
                assertTrue(discovered.containsAll(questionButtons+answerButtons))
                assertTrue(discovered.indexOf(questionButtons.first())<discovered.indexOf(answerButtons.first()))
            }
        }
    }
}
''',encoding="utf-8")
g=root/"app/build.gradle.kts"
v=g.read_text(encoding="utf-8")
assert 'versionName = "4.0.18-methodcourse-preview"' in v and "versionCode = 162" in v
g.write_text(v.replace('versionName = "4.0.18-methodcourse-preview"','versionName = "4.0.75-methodcourse-primary"').replace("versionCode = 162","versionCode = 219"),encoding="utf-8")
print("4.0.75: separated question actions and answer controls with MIDI discovery regression.")
