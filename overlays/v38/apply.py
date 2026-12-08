from pathlib import Path
import shutil
root=Path("KeyQuest-v2.0")
core=root/"core/src/main/kotlin/ru/keyquest/core"
app=root/"app/src/main/java/ru/keyquest/app"
shutil.copyfile("overlays/v38/GuidedExpression.kt",core/"GuidedExpression.kt")
shutil.copyfile("overlays/v38/ExpressionTimelineView.kt",app/"ExpressionTimelineView.kt")
def patch(path,old,new):
    s=path.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(path),old[:150],s.count(old))
    path.write_text(s.replace(old,new),encoding="utf-8")
patch(core/"GuidedExpression.kt","exercise(Academy.lesson(s).practice!!,p[7])","exercise(ExpressionCourse.lessons.first{it.skill==s}.practice!!,p[7])")
patch(core/"GuidedCourse.kt"," + GuidedHarmony.lessons"," + GuidedHarmony.lessons + GuidedExpression.lessons")
p=app/"MainActivity.kt"
patch(p,"val harmonicFigures=GuidedHarmony.figures(s,index)","val harmonicFigures=GuidedHarmony.figures(s,index)\n        val expressiveFigures=GuidedExpression.figures(s,index)")
patch(p,"if(harmonicFigures.isNotEmpty())guidedHarmonyFigures(c,s,index,harmonicFigures)","if(harmonicFigures.isNotEmpty())guidedHarmonyFigures(c,s,index,harmonicFigures)\n        if(expressiveFigures.isNotEmpty())guidedExpressionFigures(c,s,index,expressiveFigures)")
patch(p,"    private fun guidedHarmonyFigures(parent:LinearLayout,s:Skill,index:Int,figures:List<GuidedHarmony.Figure>){",'''    private fun guidedExpressionFigures(parent:LinearLayout,s:Skill,index:Int,figures:List<GuidedExpression.Figure>){
        for(f in figures){
            val item=col().apply{
                background=CastleSkin.panel(panel,palette.outline,radius=dp(12).toFloat())
                setPadding(dp(14),dp(12),dp(14),dp(14))
            }
            add(item,text(f.caption,16,gold,true).apply{setLineSpacing(dp(2).toFloat(),1f)},0)
            val all=f.tones.flatMap{it.notes}
            val low=(all.minOrNull()!!/12*12).coerceAtLeast(Notes.LOW)
            var high=maxOf(low+12,all.maxOrNull()!!).coerceAtMost(Notes.HIGH)
            if(Notes.isBlack(high)&&high<Notes.HIGH)high++
            val keys=KeyboardView(this,low,high,true)
            keys.pressed=all.toSet();add(item,keys,8,105)
            add(item,text(f.tones.joinToString(" → "){t->t.notes.joinToString(" + "){Notes.label(it)}},14,white,true),6)
            val timeline=ExpressionTimelineView(this,f)
            add(item,timeline,8,if(f.pedal.isEmpty())115 else 155)
            add(item,text("Длина золотой полосы — время удержания клавиши. Высота полосы — скорость атаки Velocity (не децибелы). Зелёная дорожка педали, если есть, показывает её нажатое состояние.",12,muted).apply{setLineSpacing(dp(2).toFloat(),1f)},5)
            val status=text("Готово к прослушиванию.",13,muted);add(item,status,8)
            button(item,"Послушать пример",true){
                ensureAudio(item){
                    stopLab();val token=labToken;val start=System.nanoTime()+120_000_000L
                    var cursor=0L
                    for((i,t) in f.tones.withIndex()){
                        val onset=cursor;val from=start+onset*1_000_000L
                        at(from,token){
                            keys.pressed=t.notes.toSet();timeline.active=i
                            status.text="Звук "+(i+1)+" из "+f.tones.size+" · Velocity "+t.velocity
                            val streams=t.notes.map{audio.note(it,t.velocity)}
                            val release=onset+t.hold
                            // Approximate audible sustain only; physical key hold remains unchanged in the diagram.
                            val down=f.pedal.lastOrNull{it.ms<=release}?.down==true
                            val until=if(down)f.pedal.firstOrNull{it.ms>release&&!it.down}?.ms?:release else release
                            at(start+release*1_000_000L,token){if(timeline.active==i)keys.pressed=emptySet()}
                            at(start+until*1_000_000L,token){streams.forEach{audio.stop(it)}}
                        }
                        cursor+=t.slot
                    }
                    at(start+cursor*1_000_000L,token){keys.pressed=all.toSet();timeline.active=-1;status.text="Пример закончился. Повтори действие на Casio."}
                }
            }
            if(f.pedal.isNotEmpty())add(item,text("Прослушивание лишь приблизительно имитирует сустейн. Настоящее звучание педали проверь на WK-240.",12,muted),4)
            if(s==Skill.DYN&&index==1){
                add(item,WkPanelView(this,"FUNCTION","1","Touch"),8,194)
                add(item,text("1. FUNCTION: открываем настройки.",14,white,true),5)
                add(item,WkPanelView(this,"4|6","1","Touch"),8,194)
                add(item,text("2. Цифрами 4 и 6 находим Touch.",14,white,true),5)
                add(item,WkPanelView(this,"−|+","1","Touch"),8,194)
                add(item,text("3. Минусом или плюсом выбираем 1. Выходим FUNCTION.",14,white,true),5)
                button(item,"Проверить Velocity в диагностике"){diagnostics()}
            }
            if(s==Skill.PEDAL&&index==2){
                for((target,caption,display) in listOf(Triple("FUNCTION","Открой FUNCTION.","OTHER"),Triple("4|6","Выбери OTHER.","OTHER"),Triple("9","Нажми 9 (ENTER).","Jack"),Triple("4|6","Найди Jack.","Jack"),Triple("−|+","Выбери SUS, затем выйди FUNCTION.","Jack"))){
                    add(item,WkPanelView(this,target,"SUS",display),8,194)
                    add(item,text(caption,14,white,true),5)
                }
                button(item,"Проверить CC64 в диагностике"){diagnostics()}
            }
            add(parent,item,10)
        }
    }
    private fun guidedHarmonyFigures(parent:LinearLayout,s:Skill,index:Int,figures:List<GuidedHarmony.Figure>){''')
