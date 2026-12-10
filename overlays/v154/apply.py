from pathlib import Path
import shutil
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
core=root/"core/src/main/kotlin/ru/keyquest/core"
tests=root/"app/src/androidTest/java/ru/keyquest/app"
shutil.copyfile("overlays/v154/PilotSeventh.kt",core/"PilotSeventh.kt")
def patch(p,old,new,count=1):
    s=p.read_text(encoding="utf-8")
    assert s.count(old)==count,(str(p),old[:150],s.count(old))
    p.write_text(s.replace(old,new),encoding="utf-8")
p=app/"MainActivity.kt"
patch(p,'"Музыка в движении","Между ударами")','"Музыка в движении","Между ударами","Играем на «и»")')
patch(p,'5->pilotSixthReady();else->false','5->pilotSixthReady();6->pilotSeventhReady();else->false')
patch(p,'        5->pilotSixthReady()&&pilotSixthCursor()==ru.keyquest.core.PilotSixth.stages.size','''        5->pilotSeventhReady()
        6->pilotSeventhReady()&&pilotSeventhCursor()==ru.keyquest.core.PilotSeventh.stages.size''')
patch(p,'5->pilotSixthCursor();else->0','5->pilotSixthCursor();6->pilotSeventhCursor();else->0')
patch(p,'5->ru.keyquest.core.PilotSixth.stages.size;else->1','5->ru.keyquest.core.PilotSixth.stages.size;6->ru.keyquest.core.PilotSeventh.stages.size;else->1')
patch(p,'5->pilotSixthIntro()}','5->pilotSixthIntro();6->pilotSeventhIntro()}')
patch(p,'    private fun pilotSixthReady()=', '''    private fun pilotSeventhReady()=pilotSixthReady()&&pilotSixthCursor()==ru.keyquest.core.PilotSixth.stages.size
    private fun pilotSeventhCursor()=pilotPrefs().getInt("lesson7_cursor",0).coerceIn(0,ru.keyquest.core.PilotSeventh.stages.size)
    private fun pilotSeventhOffset()=pilotSixthOffset()+ru.keyquest.core.PilotSixth.stages.size
    private fun pilotSeventhIntro(){
        if(!pilotSeventhReady()){pilotSixthIntro();return}
        routedPage({pilotSeventhIntro()},true,"pilotSeventhIntro","Играем на «и»","KEY QUEST 4.0 · урок 7")
        val c=card()
        add(c,text("Научимся играть между ударами метронома, отсчитывать восьмые паузы и исполнять пьесу «Прыгающий фонарик».",17),0)
        val stages=ru.keyquest.core.PilotSeventh.stages
        val cursor=pilotSeventhCursor()
        bar(c,cursor,stages.size)
        button(c,"Послушать пьесу"){ensureAudio(c){pilotPlay(ru.keyquest.core.PilotSeventh.piece.flatten())}}
        for((i,stage) in stages.withIndex()){
            add(c,text((i+1).toString()+". "+stage.title+if(i<cursor)" ✓" else "",16,white,true),6)
            add(c,text(stage.goal,14,muted),2)
            if(i<=cursor)button(c,if(i==cursor)"Начать / продолжить" else "Повторить"){pilotStage(pilotSeventhOffset()+i)}
        }
        if(cursor==stages.size)add(c,text("Урок 7 завершен: восьмые паузы, вступления между долями и самостоятельная проверка.",17,green,true),8)
        button(c,"К шестому уроку"){pilotSixthIntro()}
        button(c,"К мирам"){home()}
    }
    private fun pilotSixthReady()=''')
patch(p,'        if(cursor==stages.size)add(c,text("Урок 6 завершен: восьмые ноты, пьеса и самостоятельная проверка.",17,green,true),8)','''        if(cursor==stages.size)add(c,text("Урок 6 завершен: восьмые ноты, пьеса и самостоятельная проверка.",17,green,true),8)
        button(c,"Урок 7 · Играем на «и»",true,enabled=pilotSeventhReady()){pilotSeventhIntro()}''')
patch(p,'        val lessonSix=index>=pilotSixthOffset()\n        val lessonFive=index>=pilotFifthOffset()&&!lessonSix\n        val lessonFour=index>=pilotFourthOffset()&&!lessonFive&&!lessonSix\n        val lessonThree=index>=pilotThirdOffset()&&!lessonFour&&!lessonFive&&!lessonSix','''        val lessonSeven=index>=pilotSeventhOffset()
        val lessonSix=index>=pilotSixthOffset()&&!lessonSeven
        val lessonFive=index>=pilotFifthOffset()&&!lessonSix&&!lessonSeven
        val lessonFour=index>=pilotFourthOffset()&&!lessonFive&&!lessonSix&&!lessonSeven
        val lessonThree=index>=pilotThirdOffset()&&!lessonFour&&!lessonFive&&!lessonSix&&!lessonSeven''')
