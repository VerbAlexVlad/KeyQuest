from pathlib import Path
import shutil
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
tests=root/"app/src/androidTest/java/ru/keyquest/app"
shutil.copyfile("overlays/v76/LessonResultPresentation.kt",app/"LessonResultPresentation.kt")
def patch(path,old,new):
    s=path.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(path),old[:150],s.count(old))
    path.write_text(s.replace(old,new),encoding="utf-8")
p=app/"MainActivity.kt"
patch(p,'        val alreadyPassed=Academy.theoryPassed(progress.academy,s)',
'''        val xpBefore=Game.xp(progress.academy,progress.game)
        val alreadyPassed=Academy.theoryPassed(progress.academy,s)''')
patch(p,'''        val c=card();add(c,text((items.size-wrong.size).toString()+" / "+items.size,30,if(wrong.isEmpty())green else gold,true),0)''',
'''        val result=LessonResultPresentation(items.size,items.size-wrong.size,saved,
            Academy.theoryPassed(progress.academy,s),Academy.completed(progress.academy,s),
            xpBefore,Game.xp(progress.academy,progress.game))
        val c=card();c.tag="lesson-result"
        val world=Game.worlds.first{s in it.skills}.number
        val theme=WorldAtmosphere.forWorld(world)
        val score=col().apply{
            background=theme.backdrop(dp(14).toFloat())
            setPadding(dp(12),dp(12),dp(12),dp(12))
        }
        add(score,text(result.percent.toString()+"%",36,theme.accent,true).apply{gravity=Gravity.CENTER},0)
        add(score,text(result.correct.toString()+" / "+result.total+" правильных ответов",16,0xffeee8dc.toInt()).apply{gravity=Gravity.CENTER},5)
        add(score,text(result.status,16,0xffeee8dc.toInt(),true),7)
        add(c,score,0)
        if(saved){
            add(c,text("Опыт за попытку: +"+result.gained+" XP",16,gold,true),8)
            add(c,text(if(result.complete)"Урок зачтён в общем прогрессе." else if(result.theoryPassed)"Теория сохранена; статус урока зависит от практики." else "Полный зачёт ещё не получен.",14,muted),5)
        }''')
patch(p,'''            for((q,a) in wrong){add(c,text(q.prompt,16,gold,true));add(c,text("Твой ответ: "+a+"\\nПравильный: "+q.answer+"\\n"+q.explanation))}''',
'''            add(c,text("Разбор ошибок · "+wrong.size,18,gold,true),10)
            for((q,a) in wrong){
                val detail=col().apply{
                    background=CastleSkin.panel(panel,palette.outline,radius=dp(10).toFloat())
                    setPadding(dp(10),dp(10),dp(10),dp(10))
                }
                add(detail,text(q.prompt,17,gold,true),0)
                add(detail,text("Твой ответ: "+a,15,red),6)
                add(detail,text("Правильный ответ: "+q.answer,15,green,true),5)
                add(detail,text(q.explanation,16),7)
                add(c,detail,8)
            }''')
p=tests/"LessonResultInstrumentedTest.kt"
p.write_text("""package ru.keyquest.app

import androidx.test.ext.junit.runners.AndroidJUnit4
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith

@RunWith(AndroidJUnit4::class)
class LessonResultInstrumentedTest {
    @Test fun resultDistinguishesAttemptsCreditsAndXp(){
        val first=LessonResultPresentation(4,4,true,true,true,100,150)
        assertEquals(100,first.percent)
        assertEquals(50,first.gained)
        assertEquals("Урок полностью освоен",first.status)
        val pending=LessonResultPresentation(4,4,true,true,false,100,100)
        assertEquals("Теория зачтена · нужна практика",pending.status)
        assertEquals(0,pending.gained)
        val retry=LessonResultPresentation(4,3,true,true,true,150,150)
        assertEquals(75,retry.percent)
        assertFalse(retry.successfulAttempt)
        assertEquals("Нужно повторить материал",retry.status)
        assertEquals(0,retry.gained)
        val unsaved=LessonResultPresentation(4,4,false,false,false,100,150)
        assertEquals("Результат не сохранён",unsaved.status)
        assertFalse(unsaved.successfulAttempt)
        assertEquals(0,unsaved.gained)
    }
}
""",encoding="utf-8")
p=root/"app/build.gradle.kts"
patch(p,'versionName = "3.8.49-lesson-interface"','versionName = "3.8.50-lesson-results"')
patch(p,"versionCode = 75","versionCode = 76")
print("3.8.50: lesson attempt score, actual XP delta, stored mastery and error review cards.")
