from pathlib import Path
import shutil,re
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
core=root/"core/src/main/kotlin/ru/keyquest/core"
tests=root/"app/src/androidTest/java/ru/keyquest/app"
shutil.copyfile("overlays/v153/PilotSixth.kt",core/"PilotSixth.kt")
def patch(p,old,new,count=1):
    s=p.read_text(encoding="utf-8")
    assert s.count(old)==count,(str(p),old[:150],s.count(old))
    p.write_text(s.replace(old,new),encoding="utf-8")
m=core/"PilotMusic.kt"
patch(m,'data class Tone(val pitch:Int,val beats:Int=1){','''data class Tone(val pitch:Int,val beats:Int=1,val eighth:Boolean=false){
        init{require(beats in 1..4&&(!eighth||beats==1))}
        val units:Int get()=if(eighth)1 else beats*2''')
patch(m,'bar.add(t);count+=t.beats','bar.add(t);count+=t.units')
patch(m,'require(count<=stage.beatsPerBar)','require(count<=stage.beatsPerBar*2)')
patch(m,'if(count==stage.beatsPerBar){','if(count==stage.beatsPerBar*2){')
patch(m,'val length=t.beats*beat','val length=t.units*beat/2')
patch(m,'units/stage.beatsPerBar+1','units/(stage.beatsPerBar*2)+1')
patch(m,'position+=length;units+=t.beats','position+=length;units+=t.units')
patch(m,'val end=start+t.beats*beat','val end=start+t.units*beat/2')
patch(m,'if(kotlin.math.abs(delta)>250)','if(kotlin.math.abs(delta)>onsetTolerance(stage))')
patch(m,'(target.duration*65/100)..(target.duration+250)','(target.duration*65/100)..(target.duration+holdTolerance(target.duration))')
patch(m,'kotlin.math.abs(h.onset-e.onset)<=250','kotlin.math.abs(h.onset-e.onset)<=onsetTolerance(stage)')
patch(m,'(e.duration*65/100)..(e.duration+250)','(e.duration*65/100)..(e.duration+holdTolerance(e.duration))')
patch(m,'    fun evaluate(stage:Stage,hits:List<Hit>,bpm:Int=60):Evaluation {','''    private fun onsetTolerance(stage:Stage):Long=if(stage.tones.any{it.eighth})150 else 250
    private fun holdTolerance(duration:Long):Long=if(duration<1000)120 else 250
    fun evaluate(stage:Stage,hits:List<Hit>,bpm:Int=60):Evaluation {''')
p=app/"MainActivity.kt"
patch(p,'"Музыкальное время","Музыка в движении")','"Музыкальное время","Музыка в движении","Между ударами")')
patch(p,'4->pilotFifthReady();else->false','4->pilotFifthReady();5->pilotSixthReady();else->false')
patch(p,'        4->pilotFifthReady()&&pilotFifthCursor()==ru.keyquest.core.PilotFifth.stages.size','''        4->pilotSixthReady()
        5->pilotSixthReady()&&pilotSixthCursor()==ru.keyquest.core.PilotSixth.stages.size''')
patch(p,'4->pilotFifthCursor();else->0','4->pilotFifthCursor();5->pilotSixthCursor();else->0')
patch(p,'4->ru.keyquest.core.PilotFifth.stages.size;else->1','4->ru.keyquest.core.PilotFifth.stages.size;5->ru.keyquest.core.PilotSixth.stages.size;else->1')
patch(p,'4->pilotFifthIntro()}','4->pilotFifthIntro();5->pilotSixthIntro()}')
patch(p,'    private fun pilotFifthReady()=', '''    private fun pilotSixthReady()=pilotFifthReady()&&pilotFifthCursor()==ru.keyquest.core.PilotFifth.stages.size
    private fun pilotSixthCursor()=pilotPrefs().getInt("lesson6_cursor",0).coerceIn(0,ru.keyquest.core.PilotSixth.stages.size)
    private fun pilotSixthOffset()=pilotFifthOffset()+ru.keyquest.core.PilotFifth.stages.size
    private fun pilotSixthIntro(){
        if(!pilotSixthReady()){pilotFifthIntro();return}
        routedPage({pilotSixthIntro()},true,"pilotSixthIntro","Между ударами","KEY QUEST 4.0 · урок 6")
        val c=card()
        add(c,text("Сегодня научимся делить четвертную долю пополам. Метроном не ускоряется: между его ударами появляются дополнительные звуки. Разучим новую пьесу «Ручеек».",17),0)
        val stages=ru.keyquest.core.PilotSixth.stages
        val cursor=pilotSixthCursor()
        bar(c,cursor,stages.size)
        button(c,"Послушать «Ручеек»"){ensureAudio(c){pilotPlay(ru.keyquest.core.PilotSixth.piece.flatten())}}
        for((i,stage) in stages.withIndex()){
            add(c,text((i+1).toString()+". "+stage.title+if(i<cursor)" ✓" else "",16,white,true),6)
            add(c,text(stage.goal,14,muted),2)
            if(i<=cursor)button(c,if(i==cursor)"Начать / продолжить" else "Повторить"){pilotStage(pilotSixthOffset()+i)}
        }
        if(cursor==stages.size)add(c,text("Урок 6 завершен: восьмые ноты, пьеса и самостоятельная проверка.",17,green,true),8)
        button(c,"К пятому уроку"){pilotFifthIntro()}
        button(c,"К мирам"){home()}
    }
    private fun pilotFifthReady()=''')
