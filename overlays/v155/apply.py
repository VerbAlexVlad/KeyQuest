from pathlib import Path
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
p=app/"MainActivity.kt"
s=p.read_text(encoding="utf-8")
def method(name,new):
    global s
    a=s.index("    private fun "+name+"(")
    b=s.index("\n    private ",a+10)
    s=s[:a]+new.rstrip()+"\n"+s[b:]
def replace(old,new):
    global s
    assert s.count(old)==1,(old[:120],s.count(old))
    s=s.replace(old,new)
method("pilotIntro",'''    private fun pilotIntro(){
        routedPage({pilotIntro()},true,"pilotIntro","Твоя первая музыка","KEY QUEST 4.0 · урок 1")
        val c=card()
        val cursor=pilotCursor()
        val extras=ru.keyquest.core.PilotExtras
        val reviewOffset=extras.all.size
        val mastered=extras.reviews.indices.count{pilotPrefs().getBoolean("extra_"+(reviewOffset+it),false)}
        val currentReview=extras.reviews.indices.firstOrNull{!pilotPrefs().getBoolean("extra_"+(reviewOffset+it),false)}
        add(c,text("ТВОЙ ПРОГРЕСС · "+(cursor+mastered)+"/"+(pilotStages.size+extras.reviews.size),14,gold,true),0)
        bar(c,cursor+mastered,pilotStages.size+extras.reviews.size)
        if(cursor<pilotStages.size){
            val stage=pilotStages[cursor]
            add(c,text(stage.title,24,white,true),10)
            if(cursor==0){
                val keyboard=KeyboardView(this,60,71,true)
                keyboard.pressed=setOf(60)
                add(c,keyboard,8,138)
                add(c,text("До (C) — белая клавиша слева от двух черных.",16),4)
            }else if(cursor==1){
                add(c,PilotFingerView(this,white,gold),8,148)
            }
            add(c,text(stage.goal,17),6)
            button(c,if(cursor==0)"Начать первое задание" else "Продолжить урок",true){pilotStage(cursor)}
        }else if(currentReview!=null){
            add(c,text("Проверим, чему ты научился",23,white,true),8)
            add(c,text(extras.reviews[currentReview].stage.title,19,gold,true),4)
            add(c,text("Проверка "+(mastered+1)+" из "+extras.reviews.size,15,muted),4)
            button(c,"Начать проверку",true){pilotStage(pilotStages.size+reviewOffset+currentReview)}
        }else{
            add(c,text("Урок пройден!",25,green,true),8)
            add(c,text("Ты сыграл первую пьесу и прошел три проверки навыков.",16),4)
            button(c,"Следующий урок",true){pilotSecondIntro()}
        }
        button(c,"Послушать итоговую пьесу"){ensureAudio(c){pilotPlay(ru.keyquest.core.PilotMusic.bars.flatten())}}
        val repeat=col()
        button(c,"Повторение и мастерская"){repeat.visibility=if(repeat.visibility==View.GONE)View.VISIBLE else View.GONE}
        add(c,repeat,4);repeat.visibility=View.GONE
        for(i in 0 until cursor){
            button(repeat,(i+1).toString()+". "+pilotStages[i].title){pilotStage(i)}
        }
        for((i,extra) in extras.all.withIndex()){
            if(extras.available(i,cursor))button(repeat,extra.stage.title){pilotStage(pilotStages.size+i)}
        }
        if(cursor>=3)button(repeat,"Сочини свой мотив"){pilotCompose()}
        for(i in extras.reviews.indices){
            if(pilotPrefs().getBoolean("extra_"+(reviewOffset+i),false))
                button(repeat,extras.reviews[i].stage.title){pilotStage(pilotStages.size+reviewOffset+i)}
        }
        if(cursor==0)add(repeat,text("Дополнительные задания откроются по мере обучения.",14,muted),4)
        button(c,"В миры"){home()}
    }
    private fun compactPilotOverview(stages:List<ru.keyquest.core.PilotMusic.Stage>,cursor:Int,offset:Int,
        preview:List<ru.keyquest.core.PilotMusic.Tone>,next:(()->Unit)?){
        val c=card()
        add(c,text("ТВОЙ ПРОГРЕСС · "+cursor+"/"+stages.size,14,gold,true),0)
        bar(c,cursor,stages.size)
        if(cursor<stages.size){
            val stage=stages[cursor]
            add(c,text(stage.title,24,white,true),10)
            if(stage.mode=="guided"||stage.mode=="letter"){
                val keyboard=KeyboardView(this,60,72,true)
                if(stage.mode=="guided")keyboard.pressed=setOf(stage.tones.first().pitch)
                add(c,keyboard,8,136)
            }else if(stage.timed&&cursor!=stages.lastIndex){
                val firstBar=ru.keyquest.core.PilotMusic.fragments(stage).first()
                add(c,PilotTimeView(this,firstBar,60,white,gold,green,0xffd69a52.toInt()),8,138)
            }
            add(c,text(stage.goal,17),6)
            button(c,if(cursor==0)"Начать задание" else "Продолжить урок",true){pilotStage(offset+cursor)}
        }else{
            add(c,text("Урок пройден!",25,green,true),8)
            if(next!=null)button(c,"Следующий урок",true){next.invoke()}
            else add(c,text("Следующий урок нового курса еще готовится.",15,muted),4)
        }
        button(c,"Послушать итоговую пьесу"){ensureAudio(c){pilotPlay(preview)}}
        if(cursor>0){
            val repeat=col()
            button(c,"Повторить пройденное"){repeat.visibility=if(repeat.visibility==View.GONE)View.VISIBLE else View.GONE}
            add(c,repeat,4);repeat.visibility=View.GONE
            for(i in 0 until cursor)button(repeat,(i+1).toString()+". "+stages[i].title){pilotStage(offset+i)}
        }
        button(c,"В миры"){home()}
    }''')
