from pathlib import Path
import shutil
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
tests=root/"app/src/androidTest/java/ru/keyquest/app"
for name in ("NoteTimeline.kt","NoteTimelineView.kt"):
    shutil.copyfile("overlays/v80/"+name,app/name)
def patch(path,old,new):
    s=path.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(path),old[:150],s.count(old))
    path.write_text(s.replace(old,new),encoding="utf-8")
p=app/"MainActivity.kt"
patch(p,'    private fun noteInventoryPanel(parent:LinearLayout,expected:List<Int>,played:List<Int>){',
'''    private fun noteTimelinePanel(parent:LinearLayout,expected:List<NoteTimeline.Event>,played:List<NoteTimeline.Event>){
        val entries=NoteTimeline.compare(expected,played)
        val report=col().apply{
            tag="note-timeline-panel"
            background=CastleSkin.panel(panel,palette.outline,radius=dp(12).toFloat())
            setPadding(dp(12),dp(12),dp(12),dp(12))
        }
        add(report,text("Время нажатия и удержания",19,gold,true),0)
        add(report,text("Верхняя полоска — задание, нижняя — сыгранная нота.",14,muted),6)
        add(report,text("Серый: образец · зелёный: совпадение · жёлтый: время · красный: нет пары в исполнении · оранжевый: лишнее событие.",13,muted),5)
        if(entries.isNotEmpty()){
            add(report,NoteTimelineView(this,entries),8,24+minOf(entries.size,24)*32)
        }
        fun delta(value:Long,early:String,late:String):String =
            if(value<0)early+" "+(-value)+" мс" else if(value>0)late+" "+value+" мс" else "точно"
        for(e in entries.take(24)){
            val status=when(e.state){
                "missing"->"Нет соответствующего нажатия"
                "extra"->"Нет соответствующей ноты задания"
                else->"Начало: "+delta(e.onset!!,"раньше","позже")+" · удержание: "+(e.hold?.let{delta(it,"короче","дольше")} ?: "нет данных об отпускании")
            }
            add(report,text(NoteInventory.name(e.note),14,if(e.state=="ok")green else if(e.state=="missing")red else gold,true),7)
            add(report,text(status,13),3)
        }
        if(entries.size>24)add(report,text("Показаны первые 24 из "+entries.size+" событий сравнения.",12,muted),6)
        add(report,text("Диагностика сопоставляет одинаковые высоты в пределах 500 мс. Зелёный: начало в пределах ±80 мс, удержание в пределах ±100 мс или 20% длительности (большая граница). Используется записанное время без дополнительной калибровки. Это не алгоритм зачёта.",12,muted),10)
        add(parent,report,8)
    }
    private fun noteInventoryPanel(parent:LinearLayout,expected:List<Int>,played:List<Int>){''')
patch(p,'''            noteInventoryPanel(c,ExpressionTraining.task(p).notes.map{it.note},played.map{it.note})''',
'''            val expectedNotes=ExpressionTraining.task(p).notes
            noteInventoryPanel(c,expectedNotes.map{it.note},played.map{it.note})
            noteTimelinePanel(c,expectedNotes.map{NoteTimeline.Event(it.note,it.startMs.toLong(),(it.startMs+it.durationMs).toLong())},
                played.map{NoteTimeline.Event(it.note,it.startMs.toLong(),it.endMs?.toLong())})''')
p=tests/"NoteTimelineInstrumentedTest.kt"
p.write_text("""package ru.keyquest.app

import androidx.test.ext.junit.runners.AndroidJUnit4
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith

@RunWith(AndroidJUnit4::class)
class NoteTimelineInstrumentedTest {
    private fun event(note:Int,start:Long,end:Long?)=NoteTimeline.Event(note,start,end)
    @Test fun timingAndWrongOctaveRemainSeparate(){
        val e=listOf(event(60,0,500),event(62,500,1000),event(64,1000,1500))
        val p=listOf(event(60,20,520),event(62,630,900),event(76,1000,1500))
        val rows=NoteTimeline.compare(e,p)
        assertEquals(listOf("ok","timing","missing","extra"),rows.map{it.state})
        assertEquals(130L,rows[1].onset!!)
        assertEquals(-230L,rows[1].hold!!)
    }
    @Test fun repeatedPitchPrefersMoreMatchesBeforeDistance(){
        val e=listOf(event(60,0,300),event(60,400,700))
        val p=listOf(event(60,300,600),event(60,800,1100))
        val rows=NoteTimeline.compare(e,p)
        assertEquals(2,rows.size)
        assertTrue(rows.all{it.expected!=null&&it.played!=null})
    }
    @Test fun missingReleaseAndUnmatchedLateEventAreExplicit(){
        val e=listOf(event(60,0,500))
        val p=listOf(event(60,0,null))
        val r=NoteTimeline.compare(e,p).single()
        assertNull(r.hold)
        assertEquals("timing",r.state)
        assertEquals(listOf("missing","extra"),NoteTimeline.compare(e,listOf(event(60,700,1200))).map{it.state})
    }
    @Test fun allEventsAreUsedExactlyOnce(){
        val rand=kotlin.random.Random(80)
        repeat(100){
            val e=List(12){event(rand.nextInt(60,65),it*200L,it*200L+150)}
            val p=List(15){event(rand.nextInt(60,65),it*180L,it*180L+140)}
            val rows=NoteTimeline.compare(e,p)
            assertEquals(e.size,rows.count{it.expected!=null})
            assertEquals(p.size,rows.count{it.played!=null})
            assertTrue(rows.filter{it.onset!=null}.all{kotlin.math.abs(it.onset!!)<=NoteTimeline.MATCH_MS})
        }
    }
}
""",encoding="utf-8")
p=root/"app/build.gradle.kts"
patch(p,'versionName = "3.8.53-practice-history"','versionName = "3.8.54-note-timeline"')
patch(p,"versionCode = 79","versionCode = 80")
print("3.8.54: timing diagnostic alignment and timeline rendering; no grading changes.")
