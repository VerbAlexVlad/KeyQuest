from pathlib import Path
import shutil
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
tests=root/"app/src/androidTest/java/ru/keyquest/app"
shutil.copyfile("overlays/v75/LessonStepsView.kt",app/"LessonStepsView.kt")
def patch(path,old,new):
    s=path.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(path),old[:150],s.count(old))
    path.write_text(s.replace(old,new),encoding="utf-8")
p=app/"MainActivity.kt"
patch(p,'    private fun guidedExplain(s:Skill,index:Int){','''    private fun lessonHeader(s:Skill,index:Int,checking:Boolean){
        val steps=GuidedCourse.lessons.getValue(s)
        val world=Game.worlds.first{s in it.skills}.number
        val theme=WorldAtmosphere.forWorld(world)
        val header=col().apply{
            tag="lesson-stage-header"
            background=theme.backdrop(dp(12).toFloat())
            setPadding(dp(12),dp(10),dp(12),dp(10))
        }
        add(header,text(s.title+" · "+if(checking)"Самопроверка" else "Объяснение и пример",14,theme.accent,true),0)
        val recorded=guidedCursor(s)
        add(header,LessonStepsView(this,steps.size,index,recorded,theme.accent),8)
        add(header,text("Шаг "+(index+1)+" из "+steps.size+" · сохранено "+recorded+" / "+steps.size,13,0xffeee8dc.toInt()),6)
        add(body,header,4)
    }
    private fun guidedExplain(s:Skill,index:Int){''')
patch(p,'''        page("guidedExplain",step.title,"Урок "+Beginner.level(s)+" · шаг "+(index+1)+" из "+steps.size)
        bar(body,index+1,steps.size)''',
'''        page("guidedExplain",step.title,"Урок "+Beginner.level(s)+" · шаг "+(index+1)+" из "+steps.size)
        lessonHeader(s,index,false)''')
patch(p,'''        page("guidedQuestion","Закрепим","Шаг "+(index+1)+" из "+steps.size+" · можно ошибаться")
        bar(body,index+1,steps.size)''',
'''        page("guidedQuestion","Закрепим","Шаг "+(index+1)+" из "+steps.size+" · можно ошибаться")
        lessonHeader(s,index,true)''')
patch(p,'''        val scenes=LessonScenes.scenes(s,index)''',
'''        c.tag="lesson-explanation"
        add(c,text("1 · ИЗУЧИ ПРИМЕР",13,gold,true),0)
        val scenes=LessonScenes.scenes(s,index)''')
patch(p,'''        add(c,text(step.explanation,16).apply{setLineSpacing(dp(3).toFloat(),1f)},0)''',
'''        add(c,text(step.explanation,18).apply{setLineSpacing(dp(3).toFloat(),1f)},8)''')
patch(p,'''        val remember=card();add(remember,text("ЗАПОМНИ",14,gold,true),0);add(remember,text(step.remember,19,white,true))''',
'''        val remember=card();remember.tag="lesson-rule"
        add(remember,text("2 · ЗАПОМНИ",14,gold,true),0)
        val rule=text(step.remember,19,white,true).apply{
            setPadding(dp(10),dp(10),dp(10),dp(10))
            background=CastleSkin.panel(panel,gold,radius=dp(10).toFloat())
        }
        add(remember,rule,7)''')
patch(p,'''        val action=card();add(action,text("ПОПРОБУЙ САМ",14,gold,true),0);''',
'''        val action=card();action.tag="lesson-action"
        add(action,text("3 · ПОПРОБУЙ САМ",14,gold,true),0)
        ''')
patch(p,'add(action,text(line,15).apply','add(action,text(line,17).apply')
patch(p,'''        val c=card();add(c,text(q.prompt,22,white,true),0)
        val feedback=text("",16);val choices=mutableListOf<Button>()''',
'''        val c=card();c.tag="lesson-question"
        add(c,text("4 · ПРОВЕРЬ СЕБЯ",14,gold,true),0)
        add(c,text(q.prompt,22,white,true),7)
        add(c,text("Выбери один ответ. Ошибку можно исправить.",14,muted),6)
        val feedback=text("",17);val choices=mutableListOf<Button>()''')
# Keep the existing art in reading order and all exact score widgets.
patch(p,'''            add(item,text(if(scenes.size>1)(i+1).toString()+". "+scene.caption else scene.caption,15,white,true).apply{setPadding(dp(2),dp(3),dp(2),dp(2));setLineSpacing(dp(2).toFloat(),1f)},9)''',
'''            add(item,text(if(scenes.size>1)"Рисунок "+(i+1)+" из "+scenes.size else "Наглядный пример",12,gold,true),7)
            add(item,text(scene.caption,16,white,true).apply{setLineSpacing(dp(2).toFloat(),1f)},3)''')
# Direct widget regression independent of stored user progress and navigation state.
p=tests/"LessonStepsInstrumentedTest.kt"
p.write_text("""package ru.keyquest.app

import android.graphics.Color
import android.widget.TextView
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith

@RunWith(AndroidJUnit4::class)
class LessonStepsInstrumentedTest {
    @Test fun currentAndRecordedStepsStayIndependent(){
        val ins=InstrumentationRegistry.getInstrumentation()
        ins.runOnMainSync{
            for(current in 0..3)for(recorded in 0..4){
                val v=LessonStepsView(ins.targetContext,4,current,recorded,Color.YELLOW)
                assertEquals(4,v.childCount)
                assertEquals("Шаг "+(current+1)+" из 4. Сохранено шагов: "+recorded,v.contentDescription.toString())
                for(i in 0..3){
                    val label=v.getChildAt(i) as TextView
                    assertEquals("lesson-step-"+(i+1),label.tag)
                    assertEquals(if(i<recorded&&i!=current)"✓ "+(i+1) else (i+1).toString(),label.text.toString())
                }
            }
        }
    }
}
""",encoding="utf-8")
p=root/"app/build.gradle.kts"
patch(p,'versionName = "3.8.48-trophy-gallery"','versionName = "3.8.49-lesson-interface"')
patch(p,"versionCode = 74","versionCode = 75")
print("3.8.49: separate current and saved steps, clear rule/action/question sections, caption sequence, UI state test.")
