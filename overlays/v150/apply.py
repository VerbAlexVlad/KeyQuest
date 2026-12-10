from pathlib import Path
import shutil
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
core=root/"core/src/main/kotlin/ru/keyquest/core"
shutil.copyfile("overlays/v150/PilotFourth.kt",core/"PilotFourth.kt")
def patch(p,old,new,count=1):
    s=p.read_text(encoding="utf-8")
    assert s.count(old)==count,(str(p),old[:150],s.count(old))
    p.write_text(s.replace(old,new),encoding="utf-8")
m=core/"PilotMusic.kt"
patch(m,'data class Tone(val pitch:Int,val beats:Int=1)','''data class Tone(val pitch:Int,val beats:Int=1){
        val rest get()=pitch<0
    }''')
s=m.read_text(encoding="utf-8")
a=s.index("    fun firstIssue(")
b=s.index("    data class Hit",a)
s=s[:a]+'''    data class Expected(val pitch:Int,val onset:Long,val duration:Long,val bar:Int)
    fun expected(stage:Stage,bpm:Int=60):List<Expected>{
        require(bpm in 40..60)
        val beat=60_000L/bpm
        var position=0L
        var units=0
        val out=mutableListOf<Expected>()
        for(t in stage.tones){
            val length=t.beats*beat
            if(!t.rest)out.add(Expected(t.pitch,position,length,units/4+1))
            position+=length;units+=t.beats
        }
        return out
    }
    fun firstIssue(stage:Stage,hits:List<Hit>,bpm:Int=60):Issue?{
        val expected=expected(stage,bpm)
        fun issue(kind:String,i:Int,delta:Long=0):Issue{
            val target=expected[i]
            return Issue(kind,i+1,target.bar,target.pitch,hits.getOrNull(i)?.pitch,delta)
        }
        if(expected.isEmpty())return null
        for(i in expected.indices){
            if(hits.getOrNull(i)==null)return issue("missing",i)
            if(hits[i].pitch!=expected[i].pitch)return issue("pitch",i)
        }
        if(hits.size>expected.size)return issue("extra",expected.lastIndex)
        if(!stage.timed)return null
        for(i in expected.indices){
            val target=expected[i]
            val hit=hits[i]
            val delta=hit.onset-target.onset
            if(kotlin.math.abs(delta)>250)return issue("onset",i,delta)
            if(hit.duration !in (target.duration*65/100)..(target.duration+250))
                return issue("duration",i,hit.duration-target.duration)
        }
        val restError=restViolation(stage,hits,bpm)
        if(restError!=null)return issue("rest",restError)
        return null
    }
    // Allow a small hardware/human timing margin at rest boundaries, but
    // reject a held key or an attack inside the actual silence interval.
    fun restViolation(stage:Stage,hits:List<Hit>,bpm:Int=60):Int?{
        val beat=60_000L/bpm
        var start=0L
        for(t in stage.tones){
            val end=start+t.beats*beat
            if(t.rest){
                val i=hits.indexOfFirst{h->h.onset<end-120&&h.onset+h.duration>start+120}
                if(i>=0)return i
            }
            start=end
        }
        return null
    }
'''+s[b:]
a=s.index("    fun evaluate(")
b=s.rfind("\n}")
s=s[:a]+'''    fun evaluate(stage:Stage,hits:List<Hit>,bpm:Int=60):Evaluation {
        val expected=expected(stage,bpm)
        val pitch=(expected.isNotEmpty()||stage.timed&&stage.tones.isNotEmpty()&&stage.tones.all{it.rest})&&hits.map{it.pitch}==expected.map{it.pitch}
        if(!stage.timed)return Evaluation(pitch,true,true)
        val count=hits.size==expected.size
        return Evaluation(pitch,count&&restViolation(stage,hits,bpm)==null&&hits.zip(expected).all{(h,e)->kotlin.math.abs(h.onset-e.onset)<=250},
            count&&hits.zip(expected).all{(h,e)->h.duration in (e.duration*65/100)..(e.duration+250)})
    }'''+s[b:]
