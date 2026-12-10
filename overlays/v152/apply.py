from pathlib import Path
import shutil
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
core=root/"core/src/main/kotlin/ru/keyquest/core"
tests=root/"app/src/androidTest/java/ru/keyquest/app"
shutil.copyfile("overlays/v152/PilotFifth.kt",core/"PilotFifth.kt")
def patch(p,old,new,count=1):
    s=p.read_text(encoding="utf-8")
    assert s.count(old)==count,(str(p),old[:150],s.count(old))
    p.write_text(s.replace(old,new),encoding="utf-8")
m=core/"PilotMusic.kt"
# Meter is a property of the score and evaluation, not only a UI label.
patch(m,'val mode:String,val timed:Boolean=false)','val mode:String,val timed:Boolean=false,val beatsPerBar:Int=4)')
patch(m,'require(count<=4)','require(count<=stage.beatsPerBar)')
patch(m,'if(count==4){out.add(bar.toList());','if(count==stage.beatsPerBar){out.add(bar.toList());')
patch(m,'units/4+1','units/stage.beatsPerBar+1')
p=app/"MainActivity.kt"
patch(p,'listOf("Твоя первая музыка","Пять нот — целый музыкальный мир","Музыкальные истории","Музыкальное время")','listOf("Твоя первая музыка","Пять нот — целый музыкальный мир","Музыкальные истории","Музыкальное время","Музыка в движении")')
patch(p,'0->true;1->pilotSecondReady();2->pilotThirdReady();3->pilotFourthReady();else->false','0->true;1->pilotSecondReady();2->pilotThirdReady();3->pilotFourthReady();4->pilotFifthReady();else->false')
patch(p,'        3->pilotFourthReady()&&pilotFourthCursor()==ru.keyquest.core.PilotFourth.stages.size','''        3->pilotFifthReady()
        4->pilotFifthReady()&&pilotFifthCursor()==ru.keyquest.core.PilotFifth.stages.size''')
patch(p,'3->pilotFourthCursor();else->0','3->pilotFourthCursor();4->pilotFifthCursor();else->0')
patch(p,'3->ru.keyquest.core.PilotFourth.stages.size;else->1','3->ru.keyquest.core.PilotFourth.stages.size;4->ru.keyquest.core.PilotFifth.stages.size;else->1')
patch(p,'3->pilotFourthIntro()}','3->pilotFourthIntro();4->pilotFifthIntro()}')
patch(p,'currentCourseDone(3)','currentCourseDone(currentCourseTitles.lastIndex)',2)
patch(p,'    private fun pilotFourthReady()=', '''    private fun pilotFifthReady()=pilotFourthReady()&&pilotFourthCursor()==ru.keyquest.core.PilotFourth.stages.size
    private fun pilotFifthCursor()=pilotPrefs().getInt("lesson5_cursor",0).coerceIn(0,ru.keyquest.core.PilotFifth.stages.size)
    private fun pilotFifthOffset()=pilotFourthOffset()+ru.keyquest.core.PilotFourth.stages.size
    private fun pilotFifthIntro(){
        if(!pilotFifthReady()){pilotFourthIntro();return}
        routedPage({pilotFifthIntro()},true,"pilotFifthIntro","Музыка в движении","KEY QUEST 4.0 · урок 5")
        val c=card()
        add(c,text("Сегодня узнаем, почему музыка может напоминать шаги или танец, даже если темп одинаковый. Освоим 2/4, 3/4 и 4/4, сыграем марш и вальс. Для начала считай вслух и слегка выделяй первую долю, не напрягая руку.",17),0)
        val stages=ru.keyquest.core.PilotFifth.stages
        val cursor=pilotFifthCursor()
        bar(c,cursor,stages.size)
        button(c,"Послушать марш «Поход»"){ensureAudio(c){pilotPlay(ru.keyquest.core.PilotFifth.march.flatten())}}
        button(c,"Послушать «Легкий вальс»"){ensureAudio(c){pilotPlay(ru.keyquest.core.PilotFifth.waltz.flatten())}}
        for((i,stage) in stages.withIndex()){
            add(c,text((i+1).toString()+". "+stage.title+if(i<cursor)" ✓" else "",16,white,true),6)
            add(c,text(stage.goal+" · "+stage.beatsPerBar+"/4",14,muted),2)
            if(i<=cursor)button(c,if(i==cursor)"Начать / продолжить" else "Повторить"){pilotStage(pilotFifthOffset()+i)}
        }
        if(cursor==stages.size)add(c,text("Урок 5 завершен: три размера, марш, вальс и самостоятельная проверка.",17,green,true),8)
        button(c,"К четвертому уроку"){pilotFourthIntro()}
        button(c,"К мирам"){home()}
    }
    private fun pilotFourthReady()=''')
