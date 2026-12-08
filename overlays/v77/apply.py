from pathlib import Path
import shutil
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
tests=root/"app/src/androidTest/java/ru/keyquest/app"
shutil.copyfile("overlays/v77/PracticeReport.kt",app/"PracticeReport.kt")
def patch(path,old,new):
    s=path.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(path),old[:150],s.count(old))
    path.write_text(s.replace(old,new),encoding="utf-8")
p=app/"MainActivity.kt"
patch(p,'    private fun lessonHeader(s:Skill,index:Int,checking:Boolean){',
'''    private fun practiceMetricPanel(parent:LinearLayout,score:Int,metrics:List<PracticeReport.Metric>,caption:String){
        val report=col().apply{
            tag="practice-metric-panel"
            background=CastleSkin.panel(panel,palette.outline,radius=dp(12).toFloat())
            setPadding(dp(12),dp(12),dp(12),dp(12))
        }
        add(report,text("Анализ исполнения",19,gold,true),0)
        add(report,text(score.toString()+" / 100",30,if(score>=85)green else gold,true),6)
        add(report,text(caption,14,muted),4)
        for(metric in metrics){
            val line=row().apply{gravity=Gravity.CENTER_VERTICAL}
            line.addView(text(metric.name,15,white,true),LinearLayout.LayoutParams(0,-2,1f))
            line.addView(text(metric.score.toString()+"%",15,if(metric.score>=85)green else gold,true))
            add(report,line,9)
            bar(report,metric.score,100)
        }
        val priorities=PracticeReport.priorities(metrics)
        if(priorities.isNotEmpty()){
            add(report,text("В первую очередь: "+priorities.first().name.lowercase(),15,gold,true),10)
            add(report,text(priorities.first().advice,14),4)
        }else if(metrics.isNotEmpty()){
            add(report,text("Все показанные компоненты не ниже 85%.",14,green),8)
        }
        add(report,text("Шкалы объясняют оценку. Правила зачёта остаются прежними.",12,muted),8)
        add(parent,report,8)
    }
    private fun lessonHeader(s:Skill,index:Int,checking:Boolean){''')
patch(p,'''        if(theory==null){
            val advice=mutableListOf<String>()
            if(r.pitch<85)''',
'''        if(theory==null){
            practiceMetricPanel(c,r.evidence,PracticeReport.expression(r.pitch,r.rhythm,r.hold,r.expressive,r.pedal),
                "Общая оценка по действующему алгоритму · сыграно MIDI-нот: "+played.size)
            val advice=mutableListOf<String>()
            if(r.pitch<85)''')
patch(p,'''button(c,"К этюду"){val s=HandsCourse.skills.firstOrNull{Academy.lesson(it).practice==d.practice};if(s!=null)guidedDuo(d,s,listOf(Part.RIGHT,Part.LEFT,Part.BOTH).indexOf(part))else duoDetail(d)}''',
'''practiceMetricPanel(c,r.evidence,emptyList(),
                PracticeReport.party(part!=Part.LEFT,part!=Part.RIGHT)+
                if(part==Part.BOTH)" · совместное исполнение" else " · отдельное упражнение")
            button(c,"К этюду"){val s=HandsCourse.skills.firstOrNull{Academy.lesson(it).practice==d.practice};if(s!=null)guidedDuo(d,s,listOf(Part.RIGHT,Part.LEFT,Part.BOTH).indexOf(part))else duoDetail(d)}''')
p=tests/"PracticeReportInstrumentedTest.kt"
p.write_text("""package ru.keyquest.app

import androidx.test.ext.junit.runners.AndroidJUnit4
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith

@RunWith(AndroidJUnit4::class)
class PracticeReportInstrumentedTest {
    @Test fun metricsRetainOriginalScoresAndPrioritizeWeaknesses(){
        val metrics=PracticeReport.expression(100,76,45,84,85)
        assertEquals(listOf(100,76,45,84,85),metrics.map{it.score})
        assertEquals(listOf("Удержание клавиш","Ритм","Выразительность"),PracticeReport.priorities(metrics).map{it.name})
        assertTrue(PracticeReport.priorities(PracticeReport.expression(100,100,100,100,100)).isEmpty())
        assertEquals(5,PracticeReport.priorities(PracticeReport.expression(0,0,0,0,0)).size)
        assertEquals("Правая партия",PracticeReport.party(true,false))
        assertEquals("Левая партия",PracticeReport.party(false,true))
        assertEquals("Обе партии",PracticeReport.party(true,true))
        assertEquals("Партия не указана",PracticeReport.party(false,false))
    }
}
""",encoding="utf-8")
p=root/"app/build.gradle.kts"
patch(p,'versionName = "3.8.50-lesson-results"','versionName = "3.8.51-practice-report"')
patch(p,"versionCode = 76","versionCode = 77")
print("3.8.51: explain real expression scores, prioritize weak components, distinguish duet parts.")
