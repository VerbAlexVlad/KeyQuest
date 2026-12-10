from pathlib import Path
import shutil
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
core=root/"core/src/main/kotlin/ru/keyquest/core"
shutil.copyfile("overlays/v148/PilotSecond.kt",core/"PilotSecond.kt")
def patch(p,old,new,count=1):
    s=p.read_text(encoding="utf-8")
    assert s.count(old)==count,(str(p),old[:150],s.count(old))
    p.write_text(s.replace(old,new),encoding="utf-8")
p=app/"MainActivity.kt"
patch(p,'    private fun pilotCursor()=pilotPrefs().getInt("cursor",0).coerceIn(0,pilotStages.size)', '''    private fun pilotCursor()=pilotPrefs().getInt("cursor",0).coerceIn(0,pilotStages.size)
    private fun pilotSecondReady()=pilotCursor()==pilotStages.size&&ru.keyquest.core.PilotExtras.reviews.indices.all{
        pilotPrefs().getBoolean("extra_"+(ru.keyquest.core.PilotExtras.all.size+it),false)
    }
    private fun pilotSecondCursor()=pilotPrefs().getInt("lesson2_cursor",0).coerceIn(0,ru.keyquest.core.PilotSecond.stages.size)
    private fun pilotSecondOffset()=pilotStages.size+ru.keyquest.core.PilotExtras.activities.size
    private fun pilotSecondIntro(){
        if(!pilotSecondReady()){pilotIntro();return}
        routedPage({pilotSecondIntro()},true,"pilotSecondIntro","Пять нот — целый музыкальный мир","KEY QUEST 4.0 · урок 2")
        val c=card()
        add(c,text("Сегодня ты расширишь диапазон правой руки до пяти нот, научишься узнавать C, D, E, F и G, прочитаешь фа и соль и сыграешь новую пьесу. Понадобится примерно 30–40 минут. Можно разделить занятие на несколько дней.",17),0)
        val stages=ru.keyquest.core.PilotSecond.stages
        val cursor=pilotSecondCursor()
        bar(c,cursor,stages.size)
        button(c,"Послушать пьесу «Лесная тропинка»"){ensureAudio(c){pilotPlay(ru.keyquest.core.PilotSecond.piece.flatten())}}
        for((i,stage) in stages.withIndex()){
            add(c,text((i+1).toString()+". "+stage.title+if(i<cursor)" ✓" else "",16,white,true),6)
            add(c,text(stage.goal,14,muted),2)
            if(i<=cursor)button(c,if(i==cursor)"Начать / продолжить" else "Повторить"){pilotStage(pilotSecondOffset()+i)}
        }
        if(cursor==stages.size)add(c,text("Урок 2 освоен: пьеса и самостоятельная проверка выполнены.",17,green,true),8)
        button(c,"К первому уроку"){pilotIntro()}
    }''')
patch(p,'        if(cursor==8&&mastered<reviews.size) add(c,text("Основной урок пройден. Самостоятельная проверка ещё не завершена.",14,muted),4)', '''        if(cursor==8&&mastered<reviews.size) add(c,text("Основной урок пройден. Самостоятельная проверка ещё не завершена.",14,muted),4)
        button(c,"Урок 2 · Пять нот",true,enabled=pilotSecondReady()){pilotSecondIntro()}
        if(!pilotSecondReady())add(c,text("Второй урок откроется после первого мини-концерта и трех проверок навыков.",13,muted),4)''')
patch(p,'        val optional=index>=pilotStages.size\n        val extraIndex=index-pilotStages.size\n        if(if(optional)!ru.keyquest.core.PilotExtras.available(extraIndex,pilotCursor()) else index !in pilotStages.indices||index>pilotCursor()){pilotIntro();return}\n        val chosen=if(optional)ru.keyquest.core.PilotExtras.stages[extraIndex] else pilotStages[index]\n        val review=optional&&ru.keyquest.core.PilotExtras.isReview(extraIndex)', '''        val lessonTwo=index>=pilotSecondOffset()
        val secondIndex=index-pilotSecondOffset()
        val optional=!lessonTwo&&index>=pilotStages.size
        val extraIndex=index-pilotStages.size
        if(lessonTwo){
            if(!ru.keyquest.core.PilotSecond.available(secondIndex,pilotSecondCursor(),pilotSecondReady())){pilotSecondIntro();return}
        }else if(if(optional)!ru.keyquest.core.PilotExtras.available(extraIndex,pilotCursor()) else index !in pilotStages.indices||index>pilotCursor()){pilotIntro();return}
        val chosen=if(lessonTwo)ru.keyquest.core.PilotSecond.stages[secondIndex] else if(optional)ru.keyquest.core.PilotExtras.stages[extraIndex] else pilotStages[index]
        val review=if(lessonTwo)secondIndex==ru.keyquest.core.PilotSecond.stages.lastIndex else optional&&ru.keyquest.core.PilotExtras.isReview(extraIndex)''')
patch(p,'if(review)"Самостоятельная проверка" else if(optional)"Музыкальная мастерская" else "Первая музыка · "+(index+1)+"/"+pilotStages.size', '''if(review)"Самостоятельная проверка" else if(lessonTwo)"Пять нот · "+(secondIndex+1)+"/"+ru.keyquest.core.PilotSecond.stages.size else if(optional)"Музыкальная мастерская" else "Первая музыка · "+(index+1)+"/"+pilotStages.size''')
patch(p,'        if(index==1){\n            add(c,PilotFingerView(this,white,gold),8,148)', '''        if(lessonTwo&&secondIndex==1)add(c,PilotFingerView(this,white,gold,true),8,148)
        if(index==1){
            add(c,PilotFingerView(this,white,gold),8,148)''')