# Keep screen names and prerequisites unchanged, but use the same compact layout for all seven.
names=[
("Second","Пять нот — целый музыкальный мир",2,"piece.flatten()","pilotThirdIntro()"),
("Third","Музыкальные истории",3,"jacques.flatten()","pilotFourthIntro()"),
("Fourth","Музыкальное время",4,"piece.flatten()","pilotFifthIntro()"),
("Fifth","Музыка в движении",5,"march.flatten()","pilotSixthIntro()"),
("Sixth","Между ударами",6,"piece.flatten()","pilotSeventhIntro()"),
("Seventh","Играем на «и»",7,"piece.flatten()",None)]
for i,(name,title,number,preview,next_call) in enumerate(names):
    previous="pilotIntro()" if i==0 else "pilot"+names[i-1][0]+"Intro()"
    next_expr="{"+next_call+"}" if next_call else "null"
    method("pilot"+name+"Intro",'''    private fun pilot%sIntro(){
        if(!pilot%sReady()){%s;return}
        routedPage({pilot%sIntro()},true,"pilot%sIntro","%s","KEY QUEST 4.0 · урок %d")
        compactPilotOverview(ru.keyquest.core.Pilot%s.stages,pilot%sCursor(),pilot%sOffset(),
            ru.keyquest.core.Pilot%s.%s,%s)
    }'''%(name,name,previous,name,name,title,number,name,name,name,name,preview,next_expr))
# Simplify the active exercise, preserve all grading and rehearsal logic.
a=s.index("    private fun pilotStage(")
b=s.index("\n    private ",a+10)
part=s[a:b]
def stage_patch(old,new,count=1):
    global part
    assert part.count(old)==count,(old[:100],part.count(old))
    part=part.replace(old,new)
stage_patch('        add(c,text("ЗАЧЕМ ЭТО НУЖНО",14,gold,true),0);add(c,text(stage.goal,20,white,true))\n        add(c,text(stage.explanation,17),8)',
'''        val position=if(lessonTwo)secondIndex+1 else if(optional)extraIndex+1 else index+1
        val totalSteps=if(lessonTwo)laterStages.size else if(optional)ru.keyquest.core.PilotExtras.activities.size else pilotStages.size
        bar(c,position-1,totalSteps)
        add(c,text(stage.goal,20,white,true),6)
        if(index==0&&!rehearsal){
            val closeup=KeyboardView(this,60,71,true)
            closeup.pressed=setOf(60)
            add(c,closeup,8,140)
            add(c,text("До (C): белая клавиша сразу слева от двух черных.",16,gold,true),4)
            add(c,text("Найди такую же клавишу в середине синтезатора. Справа звуки выше, слева ниже.",15),4)
        }else add(c,text(stage.explanation,16),6)''')