# Extend lesson 4's end screen and make the fifth a first-class route.
patch(p,'        if(cursor==stages.size)add(c,text("Урок 4 завершен: паузы, пьеса и самостоятельная проверка.",17,green,true),8)','''        if(cursor==stages.size)add(c,text("Урок 4 завершен: паузы, пьеса и самостоятельная проверка.",17,green,true),8)
        button(c,"Урок 5 · Музыка в движении",true,enabled=pilotFifthReady()){pilotFifthIntro()}''')
patch(p,'        val lessonFour=index>=pilotFourthOffset()\n        val lessonThree=index>=pilotThirdOffset()&&!lessonFour','''        val lessonFive=index>=pilotFifthOffset()
        val lessonFour=index>=pilotFourthOffset()&&!lessonFive
        val lessonThree=index>=pilotThirdOffset()&&!lessonFour&&!lessonFive''')
patch(p,'when{lessonFour->pilotFourthOffset();lessonThree->pilotThirdOffset();else->pilotSecondOffset()}','when{lessonFive->pilotFifthOffset();lessonFour->pilotFourthOffset();lessonThree->pilotThirdOffset();else->pilotSecondOffset()}')
patch(p,'when{lessonFour->ru.keyquest.core.PilotFourth.stages;','when{lessonFive->ru.keyquest.core.PilotFifth.stages;lessonFour->ru.keyquest.core.PilotFourth.stages;')
patch(p,'when{lessonFour->"lesson4_cursor";','when{lessonFive->"lesson5_cursor";lessonFour->"lesson4_cursor";')
patch(p,'when{lessonFour->pilotFourthCursor();','when{lessonFive->pilotFifthCursor();lessonFour->pilotFourthCursor();')
patch(p,'when{lessonFour->pilotFourthIntro();','when{lessonFive->pilotFifthIntro();lessonFour->pilotFourthIntro();')
patch(p,'                lessonFour->ru.keyquest.core.PilotFourth.available','                lessonFive->ru.keyquest.core.PilotFifth.available(secondIndex,pilotFifthCursor(),pilotFifthReady())\n                lessonFour->ru.keyquest.core.PilotFourth.available')
patch(p,'when{lessonFour->"Музыкальное время";','when{lessonFive->"Музыка в движении";lessonFour->"Музыкальное время";')
patch(p,'if(lessonTwo&&!lessonThree&&!lessonFour&&secondIndex==1)','if(lessonTwo&&!lessonThree&&!lessonFour&&!lessonFive&&secondIndex==1)')
patch(p,'val repeatIndex=if(lessonFour)pilotFourthOffset()+7','val repeatIndex=if(lessonFive)pilotFifthOffset()+6 else if(lessonFour)pilotFourthOffset()+7')
# Render the actual meter and use bar grouping for metronome and diagnostic labels.
patch(p,'if(sum==4){','if(sum==stage.beatsPerBar){')
patch(p,'ru.keyquest.core.Meter(4,4),ru.keyquest.core.ScoreClef.TREBLE,notes=group.toList()','ru.keyquest.core.Meter(stage.beatsPerBar,4),ru.keyquest.core.ScoreClef.TREBLE,notes=group.toList()')
patch(p,'PilotTimeView(this,stage.tones,tempo,white,gold,green,0xffd69a52.toInt())','PilotTimeView(this,stage.tones,tempo,white,gold,green,0xffd69a52.toInt(),stage.beatsPerBar)')
patch(p,'+if(stage.timed)4*beat+250L else 0L','+if(stage.timed)stage.beatsPerBar*beat+250L else 0L')
patch(p,'for(i in -4..total){','for(i in -stage.beatsPerBar until total){')
patch(p,'if(i<0)"Отсчет "+(i+5)+"/4" else "Доля "+(i+1)+" · "+tempo+" BPM"','if(i<0)"Отсчет "+(i+stage.beatsPerBar+1)+"/"+stage.beatsPerBar else "Такт "+(i/stage.beatsPerBar+1)+" · доля "+(i%stage.beatsPerBar+1)+" · "+tempo+" BPM"')
# Limit the replacement to the pilot's metronome; other MIDI exercises retain their own policy.
s=p.read_text(encoding="utf-8")
a=s.index("    private fun pilotStage(")
b=s.index("    private var guidedRhythmInput:",a)
part=s[a:b]
old='audio.note(if(i<0)84 else 76)'
assert part.count(old)==1,part.count(old)
part=part.replace(old,'audio.note(if(i%stage.beatsPerBar==0)84 else 76)')
s=s[:a]+part+s[b:]
p.write_text(s,encoding="utf-8")
v=app/"PilotTimeView.kt"
patch(v,'private val success:Int, private val warning:Int):View(context)','private val success:Int, private val warning:Int,private val beatsPerBar:Int=4):View(context)')
patch(v,'i%4==0','i%beatsPerBar==0',2)
patch(v,'(i%4+1).toString()','(i%beatsPerBar+1).toString()')
nav=tests/"NavigationInstrumentedTest.kt"
patch(nav,'if(ordinal<=4)','if(ordinal<=5)')
patch(nav,'substringAfterLast("-").toInt()<=4)','substringAfterLast("-").toInt()<=5)')
glossary=tests/"GlossaryNavigationTest.kt"
patch(glossary,'listOf("Твоя первая музыка","Пять нот — целый музыкальный мир","Музыкальные истории","Музыкальное время")','listOf("Твоя первая музыка","Пять нот — целый музыкальный мир","Музыкальные истории","Музыкальное время","Музыка в движении")')
test=root/"tests/CoreTest.kt"
patch(test,'    auditPilotFourth { condition,message -> ok(condition,message) }','''    auditPilotFourth { condition,message -> ok(condition,message) }
    auditPilotFifth { condition,message -> ok(condition,message) }''')
