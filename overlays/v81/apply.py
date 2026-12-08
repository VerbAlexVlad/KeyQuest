from pathlib import Path
import shutil
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
tests=root/"app/src/androidTest/java/ru/keyquest/app"
shutil.copyfile("overlays/v81/TimingPresentation.kt",app/"TimingPresentation.kt")
def patch(path,old,new):
    s=path.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(path),old[:150],s.count(old))
    path.write_text(s.replace(old,new),encoding="utf-8")
p=app/"MainActivity.kt"
patch(p,'    private fun noteTimelinePanel(parent:LinearLayout,expected:List<NoteTimeline.Event>,played:List<NoteTimeline.Event>){',
'''    private fun timingDiagnostics(parent:LinearLayout,r:TimingReport,caption:String,includeTimeline:Boolean=true){
        practiceMetricPanel(parent,r.score,TimingPresentation.metrics(r),caption)
        if(!includeTimeline)return
        val expected=TimingPresentation.expected(r)
        val played=TimingPresentation.played(r)
        noteInventoryPanel(parent,expected.map{it.note},played.map{it.note})
        if(expected.size+played.size<=1024){
            noteTimelinePanel(parent,expected,played,true)
        }else add(parent,text("Для подробной временной шкалы выбери короткий отрывок.",14,muted),8)
    }
    private fun noteTimelinePanel(parent:LinearLayout,expected:List<NoteTimeline.Event>,played:List<NoteTimeline.Event>,calibrated:Boolean=false){''')
patch(p,'Используется записанное время без дополнительной калибровки. Это не алгоритм зачёта.",12,muted)',
'''"+(if(calibrated)"Время уже скорректировано действующей калибровкой ввода." else "Используется записанное время без дополнительной калибровки.")+" Это не алгоритм зачёта.",12,muted)''')
patch(p,'add(c,text("${r.score} / 100",32,gold,true),0);add(c,text("Ноты: ${r.pitchPercent}% · ритм: ${r.rhythmPercent}% · удержание: ${r.durationPercent}%"))',
'''add(c,text("${r.score} / 100",32,gold,true),0);timingDiagnostics(c,r,"Темп: "+bpm+" BPM · "+if(source==Input.MIDI)"Casio MIDI" else "Экран");add(c,text("Ноты: ${r.pitchPercent}% · ритм: ${r.rhythmPercent}% · удержание: ${r.durationPercent}%"))''')
patch(p,'''practiceMetricPanel(c,r.evidence,emptyList(),
                PracticeReport.party(part!=Part.LEFT,part!=Part.RIGHT)+
                if(part==Part.BOTH)" · совместное исполнение" else " · отдельное упражнение")''',
'''timingDiagnostics(c,r.combined,PracticeReport.party(part!=Part.LEFT,part!=Part.RIGHT)+" · "+speed+" BPM")
            if(part==Part.BOTH){
                r.right?.let{timingDiagnostics(c,it,"Правая партия · группировка по регистру",false)}
                r.left?.let{timingDiagnostics(c,it,"Левая партия · группировка по регистру",false)}
            }
            add(c,text("Для зачёта обеих партий учитывается минимальный показатель: "+r.evidence+"%.",14,muted),6)''')
p=tests/"TimingPresentationInstrumentedTest.kt"
p.write_text("""package ru.keyquest.app

import ru.keyquest.core.Expected
import ru.keyquest.core.Played
import ru.keyquest.core.Timing
import androidx.test.ext.junit.runners.AndroidJUnit4
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith

@RunWith(AndroidJUnit4::class)
class TimingPresentationInstrumentedTest {
    @Test fun timingDiagnosticsUseAlreadyCalibratedEventsAndOfficialScores(){
        val expected=listOf(Expected(60,0,500,1),Expected(62,500,500,1))
        val played=listOf(Played(60,120,620,80),Played(74,620,1120,80),Played(67,2400,2600,80))
        val r=Timing.assess(expected,played,60,120)
        assertEquals(listOf(r.pitchPercent,r.rhythmPercent,r.durationPercent),TimingPresentation.metrics(r).map{it.score})
        assertEquals(expected.map{it.note},TimingPresentation.expected(r).map{it.note})
        val events=TimingPresentation.played(r).sortedBy{it.start}
        assertEquals(listOf(60,74,67),events.map{it.note})
        assertEquals(listOf(0L,500L,2280L),events.map{it.start})
        assertEquals(listOf(500L,1000L,2480L),events.map{it.end!!})
        assertEquals(played.size,events.size)
        val inventory=NoteInventory.compare(TimingPresentation.expected(r).map{it.note},events.map{it.note})
        assertEquals(1,inventory.matched)
        assertEquals(1,inventory.missingCount)
        assertEquals(2,inventory.extraCount)
    }
}
""",encoding="utf-8")
p=root/"app/build.gradle.kts"
patch(p,'versionName = "3.8.54-note-timeline"','versionName = "3.8.55-unified-practice"')
patch(p,"versionCode = 80","versionCode = 81")
print("3.8.55: official timing diagnostics for rhythm, reading and duets; calibrated note events and regression test.")