for old,new in [
    ('when{lessonSix->pilotSixthOffset();','when{lessonSeven->pilotSeventhOffset();lessonSix->pilotSixthOffset();'),
    ('when{lessonSix->ru.keyquest.core.PilotSixth.stages;','when{lessonSeven->ru.keyquest.core.PilotSeventh.stages;lessonSix->ru.keyquest.core.PilotSixth.stages;'),
    ('when{lessonSix->"lesson6_cursor";','when{lessonSeven->"lesson7_cursor";lessonSix->"lesson6_cursor";'),
    ('when{lessonSix->pilotSixthCursor();','when{lessonSeven->pilotSeventhCursor();lessonSix->pilotSixthCursor();'),
    ('when{lessonSix->pilotSixthIntro();','when{lessonSeven->pilotSeventhIntro();lessonSix->pilotSixthIntro();'),
    ('                lessonSix->ru.keyquest.core.PilotSixth.available','                lessonSeven->ru.keyquest.core.PilotSeventh.available(secondIndex,pilotSeventhCursor(),pilotSeventhReady())\n                lessonSix->ru.keyquest.core.PilotSixth.available'),
    ('when{lessonSix->"Между ударами";','when{lessonSeven->"Играем на «и»";lessonSix->"Между ударами";'),
    ('if(lessonTwo&&!lessonThree&&!lessonFour&&!lessonFive&&!lessonSix&&secondIndex==1)','if(lessonTwo&&!lessonThree&&!lessonFour&&!lessonFive&&!lessonSix&&!lessonSeven&&secondIndex==1)'),
    ('val repeatIndex=if(lessonSix)pilotSixthOffset()+6','val repeatIndex=if(lessonSeven)pilotSeventhOffset()+6 else if(lessonSix)pilotSixthOffset()+6')
]: patch(p,old,new)
patch(p,'        if(lessonSix&&secondIndex==0&&!rehearsal){','''        if(lessonSeven&&secondIndex in 0..1&&!rehearsal){
            val comparison=col()
            add(c,comparison,8)
            add(comparison,text("ОДИН ПУЛЬС, ДВА РИТМА",15,gold,true),0)
            button(comparison,"Звук на удар"){if(!active)ensureAudio(comparison){pilotPlay(ru.keyquest.core.PilotSeventh.onBeat)}}
            button(comparison,"Звук между ударами"){if(!active)ensureAudio(comparison){pilotPlay(ru.keyquest.core.PilotSeventh.offBeat)}}
            add(comparison,text("Счет: раз-и, два-и, три-и, четыре-и. Сравни, где звучит до. В обоих случаях длительность каждого звука одинакова.",14,muted),4)
        }
        if(lessonSix&&secondIndex==0&&!rehearsal){''')
nav=tests/"NavigationInstrumentedTest.kt"
patch(nav,'if(ordinal<=6)','if(ordinal<=7)')
patch(nav,'substringAfterLast("-").toInt()<=6)','substringAfterLast("-").toInt()<=7)')
glossary=tests/"GlossaryNavigationTest.kt"
patch(glossary,'"Музыка в движении","Между ударами")','"Музыка в движении","Между ударами","Играем на «и»")')
test=root/"tests/CoreTest.kt"
patch(test,'    auditPilotSixth { condition,message -> ok(condition,message) }','''    auditPilotSixth { condition,message -> ok(condition,message) }
    auditPilotSeventh { condition,message -> ok(condition,message) }''')
with test.open("a",encoding="utf-8") as f:
    f.write(r'''
private fun auditPilotSeventh(ok:(Boolean,String)->Unit){
    val seventh=ru.keyquest.core.PilotSeventh
    val pilot=ru.keyquest.core.PilotMusic
    ok(seventh.stages.size==8,"seventh lesson has eight stages")
    ok(seventh.piece.all{it.sumOf{t->t.units}==8},"seventh piece has full bars")
    for(s in seventh.stages){
        val expected=pilot.expected(s)
        val hits=expected.map{e->ru.keyquest.core.PilotMusic.Hit(e.pitch,e.onset,e.duration-50)}
        ok(pilot.fragments(s).all{b->b.sumOf{it.units}==8},"seventh lesson complete bars "+s.title)
        ok(expected.none{it.pitch<0}&&expected.size==s.tones.count{!it.rest},"eighth rests create no notes")
        ok(pilot.evaluate(s,hits).passed&&pilot.firstIssue(s,hits)==null,"seventh lesson valid performance "+s.title)
        ok(!pilot.evaluate(s,emptyList()).passed,"silence alone cannot pass")
    }
    val on=seventh.stages[0]
    val off=seventh.stages[1]
    ok(pilot.expected(on).map{it.onset}==listOf(0L,1000L,2000L,3000L),"onbeat grid")
    ok(pilot.expected(off).map{it.onset}==listOf(500L,1500L,2500L,3500L),"offbeat grid")
    ok(pilot.expected(off,40).first().onset==750L,"offbeat follows tempo")
    val early=pilot.expected(on).map{e->ru.keyquest.core.PilotMusic.Hit(e.pitch,e.onset,e.duration-50)}
    ok(!pilot.evaluate(off,early).passed,"onbeat attacks cannot pass offbeat exercise")
    val held=early.mapIndexed{i,h->if(i==0)h.copy(duration=900L) else h}
    ok(pilot.restViolation(on,held)!=null&&!pilot.evaluate(on,held).passed,"held key violates eighth rest")
    ok(pilot.fragments(seventh.stages[6])==seventh.piece,"seventh lesson rehearsal uses actual bars")
    ok(!seventh.available(0,0,false)&&seventh.available(0,0,true)&&!seventh.available(1,0,true),"seventh lesson progression")
}
''')
patch(root/"app/build.gradle.kts",'versionName = "4.0.11-eighths"','versionName = "4.0.12-offbeat"')
patch(root/"app/build.gradle.kts","versionCode = 155","versionCode = 156")
print("4.0.12: seventh replacement lesson, eighth rests, offbeat entrances, independent reading.")