with test.open("a",encoding="utf-8") as f:
    f.write(r'''
private fun auditPilotFifth(ok:(Boolean,String)->Unit){
    val fifth=ru.keyquest.core.PilotFifth
    val pilot=ru.keyquest.core.PilotMusic
    ok(fifth.stages.size==8,"fifth lesson has eight stages")
    ok(fifth.stages.map{it.beatsPerBar}.toSet()==setOf(2,3,4),"three meters")
    ok(fifth.march.all{it.sumOf{t->t.beats}==2}&&fifth.waltz.all{it.sumOf{t->t.beats}==3},"complete march and waltz bars")
    ok(!fifth.available(0,0,false)&&fifth.available(0,0,true)&&!fifth.available(1,0,true),"fifth lesson prerequisite")
    for(s in fifth.stages){
        val expected=pilot.expected(s)
        val hits=expected.map{e->ru.keyquest.core.PilotMusic.Hit(e.pitch,e.onset,e.duration-100)}
        ok(pilot.fragments(s).all{b->b.sumOf{it.beats}==s.beatsPerBar},"meter-correct fragments "+s.title)
        ok(pilot.evaluate(s,hits).passed&&pilot.firstIssue(s,hits)==null,"meter-correct performance "+s.title)
        ok(!pilot.evaluate(s,emptyList()).passed,"fifth lesson requires notes")
    }
    val march=fifth.stages[4]
    ok(pilot.expected(march)[2].bar==2,"2/4 diagnostic bar boundary")
    val waltz=fifth.stages[6]
    ok(pilot.expected(waltz)[3].bar==2,"3/4 diagnostic bar boundary")
    ok(pilot.fragments(march)==fifth.march&&pilot.fragments(waltz)==fifth.waltz,"rehearsal follows actual meter")
}
''')
patch(root/"app/build.gradle.kts",'versionName = "4.0.9-course-replacement"','versionName = "4.0.10-meter"')
patch(root/"app/build.gradle.kts","versionCode = 153","versionCode = 154")
print("4.0.10: fifth replacement lesson, variable meter, accented metronome, real bar boundaries.")
