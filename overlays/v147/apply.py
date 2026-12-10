from pathlib import Path
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
core=root/"core/src/main/kotlin/ru/keyquest/core"
def patch(p,old,new,count=1):
    s=p.read_text(encoding="utf-8")
    assert s.count(old)==count,(str(p),old[:150],s.count(old))
    p.write_text(s.replace(old,new),encoding="utf-8")
m=core/"PilotExtras.kt"
patch(m,'    val stages get()=all.map{it.stage}', '''    val reviews=listOf(
        Extra(8,PilotMusic.Stage("Слышу и повторяю","Повторить новый мотив без подсветки",
            "Послушай новую фразу. Можно прослушать ее повторно, но на экране не будет названий нот.",
            "Первый звук — до. Воспроизведи услышанные шесть звуков.",
            listOf(q(60),q(64),q(64),q(62),q(60),q(62)),"echo")),
        Extra(8,PilotMusic.Stage("Читаю самостоятельно","Прочитать новый такт без буквенных подписей",
            "Посмотри на положение головок нот на стане. Здесь не оценивается скорость поиска клавиш.",
            "Сыграй четыре ноты слева направо, отпуская каждую перед следующей.",
            listOf(q(62),q(60),q(64),q(62)),"score")),
        Extra(8,PilotMusic.Stage("Держу пульс","Сыграть новый двухтактовый рисунок в темпе",
            "Посмотри на длительности и мысленно отсчитай четыре доли каждого такта. Во время проверки остается метроном, но нет движущейся подсказки.",
            "Сыграй запись от начала до конца после четырех сигналов.",
            listOf(h(62),q(60),q(64),q(64),q(60),h(62)),"score",true))
    )
    val activities get()=all+reviews
    val stages get()=activities.map{it.stage}
    fun isReview(index:Int)=index in all.size until activities.size''')
patch(m,'all.getOrNull(index)?.let{cursor>=it.requiredCursor}','activities.getOrNull(index)?.let{cursor>=it.requiredCursor}')
p=app/"MainActivity.kt"
patch(p,'        button(c,"Сочини свой мотив",enabled=cursor>=3){pilotCompose()}','''        button(c,"Сочини свой мотив",enabled=cursor>=3){pilotCompose()}
        add(c,text("ГОТОВНОСТЬ К СЛЕДУЮЩЕМУ УРОКУ",17,gold,true),12)
        val reviews=ru.keyquest.core.PilotExtras.reviews
        val reviewOffset=ru.keyquest.core.PilotExtras.all.size
        val mastered=reviews.indices.count{pilotPrefs().getBoolean("extra_"+(reviewOffset+it),false)}
        bar(c,mastered,reviews.size)
        add(c,text(if(mastered==reviews.size)"Все три самостоятельные проверки выполнены." else "После мини-концерта проверь слух, чтение нот и ритм на новом материале.",15),4)
        for((i,extra) in reviews.withIndex()){
            val extraId=reviewOffset+i
            val passed=pilotPrefs().getBoolean("extra_"+extraId,false)
            add(c,text(extra.stage.title+if(passed)" ✓" else "",16,white,true),6)
            button(c,if(passed)"Повторить проверку" else "Проверить навык",enabled=cursor>=8){pilotStage(pilotStages.size+extraId)}
        }
        if(cursor==8&&mastered<reviews.size) add(c,text("Основной урок пройден. Самостоятельная проверка ещё не завершена.",14,muted),4)''')
patch(p,'        val chosen=if(optional)ru.keyquest.core.PilotExtras.stages[extraIndex] else pilotStages[index]','''        val chosen=if(optional)ru.keyquest.core.PilotExtras.stages[extraIndex] else pilotStages[index]
        val review=optional&&ru.keyquest.core.PilotExtras.isReview(extraIndex)''')
