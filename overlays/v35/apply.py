from pathlib import Path
import shutil
root=Path("KeyQuest-v2.0")
core=root/"core/src/main/kotlin/ru/keyquest/core"
app=root/"app/src/main/java/ru/keyquest/app"
shutil.copyfile("overlays/v35/GuidedNext.kt",core/"GuidedNext.kt")
def patch(path,old,new):
    s=path.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(path),old[:150],s.count(old))
    path.write_text(s.replace(old,new),encoding="utf-8")
g=core/"GuidedCourse.kt"
patch(g,"Skill.FIRST to first())","Skill.FIRST to first()) + GuidedNext.lessons")
# Retain the old optional bank and all saved IDs. Converted diagnostic sessions use the new bank.
# First reading now teaches the basic quarter note itself; full rhythm course follows in world 3.
patch(core/"Beginner.kt","setOf(Skill.READ_INTERVAL,Skill.GRAND,Skill.LENGTH)","setOf(Skill.READ_INTERVAL,Skill.GRAND)")
p=app/"MainActivity.kt"
patch(p,"val hardware=hardwareSteps(s,index)","val hardware=hardwareSteps(s,index)\n        val figures=GuidedNext.figures(s,index)")
patch(p,"if(hardware.isNotEmpty())hardwarePictures(c,hardware)","if(figures.isNotEmpty())guidedFigures(c,figures,s in Beginner.worlds[2])\n        if(hardware.isNotEmpty())hardwarePictures(c,hardware)")
patch(p,"s==Skill.FIRST&&index==2->listOf(","(s==Skill.FIRST||s==Skill.PULSE)&&index==2->listOf(")
patch(p,"    private fun lessonPictures(parent:LinearLayout,scenes:List<VisualScene>){",'''    private fun guidedFigures(parent:LinearLayout,figures:List<StudyFigure>,rhythm:Boolean){
        for((i,figure) in figures.withIndex()){
            val item=col().apply{
                background=CastleSkin.panel(panel,palette.outline,radius=dp(12).toFloat())
                setPadding(dp(14),dp(12),dp(14),dp(14))
            }
            add(item,ScoreView(this,figure.bars,showMeter=figure.showMeter),0,if(figure.bars.size==2)250 else 158)
            add(item,text(if(figures.size>1)(i+1).toString()+". "+figure.caption else figure.caption,15,white,true).apply{setLineSpacing(dp(2).toFloat(),1f)},8)
            val notes=figure.bars.flatMap{it.notes}.mapNotNull{it.pitch?.midi}.distinct()
            if(!rhythm&&notes.isNotEmpty()&&notes.maxOrNull()!!-notes.minOrNull()!!<=19){
                val low=(notes.minOrNull()!!/12*12).coerceAtLeast(Notes.LOW)
                val high=maxOf(low+12,notes.maxOrNull()!!).coerceAtMost(Notes.HIGH)
                val keys=KeyboardView(this,low,high,true)
                keys.pressed=notes.toSet()
                add(item,keys,7,90)
                add(item,text("Клавиши: "+notes.joinToString(" · "){Notes.label(it)},13,muted),4)
            }
            if(rhythm&&figure.bars.size==1){
                val bar=figure.bars.single()
                add(item,StudyTimelineView(this,bar),8,78)
                add(item,text("Полосы показывают время. Золотая — звук, серая — пауза. Рисунок размечен в долях, не в секундах.",12,muted),3)
            }
            if(notes.isNotEmpty())button(item,"Послушать пример · 60 BPM"){
                ensureAudio(item){
                    stopLab();val token=labToken;val start=System.nanoTime()+100_000_000L
                    for(n in figure.bars.flatMap(Notation::sounding).distinctBy{Triple(it.midi,it.onset,it.units)}){
                        val from=start+n.onset*1_000_000_000L/12
                        val until=start+(n.onset+n.units)*1_000_000_000L/12
                        at(from,token){val stream=audio.note(n.midi,n.velocity);at(until,token){audio.stop(stream)}}
                    }
                }
            }
            add(parent,item,10)
        }
    }
    private fun lessonPictures(parent:LinearLayout,scenes:List<VisualScene>){''')