m.write_text(s,encoding="utf-8")
p=app/"MainActivity.kt"
patch(p,'    private fun pilotThirdIntro(){','''    private fun pilotFourthReady()=pilotThirdReady()&&pilotThirdCursor()==ru.keyquest.core.PilotThird.stages.size
    private fun pilotFourthCursor()=pilotPrefs().getInt("lesson4_cursor",0).coerceIn(0,ru.keyquest.core.PilotFourth.stages.size)
    private fun pilotFourthOffset()=pilotThirdOffset()+ru.keyquest.core.PilotThird.stages.size
    private fun pilotFourthIntro(){
        if(!pilotFourthReady()){pilotThirdIntro();return}
        routedPage({pilotFourthIntro()},true,"pilotFourthIntro","Музыкальное время","KEY QUEST 4.0 · урок 4")
        val c=card()
        add(c,text("Сегодня научимся слышать тишину, не теряя музыкального пульса. Освоим четвертные, половинные и полные тактовые паузы и сыграем пьесу «Капли дождя». Не используй педаль: нам важно действительно отпускать клавиши.",17),0)
        val stages=ru.keyquest.core.PilotFourth.stages
        val cursor=pilotFourthCursor()
        bar(c,cursor,stages.size)
        button(c,"Послушать «Капли дождя»"){ensureAudio(c){pilotPlay(ru.keyquest.core.PilotFourth.piece.flatten())}}
        for((i,stage) in stages.withIndex()){
            add(c,text((i+1).toString()+". "+stage.title+if(i<cursor)" ✓" else "",16,white,true),6)
            add(c,text(stage.goal,14,muted),2)
            if(i<=cursor)button(c,if(i==cursor)"Начать / продолжить" else "Повторить"){pilotStage(pilotFourthOffset()+i)}
        }
        if(cursor==stages.size)add(c,text("Урок 4 завершен: паузы, пьеса и самостоятельная проверка.",17,green,true),8)
        button(c,"К третьему уроку"){pilotThirdIntro()}
    }
    private fun pilotThirdIntro(){''')
patch(p,'        if(cursor==stages.size)add(c,text("Урок 3 освоен: две мелодии и самостоятельная проверка выполнены.",17,green,true),8)','''        if(cursor==stages.size)add(c,text("Урок 3 освоен: две мелодии и самостоятельная проверка выполнены.",17,green,true),8)
        button(c,"Урок 4 · Музыкальное время",true,enabled=pilotFourthReady()){pilotFourthIntro()}
        if(!pilotFourthReady())add(c,text("Четвертый урок откроется после самостоятельной проверки третьего.",13,muted),4)''')
patch(p,'        val lessonThree=index>=pilotThirdOffset()\n        val lessonTwo=index>=pilotSecondOffset()\n        val secondIndex=index-(if(lessonThree)pilotThirdOffset() else pilotSecondOffset())\n        val laterStages=if(lessonThree)ru.keyquest.core.PilotThird.stages else ru.keyquest.core.PilotSecond.stages\n        val laterCursorKey=if(lessonThree)"lesson3_cursor" else "lesson2_cursor"\n        fun laterCursor()=if(lessonThree)pilotThirdCursor() else pilotSecondCursor()\n        fun laterIntro(){if(lessonThree)pilotThirdIntro()else pilotSecondIntro()}','''        val lessonFour=index>=pilotFourthOffset()
        val lessonThree=index>=pilotThirdOffset()&&!lessonFour
        val lessonTwo=index>=pilotSecondOffset()
        val secondIndex=index-(when{lessonFour->pilotFourthOffset();lessonThree->pilotThirdOffset();else->pilotSecondOffset()})
        val laterStages=when{lessonFour->ru.keyquest.core.PilotFourth.stages;lessonThree->ru.keyquest.core.PilotThird.stages;else->ru.keyquest.core.PilotSecond.stages}
        val laterCursorKey=when{lessonFour->"lesson4_cursor";lessonThree->"lesson3_cursor";else->"lesson2_cursor"}
        fun laterCursor()=when{lessonFour->pilotFourthCursor();lessonThree->pilotThirdCursor();else->pilotSecondCursor()}
        fun laterIntro(){when{lessonFour->pilotFourthIntro();lessonThree->pilotThirdIntro();else->pilotSecondIntro()}}''')
