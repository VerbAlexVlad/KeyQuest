package ru.keyquest.app

import androidx.test.core.app.ActivityScenario
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith
import android.view.View
import android.view.ViewGroup
import android.widget.TextView
import android.text.Spanned
import android.text.style.ClickableSpan
import android.text.TextPaint
import ru.keyquest.core.Skill

@RunWith(AndroidJUnit4::class)
class GlossaryNavigationTest{
    @Test fun termLinksAreGoldAndOpenCorrectDefinition(){
        val instrumentation=InstrumentationRegistry.getInstrumentation()
        instrumentation.runOnMainSync{
            val view=TextView(instrumentation.targetContext)
            var selected=""
            val color=0xffe5c27b.toInt()
            MusicTermLinks.apply(view,"Аккорд и ритм. Аккордами.",color){selected=it.title}
            val value=view.text as Spanned
            val spans=value.getSpans(0,value.length,ClickableSpan::class.java)
            assertEquals(3,spans.size)
            val paint=TextPaint()
            spans.first().updateDrawState(paint)
            assertEquals(color,paint.color)
            spans.first().onClick(view)
            assertEquals("Аккорд",selected)
        }
    }
    @Test fun profileBackUsesActualHistory(){
        ActivityScenario.launch(MainActivity::class.java).use{scenario->
            scenario.onActivity{activity->
                fun screen():String{
                    val f=MainActivity::class.java.getDeclaredField("screen");f.isAccessible=true
                    return f.get(activity) as String
                }
                fun open(name:String){
                    val f=MainActivity::class.java.getDeclaredMethod(name);f.isAccessible=true;f.invoke(activity)
                }
                val world=screen()
                open("profileTab");val profile=screen()
                open("gameProfile");val rewards=screen()
                open("skillProfile");val skills=screen()
                assertNotEquals(profile,rewards);assertNotEquals(rewards,skills)
                activity.onBackPressed();assertEquals(rewards,screen())
                activity.onBackPressed();assertEquals(profile,screen())
                activity.onBackPressed();assertEquals(world,screen())
            }
        }
    }
    @Test fun firstLessonContainsClickableTerms(){
        ActivityScenario.launch(MainActivity::class.java).use{scenario->
            scenario.onActivity{activity->
                val start=MainActivity::class.java.getDeclaredMethod("guidedStart",Skill::class.java)
                start.isAccessible=true;start.invoke(activity,Skill.SETUP)
                val method=MainActivity::class.java.getDeclaredMethod("guidedExplain",Skill::class.java,Int::class.javaPrimitiveType)
                method.isAccessible=true;method.invoke(activity,Skill.SETUP,0)
                fun walk(v:View):Sequence<View> = sequence{
                    yield(v)
                    if(v is ViewGroup)for(i in 0 until v.childCount)yieldAll(walk(v.getChildAt(i)))
                }
                val root=activity.findViewById<View>(android.R.id.content)
                val linked=walk(root).filterIsInstance<TextView>().any{
                    val text=it.text
                    text is Spanned&&text.getSpans(0,text.length,ClickableSpan::class.java).isNotEmpty()
                }
                assertTrue("the first guided explanation contains glossary spans",linked)
            }
        }
    }
    @Test fun libraryMarksPersist(){
        val context=InstrumentationRegistry.getInstrumentation().targetContext
        val key="local:test-glossary-navigation"
        val marks=LibraryMarks(context)
        val before=marks.favorites().contains(key)
        try{
            assertEquals(!before,marks.toggle(key))
            assertEquals(!before,LibraryMarks(context).favorites().contains(key))
            marks.record(key+"#part=P1")
            assertTrue(LibraryMarks(context).recent().containsKey(key))
            val count=marks.completions()[key]?:0L
            marks.complete(key+"#part=P1")
            assertEquals(count+1L,LibraryMarks(context).completions()[key])
        }finally{
            if(marks.favorites().contains(key)!=before)marks.toggle(key)
        }
    }
}
