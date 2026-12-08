from pathlib import Path
import shutil
root=Path("KeyQuest-v2.0")
core=root/"core/src/main/kotlin/ru/keyquest/core"
app=root/"app/src/main/java/ru/keyquest/app"
shutil.copyfile("overlays/v36/GuidedHands.kt",core/"GuidedHands.kt")
def patch(path,old,new):
    s=path.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(path),old[:150],s.count(old))
    path.write_text(s.replace(old,new),encoding="utf-8")
patch(core/"GuidedCourse.kt"," + GuidedNext.lessons"," + GuidedNext.lessons + GuidedHands.lessons")
p=app/"MainActivity.kt"
patch(p,"val figures=GuidedNext.figures(s,index)","val figures=GuidedNext.figures(s,index)\n        val handFigures=GuidedHands.figures(s,index)")
patch(p,"if(figures.isNotEmpty())guidedFigures(c,figures,s in Beginner.worlds[2])","if(figures.isNotEmpty())guidedFigures(c,figures,s in Beginner.worlds[2])\n        if(handFigures.isNotEmpty())guidedHandFigures(c,s,handFigures)")
patch(p,"    private fun guidedFigures(parent:LinearLayout,figures:List<StudyFigure>,rhythm:Boolean){",'''    private fun guidedHandFigures(parent:LinearLayout,s:Skill,figures:List<GuidedHands.Figure>){
        for(f in figures){
            val item=col().apply{background=CastleSkin.panel(panel,palette.outline,radius=dp(12).toFloat());setPadding(dp(14),dp(12),dp(14),dp(14))}
            val bars=buildList{
                if(f.part!=Part.LEFT)add(GuidedHands.score(s,f.index,Part.RIGHT))
                if(f.part!=Part.RIGHT)add(GuidedHands.score(s,f.index,Part.LEFT))
            }
            add(item,text("Такт "+(f.index+1)+" · "+f.part.title,15,gold,true),0)
            add(item,ScoreView(this,bars),7,if(bars.size==2)280 else 165)
            add(item,text(f.caption,15,white,true).apply{setLineSpacing(dp(2).toFloat(),1f)},8)
            for(b in bars){
                val right=b.clef==ScoreClef.TREBLE
                add(item,text(if(right)"Правая рука" else "Левая рука",14,gold,true),9)
                add(item,StudyTimelineView(this,b),3,78)
                val notes=b.notes.mapNotNull{it.pitch?.midi}.distinct()
                if(notes.isNotEmpty()){
                    val low=(notes.minOrNull()!!/12*12).coerceAtLeast(Notes.LOW)
                    val high=maxOf(low+12,notes.maxOrNull()!!).coerceAtMost(Notes.HIGH)
                    val keys=KeyboardView(this,low,high,true);keys.pressed=notes.toSet();add(item,keys,5,85)
                    val order=b.notes.joinToString(" · "){n->n.pitch?.let{Notes.label(it.midi)+(n.finger?.let{f->" ("+f+")"}?:"")}?: "пауза"}
                    add(item,text(order,13,muted).apply{setLineSpacing(dp(2).toFloat(),1f)},5)
                }
            }
            add(item,text("Числа у нот — рекомендуемые пальцы. Золотые полосы — звуки, серые — паузы. У обеих партий общий счёт.",12,muted),6)
            button(item,"Послушать этот такт · 40 BPM"){
                ensureAudio(item){
                    stopLab();val token=labToken;val start=System.nanoTime()+150_000_000L
                    for(n in bars.flatMap(Notation::sounding)){
                        val from=start+n.onset*1_500_000_000L/12
                        val until=start+(n.onset+n.units)*1_500_000_000L/12
                        at(from,token){val stream=audio.note(n.midi,n.velocity);at(until,token){audio.stop(stream)}}
                    }
                }
            }
            add(parent,item,10)
        }
    }
    private fun guidedFigures(parent:LinearLayout,figures:List<StudyFigure>,rhythm:Boolean){''')