patch(p,'val available=if(lessonThree)ru.keyquest.core.PilotThird.available(secondIndex,pilotThirdCursor(),pilotThirdReady()) else ru.keyquest.core.PilotSecond.available(secondIndex,pilotSecondCursor(),pilotSecondReady())','''val available=when{
                lessonFour->ru.keyquest.core.PilotFourth.available(secondIndex,pilotFourthCursor(),pilotFourthReady())
                lessonThree->ru.keyquest.core.PilotThird.available(secondIndex,pilotThirdCursor(),pilotThirdReady())
                else->ru.keyquest.core.PilotSecond.available(secondIndex,pilotSecondCursor(),pilotSecondReady())
            }''')
patch(p,'(if(lessonThree)"Музыкальные истории" else "Пять нот")','(when{lessonFour->"Музыкальное время";lessonThree->"Музыкальные истории";else->"Пять нот"})')
patch(p,'if(lessonTwo&&!lessonThree&&secondIndex==1)add(c,PilotFingerView','if(lessonTwo&&!lessonThree&&!lessonFour&&secondIndex==1)add(c,PilotFingerView')
patch(p,'val repeatIndex=if(lessonThree)pilotThirdOffset()+6','val repeatIndex=if(lessonFour)pilotFourthOffset()+7 else if(lessonThree)pilotThirdOffset()+6')
patch(p,'group.add(ru.keyquest.core.ScoreNote(length,ru.keyquest.core.WrittenPitch.parse(name(t.pitch))))','group.add(ru.keyquest.core.ScoreNote(length,if(t.rest)null else ru.keyquest.core.WrittenPitch.parse(name(t.pitch))))')
patch(p,'at(from,token){val stream=audio.note(t.pitch);at(until,token){audio.stop(stream)}}','if(!t.rest)at(from,token){val stream=audio.note(t.pitch);at(until,token){audio.stop(stream)}}')
patch(p,'                        else if(!stage.timed&&stage.mode=="guided"&&event.note!=stage.tones[hits.size].pitch){','                        else if(!stage.timed&&stage.mode=="guided"&&event.note!=stage.tones[hits.size].pitch){')
# A timed rest contributes to elapsed time, not the number of expected key presses.
patch(p,'hits.size>=stage.tones.size){invalid=true}','hits.size>=stage.tones.count{!it.rest}){invalid=true}')
patch(p,'                        "onset"->"Нота вступила на "','                        "rest"->"Клавиша звучала внутри паузы. Отпускай ее к началу тишины и продолжай считать."\n                        "onset"->"Нота вступила на "')
patch(p,'        if(lessonThree&&secondIndex==0&&!rehearsal){','''        if(lessonFour&&secondIndex==0&&!rehearsal){
            val experiment=col()
            add(c,experiment,8)
            add(experiment,text("СРАВНИ ДВА ТАКТА",15,gold,true),0)
            button(experiment,"Четыре звука"){if(!active)ensureAudio(experiment){pilotPlay(ru.keyquest.core.PilotFourth.continuous)}}
            button(experiment,"Три звука и пауза"){if(!active)ensureAudio(experiment){pilotPlay(ru.keyquest.core.PilotFourth.interrupted)}}
            add(experiment,text("Отстучи четыре ровных удара для каждого образца. В обоих случаях проходит одинаковое время.",14,muted),4)
        }
        if(lessonThree&&secondIndex==0&&!rehearsal){''')