patch(p,'            in HarmonyCourse.skills->{','''            in ExpressionCourse.skills->{
                val practice=Academy.lesson(s).practice
                add(c,text("Сначала послушай пример урока и повтори самостоятельно. В слуховом зачёте подсказки скрыты до ответа; в исполнительском оцениваются конкретные MIDI-события, а не музыкальность целиком.",16),0)
                button(c,"Повторить примеры урока"){guidedExpressionPractice(s)}
                when{
                    practice in EarTraining.choices->{
                        add(c,text("8 слуховых заданий. Сначала прослушай до конца, затем выбери ответ. Для зачёта нужно не менее 7 из 8.",15))
                        button(c,"Начать слуховой зачёт",true){advancedEar(requireNotNull(practice))}
                    }
                    practice==Practice.EAR_PICK->{
                        add(c,text("8 фраз по четыре ноты. В каждой одно прослушивание. Первый звук C4, затем повтори точные клавиши в правильном порядке. Ритм не оценивается.",15))
                        button(c,"Подбор на Casio",true,midi.ready){earPick(List(8){EarTraining.melody()})}
                    }
                    practice in ExpressionTraining.practices->{
                        val t=ExpressionTraining.task(requireNotNull(practice))
                        add(c,text(t.instruction,16,gold,true))
                        add(c,text("60 BPM, четыре счётные доли перед началом. Итог — минимум технических оценок, нужно не менее 85%. Перед стартом отпусти все клавиши и педаль.",15))
                        button(c,"Исполнительский зачёт",true,midi.ready){expressionRun(practice)}
                    }
                    else->{
                        add(c,text("Самостоятельная практика. Приложение не оценивает голос, внутренний слух, фразировку или художественное rubato автоматически.",14,muted))
                        if(s in listOf(Skill.PHRASE,Skill.RUBATO))button(c,"Записать и сравнить в студии"){studioHome()}
                    }
                }
                if(practice!=null&&Academy.lesson(s).midiRequired&&!midi.ready)button(c,"Подключение и диагностика"){diagnostics()}
            }
            in HarmonyCourse.skills->{''')