# Only converted lessons get the linked question bank in diagnostic mode.
patch(p,"val items=if(!diagnostic&&GuidedCourse.contains(s))GuidedCourse.exam(s) else if(diagnostic)Academy.questions(s,count=6) else Academy.controlQuestions(s,state.mastery[s]);",
'''val items=if(GuidedCourse.contains(s)){if(diagnostic)GuidedCourse.bank(s).shuffled().take(6).map{it.copy(options=it.options.shuffled())}else GuidedCourse.exam(s)} else if(diagnostic)Academy.questions(s,count=6) else Academy.controlQuestions(s,state.mastery[s]);''')
# Preserve mandatory evidence routes, and provide optional exercises for theory-only lessons.
patch(p,'            else->add(c,text("Отдельный практический зачёт для этой темы не нужен."),0)',
'''            Skill.STAFF,Skill.BASS->{
                add(c,text("Сначала посмотри на ноту на нотном стане. Затем выбери её название и октаву. Для зачёта нужно не менее 85%.",16),0)
                button(c,"Начать чтение нот",true){start(if(s==Skill.BASS)Kind.BASS else Kind.STAFF,Input.TOUCH)}
                button(c,"Тренировка с Casio",enabled=midi.ready){start(if(s==Skill.BASS)Kind.BASS else Kind.STAFF,Input.MIDI)}
            }
            Skill.STAFF_LINES,Skill.STAFF_SPACES,Skill.LEDGER,Skill.BASS_LINES,Skill.BASS_SPACES,Skill.GRAND,Skill.READ_INTERVAL->{
                add(c,text("12 нот для закрепления чтения. Это дополнительная тренировка, обязательного MIDI-зачёта здесь нет.",16),0)
                button(c,"Читать случайные ноты",true){readingRound(s,0,0)}
            }
            Skill.READ_FIRST->{
                add(c,text("Выбери незнакомый короткий этюд. Сначала сыграй без прослушивания, затем разберись с ошибками.",16),0)
                button(c,"Библиотека этюдов",true){patternMenu()}
            }
            else->{
                val l=Academy.lesson(s);val pattern=Patterns.forPractice(l.practice)
                if(pattern!=null){
                    bpm=if(s==Skill.SIXTEENTHS)40 else 50
                    add(c,text("Этюд: "+pattern.title,19,gold,true),0)
                    add(c,text("1. Прослушай образец. 2. Разучи по одному такту в учебном режиме. 3. Сыграй с метрономом. Для зачёта на Casio требуется не менее 85% по нотам, ритму и длительности.",15))
                    if(s==Skill.METER)button(c,"Сначала собрать такт"){barBuilder(4,emptyList())}
                    button(c,"Ноты, образец и тренировка",true){patternDetail(pattern)}
                    button(c,"Зачёт на Casio",enabled=midi.ready){rhythmRun(pattern,Input.MIDI)}
                }else add(c,text("Отдельный практический зачёт для этой темы не нужен."),0)
            }''')
# Optional practice available even when theory alone is sufficient.
patch(p,'button(c,"Шпаргалка"){guidedSummary(s,true)}','''button(c,"Шпаргалка"){guidedSummary(s,true)}
            if(s in Beginner.worlds[1]||s in Beginner.worlds[2])button(c,"Тренировка по теме"){guidedPractical(s)}''')
patch(p,'button(c,"Моя шпаргалка"){guidedSummary(s,true)}}','''button(c,"Моя шпаргалка"){guidedSummary(s,true)};if(s in Beginner.worlds[1]||s in Beginner.worlds[2])button(c,"Закрепить на практике"){guidedPractical(s)}}''')
# Avoid redundant or unrelated examples on the result page.
shutil.copyfile("overlays/v35/StudyTimelineView.kt",app/"StudyTimelineView.kt")
# The earlier assertions referred to the first world only; extend them to all three.
test=root/"tests/CoreTest.kt"
patch(test,'GuidedCourse.lessons.keys.toList()==Beginner.worlds.first(),"guided course covers first world in order"','GuidedCourse.lessons.keys.toList()==Beginner.worlds.flatten(),"guided course covers first three worlds in order"')
patch(test,'it.size==80&&it.map{q->q.id}.distinct().size==80},"80 unique guided questions"','it.size==240&&it.map{q->q.id}.distinct().size==240},"240 unique guided questions"')
s=test.read_text(encoding="utf-8")
idx=s.rfind("    println(")
assert idx>0
s=s[:idx]+'''    ok(GuidedNext.lessons.size==20,"20 newly authored notation and rhythm lessons")
    ok(GuidedNext.lessons.keys.all{s->GuidedNext.lessons.getValue(s).indices.all{i->GuidedNext.figures(s,i).isNotEmpty()}},"all 80 new concepts have notation figures")
    val guidedFigures=GuidedNext.lessons.keys.flatMap{s->GuidedNext.lessons.getValue(s).indices.flatMap{i->GuidedNext.figures(s,i)}}
    ok(guidedFigures.all{f->f.caption.isNotBlank()&&f.bars.all{b->Notation.engrave(b).size==b.notes.size&&b.notes.sumOf{it.length.units}==b.totalUnits}},"all guided notation figures have complete durations and engrave")
    ok(guidedFigures.flatMap{it.bars}.all{b->Notation.sounding(b).all{n->n.midi in Notes.LOW..Notes.HIGH&&n.onset+n.units<=b.totalUnits}},"guided audio uses valid WK-240 pitches and durations")
    ok(GuidedNext.lessons.keys.all{s->GuidedCourse.exam(s,Random(19)).all{q->q.explanation in GuidedNext.lessons.getValue(s).map{it.remember}}},"converted assessments link to authored rules")
    ok(Challenge.values().all{b->Game.questions(b,Random(12)).filter{GuidedCourse.contains(it.skill)}.all{it.id.startsWith("guided_")}},"converted boss questions only use guided material")
    ok(Skill.LENGTH !in Academy.lesson(Skill.READ_FIRST).requires,"world 2 first reading no longer requires world 3")
'''+s[idx:]
test.write_text(s,encoding="utf-8")
gradle=root/"app/build.gradle.kts"
patch(gradle,'versionName = "3.4.0-guide-preview1"','versionName = "3.5.0-guide-preview1"')
patch(gradle,"versionCode = 22","versionCode = 23")
print("Expanded to 30 guided lessons; 240 linked questions; 80 new concept blocks with precise score data.")