v=app/"PilotTimeView.kt"
patch(v,'            block(onset,end,top,mid,accent)\n            if(x(end)-x(onset)>30*density)label(canvas,names[t.pitch]?:t.pitch.toString(),x(onset)+3*density,mid-3*density,10f,0xff1c1c1c.toInt())','''            block(onset,end,top,mid,if(t.rest)0xff999999.toInt() else accent)
            if(x(end)-x(onset)>30*density)label(canvas,if(t.rest)"Пауза" else names[t.pitch]?:t.pitch.toString(),x(onset)+3*density,mid-3*density,10f,0xff1c1c1c.toInt())''')
patch(v,'tones.getOrNull(i)?.pitch==hit.pitch','tones.filterNot{it.rest}.getOrNull(i)?.pitch==hit.pitch')
test=root/"tests/CoreTest.kt"
patch(test,'    auditPilotThird { condition,message -> ok(condition,message) }','''    auditPilotThird { condition,message -> ok(condition,message) }
    auditPilotFourth { condition,message -> ok(condition,message) }''')
with test.open("a",encoding="utf-8") as f:
    f.write(r'''
private fun auditPilotFourth(ok:(Boolean,String)->Unit){
    val fourth=ru.keyquest.core.PilotFourth
    val pilot=ru.keyquest.core.PilotMusic
    ok(fourth.stages.size==9,"fourth lesson has nine stages")
    ok(fourth.piece.all{it.sumOf{t->t.beats}==4},"rain piece has full bars")
    ok(fourth.stages[7].tones==fourth.piece.flatten(),"concert matches rehearsal")
    ok(!fourth.available(0,0,false)&&fourth.available(0,0,true)&&!fourth.available(1,0,true),"fourth lesson progression")
    for(s in fourth.stages){
        val expected=pilot.expected(s,60)
        val hits=expected.map{e->ru.keyquest.core.PilotMusic.Hit(e.pitch,e.onset,e.duration-100)}
        ok(expected.none{it.pitch<0}&&expected.size==s.tones.count{!it.rest},"rests create no attacks")
        ok(pilot.evaluate(s,hits).passed&&pilot.firstIssue(s,hits)==null,"valid rest performance "+s.title)
        ok(!pilot.evaluate(s,emptyList()).passed,"silence alone cannot pass")
        ok(pilot.fragments(s).all{it.sumOf{t->t.beats}==4},"complete rest measures")
    }
    val onlyRest=fourth.stages[3].copy(tones=pilot.fragments(fourth.stages[3])[1])
    ok(pilot.evaluate(onlyRest,emptyList()).passed,"all-rest rehearsal accepts silence")
    ok(!pilot.evaluate(onlyRest,listOf(ru.keyquest.core.PilotMusic.Hit(60,1000,900))).passed,"all-rest rehearsal rejects playing")
    val startRest=fourth.stages[2]
    ok(pilot.expected(startRest).first().onset==2000L,"initial half rest delays first attack")
    val fullRest=fourth.stages[3]
    ok(pilot.expected(fullRest)[1].onset==8000L,"full rest preserves four beats")
    val held=listOf(ru.keyquest.core.PilotMusic.Hit(60,0,1250),ru.keyquest.core.PilotMusic.Hit(64,2000,900),ru.keyquest.core.PilotMusic.Hit(65,3000,900))
    ok(!pilot.evaluate(fourth.stages[0],held).passed&&pilot.firstIssue(fourth.stages[0],held)?.kind=="rest","held key in rest rejected")
    val extra=held+ru.keyquest.core.PilotMusic.Hit(62,1500,200)
    ok(!pilot.evaluate(fourth.stages[0],extra).passed,"extra note in rest rejected")
}
''')
patch(root/"app/build.gradle.kts",'versionName = "4.0.7-pilot-phrases"','versionName = "4.0.8-pilot-rests"')
patch(root/"app/build.gradle.kts","versionCode = 151","versionCode = 152")
print("4.0.8: fourth lesson with real rest playback, notation, scoring and progression.")
