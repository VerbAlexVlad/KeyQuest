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
        var ready=0;var drills=0;var timed=0;var chords=0;var texts=0;var links=0
        var bulkAdded=0;var connected=0;var previews=0;var workshops=0;var sourceReviewed=0;var criteria=0;var recall=0;var supplements=0;var reserveSets=0;var reserveCards=0;var theorySets=0;var theoryCards=0
        val earCounts=mutableMapOf<String,Int>()
        for(b in 0 until blocks.length()){
            val ls=blocks.getJSONObject(b).getJSONArray("lessons")
            for(l in 0 until ls.length()){
                val entry=ls.getJSONObject(l)
                val id=entry.getString("id")
                val scored=entry.getJSONArray("scoredTrainingIds")
                val expectedScored=(0 until scored.length()).map{scored.getString(it)}
                assertEquals(expectedScored.size,expectedScored.toSet().size)
                val actualScored=mutableListOf<String>()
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
                        try {
                        if(id=="001"||t.getBoolean("ready")||t.has("adapter")||t.has("controlPreview")||t.has("workshop"))connected++
                        if(t.has("sourceReview")){
                            sourceReviewed++;val review=t.getJSONObject("sourceReview")
                            if(review.getString("criterion").isNotBlank())criteria++
                            assertTrue(t.has("adapter"));assertFalse(t.has("controlPreview"));assertFalse(t.has("workshop"))
                        }
                        if(t.optBoolean("recallPractice")){recall++;assertEquals("pitch_drill",t.getString("adapter"))}
                        if(t.has("supplement")){
                            supplements++;assertEquals("timed_drill",t.getString("adapter"))
                            val w=t.getJSONObject("supplement");assertEquals("score",w.getString("kind"));assertFalse(w.optBoolean("control"))
                            val aa=t.getJSONObject("payload").getJSONArray("frames");val bb=w.getJSONArray("frames")
                            assertEquals(aa.length(),bb.length())
                            for(k in 0 until aa.length()){
                                val x=aa.getJSONObject(k);val y=bb.getJSONObject(k)
                                assertEquals(x.getString("ref"),y.getString("ref"));assertEquals(x.getInt("totalTicks"),y.getInt("totalTicks"));assertEquals(x.getInt("pulseTicks"),y.getInt("pulseTicks"));assertTrue(y.getJSONArray("staves").length()>0)
                                fun sig(frame:org.json.JSONObject):List<String>{
                                    val ns=frame.getJSONArray("notes")
                                    return (0 until ns.length()).map{j->val n=ns.getJSONObject(j);listOf(n.getInt("pitch"),n.getInt("at"),n.getInt("duration")).joinToString(":")}.sorted()
                                }
                                assertEquals(sig(x),sig(y))
                            }
                        }
                        if(t.has("workshop")){
                            workshops++;assertFalse(t.getBoolean("ready"));assertFalse(t.has("adapter"));assertFalse(t.has("controlPreview"));assertFalse(t.getString("id") in expectedScored)
                            val w=t.getJSONObject("workshop");assertTrue(w.getString("scope").isNotBlank())
                            if(w.has("quizReserves")){
                                assertTrue(w.getBoolean("control"));assertEquals("quiz",w.getString("kind"))
                                val base=w.getJSONArray("items");val sets=w.getJSONArray("quizReserves")
                                assertEquals(1,sets.length())
                                val variant=sets.getJSONObject(0);val items=variant.getJSONArray("items")
                                assertEquals(base.length(),items.length());assertEquals(w.getInt("minimum"),variant.getInt("minimum"))
                                val prompts=(0 until base.length()).map{base.getJSONObject(it).getString("prompt")}.toMutableSet()
                                for(j in 0 until items.length()){
                                    val q=items.getJSONObject(j);assertTrue(prompts.add(q.getString("prompt")))
                                    val opts=q.getJSONArray("choices")
                                    assertTrue(q.getInt("correct") in 0 until opts.length());assertEquals(opts.length(),(0 until opts.length()).map{opts.getString(it)}.toSet().size)
                                }
                                theorySets++;theoryCards+=items.length()
                            }
                            when(w.getString("kind")){
                                "score"->{
                                    val fs=w.getJSONArray("frames");assertTrue(fs.length()>0)
                                    for(k in 0 until fs.length()){
                                        val f=fs.getJSONObject(k);assertTrue(f.getJSONArray("staves").length()>0)
                                        val total=f.getInt("totalTicks");assertTrue(total>0)
                                        val ns=f.getJSONArray("notes");if(!w.optBoolean("demoOnly")&&!f.optBoolean("silentPractice"))assertTrue(ns.length()>0)
                                        if(f.optBoolean("silentPractice"))assertEquals(0,ns.length())
                                        if(f.has("minAttackRatio"))assertTrue(f.getDouble("minAttackRatio") in 0.0..1.0)
                                        if(f.has("background")){val bg=f.getJSONArray("background");for(z in 0 until bg.length()){val n=bg.getJSONObject(z);assertTrue(n.getInt("pitch") in 0..127);assertTrue(n.getInt("at")>=0&&n.getInt("duration")>0&&n.getInt("at")+n.getInt("duration")<=total)}}
                                    }
                                }
                                "cards"->{val cs=w.getJSONArray("cards");assertTrue(w.getInt("minimum") in 1..cs.length());for(k in 0 until cs.length())assertTrue(cs.getJSONObject(k).getJSONArray("notes").length()>0)}
                                "quiz"->{val qs=w.getJSONArray("items");assertTrue(w.getInt("minimum") in 1..qs.length());for(k in 0 until qs.length()){val q=qs.getJSONObject(k);assertTrue(q.getInt("correct") in 0 until q.getJSONArray("choices").length())}}
                                "aural"->{val cs=w.getJSONArray("cards");assertTrue(w.getInt("minimum") in 1..cs.length());for(k in 0 until cs.length()){val card=cs.getJSONObject(k);assertTrue(card.getJSONArray("events").length()>0);if(card.has("notes"))assertTrue(card.getJSONArray("notes").length()>0)else assertTrue(card.getInt("correct") in 0 until card.getJSONArray("choices").length())}}
                                "project"->{val vs=w.getJSONArray("versions");assertTrue(vs.length()>0);for(k in 0 until vs.length()){val v=vs.getJSONObject(k);assertTrue(v.getString("scoreVersion").isNotBlank());assertTrue(v.getJSONObject("frame").getJSONArray("notes").length()>0)}}
                                "builder"->{val fs=w.getJSONArray("frames");assertTrue(fs.length()>0);for(k in 0 until fs.length()){val f=fs.getJSONObject(k);assertTrue(f.getJSONArray("options").length()>0);assertTrue(f.has("target")||f.has("total"))}}
                                "checklist"->assertTrue(w.getJSONArray("items").length()>0)
                                "diagnostic"->assertTrue(w.getJSONArray("notes").length()>0)
                                "form"->assertTrue(w.getJSONArray("bars").length()>0)
                                "listen"->{val ts=w.getJSONArray("tracks");assertTrue(ts.length()>0);for(k in 0 until ts.length())assertTrue(ts.getJSONObject(k).getJSONArray("events").length()>0);assertTrue(w.has("questions"))}
                                "reading"->{val fs=w.getJSONArray("frames");assertTrue(fs.length()>0);for(k in 0 until fs.length()){val f=fs.getJSONObject(k);assertTrue(f.getJSONArray("staves").length()>0);assertTrue(f.getJSONArray("questions").length()>0)}}
                                "pulseTap"->{assertTrue(w.getInt("bpm") in 30..100);assertTrue(w.getInt("count") in 4..32)}
                                "rhythmDictation"->{val fs=w.getJSONArray("frames");assertTrue(fs.length()>0);for(k in 0 until fs.length()){
                                    val f=fs.getJSONObject(k);val cells=f.getJSONArray("cells")
                                    val expected=(0 until cells.length()).map{val e=cells.getJSONObject(it);ru.keyquest.core.MethodEar.Cell(if(e.isNull("pitch"))null else e.getInt("pitch"),e.getInt("ticks"),e.optBoolean("tie"))}
                                    if(w.optBoolean("construction")){assertEquals(3840,f.getInt("total"));assertEquals(1920,f.getInt("bar"))}
                                    else{assertNotNull(ru.keyquest.core.MethodEar.sounds(expected,f.getInt("total"),f.getInt("bar"),false));assertTrue(f.getJSONArray("events").length()>0);assertTrue(f.getInt("maxPlays")>0)}
                                }}
                                "freeMidi"->{val fs=w.getJSONArray("frames");assertTrue(fs.length()>0);for(k in 0 until fs.length()){val f=fs.getJSONObject(k);assertTrue(f.getInt("beats") in 4..32);assertTrue(f.getInt("bpm") in 30..100);assertTrue(f.getInt("minAttacks")>0);assertTrue(f.getInt("minDistinct")>0)}}
                                "summary"->assertTrue(w.getJSONArray("entries").length()>0)
                                "studio"->{
                                    assertTrue(w.getString("phase") in setOf("record","motif","chordMaps","quantize","projectChoice","projectEditor","projectExpression","projectRehearsal","projectRecord","projectControl","projectPortfolio","workMap","diagnosticMenu"))
                                    if(w.getString("phase")=="record"){assertTrue(w.getInt("takes") in 1..2);assertEquals(4,w.getInt("bars"))}
                                    if(w.getString("phase")=="workMap")assertTrue(w.getJSONArray("versions").length()>0)
                                    if(w.getString("phase")=="diagnosticMenu")assertEquals(4,w.getJSONArray("entries").length())
                                }
                                else->fail("Unknown workshop")
                            }
                        }
                        if(t.has("controlPreview")){
                            previews++;assertFalse(t.getBoolean("ready"));assertFalse(t.has("adapter"));assertTrue(t.getString("mode").contains("control"));assertFalse(t.getString("id") in expectedScored)
                            val p=t.getJSONObject("controlPreview");assertTrue(p.getString("kind") in setOf("quiz","midi","timed","ear_choice","ear_midi","ear_dictation"));assertTrue(p.getJSONArray("variants").length() in (if(p.getString("kind") in setOf("ear_choice","ear_midi"))1..3 else if(p.getString("kind").startsWith("ear_"))1..1 else 2..4))
                            if(p.getString("kind").startsWith("ear_")){
                                val variants=p.getJSONArray("variants")
                                val variantIds=mutableSetOf<String>()
                                val fixed=variants.getJSONObject(variants.length()-1)
                                for(jj in 0 until variants.length()){
                                    val v=variants.getJSONObject(jj);val cards=v.getJSONArray("cards")
                                    assertTrue(variantIds.add(v.getString("id")))
                                    assertTrue(v.getInt("minimum") in 1..cards.length());assertEquals(2,v.getInt("maxPlays"))
                                    if(v.optBoolean("newStimulusCandidate")){
                                        reserveSets++;reserveCards+=cards.length()
                                        assertTrue(p.getString("kind") in setOf("ear_choice","ear_midi"));assertEquals(fixed.getInt("minimum"),v.getInt("minimum"))
                                        assertEquals(fixed.getInt("minByClass"),v.getInt("minByClass"))
                                        assertEquals(fixed.getJSONArray("cards").length(),cards.length())
                                    }
                                    for(k in 0 until cards.length()){val card=cards.getJSONObject(k);assertTrue(card.getJSONArray("events").length()>0)
                                        if(p.getString("kind")=="ear_choice")assertTrue(card.getInt("correct") in 0 until card.getJSONArray("choices").length())
                                        else if(p.getString("kind")=="ear_midi")assertTrue(card.getJSONArray("notes").length()>0)
                                        else {assertTrue(card.getJSONArray("cells").length()>0);assertTrue(card.getInt("maxPlays") in 2..3);assertTrue(card.getInt("total")%card.getInt("bar")==0)}
                                        if(v.optBoolean("newStimulusCandidate")){
                                            val original=fixed.getJSONArray("cards").getJSONObject(k)
                                            if(p.getString("kind")=="ear_choice"){
                                                assertEquals(original.getInt("correct"),card.getInt("correct"))
                                                assertEquals(original.getJSONArray("choices").toString(),card.getJSONArray("choices").toString())
                                            }else{
                                                val ev=card.getJSONArray("events")
                                                val pitches=(0 until ev.length()).map{ev.getJSONObject(it).getInt("midi")}
                                                val answer=card.getJSONArray("notes")
                                                val expected=if(card.optBoolean("firstNoteGiven"))pitches else listOf(pitches.minOrNull()!!)
                                                assertEquals(expected,(0 until answer.length()).map{answer.getInt(it)})
                                                assertEquals(original.optBoolean("firstNoteGiven"),card.optBoolean("firstNoteGiven"))
                                            }
                                            assertEquals(original.getJSONArray("events").length(),card.getJSONArray("events").length())
                                            for(ev in 0 until card.getJSONArray("events").length()){
                                                val before=original.getJSONArray("events").getJSONObject(ev);val after=card.getJSONArray("events").getJSONObject(ev)
                                                assertTrue(after.getInt("midi") in 36..96)
                                                assertEquals(before.getLong("atMs"),after.getLong("atMs"))
                                                assertEquals(before.getLong("durationMs"),after.getLong("durationMs"))
                                            }
                                        }
                                    }
                                }
                            }
                            if(p.getString("kind")=="timed")for(k in 0 until p.getJSONArray("variants").length()){
                                val v=p.getJSONArray("variants").getJSONObject(k);val ns=v.getJSONArray("notes");assertTrue(ns.length() in 3..6);assertTrue(v.getInt("minAttacks") in 1..ns.length());assertTrue(v.getInt("totalTicks") in setOf(1920,3840))
                            }
                        }
                        if(t.has("bulkScope")){
                            bulkAdded++
                            assertTrue(t.getString("bulkScope").isNotBlank())
                            if(t.getString("mode").contains("control")){
                                assertEquals("Only local composition controls can use a bulk adapter: "+t.getString("id"),"creative_control",t.getString("mode"))
                                assertEquals("creative_editor",t.optString("adapter"))
                                assertTrue(t.getString("id") in setOf("101.4-T02","102.4-T01","103A.4-T01","104.4-T01","105B.4-T02","107.4-T02","108A.4-T02","108B.3-T01","108B.4-T01","110.3-T01"))
                                assertFalse(t.getString("id") in expectedScored)
                                assertFalse(t.getBoolean("ready"))
                            }
                            assertTrue(t.optString("adapter") in setOf("pitch_drill","timed_drill","chord_drill","theory_drill","echo_drill","audio_example","staff_drill","rhythm_builder","manual_review","creative_editor","creative_play","creative_record","creative_compare","creative_quantize","creative_portfolio"))
                            assertFalse(id=="001")
                        }
                        if((t.getBoolean("ready")&&t.getString("id") !in setOf("002.01-T01","002.02-T01"))||t.optString("adapter") in setOf("pitch_drill","timed_drill","chord_drill","theory_drill","ear_drill","echo_drill","dictation_drill","velocity_drill","articulation_drill","pedal_drill","staff_drill","rhythm_builder"))actualScored.add(t.getString("id"))
                        if(t.getBoolean("ready")){assertTrue(id=="002");ready++}
                        else if(t.optString("adapter")=="pitch_drill"){
                            val p=t.getJSONObject("payload")
                            assertFalse(t.getString("mode").contains("control"))
                            assertTrue(p.getString("policy") in setOf("exact","pitch_class","octave_shift"))
                            assertTrue(p.getJSONArray("patterns").length()>0)
                            drills++
                        }else if(t.optString("adapter")=="timed_drill"){
                            val p=t.getJSONObject("payload");val frames=p.getJSONArray("frames")
                            assertFalse(t.getString("mode").contains("control"))
                            assertTrue(frames.length()>0)
                            for(k in 0 until frames.length()){
                                val f=frames.getJSONObject(k);val total=f.getInt("totalTicks");val notes=f.getJSONArray("notes")
                                assertTrue(total>0&&notes.length()>0)
                                assertTrue(f.getInt("pulseTicks") in setOf(480,720))
                                for(q in 0 until notes.length()){
                                    val n=notes.getJSONObject(q)
                                    assertTrue(n.getInt("pitch") in 36..96&&n.getInt("at")>=0&&n.getInt("duration")>0&&n.getInt("at")+n.getInt("duration")<=total)
                                }
                            };timed++
                        }else if(t.optString("adapter")=="chord_drill"){
                            assertFalse(t.getString("mode").contains("control"))
                            assertTrue(t.getJSONObject("payload").getJSONArray("sets").length()>0);chords++
                        }else if(t.optString("adapter") in setOf("theory_drill","ear_drill","echo_drill","dictation_drill","audio_example")){
                            val type=t.getString("adapter");val p=t.getJSONObject("payload")
                            assertFalse(t.getString("mode").contains("control"))
                            when(type){
                                "theory_drill","ear_drill"->{val items=p.getJSONArray("items");assertTrue(items.length()>0)
                                    for(k in 0 until items.length()){val q=items.getJSONObject(k);assertTrue(q.getInt("correct") in 0 until q.getJSONArray("choices").length())
                                        if(type=="ear_drill")assertTrue(q.getJSONArray("events").length()>0)
                                    }}
                                "echo_drill"->assertTrue(p.getJSONArray("patterns").length()>0)
                                "dictation_drill","audio_example"->assertTrue(p.getJSONArray("frames").length()>0)
                            }
                            earCounts[type]=(earCounts[type]?:0)+1
                        }else if(t.optString("adapter") in setOf("creative_editor","creative_play","creative_record","creative_compare","creative_quantize","creative_portfolio")){
                            val type=t.getString("adapter");val payload=t.getJSONObject("payload")
                            assertFalse(t.getString("id") in expectedScored)
                            if(type=="creative_editor"){
                                assertTrue(payload.getInt("bars") in 1..12)
                                assertTrue(payload.getJSONArray("notes").length()>0)
                                assertTrue(payload.getJSONArray("durations").length()>0)
                            }
                            if(type=="creative_play")assertTrue(payload.getString("source").isNotBlank())
                            earCounts[type]=(earCounts[type]?:0)+1
                        }else if(t.optString("adapter") in setOf("staff_drill","rhythm_builder","manual_review")){
                            val type=t.getString("adapter");val payload=t.getJSONObject("payload")
                            if(type=="manual_review"){
                                assertTrue(payload.getJSONArray("items").length()>0)
                                assertFalse(t.getString("id") in expectedScored)
                            }else if(type=="staff_drill"){
                                val positions=payload.getJSONArray("positions")
                                assertTrue(positions.length()>0)
                                assertTrue(payload.getString("clef") in setOf("none","treble","bass"))
                                for(z in 0 until positions.length())assertTrue(positions.getInt(z) in -6..14)
                                if(payload.getString("kind")!="location")assertEquals(positions.length(),payload.getJSONArray("notes").length())
                            }else{
                                assertTrue(payload.getJSONArray("required").length()>0)
                                assertTrue(payload.getJSONArray("extra").length()>0)
                            }
                            earCounts[type]=(earCounts[type]?:0)+1
                        }else if(t.optString("adapter")=="pedal_drill"){
                            val payload=t.getJSONObject("payload")
                            assertEquals("pedal_practice",t.getString("mode"))
                            val frames=payload.getJSONArray("frames")
                            assertTrue(frames.length()>0)
                            for(f in 0 until frames.length()){
                                val frame=frames.getJSONObject(f)
                                val changes=frame.getJSONArray("pedal")
                                assertEquals(0,changes.length()%2)
                                for(j in 0 until changes.length()){
                                    assertEquals(j%2==0,changes.getJSONObject(j).getBoolean("down"))
                                    assertTrue(changes.getJSONObject(j).getInt("tick") in 0..frame.getInt("totalTicks"))
                                }
                            }
                            earCounts["pedal_drill"]=(earCounts["pedal_drill"]?:0)+1
                        }else if(t.optString("adapter")=="articulation_drill"){
                            val payload=t.getJSONObject("payload")
                            assertEquals("articulation_practice",t.getString("mode"))
                            assertTrue(payload.getString("kind") in setOf("legato","staccato"))
                            assertTrue(payload.getInt("required") in 1..payload.getJSONArray("indices").length())
                            assertTrue(payload.getJSONArray("frames").length()>0)
                            earCounts["articulation_drill"]=(earCounts["articulation_drill"]?:0)+1
                        }else if(t.optString("adapter") in setOf("velocity_drill","velocity_calibration")){
                            val type=t.getString("adapter")
                            val payload=t.getJSONObject("payload")
                            assertFalse(t.getString("mode").contains("control"))
                            if(type=="velocity_drill"){
                                val patterns=payload.getJSONArray("patterns")
                                assertTrue(patterns.length()>0)
                                assertEquals(patterns.length(),payload.getJSONArray("labels").length())
                            }else assertEquals("calibration",payload.getString("kind"))
                            earCounts[type]=(earCounts[type]?:0)+1
                        }else assertFalse(t.has("payload"))
                        } catch(e: AssertionError) {
                            throw AssertionError("Task "+t.getString("id")+" · "+t.getString("mode")+" · "+t.optString("adapter")+" · "+e.message,e)
                        }
                    }
                }
                assertEquals(expectedScored,actualScored)
            }
        }
        val guardians=idx.getJSONArray("guardians")
        assertEquals(13,guardians.length())
        val guardianIds=mutableSetOf<String>()
        for(i in 0 until guardians.length()){
            val g=guardians.getJSONObject(i)
            val block=blocks.getJSONObject(i)
            val lessons=block.getJSONArray("lessons")
            assertEquals(block.getString("title"),g.getString("block"))
            assertEquals(lessons.getJSONObject(lessons.length()-1).getString("id"),g.getString("id"))
            assertTrue(guardianIds.add(g.getString("id")))
            assertTrue(lessons.getJSONObject(lessons.length()-1).getBoolean("guardian"))
            val lessonIds=(0 until lessons.length()).map{lessons.getJSONObject(it).getString("id")}.toSet()
            val gt=g.getJSONArray("tasks")
            val kinds=mutableSetOf<String>()
            for(j in 0 until gt.length()){
                val item=gt.getJSONObject(j)
                assertTrue(item.getString("lesson") in lessonIds)
                assertTrue(item.getString("kind") in setOf("midi","ear","theory"))
                assertTrue(kinds.add(item.getString("kind")))
                val actual=read(item.getString("lesson")).getJSONArray("screens").getJSONObject(item.getInt("screen")).getJSONArray("tasks").getJSONObject(item.getInt("task"))
                assertEquals(actual.getString("id"),item.getString("id"))
                assertTrue(actual.getBoolean("ready")||actual.optString("adapter") in setOf("pitch_drill","timed_drill","chord_drill","echo_drill","ear_drill","dictation_drill","theory_drill","velocity_drill","articulation_drill","pedal_drill","staff_drill","rhythm_builder"))
            }
        }
        assertEquals(153,ids.size);assertEquals(660,screens.size);assertEquals(1238,tasks.size)
        assertEquals(531,texts);assertEquals(12,ready);assertEquals(idx.getInt("pitchDrills"),drills);assertTrue(drills>=88)
        val quality=idx.getJSONObject("qualityPass")
        assertEquals(439,sourceReviewed);assertEquals(sourceReviewed,quality.getInt("partialRoutes"))
        assertEquals(criteria,quality.getInt("sourceCriteria"))
        assertEquals(110,recall);assertEquals(recall,quality.getInt("pitchRecall"))
        assertEquals(supplements,quality.getInt("notationSupplement"))
        assertEquals(236,quality.getInt("workshopFirstAttempt"));assertEquals(36,quality.getInt("previewAttemptIntegrity"));assertEquals(0,quality.getInt("formalCredit"));assertEquals(22,theorySets);assertEquals(88,theoryCards);assertEquals(theorySets,quality.getInt("theoryReserveSets"));assertEquals(theoryCards,quality.getInt("theoryReserveCards"));assertEquals(18,reserveSets);assertEquals(110,reserveCards);assertEquals(reserveSets,quality.getInt("newEarReserveSets"));assertEquals(reserveCards,quality.getInt("newEarReserveCards"))
        val coverage=idx.getJSONObject("coverage")
        assertEquals(1238,coverage.getInt("total"))
        assertEquals(connected,coverage.getInt("connected"))
        assertEquals(1238-connected,coverage.getInt("pending"))
        assertEquals(bulkAdded,coverage.getInt("bulkAdded"))
        assertTrue(coverage.getInt("studyAdded")>=36)
        assertTrue(coverage.getInt("manualSupport")>=30)
        assertEquals(133,coverage.getInt("previousBulkAdded"))
        assertEquals(32,coverage.getInt("creativeAdded"))
        assertEquals(1238,connected)
        assertEquals(0,coverage.getInt("pending"))
        assertEquals(14,coverage.getJSONObject("workshopByKind").getInt("studio"))
        assertEquals(36,previews);assertEquals(previews,coverage.getInt("controlPreview"))
        assertEquals(590+coverage.getInt("creativeAdded")+workshops,connected);assertEquals(workshops,coverage.getInt("workshopAdded"));assertTrue(workshops>=50)
        assertEquals(367+bulkAdded+previews+workshops,connected)
        val counts=coverage.getJSONObject("byStatus")
        assertEquals(1238,counts.keys().asSequence().sumOf{counts.getInt(it)})
        assertTrue("Ensemble training exists",read("024").getJSONArray("screens").toString().contains("ensembleExample"))
        assertTrue("Expression training exists",read("063").getJSONArray("screens").toString().contains("pitch_drill"))
        assertTrue("Concert timing training exists",read("112").getJSONArray("screens").toString().contains("timed_drill"))
        for(i in 0 until guardians.length())assertTrue("Every guardian now has practice: "+guardians.getJSONObject(i).getString("id"),guardians.getJSONObject(i).getJSONArray("tasks").length()>0)
        assertEquals(idx.getInt("timedDrills"),timed);assertTrue(timed>0)
        assertEquals(idx.getInt("chordDrills"),chords);assertTrue(chords>0)
        for(k in listOf("theory_drill","ear_drill","echo_drill","dictation_drill","audio_example","velocity_drill","velocity_calibration","articulation_drill","pedal_drill","staff_drill","rhythm_builder","manual_review","creative_editor","creative_play","creative_record","creative_compare","creative_quantize","creative_portfolio")){if(k!="creative_portfolio")assertTrue((earCounts[k]?:0)>0);assertEquals(idx.optInt(k,0),earCounts[k]?:0)}
        assertEquals(idx.getInt("glossaryLinks"),links);assertTrue(links>0)
        assertEquals(303,read("glossary").getJSONArray("terms").length())
    }
}