patch(p,'        if(cursor==stages.size)add(c,text("Урок 5 завершен: три размера, марш, вальс и самостоятельная проверка.",17,green,true),8)','''        if(cursor==stages.size)add(c,text("Урок 5 завершен: три размера, марш, вальс и самостоятельная проверка.",17,green,true),8)
        button(c,"Урок 6 · Между ударами",true,enabled=pilotSixthReady()){pilotSixthIntro()}''')
patch(p,'        val lessonFive=index>=pilotFifthOffset()\n        val lessonFour=index>=pilotFourthOffset()&&!lessonFive\n        val lessonThree=index>=pilotThirdOffset()&&!lessonFour&&!lessonFive','''        val lessonSix=index>=pilotSixthOffset()
        val lessonFive=index>=pilotFifthOffset()&&!lessonSix
        val lessonFour=index>=pilotFourthOffset()&&!lessonFive&&!lessonSix
        val lessonThree=index>=pilotThirdOffset()&&!lessonFour&&!lessonFive&&!lessonSix''')
patch(p,'when{lessonFive->pilotFifthOffset();','when{lessonSix->pilotSixthOffset();lessonFive->pilotFifthOffset();')
patch(p,'when{lessonFive->ru.keyquest.core.PilotFifth.stages;','when{lessonSix->ru.keyquest.core.PilotSixth.stages;lessonFive->ru.keyquest.core.PilotFifth.stages;')
patch(p,'when{lessonFive->"lesson5_cursor";','when{lessonSix->"lesson6_cursor";lessonFive->"lesson5_cursor";')
patch(p,'when{lessonFive->pilotFifthCursor();','when{lessonSix->pilotSixthCursor();lessonFive->pilotFifthCursor();')
patch(p,'when{lessonFive->pilotFifthIntro();','when{lessonSix->pilotSixthIntro();lessonFive->pilotFifthIntro();')
patch(p,'                lessonFive->ru.keyquest.core.PilotFifth.available','                lessonSix->ru.keyquest.core.PilotSixth.available(secondIndex,pilotSixthCursor(),pilotSixthReady())\n                lessonFive->ru.keyquest.core.PilotFifth.available')
patch(p,'when{lessonFive->"Музыка в движении";','when{lessonSix->"Между ударами";lessonFive->"Музыка в движении";')
patch(p,'if(lessonTwo&&!lessonThree&&!lessonFour&&!lessonFive&&secondIndex==1)','if(lessonTwo&&!lessonThree&&!lessonFour&&!lessonFive&&!lessonSix&&secondIndex==1)')
patch(p,'val repeatIndex=if(lessonFive)pilotFifthOffset()+6','val repeatIndex=if(lessonSix)pilotSixthOffset()+6 else if(lessonFive)pilotFifthOffset()+6')
# Score notes, playback, and finish time use half-beat units. Existing stages retain identical timing.
patch(p,'val length=when(t.beats){','val length=if(t.eighth)ru.keyquest.core.ScoreLength.EIGHTH else when(t.beats){')
patch(p,'sum+=t.beats','sum+=t.units')
patch(p,'if(sum==stage.beatsPerBar){','if(sum==stage.beatsPerBar*2){')
patch(p,'t.beats*(60_000_000_000L/tempo)','t.units*(60_000_000_000L/tempo)/2',2)
patch(p,'val total=stage.tones.sumOf{it.beats}','val total=stage.tones.sumOf{it.units}/2')
patch(p,'        if(lessonFour&&secondIndex==0&&!rehearsal){','''        if(lessonSix&&secondIndex==0&&!rehearsal){
            val subdivision=col()
            add(c,subdivision,8)
            add(subdivision,text("ОДИН ПУЛЬС, ДВЕ СКОРОСТИ НОТ",15,gold,true),0)
            button(subdivision,"Четыре четверти"){if(!active)ensureAudio(subdivision){pilotPlay(ru.keyquest.core.PilotSixth.slow)}}
            button(subdivision,"Восемь восьмых"){if(!active)ensureAudio(subdivision){pilotPlay(ru.keyquest.core.PilotSixth.divided)}}
            add(subdivision,text("Простучи четыре удара ногой или ладонью. Между ударами произноси «и». Обе записи занимают четыре доли.",14,muted),4)
        }
        if(lessonFour&&secondIndex==0&&!rehearsal){''')
