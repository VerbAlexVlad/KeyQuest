from pathlib import Path
import shutil
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
tests=root/"app/src/androidTest/java/ru/keyquest/app"
shutil.copyfile("overlays/v82/BossPresentation.kt",app/"BossPresentation.kt")
def patch(path,old,new):
    s=path.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(path),old[:150],s.count(old))
    path.write_text(s.replace(old,new),encoding="utf-8")
p=app/"MainActivity.kt"
# One canonical timing report, retaining bar-specific original detail.
patch(p,'''add(c,text("${r.score} / 100",32,gold,true),0);timingDiagnostics(c,r,"Темп: "+bpm+" BPM · "+if(source==Input.MIDI)"Casio MIDI" else "Экран");add(c,text("Ноты: ${r.pitchPercent}% · ритм: ${r.rhythmPercent}% · удержание: ${r.durationPercent}%"))''',
'''timingDiagnostics(c,r,"Темп: "+bpm+" BPM · "+if(source==Input.MIDI)"Casio MIDI" else "Экран")''')
# Keep all detailed results optional and transient; never store raw MIDI in boss history.
patch(p,'''private fun battleFinish(b:Challenge,theory:Int,midiCorrect:Int,performance:Int?=null,finalScores:List<Int> = emptyList()){''',
'''private fun battleFinish(b:Challenge,theory:Int,midiCorrect:Int,performance:Int?=null,finalScores:List<Int> = emptyList(),details:((LinearLayout)->Unit)?=null){''')
patch(p,'''add(c,text(battleSummary(r),19,if(r.won)green else red,true));''',
'''add(c,text(battleSummary(r),19,if(r.won)green else red,true));bossPhasePanel(c,r);details?.invoke(c);''')
patch(p,'''    private fun battleFinish(b:Challenge''',
'''    private fun bossPhasePanel(parent:LinearLayout,r:BattleResult){
        val phases=BossPresentation.phases(r)
        if(phases.isEmpty())return
        val report=col().apply{
            tag="boss-phase-panel"
            background=CastleSkin.panel(panel,palette.outline,radius=dp(12).toFloat())
            setPadding(dp(12),dp(12),dp(12),dp(12))
        }
        add(report,text("Условия победы",19,gold,true),0)
        for(phase in phases){
            add(report,text(phase.name+" · "+phase.percent+"% / нужно "+phase.required+"%",16,if(phase.passed)green else red,true),8)
            bar(report,phase.percent,100)
            add(report,text(if(phase.passed)"Условие выполнено" else "Повтори эту фазу",13,muted),3)
        }
        add(parent,report,8)
    }
    private fun bossNoteDetails(parent:LinearLayout,expected:List<Int>,played:List<Int>){
        noteInventoryPanel(parent,expected,played)
        add(parent,text("Порядок ответов",18,gold,true),8)
        for((i,pair) in expected.zip(played).withIndex()){
            val (want,actual)=pair
            val label=(i+1).toString()+". "+NoteInventory.name(want)+if(want==actual)" · верно" else " · сыграно "+NoteInventory.name(actual)
            add(parent,text(label,14,if(want==actual)green else red),4)
        }
    }
    private fun harmonyTaskPanel(parent:LinearLayout,tasks:List<Harmony.Task>,answers:List<Boolean>){
        add(parent,text("Разбор заданий · "+answers.count{it}+" из "+tasks.size,18,gold,true),8)
        for((i,task) in tasks.withIndex()){
            val ok=answers.getOrNull(i)==true
            add(parent,text((if(ok)"✓ " else "× ")+task.prompt,15,if(ok)green else red),4)
            if(!ok)add(parent,text("Образец: "+task.groups.joinToString(" → "){group->group.joinToString(" + "){NoteInventory.name(it)}},14,muted),3)
        }
        add(parent,text("Оцениваются группы клавиш. Ритм и длительность в этом задании не проверяются.",13,muted),8)
    }
    private fun battleFinish(b:Challenge''')
