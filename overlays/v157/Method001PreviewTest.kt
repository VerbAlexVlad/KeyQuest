package ru.keyquest.app

import androidx.test.core.app.ActivityScenario
import androidx.test.ext.junit.runners.AndroidJUnit4
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith
import android.view.View
import android.view.ViewGroup
import android.widget.Button
import android.widget.TextView
import android.content.Context
import org.json.JSONObject

@RunWith(AndroidJUnit4::class)
class Method001PreviewTest {
    private fun walk(v:View):Sequence<View> = sequence {
        yield(v)
        if(v is ViewGroup)for(i in 0 until v.childCount)yieldAll(walk(v.getChildAt(i)))
    }
    private fun root(a:MainActivity)=a.findViewById<View>(android.R.id.content)
    private fun screen(a:MainActivity):String {
        val f=MainActivity::class.java.getDeclaredField("screen").apply{isAccessible=true}
        return f.get(a) as String
    }
    private fun open(a:MainActivity,i:Int){
        MainActivity::class.java.getDeclaredMethod("method001Task",Int::class.javaPrimitiveType).apply{isAccessible=true}.invoke(a,i)
    }
    @Test fun allTaskRoutesOpenWithoutDuplicateParent(){
        ActivityScenario.launch(MainActivity::class.java).use{scenario->
            scenario.onActivity{a->
                val json=a.assets.open("method001/content.json").bufferedReader().use{JSONObject(it.readText())}
                assertEquals(12,json.getJSONArray("screens").length())
                val tasks=json.getJSONArray("tasks")
                assertEquals(22,tasks.length())
                for(i in 0 until tasks.length()){
                    open(a,i)
                    assertEquals("method001Task",screen(a))
                    assertTrue(walk(root(a)).filterIsInstance<TextView>().any{it.text.toString()=="Задание "+(i+1)+" из 22"})
                }
            }
        }
    }
    @Test fun previewIntroAndFirstScreenHaveNoPrematureLabels(){
        ActivityScenario.launch(MainActivity::class.java).use{scenario->
            scenario.onActivity{a->
                MainActivity::class.java.getDeclaredMethod("method001Intro").apply{isAccessible=true}.invoke(a)
                assertEquals("method001Intro",screen(a))
                assertTrue(walk(root(a)).filterIsInstance<Button>().any{it.text.toString()=="Начать / продолжить"})
                open(a,0)
                val strings=walk(root(a)).filterIsInstance<TextView>().map{it.text.toString()}.toList()
                assertFalse(strings.any{Regex("\\b[A-G][0-9]\\b").containsMatchIn(it)})
            }
        }
    }
    @Test fun skippingMidiWithoutInputDoesNotClaimSuccess(){
        ActivityScenario.launch(MainActivity::class.java).use{scenario->
            scenario.onActivity{a->
                val prefs=a.getSharedPreferences("method001_preview_0294",Context.MODE_PRIVATE)
                prefs.edit().remove("state_001.03-T02").remove("first_001.03-T02").commit()
                open(a,3)
                assertEquals("method001Task",screen(a))
                val skip=walk(root(a)).filterIsInstance<Button>().first{it.text.toString()=="Пропустить игру"}
                skip.performClick()
                assertEquals("not_checked",prefs.getString("state_001.03-T02",null))
                assertEquals("not_checked",prefs.getString("first_001.03-T02",null))
                assertTrue(walk(root(a)).filterIsInstance<TextView>().any{it.text.toString().contains("Игра не проверена")})
            }
        }
    }
}