v=app/"PilotTimeView.kt"
patch(v,'tones.sumOf{it.beats}*beat','tones.sumOf{it.units}*beat/2')
patch(v,'val beats=tones.sumOf{it.beats}','val beats=tones.sumOf{it.units}/2')
patch(v,'        fun block(a:Long,b:Long,y:Float,end:Float,c:Int){','''        if(tones.any{it.eighth}){
            for(i in 0 until beats){
                val pos=x(i*beat+beat/2)
                color(ink,28);paint.strokeWidth=density
                canvas.drawLine(pos,top,pos,bottom,paint)
                if(beats<=4)label(canvas,"и",pos+2*density,top-3*density,10f,ink)
            }
        }
        fun block(a:Long,b:Long,y:Float,end:Float,c:Int){''')
patch(v,'val end=onset+t.beats*beat','val end=onset+t.units*beat/2')
nav=tests/"NavigationInstrumentedTest.kt"
patch(nav,'if(ordinal<=5)','if(ordinal<=6)')
patch(nav,'substringAfterLast("-").toInt()<=5)','substringAfterLast("-").toInt()<=6)')
glossary=tests/"GlossaryNavigationTest.kt"
patch(glossary,'"Музыкальное время","Музыка в движении")','"Музыкальное время","Музыка в движении","Между ударами")')
test=root/"tests/CoreTest.kt"
patch(test,'    auditPilotFifth { condition,message -> ok(condition,message) }','''    auditPilotFifth { condition,message -> ok(condition,message) }
    auditPilotSixth { condition,message -> ok(condition,message) }''')
with test.open("a",encoding="utf-8") as f:
    f.write(r'''
private fun auditPilotSixth(ok:(Boolean,String)->Unit){
    val sixth=ru.keyquest.core.PilotSixth
    val pilot=ru.keyquest.core.PilotMusic
    ok(sixth.stages.size==8,"sixth lesson has eight stages")
    ok(sixth.slow.sumOf{it.units}==sixth.divided.sumOf{it.units},"quarters and eighths occupy identical time")
    ok(sixth.piece.all{it.sumOf{t->t.units}==8},"eighth-note piece has complete bars")
    for(s in sixth.stages){
        val expected=pilot.expected(s)
        val hits=expected.map{e->ru.keyquest.core.PilotMusic.Hit(e.pitch,e.onset,e.duration-50)}
        ok(pilot.fragments(s).all{b->b.sumOf{it.units}==8},"half-beat bar grouping "+s.title)
        ok(pilot.evaluate(s,hits).passed&&pilot.firstIssue(s,hits)==null,"eighth-note performance "+s.title)
        ok(!pilot.evaluate(s,emptyList()).passed,"sixth lesson requires notes")
    }
    val e=sixth.stages[0]
    val expected=pilot.expected(e)
    ok(expected.map{it.onset}==(0..7).map{it*500L},"eight attacks on half-beat grid")
    ok(pilot.expected(e,40)[1].onset==750L,"eighth notes follow rehearsal tempo")
    val late=expected.mapIndexed{i,n->ru.keyquest.core.PilotMusic.Hit(n.pitch,n.onset+if(i==1)200 else 0,n.duration-50)}
    ok(!pilot.evaluate(e,late).passed,"eighth-note timing rejects delayed attack")
    ok(pilot.fragments(sixth.stages[6])==sixth.piece,"piece rehearsal follows real bars")
    ok(!sixth.available(0,0,false)&&sixth.available(0,0,true)&&!sixth.available(1,0,true),"sixth lesson progression")
}
''')
patch(root/"app/build.gradle.kts",'versionName = "4.0.10-meter"','versionName = "4.0.11-eighths"')
patch(root/"app/build.gradle.kts","versionCode = 154","versionCode = 155")
print("4.0.11: sixth replacement lesson, eighth notes, subdivision visualization, half-beat MIDI grading.")