stage_patch('val feedback=text("Подключи инструмент и нажми Старт.",16);add(c,feedback,8)',
'''val feedback=text(if(midi.ready)"Инструмент подключен. Нажми «Играть»." else "Подключи MIDI, затем нажми «Играть».",16);add(c,feedback,8)''')
# Keep next disabled for tests and hidden until a successful attempt.
stage_patch('        val correction=col()','        next.visibility=View.GONE\n        val correction=col()')
stage_patch('next.isEnabled=true;next.alpha=1f','next.isEnabled=true;next.alpha=1f;next.visibility=View.VISIBLE')
# The previous failure/reset paths must not leave the next action visible.
part=part.replace('next.isEnabled=false','next.isEnabled=false;next.visibility=View.GONE')
# Keep sound demo easy to find, move nonessential experiments and practice modes
# after the main action and behind one expandable button.
start=part.index('        if(lessonSeven&&secondIndex in 0..1&&!rehearsal){')
end=part.index('        button(c,if(stage.timed)"Старт · "+tempo+" BPM" else "Старт",true)',start)
optional=part[start:end]
sample_lines=[line for line in optional.splitlines(keepends=True) if 'button(c,"Послушать образец")' in line]
assert len(sample_lines)==1
sample=sample_lines[0]
optional=optional.replace(sample,"")
optional=optional.replace("add(c,","add(more,").replace("button(c,","button(more,")
part=part[:start]+sample+part[end:]
part=part.replace('button(c,if(stage.timed)"Старт · "+tempo+" BPM" else "Старт",true)','button(c,if(stage.timed)"Играть · "+tempo+" BPM" else "Играть",true)',1)
end=part.index('        pilotInput={event->')
part=part[:end]+'''        // A single primary action, then the optional practice tools.
        c.removeView(next)
        c.addView(next)
        val more=col()
        button(c,"Дополнительные примеры и репетиции"){more.visibility=if(more.visibility==View.GONE)View.VISIBLE else View.GONE}
        add(c,more,4);more.visibility=View.GONE
'''+optional+part[end:]
# Remove the empty expandable row where no optional tools were generated.
part=part.replace('button(c,"Дополнительные примеры и репетиции"){more.visibility=if(more.visibility==View.GONE)View.VISIBLE else View.GONE}',
'val moreToggle=button(c,"Дополнительные примеры и репетиции"){more.visibility=if(more.visibility==View.GONE)View.VISIBLE else View.GONE}')
part=part.replace('        pilotInput={event->','        if(more.childCount==0)moreToggle.visibility=View.GONE\n        pilotInput={event->',1)
s=s[:a]+part+s[b:]
p.write_text(s,encoding="utf-8")
# Verify the short entry on an actual view hierarchy without changing progress.
test=root/"app/src/androidTest/java/ru/keyquest/app/GlossaryNavigationTest.kt"
t=test.read_text(encoding="utf-8")
i=t.rfind("}")
t=t[:i]+r'''
    @Test fun firstLessonStartsWithOneClearAction(){
        ActivityScenario.launch(MainActivity::class.java).use{scenario->
            scenario.onActivity{activity->
                activity.getSharedPreferences("keyquest_4_pilot",android.content.Context.MODE_PRIVATE).edit().clear().commit()
                val intro=MainActivity::class.java.getDeclaredMethod("pilotIntro").apply{isAccessible=true}
                intro.invoke(activity)
                fun walk(v:View):Sequence<View> = sequence{
                    if(v.visibility==View.VISIBLE){
                        yield(v)
                        if(v is ViewGroup)for(i in 0 until v.childCount)yieldAll(walk(v.getChildAt(i)))
                    }
                }
                val root=activity.findViewById<View>(android.R.id.content)
                val buttons=walk(root).filterIsInstance<android.widget.Button>().toList()
                assertFalse(buttons.any{it.text.toString().startsWith("После упражнения")})
                assertFalse(buttons.any{it.text.toString()=="Проверить навык"})
                buttons.first{it.text.toString()=="Начать первое задание"}.performClick()
                val f=MainActivity::class.java.getDeclaredField("screen").apply{isAccessible=true}
                assertEquals("pilotStage",f.get(activity))
                val current=activity.findViewById<View>(android.R.id.content)
                assertTrue(walk(current).any{it is KeyboardView})
                assertTrue(walk(current).filterIsInstance<android.widget.Button>().any{it.text.toString()=="Играть"})
                assertFalse(walk(current).filterIsInstance<android.widget.Button>().any{it.text.toString()=="Следующее упражнение"})
            }
        }
    }
'''+t[i:]
test.write_text(t,encoding="utf-8")
g=root/"app/build.gradle.kts"
v=g.read_text(encoding="utf-8")
assert 'versionName = "4.0.12-offbeat"' in v and "versionCode = 156" in v
g.write_text(v.replace('versionName = "4.0.12-offbeat"','versionName = "4.0.13-guided-ui"').replace("versionCode = 156","versionCode = 157"),encoding="utf-8")
print("4.0.13: compact lesson entry, visible current task, hidden extras, guided progression.")