patch(p,"    private fun guidedHarmonyPractice(s:Skill){",'''    private fun guidedExpressionPractice(s:Skill){
        page("guidedExpressionPractice",s.title,"Учебные примеры · без начисления баллов")
        val c=card()
        add(c,text("Послушай и повтори. В слуховых упражнениях сначала попробуй слушать, не глядя на клавиши; затем проверь рисунок.",15),0)
        for(i in GuidedExpression.lessons.getValue(s).indices){
            add(c,text(GuidedExpression.lessons.getValue(s)[i].title,18,gold,true),10)
            guidedExpressionFigures(c,s,i,GuidedExpression.figures(s,i))
        }
        val p=Academy.lesson(s).practice
        when{
            p in EarTraining.choices->button(body,"Слуховой зачёт",true){advancedEar(requireNotNull(p))}
            p==Practice.EAR_PICK->button(body,"Подбор на Casio",true,midi.ready){earPick(List(8){EarTraining.melody()})}
            p in ExpressionTraining.practices->button(body,"Исполнительский зачёт",true,midi.ready){expressionRun(requireNotNull(p))}
        }
        button(body,"К уроку"){guidedStart(s)}
    }
    private fun guidedHarmonyPractice(s:Skill){''')
t=p.read_text(encoding="utf-8")
old="if(s in Beginner.worlds[1]||s in Beginner.worlds[2]||s in HandsCourse.skills||s in HarmonyCourse.skills)button(c,"
assert t.count(old)==2
p.write_text(t.replace(old,"if(s in Beginner.worlds[1]||s in Beginner.worlds[2]||s in HandsCourse.skills||s in HarmonyCourse.skills||s in ExpressionCourse.skills)button(c,"),encoding="utf-8")
# After responding to a listening question reveal its actual sounds, not a generic answer.
patch(p,'add(c,text(if(ok)"Верно" else "Правильно: $'+'{t.answer}",17,if(ok)green else red));button(c,"Далее",true)', '''add(c,text(if(ok)"Верно!" else "Правильный ответ: $'''+'{t.answer}'+'''",17,if(ok)green else red))
            val figure=GuidedExpression.Figure(t.sounds.map{g->GuidedExpression.Tone(g.notes,g.ms,(g.ms-35).coerceAtLeast(100),80)},"Разбор только что услышанного примера")
            val all=figure.tones.flatMap{it.notes};val low=(all.minOrNull()!!/12*12).coerceAtLeast(Notes.LOW);val high=maxOf(low+12,all.maxOrNull()!!).coerceAtMost(Notes.HIGH)
            val k=KeyboardView(this,low,high,true);k.pressed=all.toSet();add(c,k,8,100)
            add(c,text(figure.tones.joinToString(" → "){g->g.notes.joinToString(" + "){Notes.label(it)}},15,white,true))
            if(p==Practice.EAR_RHYTHM)add(c,ExpressionTimelineView(this,figure),6,115)
            button(c,"Далее",true)''')
patch(p,'button(body,"Повторить"){advancedEar(p)};button(body,"Слух и выразительность"){expressionMenu()}','''button(body,"Повторить"){advancedEar(p)}
                ExpressionCourse.lessons.firstOrNull{it.practice==p}?.let{l->button(body,"Разобрать примеры урока"){guidedExpressionPractice(l.skill)}}
                if(saved&&score>=85)button(body,"Продолжить обучение",true){home()}
                button(body,"Слух и выразительность"){expressionMenu()}''')
patch(p,'button(body,"Повторить"){earPick(List(8){EarTraining.melody()})};button(body,"Лаборатория"){expressionMenu()}','''button(body,"Повторить"){earPick(List(8){EarTraining.melody()})};button(body,"Разобрать примеры"){guidedExpressionPractice(Skill.EAR_PICK)};if(saved&&score>=85)button(body,"Продолжить обучение",true){home()};button(body,"Лаборатория"){expressionMenu()}''')
patch(p,'else{button(c,"Повторить",true){expressionRun(p)};button(c,"Лаборатория"){expressionMenu()};button(c,"Академия"){academyHome()}}','''else{
            if(saved&&r.evidence>=85)button(c,"Продолжить обучение",true){home()}
            ExpressionCourse.lessons.firstOrNull{it.practice==p}?.let{l->button(c,"Разобрать примеры урока"){guidedExpressionPractice(l.skill)}}
            button(c,"Повторить",true){expressionRun(p)};button(c,"Лаборатория"){expressionMenu()};button(c,"Академия"){academyHome()}
        }''')