patch(p,'''else if(bossTheory!=null)battleFinish(Challenge.READ_MASTER,bossTheory,0,minOf(r.pitchPercent,r.rhythmPercent,r.durationPercent))else rhythmResult''',
'''else if(bossTheory!=null)battleFinish(Challenge.READ_MASTER,bossTheory,0,minOf(r.pitchPercent,r.rhythmPercent,r.durationPercent),details={timingDiagnostics(it,r,"Чтение с листа · "+speed+" BPM")})else rhythmResult''')
patch(p,'''else battleFinish(b,theory,ns.zip(next).count{it.first==it.second})''',
'''else battleFinish(b,theory,ns.zip(next).count{it.first==it.second},details={bossNoteDetails(it,ns,next)})''')
patch(p,'''if(boss!=null){battleFinish(boss,theory,0,score);return}''',
'''if(boss!=null){battleFinish(boss,theory,0,score,details={harmonyTaskPanel(it,tasks,answers)});return}''')
patch(p,'''for(i in tasks.indices)add(body,text("${if(answers[i])"✓" else "×"} ${tasks[i].prompt}",15,if(answers[i])green else red))''',
'''harmonyTaskPanel(body,tasks,answers)''')
# The same expressive analysis appears in regular and boss phases; only regular attempts enter history.
patch(p,'''for((name,score) in listOf("Ноты" to r.pitch,"Ритм" to r.rhythm,"Удержание" to r.hold,"Штрих / динамика" to r.expressive,"Педаль" to r.pedal))add(c,text("$name: $score%"));''','')
patch(p,'''        if(theory==null){
            practiceMetricPanel(c,r.evidence,PracticeReport.expression(r.pitch,r.rhythm,r.hold,r.expressive,r.pedal),''',
'''        run {
            practiceMetricPanel(c,r.evidence,PracticeReport.expression(r.pitch,r.rhythm,r.hold,r.expressive,r.pedal),''')
patch(p,'''            practiceHistoryPanel(c,p,PracticeHistory.Attempt(r.evidence,r.pitch,r.rhythm,r.hold,r.expressive,r.pedal),saved)''',
'''            if(theory==null)practiceHistoryPanel(c,p,PracticeHistory.Attempt(r.evidence,r.pitch,r.rhythm,r.hold,r.expressive,r.pedal),saved)''')
# Duet diagnostics already exist for regular practice: move them to common result area.
old='''timingDiagnostics(c,r.combined,PracticeReport.party(part!=Part.LEFT,part!=Part.RIGHT)+" · "+speed+" BPM")
            if(part==Part.BOTH){
                r.right?.let{timingDiagnostics(c,it,"Правая партия · группировка по регистру",false)}
                r.left?.let{timingDiagnostics(c,it,"Левая партия · группировка по регистру",false)}
            }
            add(c,text("Для зачёта обеих партий учитывается минимальный показатель: "+r.evidence+"%.",14,muted),6)'''
patch(p,old,'')
patch(p,'''for((name,report) in listOf("Все ноты" to r.combined,"Правая партия" to r.right,"Левая партия" to r.left))if(report!=null){add(c,text(name,19,gold,true));add(c,text("Высота ${report.pitchPercent}% · ритм ${report.rhythmPercent}% · удержание ${report.durationPercent}%"));add(c,text("Пропущено: ${report.matches.count{it.played==null}} · лишних: ${report.extras.size}",14,muted))}''',old)
p=tests/"BossPresentationInstrumentedTest.kt"
p.write_text("""package ru.keyquest.app

import androidx.test.ext.junit.runners.AndroidJUnit4
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith

@RunWith(AndroidJUnit4::class)
class BossPresentationInstrumentedTest {
    @Test fun thresholdsUseExactRatiosWithoutRoundingUp(){
        assertFalse(BossPresentation.countPhase("Теория",17,19,90).passed)
        assertEquals(89,BossPresentation.countPhase("Теория",17,19,90).percent)
        assertTrue(BossPresentation.countPhase("Теория",9,10,90).passed)
        assertFalse(BossPresentation.countPhase("MIDI",11,13,85).passed)
        assertTrue(BossPresentation.countPhase("MIDI",17,20,85).passed)
        assertFalse(BossPresentation.Phase("Исполнение",84,85).passed)
        assertTrue(BossPresentation.Phase("Исполнение",85,85).passed)
    }
}
""",encoding="utf-8")
p=root/"app/build.gradle.kts"
patch(p,'versionName = "3.8.55-unified-practice"','versionName = "3.8.56-boss-diagnostics"')
patch(p,"versionCode = 81","versionCode = 82")
print("3.8.56: unified duet and expressive boss phases, exact phase thresholds, harmony and reading feedback.")