patch(p,'            Skill.STAFF,Skill.BASS->{','''            in HandsCourse.skills->{
                bpm=40;val d=GuidedHands.duo(s)
                add(c,text(d.title,20,gold,true),0)
                add(c,text("Начни с 40 BPM. Педаль не используй. Сначала выучи правую партию, затем левую. Только после этого соединяй руки.",16))
                button(c,"Начать пошаговое разучивание",true){guidedDuo(d,s,0)}
                button(c,"Полный зачёт двумя руками",enabled=midi.ready){duoRun(d,Part.BOTH,bpm)}
            }
            Skill.STAFF,Skill.BASS->{''')
patch(p,"    private fun guidedNotes(){",'''    private fun guidedDuo(d:Duo,s:Skill,stage:Int){
        val part=listOf(Part.RIGHT,Part.LEFT,Part.BOTH)[stage]
        page("guidedDuo",d.title,"Разучивание "+(stage+1)+" из 3 · "+part.title)
        bar(body,stage+1,3)
        val c=card()
        add(c,text(when(part){Part.RIGHT->"1. Правая рука";Part.LEFT->"2. Левая рука";Part.BOTH->"3. Обе руки"},21,gold,true),0)
        add(c,text(if(part==Part.BOTH)"Сначала сыграй по одному такту. Затем соедини соседние такты. Общий пульс не меняется." else "Разучи эту партию, не играя другой рукой. Посмотри на номера пальцев. Повтори каждый трудный такт отдельно.",15))
        tempoControls(c){bpm=it}
        for(i in d.right.bars.indices){
            guidedHandFigures(c,s,listOf(GuidedHands.Figure(i,part,"Посмотри на начало, длительность и отпускание каждого звука.")))
        }
        button(c,"Послушать всю партию"){
            ensureAudio(c){stopLab();val token=labToken;val start=System.nanoTime()+150_000_000L
                for(e in d.expected(bpm,part))at(start+e.startMs*1_000_000,token){
                    val stream=audio.note(e.note);at(start+(e.startMs+e.durationMs)*1_000_000,token){audio.stop(stream)}
                }
            }
        }
        button(c,if(part==Part.BOTH)"Играть обеими · зачёт" else "Играть эту партию · тренировка",true,midi.ready){duoRun(d,part,bpm)}
        if(!midi.ready)button(c,"Подключить Casio"){diagnostics()}
        add(c,text(if(part==Part.BOTH)"Полный зачёт: не ниже 85% по каждому критерию обеих партий. Номера пальцев контролируй сам." else "Отдельная партия не выдаёт полный зачёт. Переходи дальше, когда можешь сыграть её уверенно.",13,muted))
        if(stage<2)button(body,"Дальше: "+listOf("","левая рука","обе руки")[stage+1],true){guidedDuo(d,s,stage+1)}
        if(stage>0)button(body,"Предыдущая партия"){guidedDuo(d,s,stage-1)}
        button(body,"К уроку"){guidedStart(s)}
    }
    private fun guidedNotes(){''')
# Keep the guided route reachable after separate practice and when returning to an etude.
patch(p,'    private fun duoDetail(d:Duo){\n        page("duoDetail",d.title,"4/4 · по отдельности, затем вместе")','''    private fun duoDetail(d:Duo){
        val guidedSkill=HandsCourse.skills.firstOrNull{Academy.lesson(it).practice==d.practice}
        if(guidedSkill!=null){guidedDuo(d,guidedSkill,0);return}
        page("duoDetail",d.title,"4/4 · по отдельности, затем вместе")''')
patch(p,'button(c,"К этюду"){duoDetail(d)};button(c,"В академию"){academyHome()}','''button(c,"К этюду"){val s=HandsCourse.skills.firstOrNull{Academy.lesson(it).practice==d.practice};if(s!=null)guidedDuo(d,s,listOf(Part.RIGHT,Part.LEFT,Part.BOTH).indexOf(part))else duoDetail(d)}
            val s=HandsCourse.skills.firstOrNull{Academy.lesson(it).practice==d.practice}
            if(s!=null&&part!=Part.BOTH)button(c,if(part==Part.RIGHT)"Следующая партия: левая" else "Соединить обе руки",true){guidedDuo(d,s,if(part==Part.RIGHT)1 else 2)}
            if(s!=null&&part==Part.BOTH&&r.evidence>=85&&saved)button(c,"Продолжить обучение",true){home()}
            button(c,"В академию"){academyHome()}''')
