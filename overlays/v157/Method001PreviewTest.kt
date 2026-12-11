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
import android.content.Context
import org.json.JSONObject

@RunWith(AndroidJUnit4::class)
class Method001PreviewTest {
    private fun walk(v:View):Sequence<View> = sequence {
        yield(v)
        if(v is ViewGroup)for(i in 0 until v.childCount)yieldAll(walk(v.getChildAt(i)))
    }
    private fun root(a:MainActivity)=a.findViewById<View>(android.R.id.content)
    private fun texts(a:MainActivity)=walk(root(a)).filterIsInstance<TextView>().toList()
    private fun labels(a:MainActivity)=texts(a).map{it.text.toString()}
    private fun screen(a:MainActivity):String {
        val f=MainActivity::class.java.getDeclaredField("screen").apply{isAccessible=true}
        return f.get(a) as String
    }
    private fun open(a:MainActivity,i:Int){
        MainActivity::class.java.getDeclaredMethod("method001Task",Int::class.javaPrimitiveType).apply{isAccessible=true}.invoke(a,i)
    }
    private fun intro(a:MainActivity){
        MainActivity::class.java.getDeclaredMethod("method001Intro").apply{isAccessible=true}.invoke(a)
    }
    private fun clickableLabel(a:MainActivity,label:String):View{
        val matches=texts(a).filter{it.text.toString()==label}
        for(v in matches){
            var current:View?=v
            while(current!=null&&current!==root(a)){
                if(current.isClickable&&current.isEnabled&&current.visibility==View.VISIBLE)return current
                current=current.parent as? View
            }
        }
        throw AssertionError("No clickable label '$label' on "+screen(a)+"; rendered labels="+labels(a))
    }
    private fun idle()=InstrumentationRegistry.getInstrumentation().waitForIdleSync()

    @Test fun allTaskRoutesOpenWithoutDuplicateParent(){
        ActivityScenario.launch(MainActivity::class.java).use{scenario->
            var total=0
            scenario.onActivity{a->
                val json=a.assets.open("method001/content.json").bufferedReader().use{JSONObject(it.readText())}
                assertEquals("Screen count",12,json.getJSONArray("screens").length())
                total=json.getJSONArray("tasks").length()
                assertEquals("Task count",22,total)
            }
            // Yield between pages so detached WebViews can release renderer resources.
            for(i in 0 until total){
                scenario.onActivity{a->
                    open(a,i)
                    assertEquals("Route index $i","method001Task",screen(a))
                    assertTrue("Missing progress label on route $i: "+labels(a),
                        labels(a).any{it=="Задание "+(i+1)+" из "+total})
                }
                idle()
            }
            scenario.onActivity{a->intro(a)}
            idle()
        }
    }

    @Test fun previewIntroAndFirstScreenHaveNoPrematureLabels(){
        ActivityScenario.launch(MainActivity::class.java).use{scenario->
            scenario.onActivity{a->
                val prefs=a.getSharedPreferences("method001_preview_0294",Context.MODE_PRIVATE)
                val previousCursor=prefs.getInt("cursor",0)
                val hadCursor=prefs.contains("cursor")
                assertTrue("Reset cursor",prefs.edit().putInt("cursor",0).commit())
                try{
                    intro(a)
                    assertEquals("Intro route","method001Intro",screen(a))
                    assertTrue("Start action was not handled",clickableLabel(a,"Начать / продолжить").performClick())
                    assertEquals("Start action must open first task","method001Task",screen(a))
                    assertTrue("Expected first task",labels(a).contains("Задание 1 из 22"))
                    val regex=Regex("\\b[A-G][0-9]\\b")
                    val unexpected=labels(a).filter{regex.containsMatchIn(it)}
                    assertTrue("Unexpected note labels on first screen: $unexpected",unexpected.isEmpty())
                    // The WebView artwork is not a TextView, so check the actual SVG asset too.
                    val data=a.assets.open("method001/content.json").bufferedReader().use{JSONObject(it.readText())}
                    val file=data.getJSONArray("screens").getJSONObject(0).getString("visual")
                    val svg=a.assets.open("method001/"+file).bufferedReader().use{it.readText()}
                    val artworkText=Regex("<(?:text|title)\\b[^>]*>(.*?)</(?:text|title)>",RegexOption.DOT_MATCHES_ALL)
                        .findAll(svg).map{it.groupValues[1]}.toList()
                    assertTrue("SVG labels must be checked",artworkText.isNotEmpty())
                    assertTrue("Unexpected note labels in artwork: $artworkText",artworkText.none{regex.containsMatchIn(it)})
                }finally{
                    val edit=prefs.edit()
                    if(hadCursor)edit.putInt("cursor",previousCursor)else edit.remove("cursor")
                    edit.commit()
                }
            }
            idle()
        }
    }

