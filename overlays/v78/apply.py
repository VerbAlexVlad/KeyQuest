from pathlib import Path
import shutil
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
tests=root/"app/src/androidTest/java/ru/keyquest/app"
shutil.copyfile("overlays/v78/NoteInventory.kt",app/"NoteInventory.kt")
def patch(path,old,new):
    s=path.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(path),old[:150],s.count(old))
    path.write_text(s.replace(old,new),encoding="utf-8")
p=app/"MainActivity.kt"
patch(p,'    private fun practiceMetricPanel(parent:LinearLayout,score:Int,metrics:List<PracticeReport.Metric>,caption:String){',
'''    private fun noteInventoryPanel(parent:LinearLayout,expected:List<Int>,played:List<Int>){
        val r=NoteInventory.compare(expected,played)
        val report=col().apply{
            tag="practice-note-inventory"
            background=CastleSkin.panel(panel,palette.outline,radius=dp(12).toFloat())
            setPadding(dp(12),dp(12),dp(12),dp(12))
        }
        add(report,text("Какие клавиши сыграны",19,gold,true),0)
        add(report,text("По заданию: "+r.expected+" · сыграно: "+r.played,15),6)
        add(report,text("Совпало по количеству и высоте: "+r.matched,15,green),5)
        fun differences(title:String,values:List<NoteInventory.Difference>,count:Int,color:Int){
            add(report,text(title+" · "+count,16,color,true),10)
            if(values.isEmpty())add(report,text("Нет",14,muted),3)
            for(d in values){
                val line=row().apply{gravity=Gravity.CENTER_VERTICAL}
                line.addView(text(d.label,15,white),LinearLayout.LayoutParams(0,-2,1f))
                line.addView(text("×"+d.count,15,color,true))
                add(report,line,4)
            }
        }
        differences("Не хватило нажатий",r.missing,r.missingCount,red)
        differences("Лишние нажатия",r.extra,r.extraCount,gold)
        if(r.missingCount==0&&r.extraCount==0){
            add(report,text("Набор и количество нот совпали.",15,green,true),8)
        }
        add(report,text("C4 — до первой октавы. Здесь сравнивается количество нажатий каждой клавиши, без учёта порядка, ритма и длительности. Эти показатели проверяются отдельно.",12,muted),10)
        add(parent,report,8)
    }
    private fun practiceMetricPanel(parent:LinearLayout,score:Int,metrics:List<PracticeReport.Metric>,caption:String){''')
patch(p,'''                "Общая оценка по действующему алгоритму · сыграно MIDI-нот: "+played.size)
            val advice=mutableListOf<String>()''',
'''                "Общая оценка по действующему алгоритму · сыграно MIDI-нот: "+played.size)
            noteInventoryPanel(c,ExpressionTraining.task(p).notes.map{it.note},played.map{it.note})
            val advice=mutableListOf<String>()''')
p=tests/"NoteInventoryInstrumentedTest.kt"
p.write_text("""package ru.keyquest.app

import androidx.test.ext.junit.runners.AndroidJUnit4
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith

@RunWith(AndroidJUnit4::class)
class NoteInventoryInstrumentedTest {
    @Test fun repeatedNotesAndOctavesAreCountedIndividually(){
        val r=NoteInventory.compare(listOf(60,60,62,64),listOf(60,62,72,72,64))
        assertEquals(4,r.expected)
        assertEquals(5,r.played)
        assertEquals(3,r.matched)
        assertEquals(listOf(NoteInventory.Difference(60,1)),r.missing)
        assertEquals(listOf(NoteInventory.Difference(72,2)),r.extra)
        assertEquals("До / C4 (MIDI 60)",r.missing.single().label)
        assertEquals("До / C5 (MIDI 72)",r.extra.single().label)
    }
    @Test fun countComparisonDoesNotPretendToAssessOrder(){
        val r=NoteInventory.compare(listOf(60,64,67,60),listOf(67,60,60,64))
        assertEquals(4,r.matched)
        assertTrue(r.missing.isEmpty())
        assertTrue(r.extra.isEmpty())
    }
    @Test fun emptyAndExcessOnlyAttemptsAreRepresented(){
        val silence=NoteInventory.compare(listOf(60,60,62),emptyList())
        assertEquals(0,silence.matched)
        assertEquals(3,silence.missingCount)
        assertEquals(0,silence.extraCount)
        val extra=NoteInventory.compare(emptyList(),listOf(61,61,72))
        assertEquals(3,extra.extraCount)
        assertEquals(0,extra.missingCount)
    }
    @Test fun comparisonConservesCountsAcrossManyInputs(){
        val random=kotlin.random.Random(78)
        repeat(200){
            val expected=List(random.nextInt(0,40)){random.nextInt(0,128)}
            val played=List(random.nextInt(0,40)){random.nextInt(0,128)}
            val r=NoteInventory.compare(expected,played)
            assertEquals(expected.size,r.matched+r.missingCount)
            assertEquals(played.size,r.matched+r.extraCount)
            assertTrue(r.missing.map{it.note}.intersect(r.extra.map{it.note}.toSet()).isEmpty())
        }
    }
}
""",encoding="utf-8")
p=root/"app/build.gradle.kts"
patch(p,'versionName = "3.8.51-practice-report"','versionName = "3.8.52-note-inventory"')
patch(p,"versionCode = 77","versionCode = 78")
print("3.8.52: pitch-count diagnostics, repetitions, octave labels and invariant tests; grading unchanged.")