# Add actionable explanations to expression results.
patch(p,'        if(played.isNotEmpty())button(c,"Прослушать последнюю попытку (без педали)")','''        if(theory==null){
            val advice=mutableListOf<String>()
            if(r.pitch<85)advice.add("Ноты: сыграй каждую клавишу отдельно, сверь октаву с примером.")
            if(r.rhythm<85)advice.add("Ритм: считай вслух и нажимай на щелчок метронома, сначала без выразительности.")
            if(r.hold<85)advice.add(if(p==Practice.STACCATO)"Удержание: отпускай примерно через треть секунды." else "Удержание: сравни длительность с полосами учебного примера.")
            if(r.expressive<85)advice.add(when(p){Practice.DYN->"Динамика: две тихие атаки должны быть слабее обеих громких минимум на 15 Velocity.";Practice.CRESC,Practice.INTERPRET->"Динамика: проверяй изменение Velocity между соседними нотами, минимум 5. В интерпретации также следи за связностью.";Practice.DYN_ACCENT->"Акценты: выдели первую и третью ноты, разница минимум 12.";else->"Связность: не оставляй длинных промежутков между звуками."})
            if(r.pedal<85)advice.add("Педаль: проверь CC64 в диагностике и последовательность нажатий. Если педаль не предусмотрена, оставь её отпущенной.")
            if(advice.isNotEmpty()){add(c,text("Что исправить",16,gold,true),8);for(a in advice)add(c,text(a,14),4)}
        }
        if(played.isNotEmpty())button(c,"Прослушать последнюю попытку (без педали)")''')
test=root/"tests/CoreTest.kt"
patch(test,'GuidedCourse.lessons.keys.toList()==Beginner.worlds.flatten()+HandsCourse.skills+HarmonyCourse.skills,"guided course covers first six worlds in order"','GuidedCourse.lessons.keys.toList()==Beginner.worlds.flatten()+HandsCourse.skills+HarmonyCourse.skills+ExpressionCourse.skills,"guided course covers first eight worlds in order"')
patch(test,'it.size==480&&it.map{q->q.id}.distinct().size==480},"480 unique guided questions"','it.size==640&&it.map{q->q.id}.distinct().size==640},"640 unique guided questions"')
s=test.read_text(encoding="utf-8")
idx=s.rfind("    println(")
assert idx>0
s=s[:idx]+'''    ok(GuidedExpression.lessons.keys.toList()==ExpressionCourse.skills,"20 ear and expression lessons authored in order")
    val expressiveFigures=ExpressionCourse.skills.flatMap{s->GuidedExpression.lessons.getValue(s).indices.flatMap{i->GuidedExpression.figures(s,i)}}
    ok(expressiveFigures.size==80,"80 new guided sound examples")
    ok(expressiveFigures.all{f->f.totalMs>0&&f.tones.all{t->t.hold in 100..t.slot&&t.velocity in 1..127&&t.notes.all{it in Notes.LOW..Notes.HIGH}}},"guided sound data and durations valid")
    ok(expressiveFigures.all{f->f.pedal.all{it.ms in 0..f.totalMs}&&f.pedal.zipWithNext().all{(a,b)->a.ms<b.ms&&a.down!=b.down}&&(f.pedal.isEmpty()||!f.pedal.last().down)},"pedal demonstration events alternate and end released")
    ok(ExpressionCourse.lessons.filter{it.practice in ExpressionTraining.practices}.all{l->val t=ExpressionTraining.task(l.practice!!);GuidedExpression.figures(l.skill,3).single().let{f->var cursor=0L;f.tones.size==t.notes.size&&f.pedal==t.pedals&&f.tones.zip(t.notes).all{(g,n)->val same=g.notes==listOf(n.note)&&g.hold==n.durationMs&&cursor==n.startMs;cursor+=g.slot;same}}},"last expression study figures match assessed note and pedal data")
    ok(ExpressionCourse.skills.all{s->GuidedCourse.exam(s,Random(11)).all{q->q.explanation in GuidedExpression.lessons.getValue(s).map{it.remember}}},"ear and expression exams linked to authored rules")
    ok(Challenge.values().all{b->Game.questions(b,Random(17)).filter{it.skill in ExpressionCourse.skills}.all{it.id.startsWith("guided_")}},"ear and expression boss questions use guided bank")
'''+s[idx:]
test.write_text(s,encoding="utf-8")
gradle=root/"app/build.gradle.kts"
patch(gradle,'versionName = "3.7.0-guide-preview1"','versionName = "3.8.0-guide-preview1"')
patch(gradle,"versionCode = 25","versionCode = 26")
print("Worlds 7–8: 20 guided lessons, 80 examples, 160 questions, post-answer diagrams and targeted MIDI feedback")
