package ru.keyquest.app
import androidx.test.core.app.ActivityScenario
import androidx.test.ext.junit.runners.AndroidJUnit4
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith
import android.view.View
import android.view.ViewGroup
import android.widget.LinearLayout
import android.content.Context
import ru.keyquest.core.Skill

@RunWith(AndroidJUnit4::class)
class MethodPrimaryCourseTest {
    private fun walk(v:View):Sequence<View> = sequence{
        yield(v)
        if(v is ViewGroup)for(i in 0 until v.childCount)yieldAll(walk(v.getChildAt(i)))
    }
    private fun screen(a:MainActivity)=MainActivity::class.java.getDeclaredField("screen").apply{isAccessible=true}.get(a)
    private fun views(a:MainActivity)=walk(a.findViewById<View>(android.R.id.content)).toList()
    private fun call(a:MainActivity,name:String)=MainActivity::class.java.getDeclaredMethod(name).apply{isAccessible=true}.invoke(a)
    @Test fun newRibbonUsesOriginalArtAndOrderedTiles(){
        ActivityScenario.launch(MainActivity::class.java).use{scenario->
            scenario.onActivity{a->
                val p=a.getSharedPreferences("methodcourse_stage_order_v1",Context.MODE_PRIVATE)
                val before=p.all
                try{
                    p.edit().clear().commit();call(a,"methodCourseIntro")
                    assertEquals("methodCourseIntro",screen(a))
                    val nodes=views(a).filter{it.tag?.toString()?.startsWith("method-lesson-")==true}
                    assertEquals(153,nodes.size)
                    assertEquals(153,views(a).filterIsInstance<RoyalArch>().size)
                    assertEquals(13,views(a).count{it.tag?.toString()?.startsWith("method-guardian-node-")==true})
                    assertTrue(nodes.first{it.tag=="method-lesson-002"}.contentDescription.toString().contains("закрыто"))
                    assertTrue(nodes.first{it.tag=="method-lesson-001"}.performClick())
                    assertEquals("method001Intro",screen(a))
                    val tiles=views(a).filter{it.tag?.toString()?.startsWith("method-screen-")==true}
                    assertEquals(12,tiles.size)
                    assertSame(tiles[0].parent,tiles[1].parent)
                    assertNotSame(tiles[1].parent,tiles[2].parent)
                    assertTrue(tiles[1].contentDescription.toString().contains("закрыт"))
                    assertTrue(tiles[0].performClick())
                    assertEquals("method001Task",screen(a))
                }finally{
                    val edit=p.edit().clear()
                    for((k,v) in before)if(v is Boolean)edit.putBoolean(k,v)
                    edit.commit()
                }
            }
        }
    }
    @Test fun laterStageAndLessonCannotBeOpenedDirectly(){
        ActivityScenario.launch(MainActivity::class.java).use{scenario->
            scenario.onActivity{a->
                val p=a.getSharedPreferences("methodcourse_stage_order_v1",Context.MODE_PRIVATE)
                val before=p.all
                try{
                    p.edit().clear().commit();call(a,"methodCourseIntro")
                    val blocker=MainActivity::class.java.getDeclaredMethod("methodRouteBlocker",String::class.java).apply{isAccessible=true}
                    assertEquals("001",blocker.invoke(a,"002"))
                    val stage=MainActivity::class.java.getDeclaredMethod("methodStageBlocker",String::class.java,Int::class.javaPrimitiveType).apply{isAccessible=true}
                    assertEquals(0,stage.invoke(a,"001",2))
                    p.edit().putBoolean("stage_001_0",true).commit()
                    assertEquals(1,stage.invoke(a,"001",2))
                    p.edit().putBoolean("stage_001_1",true).commit()
                    assertEquals(-1,stage.invoke(a,"001",2))
                    p.edit().putBoolean("lesson_001",true).commit()
                    assertNull(blocker.invoke(a,"002"))
                    MainActivity::class.java.getDeclaredMethod("methodCourseLesson",String::class.java).apply{isAccessible=true}.invoke(a,"002")
                    assertEquals("methodCourseLesson",screen(a))
                    val tiles=views(a).filter{it.tag?.toString()?.startsWith("method-screen-")==true}
                    assertTrue(tiles.size>=2)
                    assertSame(tiles[0].parent,tiles[1].parent)
                    assertTrue(tiles[1].contentDescription.toString().contains("закрыт"))
                    MainActivity::class.java.getDeclaredMethod("methodCourseScreen",String::class.java,Int::class.javaPrimitiveType).apply{isAccessible=true}.invoke(a,"002",1)
                    assertEquals("methodCourseLesson",screen(a))
                }finally{
                    val edit=p.edit().clear()
                    for((k,v) in before)if(v is Boolean)edit.putBoolean(k,v)
                    edit.commit()
                }
            }
        }
    }

