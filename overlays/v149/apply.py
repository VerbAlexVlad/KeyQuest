from pathlib import Path
import shutil
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
core=root/"core/src/main/kotlin/ru/keyquest/core"
shutil.copyfile("overlays/v149/PilotThird.kt",core/"PilotThird.kt")
def patch(p,old,new,count=1):
    s=p.read_text(encoding="utf-8")
    assert s.count(old)==count,(str(p),old[:150],s.count(old))
    p.write_text(s.replace(old,new),encoding="utf-8")
p=app/"MainActivity.kt"
patch(p,'    private fun pilotSecondIntro(){','''    private fun pilotThirdReady()=pilotSecondReady()&&pilotSecondCursor()==ru.keyquest.core.PilotSecond.stages.size
    private fun pilotThirdCursor()=pilotPrefs().getInt("lesson3_cursor",0).coerceIn(0,ru.keyquest.core.PilotThird.stages.size)
    private fun pilotThirdOffset()=pilotSecondOffset()+ru.keyquest.core.PilotSecond.stages.size
    private fun pilotThirdIntro(){
        if(!pilotThirdReady()){pilotSecondIntro();return}
        routedPage({pilotThirdIntro()},true,"pilotThirdIntro","Музыкальные истории","KEY QUEST 4.0 · урок 3")
        val c=card()
        add(c,text("Сегодня узнаем, как короткая музыкальная идея превращается в целую мелодию. Научимся слышать повторения и изменения, прочитаем знакомые пять нот и сыграем начало народной песни «Братец Яков». Занятие можно разделить на несколько подходов.",17),0)
        val stages=ru.keyquest.core.PilotThird.stages
        val cursor=pilotThirdCursor()
        bar(c,cursor,stages.size)
        button(c,"Послушать начало «Братца Якова»"){ensureAudio(c){pilotPlay(ru.keyquest.core.PilotThird.jacques.flatten())}}
        button(c,"Послушать миниатюру «Разговор»"){ensureAudio(c){pilotPlay(ru.keyquest.core.PilotThird.story.flatten())}}
        for((i,stage) in stages.withIndex()){
            add(c,text((i+1).toString()+". "+stage.title+if(i<cursor)" ✓" else "",16,white,true),6)
            add(c,text(stage.goal,14,muted),2)
            if(i<=cursor)button(c,if(i==cursor)"Начать / продолжить" else "Повторить"){pilotStage(pilotThirdOffset()+i)}
        }
        if(cursor==stages.size)add(c,text("Урок 3 освоен: две мелодии и самостоятельная проверка выполнены.",17,green,true),8)
        button(c,"К второму уроку"){pilotSecondIntro()}
    }
    private fun pilotSecondIntro(){''')
patch(p,'        if(cursor==stages.size)add(c,text("Урок 2 освоен: пьеса и самостоятельная проверка выполнены.",17,green,true),8)','''        if(cursor==stages.size)add(c,text("Урок 2 освоен: пьеса и самостоятельная проверка выполнены.",17,green,true),8)
        button(c,"Урок 3 · Музыкальные истории",true,enabled=pilotThirdReady()){pilotThirdIntro()}
        if(!pilotThirdReady())add(c,text("Третий урок откроется после самостоятельной проверки второго урока.",13,muted),4)''')
patch(p,'        val lessonTwo=index>=pilotSecondOffset()\n        val secondIndex=index-pilotSecondOffset()', '''        val lessonThree=index>=pilotThirdOffset()
        val lessonTwo=index>=pilotSecondOffset()
        val secondIndex=index-(if(lessonThree)pilotThirdOffset() else pilotSecondOffset())
        val laterStages=if(lessonThree)ru.keyquest.core.PilotThird.stages else ru.keyquest.core.PilotSecond.stages
        val laterCursorKey=if(lessonThree)"lesson3_cursor" else "lesson2_cursor"
        fun laterCursor()=if(lessonThree)pilotThirdCursor() else pilotSecondCursor()
        fun laterIntro(){if(lessonThree)pilotThirdIntro()else pilotSecondIntro()}''')
patch(p,'            if(!ru.keyquest.core.PilotSecond.available(secondIndex,pilotSecondCursor(),pilotSecondReady())){pilotSecondIntro();return}', '''            val available=if(lessonThree)ru.keyquest.core.PilotThird.available(secondIndex,pilotThirdCursor(),pilotThirdReady()) else ru.keyquest.core.PilotSecond.available(secondIndex,pilotSecondCursor(),pilotSecondReady())
            if(!available){laterIntro();return}''')