patch(p,'if(stage.mode=="score"&&(!review||rehearsal))add(c,text("Аппликатура этой пьесы: C4 = 1, D4 = 2, E4 = 3. MIDI не проверяет пальцы.",14,muted),4)', '''if(stage.mode=="score"&&(!review||rehearsal))add(c,text(if(lessonTwo)"Правая рука: C4 = 1, D4 = 2, E4 = 3, F4 = 4, G4 = 5. MIDI не проверяет пальцы." else "Аппликатура этой пьесы: C4 = 1, D4 = 2, E4 = 3. MIDI не проверяет пальцы.",14,muted),4)''')
patch(p,'if(rehearsal)"К полной версии упражнения" else if(optional)"К мастерской" else if(index+1==pilotStages.size)"Завершить урок" else "Следующее упражнение"', '''if(rehearsal)"К полной версии упражнения" else if(lessonTwo&&review)"Завершить урок" else if(optional)"К мастерской" else if(index+1==pilotStages.size)"Завершить урок" else "Следующее упражнение"''')
patch(p,'            if(rehearsal)pilotStage(index)\n            else if(optional)pilotIntro()', '''            if(rehearsal)pilotStage(index)
            else if(lessonTwo){
                pilotPrefs().edit().putInt("lesson2_cursor",maxOf(pilotSecondCursor(),secondIndex+1)).apply()
                if(review)pilotSecondIntro()else pilotStage(index+1)
            }
            else if(optional)pilotIntro()''')
patch(p,'                    if(optional)pilotPrefs().edit().putBoolean("extra_"+extraIndex,true).apply()','''                    if(lessonTwo)pilotPrefs().edit().putInt("lesson2_cursor",maxOf(pilotSecondCursor(),secondIndex+1)).apply()
                    else if(optional)pilotPrefs().edit().putBoolean("extra_"+extraIndex,true).apply()''')
patch(p,'val repeatIndex=when(extraIndex-ru.keyquest.core.PilotExtras.all.size){0->2;1->4;else->5}', '''val repeatIndex=if(lessonTwo)pilotSecondOffset()+7 else when(extraIndex-ru.keyquest.core.PilotExtras.all.size){0->2;1->4;else->5}''')
patch(p,'if(!review||stage.mode=="echo"||rehearsal)button(c,"Послушать образец")','if((!review&&stage.mode!="letter")||stage.mode=="echo"||rehearsal)button(c,"Послушать образец")')
patch(p,'        button(c,"К уроку"){pilotIntro()}','        button(c,"К уроку"){if(lessonTwo)pilotSecondIntro()else pilotIntro()}')
# A five-note mapping, preserving the original three-note diagram.
finger=app/"PilotFingerView.kt"
patch(finger,'private val accent:Int):View(context)','private val accent:Int,private val five:Boolean=false):View(context)')
patch(finger,'if(i<3)accent','if(i<(if(five)5 else 3))accent')
patch(finger,'for(i in 0..2){','for(i in 0..(if(five)4 else 2)){')
patch(finger,'        label("Правая рука",255f,118f,14f,ink)', '''        if(five){
            label("Безымян.",175f,140f,10f,ink)
            label("Мизинец",225f,140f,10f,ink)
            label("Правая",310f,118f,12f,ink)
        }else label("Правая рука",255f,118f,14f,ink)''')
patch(app/"PilotTimeView.kt",'mapOf(60 to "До",62 to "Ре",64 to "Ми")','mapOf(60 to "До",62 to "Ре",64 to "Ми",65 to "Фа",67 to "Соль")')
test=root/"tests/CoreTest.kt"
patch(test,'    auditPilotMusic { condition,message -> ok(condition,message) }','''    auditPilotMusic { condition,message -> ok(condition,message) }
    auditPilotSecond { condition,message -> ok(condition,message) }''')
with test.open("a",encoding="utf-8") as f:
    f.write(r'''
private fun auditPilotSecond(ok:(Boolean,String)->Unit){
    val second=ru.keyquest.core.PilotSecond
    val pilot=ru.keyquest.core.PilotMusic
    ok(second.stages.size==9,"second lesson contains nine stages")
    ok(second.piece.size==4&&second.piece.all{b->b.sumOf{it.beats}==4},"second piece has complete measures")
    ok(second.stages[7].tones==second.piece.flatten(),"second concert matches rehearsed bars")
    ok(second.stages.all{s->s.tones.all{it.pitch in setOf(60,62,64,65,67)}},"second lesson pitches within taught position")
    ok(!second.available(0,0,false)&&second.available(0,0,true)&&!second.available(1,0,true),"second lesson prerequisite and stage gating")
    for(s in second.stages){
        var time=0L
        val hits=s.tones.map{t->val hit=pilot.Hit_PLACEHOLDER(t.pitch,time,t.beats*1000L-100);time+=t.beats*1000L;hit}
        ok(pilot.evaluate(s,hits).passed,"second lesson ideal "+s.title)
        ok(!pilot.evaluate(s,emptyList()).passed,"second lesson requires notes")
    }
}
'''.replace("pilot.Hit_PLACEHOLDER","ru.keyquest.core.PilotMusic.Hit"))
patch(root/"app/build.gradle.kts",'versionName = "4.0.5-pilot-mastery"','versionName = "4.0.6-pilot-five-notes"')
patch(root/"app/build.gradle.kts","versionCode = 149","versionCode = 150")
print("4.0.6: sequential second lesson, five-note position, letter reading and independent transfer.")