    @Test fun firstLessonTheoryIsPagedAndNoBottomNextBeforeReading(){
        ActivityScenario.launch(MainActivity::class.java).use{scenario->
            scenario.onActivity{a->
                views(a).first{it.tag=="method-lesson-001"}.performClick()
                views(a).first{it.tag=="method-screen-0"}.performClick()
                assertEquals("method001Task",screen(a))
            }
            androidx.test.platform.app.InstrumentationRegistry.getInstrumentation().waitForIdleSync()
            scenario.onActivity{a->
                val hint=views(a).first{it.tag=="method-hands-theory"}
                assertTrue(hint.isShown)
                assertFalse(views(a).filterIsInstance<android.widget.TextView>().any{it.isShown&&it.text.toString()=="Послушать"})
                repeat(20){if(hint.isShown)hint.performClick()}
                assertFalse(hint.isShown)
                assertTrue(views(a).filterIsInstance<android.widget.TextView>().any{it.isShown&&it.text.toString()=="Послушать"})
                assertTrue(views(a).filterIsInstance<android.widget.TextView>().any{it.isShown&&it.text.toString()=="Продолжить обучение"})
                assertFalse(views(a).filterIsInstance<android.widget.TextView>().any{it.isShown&&it.text.toString() in setOf("Дальше","К списку экранов")})
            }
        }
    }

    @Test fun editorCommandsSelectButtonsAndEnterTextWithoutTouch(){
        ActivityScenario.launch(MainActivity::class.java).use{scenario->
            scenario.onActivity{a->
                val host=a.findViewById<ViewGroup>(android.R.id.content)
                val parent=LinearLayout(a).apply{orientation=LinearLayout.VERTICAL}
                val panel=LinearLayout(a).apply{orientation=LinearLayout.VERTICAL}
                host.addView(parent);parent.addView(panel)
                try{
                    var selected=""
                    for(label in listOf("Один","Два")){
                        val b=android.widget.Button(a).apply{text=label;setOnClickListener{selected=label}}
                        panel.addView(b)
                    }
                    val field=android.widget.EditText(a).apply{hint="Комментарий";setText("")}
                    panel.addView(field)
                    val shortcut=android.widget.Button(a).apply{text="Ввести ноту с MIDI";setOnClickListener{selected="pitch"}}
                    panel.addView(shortcut)
                    val info=android.widget.TextView(a);parent.addView(info)
                    val method=MainActivity::class.java.declaredMethods.single{it.name=="methodHandsPanel"}.apply{isAccessible=true}
                    val idle:()->Boolean={true};val retry:()->Unit={};val finished:()->Boolean={false}
                    method.invoke(a,panel,info,idle,retry,finished,true)
                    @Suppress("UNCHECKED_CAST")
                    val action=MainActivity::class.java.getDeclaredField("methodHandsAction").apply{isAccessible=true}.get(a) as (Int)->Unit
                    action(62);action(64);assertEquals("Два",selected)
                    action(62);action(64);action(64);action(69)
                    assertEquals("а",field.text.toString())
                    action(61);assertEquals("pitch",selected)
                }finally{host.removeView(parent)}
            }
        }
    }

    @Test fun audioExampleOffersSeparateWhiteAndBlackCommands(){
        ActivityScenario.launch(MainActivity::class.java).use{scenario->
            lateinit var whiteButton:android.widget.TextView
            lateinit var blackButton:android.widget.TextView
            var played=0
            var continued=0
            scenario.onActivity{a->
                val host=a.findViewById<ViewGroup>(android.R.id.content)
                val parent=LinearLayout(a).apply{orientation=LinearLayout.VERTICAL}
                val panel=LinearLayout(a).apply{orientation=LinearLayout.VERTICAL}
                host.addView(parent);parent.addView(panel)
                whiteButton=android.widget.Button(a).apply{text="Послушать";setOnClickListener{played++}}
                blackButton=android.widget.Button(a).apply{text="Продолжить обучение";setOnClickListener{continued++}}
                panel.addView(whiteButton);panel.addView(blackButton)
                val info=android.widget.TextView(a);parent.addView(info)
                val method=MainActivity::class.java.declaredMethods.single{it.name=="methodHandsPanel"}.apply{isAccessible=true}
                val idle:()->Boolean={true};val retry:()->Unit={};val finished:()->Boolean={false}
                method.invoke(a,panel,info,idle,retry,finished,false)
            }
            androidx.test.platform.app.InstrumentationRegistry.getInstrumentation().waitForIdleSync()
            scenario.onActivity{a->
                assertNotNull(whiteButton.compoundDrawables[0]);assertNotNull(blackButton.compoundDrawables[0])
                assertTrue(whiteButton.contentDescription.toString().startsWith("Любая белая"))
                assertTrue(blackButton.contentDescription.toString().startsWith("Любая чёрная"))
                @Suppress("UNCHECKED_CAST")
                val action=MainActivity::class.java.getDeclaredField("methodHandsAction").apply{isAccessible=true}.get(a) as (Int)->Unit
                action(60);action(64)
                assertEquals(2,played);assertEquals(0,continued)
                action(61);assertEquals(1,continued)
                val parent=whiteButton.parent.parent as View
                (parent.parent as ViewGroup).removeView(parent)
            }
        }
    }
}
