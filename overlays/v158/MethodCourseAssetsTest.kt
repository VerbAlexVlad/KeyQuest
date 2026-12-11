package ru.keyquest.app

import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith
import org.json.JSONObject

@RunWith(AndroidJUnit4::class)
class MethodCourseAssetsTest {
    @Test fun allAssetsAndRoutesAreCoherent(){
        val assets=InstrumentationRegistry.getInstrumentation().targetContext.assets
        fun read(id:String)=assets.open("methodcourse/"+id+".json").bufferedReader(Charsets.UTF_8).use{JSONObject(it.readText())}
        val idx=read("index")
        val blocks=idx.getJSONArray("blocks")
        val ids=mutableSetOf<String>();val screens=mutableSetOf<String>();val tasks=mutableSetOf<String>()
        var ready=0;var drills=0;var texts=0;var links=0
        for(b in 0 until blocks.length()){
            val ls=blocks.getJSONObject(b).getJSONArray("lessons")
            for(l in 0 until ls.length()){
                val id=ls.getJSONObject(l).getString("id")
                assertTrue(ids.add(id))
                val ss=read(id).getJSONArray("screens")
                for(i in 0 until ss.length()){
                    val s=ss.getJSONObject(i);assertTrue(screens.add(s.getString("id")))
                    val value=s.getString("text")
                    if(value.isNotBlank())texts++
                    val spans=s.getJSONArray("links");var end=0
                    for(j in 0 until spans.length()){
                        val sp=spans.getJSONObject(j)
                        assertTrue(sp.getInt("start")>=end)
                        end=sp.getInt("end")
                        assertTrue(end>sp.getInt("start")&&end<=value.length)
                        assertTrue(sp.getString("definition").isNotBlank())
                        links++
                    }
                    val ts=s.getJSONArray("tasks")
                    for(j in 0 until ts.length()){
                        val t=ts.getJSONObject(j);assertTrue(tasks.add(t.getString("id")))
                        if(t.getBoolean("ready")){assertTrue(id=="002");ready++}
                        else if(t.optString("adapter")=="pitch_drill"){
                            val p=t.getJSONObject("payload")
                            assertFalse(t.getString("mode").contains("control"))
                            assertTrue(p.getString("policy") in setOf("exact","pitch_class","octave_shift"))
                            assertTrue(p.getJSONArray("patterns").length()>0)
                            drills++
                        }else assertFalse(t.has("payload"))
                    }
                }
            }
        }
        assertEquals(153,ids.size);assertEquals(660,screens.size);assertEquals(1238,tasks.size)
        assertEquals(531,texts);assertEquals(12,ready);assertEquals(84,drills)
        assertEquals(idx.getInt("glossaryLinks"),links);assertTrue(links>0)
        assertEquals(303,read("glossary").getJSONArray("terms").length())
    }
}