    @Test fun skippingMidiWithoutInputDoesNotClaimSuccess(){
        ActivityScenario.launch(MainActivity::class.java).use{scenario->
            scenario.onActivity{a->
                val prefs=a.getSharedPreferences("method001_preview_0294",Context.MODE_PRIVATE)
                val state="state_001.03-T02"
                val first="first_001.03-T02"
                val beforeState=prefs.getString(state,null)
                val beforeFirst=prefs.getString(first,null)
                try{
                    assertTrue(prefs.edit().remove(state).remove(first).commit())
                    open(a,3)
                    assertEquals("method001Task",screen(a))
                    assertTrue("Skip action not handled",clickableLabel(a,"Пропустить игру").performClick())
                    assertEquals("Current state","not_checked",prefs.getString(state,null))
                    assertEquals("First attempt","not_checked",prefs.getString(first,null))
                    assertTrue("Missing honest feedback: "+labels(a),labels(a).any{it.contains("Игра не проверена")})
                }finally{
                    val edit=prefs.edit()
                    if(beforeState==null)edit.remove(state)else edit.putString(state,beforeState)
                    if(beforeFirst==null)edit.remove(first)else edit.putString(first,beforeFirst)
                    edit.commit()
                }
            }
            idle()
        }
    }

    @Test fun controlTheoryCorrectionPreservesFirstAnswersAndExhaustionIsExplicit(){
        ActivityScenario.launch(MainActivity::class.java).use{scenario->
            scenario.onActivity{a->
                val prefs=a.getSharedPreferences("method001_preview_0294",Context.MODE_PRIVATE)
                val id="001.11-T01"
                val q1="001.11-T01-Q1"
                val q2="001.11-T01-Q2"
                val keys=listOf("state_"+id,"first_"+id,"control_first_"+id,"control_first_"+q1,
                    "control_first_"+q2,"control_latest_"+id,"control_last_full_"+id,"shown_"+q1,"shown_"+q2)
                val before=prefs.all.filterKeys{it in keys}
                try{
                    val reset=prefs.edit()
                    keys.forEach{reset.remove(it)}
                    assertTrue(reset.commit())
                    open(a,18)
                    assertFalse("Opening a route must not expose questions",prefs.getBoolean("shown_"+q1,false))
                    assertTrue(clickableLabel(a,"Начать пробную проверку").performClick())
                    assertTrue("Reserve must be recorded before questions",prefs.getBoolean("shown_"+q1,false))
                    for(label in listOf("Клавишу","Чтобы договориться, какой звук сыграть","Стала ниже","Да","Имя")){
                        assertTrue("Choice not handled: "+label,clickableLabel(a,label).performClick())
                    }
                    val first=prefs.getString("control_first_"+id,null)!!
                    assertEquals(4,JSONObject(first).getInt("score"))
                    assertEquals("needs_review",prefs.getString("state_"+id,null))
                    assertTrue(clickableLabel(a,"Исправить ответ").performClick())
                    assertTrue(clickableLabel(a,"Стала выше").performClick())
                    assertEquals("correct",prefs.getString("state_"+id,null))
                    assertEquals("First full answers must remain immutable",first,prefs.getString("control_first_"+id,null))
                    assertEquals(4,JSONObject(prefs.getString("control_last_full_"+id,null)!!).getInt("score"))
                    assertEquals("correction",JSONObject(prefs.getString("control_latest_"+id,null)!!).getString("phase"))
                    assertTrue(prefs.edit().putBoolean("shown_"+q2,true).commit())
                    open(a,18)
                    assertTrue(labels(a).contains("Повторить знакомый вариант"))
                    assertFalse(labels(a).contains("Начать пробную проверку"))
                    assertFalse(labels(a).contains("Что можно потрогать пальцем?"))
                    assertEquals(first,prefs.getString("control_first_"+id,null))
                }finally{
                    val edit=prefs.edit()
                    keys.forEach{edit.remove(it)}
                    for((key,value) in before){
                        when(value){
                            is String->edit.putString(key,value)
                            is Boolean->edit.putBoolean(key,value)
                            else->throw AssertionError("Unexpected test preference type: "+key)
                        }
                    }
                    edit.commit()
                }
            }
            idle()
        }
    }

    @Test fun cdeGuidedPassOpensWithBothSamplesAndSkipDoesNotClaimSuccess(){
        ActivityScenario.launch(MainActivity::class.java).use{scenario->
            scenario.onActivity{a->
                val prefs=a.getSharedPreferences("method001_preview_0294",Context.MODE_PRIVATE)
                val state="state_001.08-T01"
                val first="first_001.08-T01"
                val beforeState=prefs.getString(state,null)
                val beforeFirst=prefs.getString(first,null)
                val data=a.assets.open("method001/content.json").bufferedReader().use{JSONObject(it.readText())}
                val tasks=data.getJSONArray("tasks")
                val idx=(0 until tasks.length()).first{tasks.getJSONObject(it).getString("id")=="001.08-T01"}
                try{
                    assertTrue(prefs.edit().remove(state).remove(first).commit())
                    open(a,idx)
                    assertTrue(labels(a).contains("Проход 1 из 3 · с подсказками"))
                    assertTrue(clickableLabel(a,"Послушать движение вверх").isEnabled)
                    assertTrue(clickableLabel(a,"Послушать движение вниз").isEnabled)
                    assertFalse(labels(a).contains("Проход 3 из 3 · без подсказок"))
                    assertTrue(clickableLabel(a,"Пропустить игру").performClick())
                    assertEquals("not_checked",prefs.getString(state,null))
                    assertEquals("not_checked",prefs.getString(first,null))
                    open(a,idx)
                    assertTrue(labels(a).contains("Проход 1 из 3 · с подсказками"))
                }finally{
                    val edit=prefs.edit()
                    if(beforeState==null)edit.remove(state)else edit.putString(state,beforeState)
                    if(beforeFirst==null)edit.remove(first)else edit.putString(first,beforeFirst)
                    edit.commit()
                }
            }
            idle()
        }
    }