patch(p,'val chosen=if(lessonTwo)ru.keyquest.core.PilotSecond.stages[secondIndex]','val chosen=if(lessonTwo)laterStages[secondIndex]')
patch(p,'val review=if(lessonTwo)secondIndex==ru.keyquest.core.PilotSecond.stages.lastIndex','val review=if(lessonTwo)secondIndex==laterStages.lastIndex')
patch(p,'else if(lessonTwo)"Пять нот · "+(secondIndex+1)+"/"+ru.keyquest.core.PilotSecond.stages.size','else if(lessonTwo)(if(lessonThree)"Музыкальные истории" else "Пять нот")+" · "+(secondIndex+1)+"/"+laterStages.size')
patch(p,'if(lessonTwo&&secondIndex==1)add(c,PilotFingerView','if(lessonTwo&&!lessonThree&&secondIndex==1)add(c,PilotFingerView')
patch(p,'pilotPrefs().edit().putInt("lesson2_cursor",maxOf(pilotSecondCursor(),secondIndex+1)).apply()','pilotPrefs().edit().putInt(laterCursorKey,maxOf(laterCursor(),secondIndex+1)).apply()',2)
patch(p,'if(review)pilotSecondIntro()else pilotStage(index+1)','if(review)laterIntro()else pilotStage(index+1)')
patch(p,'val repeatIndex=if(lessonTwo)pilotSecondOffset()+7','val repeatIndex=if(lessonThree)pilotThirdOffset()+6 else if(lessonTwo)pilotSecondOffset()+7')
patch(p,'button(c,"К уроку"){if(lessonTwo)pilotSecondIntro()else pilotIntro()}','button(c,"К уроку"){if(lessonTwo)laterIntro()else pilotIntro()}')
# The reading example is deliberately sight-first, just like its instructions.
patch(p,'if((!review&&stage.mode!="letter")||stage.mode=="echo"||rehearsal)button(c,"Послушать образец")','if((!review&&stage.mode!="letter"&&!(lessonThree&&secondIndex==2))||stage.mode=="echo"||rehearsal)button(c,"Послушать образец")')
patch(p,'            val result=ru.keyquest.core.PilotMusic.evaluate(stage,hits,tempo)\n            correction.removeAllViews()','''            val result=ru.keyquest.core.PilotMusic.evaluate(stage,hits,tempo)
            correction.removeAllViews()
            if(lessonThree&&secondIndex==2)button(correction,"Послушать после попытки"){ensureAudio(correction){pilotPlay(stage.tones,tempo)}}''')
# Pair contrasting examples with the first lesson-3 concept; no grading.
patch(p,'        if(!rehearsal&&index in listOf(0,2,4)){','''        if(lessonThree&&secondIndex==0&&!rehearsal){
            val phrase=col()
            add(c,phrase,8)
            add(phrase,text("ПОСЛУШАЙ ВОПРОС И ОТВЕТ",15,gold,true),0)
            button(phrase,"Вопрос · движение вверх"){if(!active)ensureAudio(phrase){pilotPlay(ru.keyquest.core.PilotThird.question)}}
            button(phrase,"Ответ · возвращение"){if(!active)ensureAudio(phrase){pilotPlay(ru.keyquest.core.PilotThird.answer)}}
            add(phrase,text("Сравни окончания. Напой обе фразы по очереди, затем сыграй их. Это свободное знакомство с музыкальной формой.",14,muted),4)
        }
        if(!rehearsal&&index in listOf(0,2,4)){''')
test=root/"tests/CoreTest.kt"
patch(test,'    auditPilotSecond { condition,message -> ok(condition,message) }','''    auditPilotSecond { condition,message -> ok(condition,message) }
    auditPilotThird { condition,message -> ok(condition,message) }''')
with test.open("a",encoding="utf-8") as f:
    f.write(r'''
private fun auditPilotThird(ok:(Boolean,String)->Unit){
    val third=ru.keyquest.core.PilotThird
    val pilot=ru.keyquest.core.PilotMusic
    ok(third.stages.size==8,"third lesson has eight stages")
    ok((third.jacques+third.story).all{b->b.sumOf{it.beats}==4},"third lesson complete bars")
    ok(third.stages[5].tones==third.jacques.flatten(),"traditional fragment matches rehearsals")
    ok(third.jacques[0]==third.jacques[1]&&third.jacques[2]==third.jacques[3],"traditional fragment repeats phrases")
    ok(third.stages.all{s->s.tones.all{it.pitch in setOf(60,62,64,65,67)}},"third lesson only uses known notes")
    ok(!third.available(0,0,false)&&third.available(0,0,true)&&!third.available(1,0,true),"third lesson progression")
    for(s in third.stages){
        var time=0L
        val hits=s.tones.map{t->val hit=ru.keyquest.core.PilotMusic.Hit(t.pitch,time,t.beats*1000L-100);time+=t.beats*1000L;hit}
        ok(pilot.evaluate(s,hits).passed,"third lesson ideal "+s.title)
        ok(!pilot.evaluate(s,emptyList()).passed,"third lesson requires real notes")
        if(s.timed)ok(pilot.fragments(s).all{it.sumOf{t->t.beats}==4},"third lesson rhythm has full bars")
    }
}
''')
patch(root/"app/build.gradle.kts",'versionName = "4.0.6-pilot-five-notes"','versionName = "4.0.7-pilot-phrases"')
patch(root/"app/build.gradle.kts","versionCode = 150","versionCode = 151")
print("4.0.7: third lesson, phrase listening, traditional song fragment and independent reading.")