patch(p,'if(optional)"Музыкальная мастерская" else "Первая музыка','if(review)"Самостоятельная проверка" else if(optional)"Музыкальная мастерская" else "Первая музыка')
patch(p,'if(stage.mode=="score")add(c,text("Аппликатура этой пьесы:', 'if(stage.mode=="score"&&(!review||rehearsal))add(c,text("Аппликатура этой пьесы:')
patch(p,'if(index==pilotStages.lastIndex&&!rehearsal)', 'if((index==pilotStages.lastIndex||review)&&!rehearsal)',2)
patch(p,'        button(c,"Послушать образец"){if(!active)ensureAudio(c){pilotPlay(stage.tones,tempo)}}','''        if(!review||stage.mode=="echo"||rehearsal)button(c,"Послушать образец"){if(!active)ensureAudio(c){pilotPlay(stage.tones,tempo)}}''')
# Keep answer-revealing rehearsal out of independent reading/rhythm checks;
# send learners to the corresponding teaching activity instead.
patch(p,'if(stage.timed&&!rehearsal){','if(stage.timed&&!rehearsal&&!review){',2)
patch(p,'if(failures>=2&&!rehearsal&&stage.timed){','if(failures>=2&&!rehearsal&&stage.timed&&!review){')
patch(p,'                failures++\n                val problem=', '''                failures++
                if(review){
                    val repeatIndex=when(extraIndex-ru.keyquest.core.PilotExtras.all.size){0->2;1->4;else->5}
                    add(correction,text("Если навык пока не получается, повтори учебный пример и вернись к проверке.",15),0)
                    button(correction,"Повторить учебное упражнение",true){pilotStage(repeatIndex)}
                }
                val problem=''')
# Do not display target answers after a failed independent assessment.
patch(p,'if(problem!=null){','if(problem!=null&&!review){')
# Move the growing pilot checks outside the JVM main method.
test=root/"tests/CoreTest.kt"
s=test.read_text(encoding="utf-8")
a=s.index("    val pilot=ru.keyquest.core.PilotMusic")
last='        if(stage.timed)ok(!pilot.evaluate(stage,hits.map{it.copy(onset=it.onset+600)}).passed,"pilot rejects wrong timing")\n    }'
b=s.index(last,a)+len(last)
block=s[a:b]
assert "pilot.firstIssue" in block and "extras.all.size==5" in block
block+= '''
    run{
        val review=ru.keyquest.core.PilotExtras
        ok(review.reviews.size==3,"three independent skill checks")
        ok(review.reviews.all{it.requiredCursor==8},"review after mini concert")
        ok(!review.available(5,7)&&review.available(5,8),"review prerequisite")
        ok(review.reviews.all{it.stage.tones.all{t->t.pitch in setOf(60,62,64)}},"review uses introduced pitches")
        ok(review.reviews[1].stage.mode=="score"&&!review.reviews[1].stage.timed,"reading without timed gate")
        ok(review.reviews[2].stage.timed&&pilot.fragments(review.reviews[2].stage).size==2,"two-bar rhythm review")
        for(e in review.reviews){
            var t=0L
            val hits=e.stage.tones.map{n->val h=ru.keyquest.core.PilotMusic.Hit(n.pitch,t,n.beats*1000L-100);t+=n.beats*1000L;h}
            ok(pilot.evaluate(e.stage,hits).passed,"review ideal "+e.stage.title)
            ok(!pilot.evaluate(e.stage,emptyList()).passed,"review cannot pass without performance")
        }
    }
'''
s=s[:a]+'    auditPilotMusic { condition,message -> ok(condition,message) }'+s[b:]+'\nprivate fun auditPilotMusic(ok:(Boolean,String)->Unit){\n'+block+'\n}\n'
test.write_text(s,encoding="utf-8")
patch(root/"app/build.gradle.kts",'versionName = "4.0.4-pilot-workshop"','versionName = "4.0.5-pilot-mastery"')
patch(root/"app/build.gradle.kts","versionCode = 148","versionCode = 149")
print("4.0.5: three independent checks, targeted review and separate test function.")