    @Test fun limitedRetentionSelectionAloneCannotClaimSuccess(){
        ActivityScenario.launch(MainActivity::class.java).use{scenario->
            scenario.onActivity{a->
                val prefs=a.getSharedPreferences("method001_preview_0294",Context.MODE_PRIVATE)
                val state="state_001.11-T02"
                val first="first_001.11-T02"
                val beforeState=prefs.getString(state,null)
                val beforeFirst=prefs.getString(first,null)
                val data=a.assets.open("method001/content.json").bufferedReader().use{JSONObject(it.readText())}
                val tasks=data.getJSONArray("tasks")
                val idx=(0 until tasks.length()).first{tasks.getJSONObject(it).getString("id")=="001.11-T02"}
                try{
                    assertTrue(prefs.edit().remove(state).remove(first).commit())
                    open(a,idx)
                    assertTrue(clickableLabel(a,"На инструменте только одна До").performClick())
                    assertFalse(prefs.contains(state))
                    assertTrue(labels(a).any{it.contains("не полный результат")})
                    assertTrue(clickableLabel(a,"Вернуться к двум До").performClick())
                    assertTrue(labels(a).contains("На инструменте только одна До"))
                    assertTrue(clickableLabel(a,"На инструменте только одна До").performClick())
                    assertTrue(clickableLabel(a,"Пропустить игру").performClick())
                    assertEquals("not_checked",prefs.getString(state,null))
                }finally{
                    val edit=prefs.edit()
                    if(beforeState==null)edit.remove(state)else edit.putString(state,beforeState)
                    if(beforeFirst==null)edit.remove(first)else edit.putString(first,beforeFirst)
                    edit.commit()
                }
            }
            idle()
        }
    }

    @Test fun pitchAndLoudnessExamplesAreDistinctAndAnswerRequiresPlayback(){
        ActivityScenario.launch(MainActivity::class.java).use{scenario->
            scenario.onActivity{a->
                val data=a.assets.open("method001/content.json").bufferedReader().use{JSONObject(it.readText())}
                val audio=data.getJSONArray("audio")
                fun events(id:String):List<JSONObject>{
                    val sample=(0 until audio.length()).map{audio.getJSONObject(it)}.single{it.getString("id")==id}
                    assertFalse(sample.getBoolean("assessmentInput"))
                    val rows=sample.getJSONArray("events")
                    return (0 until rows.length()).map{rows.getJSONObject(it)}
                }
                val pitch=events("pitch_demo")
                assertTrue(pitch[0].getInt("midi")<pitch[1].getInt("midi"))
                assertEquals(pitch[0].getInt("velocity"),pitch[1].getInt("velocity"))
                val loud=events("same_pitch_loudness")
                assertEquals(loud[0].getInt("midi"),loud[1].getInt("midi"))
                assertTrue(loud[0].getInt("velocity")<loud[1].getInt("velocity"))
                val cross=events("pitch_loudness")
                assertTrue(cross[0].getInt("midi")>cross[1].getInt("midi"))
                assertTrue(cross[0].getInt("velocity")<cross[1].getInt("velocity"))
                val tasks=data.getJSONArray("tasks")
                val idx=(0 until tasks.length()).first{tasks.getJSONObject(it).getString("id")=="001.05-T01"}
                open(a,idx)
                for(label in listOf("1. Низкий и высокий звук","2. Одна нота: тихо и громко","3. Высокий тихий и низкий громкий"))
                    assertTrue(clickableLabel(a,label).isEnabled)
                assertTrue(clickableLabel(a,"Начать сравнения").performClick())
                assertTrue(labels(a).contains("Сравнение 1 из 3"))
                assertTrue(clickableLabel(a,"Первый").performClick())
                assertTrue(labels(a).contains("Сначала дослушай пример."))
                assertTrue(labels(a).contains("Сравнение 1 из 3"))
                assertFalse(labels(a).contains("Следующее сравнение"))
                val web=walk(root(a)).filterIsInstance<android.webkit.WebView>().toList()
                assertTrue(web.isNotEmpty())
                assertTrue(web.all{!it.isShown})
            }
            idle()
        }
    }
}