# Access all converted optional practice from intro/result, including the fourth world.
patch(p,"if(s in Beginner.worlds[1]||s in Beginner.worlds[2])button(c,","if(s in Beginner.worlds[1]||s in Beginner.worlds[2]||s in HandsCourse.skills)button(c,") if False else None
t=p.read_text(encoding="utf-8")
assert t.count("if(s in Beginner.worlds[1]||s in Beginner.worlds[2])button(c,")==2
p.write_text(t.replace("if(s in Beginner.worlds[1]||s in Beginner.worlds[2])button(c,","if(s in Beginner.worlds[1]||s in Beginner.worlds[2]||s in HandsCourse.skills)button(c,"),encoding="utf-8")
# Render recommended fingering during the actual duet exercises too.
patch(p,'''        if(part!=Part.LEFT)scores+=ScoreBar.from(d.meter,d.right.bars[index])
        if(part!=Part.RIGHT)scores+=ScoreBar.from(d.meter,d.left.bars[index],true)''','''        val s=HandsCourse.skills.firstOrNull{Academy.lesson(it).practice==d.practice}
        if(part!=Part.LEFT)scores+=if(s!=null)GuidedHands.score(s,index,Part.RIGHT)else ScoreBar.from(d.meter,d.right.bars[index])
        if(part!=Part.RIGHT)scores+=if(s!=null)GuidedHands.score(s,index,Part.LEFT)else ScoreBar.from(d.meter,d.left.bars[index],true)''')
test=root/"tests/CoreTest.kt"
patch(test,'GuidedCourse.lessons.keys.toList()==Beginner.worlds.flatten(),"guided course covers first three worlds in order"','GuidedCourse.lessons.keys.toList()==Beginner.worlds.flatten()+HandsCourse.skills,"guided course covers first four worlds in order"')
patch(test,'it.size==240&&it.map{q->q.id}.distinct().size==240},"240 unique guided questions"','it.size==320&&it.map{q->q.id}.distinct().size==320},"320 unique guided questions"')
s=test.read_text(encoding="utf-8")
idx=s.rfind("    println(")
assert idx>0
s=s[:idx]+'''    ok(GuidedHands.lessons.keys.toList()==HandsCourse.skills,"all ten two-hand lessons authored in order")
    ok(GuidedHands.lessons.keys.all{s->GuidedHands.lessons.getValue(s).indices.all{i->GuidedHands.figures(s,i).isNotEmpty()}},"all 40 hand concepts have real duet figures")
    ok(HandsCourse.skills.all{s->val d=GuidedHands.duo(s);GuidedHands.lessons.getValue(s).indices.flatMap{i->GuidedHands.figures(s,i)}.all{it.index in d.right.bars.indices&&it.caption.isNotBlank()}},"hand figures point to real assessed bars")
    ok(HandsCourse.skills.all{s->val d=GuidedHands.duo(s);d.right.bars.indices.all{i->listOf(Part.RIGHT,Part.LEFT).all{part->val b=GuidedHands.score(s,i,part);val original=(if(part==Part.RIGHT)d.right else d.left).bars[i];b.notes.size==original.size&&b.notes.zip(original).all{(n,o)->n.pitch?.midi==o.note&&n.length.units==o.length.ticks*3&&(if(o.note==null)n.finger==null else n.finger!=null&&n.finger in 1..5)}}}},"all fingered scores retain exact original assessment notes and durations")
    ok(HandsCourse.skills.all{s->GuidedCourse.exam(s,Random(9)).all{q->q.explanation in GuidedHands.lessons.getValue(s).map{it.remember}}},"hand exam questions use linked teaching rules")
    ok(Challenge.values().all{b->Game.questions(b,Random(31)).filter{it.skill in HandsCourse.skills}.all{it.id.startsWith("guided_")}},"all two-hand boss questions linked to new lessons")
'''+s[idx:]
test.write_text(s,encoding="utf-8")
gradle=root/"app/build.gradle.kts"
patch(gradle,'versionName = "3.5.0-guide-preview1"','versionName = "3.6.0-guide-preview1"')
patch(gradle,"versionCode = 23","versionCode = 24")
print("World 4 guided course: 10 lessons, 40 concepts, 80 linked questions, fingered duet scores and three-stage practice")
