from pathlib import Path
import shutil
root=Path("KeyQuest-v2.0")
core=root/"core/src/main/kotlin/ru/keyquest/core"
app=root/"app/src/main/java/ru/keyquest/app"
shutil.copyfile("overlays/v37/GuidedHarmony.kt",core/"GuidedHarmony.kt")
def patch(path,old,new):
    s=path.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(path),old[:150],s.count(old))
    path.write_text(s.replace(old,new),encoding="utf-8")

patch(core/"GuidedCourse.kt"," + GuidedHands.lessons"," + GuidedHands.lessons + GuidedHarmony.lessons")
p=app/"MainActivity.kt"
patch(p,"val handFigures=GuidedHands.figures(s,index)","val handFigures=GuidedHands.figures(s,index)\n        val harmonicFigures=GuidedHarmony.figures(s,index)")
patch(p,"if(handFigures.isNotEmpty())guidedHandFigures(c,s,handFigures)","if(handFigures.isNotEmpty())guidedHandFigures(c,s,handFigures)\n        if(harmonicFigures.isNotEmpty())guidedHarmonyFigures(c,s,index,harmonicFigures)")
patch(p,"    private fun guidedHandFigures(parent:LinearLayout,s:Skill,figures:List<GuidedHands.Figure>){",'''    private fun guidedHarmonyFigures(parent:LinearLayout,s:Skill,index:Int,figures:List<GuidedHarmony.Figure>){
        for(f in figures){
            val item=col().apply{
                background=CastleSkin.panel(panel,palette.outline,radius=dp(12).toFloat())
                setPadding(dp(14),dp(12),dp(14),dp(14))
            }
            add(item,text(f.caption,17,gold,true).apply{setLineSpacing(dp(2).toFloat(),1f)},0)
            val all=f.midi.flatten()
            var low=(all.minOrNull()!!/12*12).coerceAtLeast(Notes.LOW)
            if(all.maxOrNull()!!-low>26)low=all.minOrNull()!!.coerceAtLeast(Notes.LOW)
            if(Notes.isBlack(low))low--
            var high=maxOf(low+12,all.maxOrNull()!!).coerceAtMost(Notes.HIGH)
            if(Notes.isBlack(high)&&high<Notes.HIGH)high++
            val views=mutableListOf<KeyboardView>()
            val names=mutableListOf<TextView>()
            fun written(g:List<WrittenPitch>)=g.joinToString(" + "){it.toString()}
            if(f.groups.all{it.size==1}){
                // One keyboard and exact staff examples, not a carousel of pictures.
                val k=KeyboardView(this,low,high,true)
                k.pressed=all.toSet();views.add(k);add(item,k,8,115)
                val label=text(f.groups.joinToString(" → "){written(it)},15,white,true)
                names.add(label);add(item,label,6)
                add(item,text("Порядок нажатий слева направо в строке. Знаки ♯ и ♭ относятся к написанию, даже если на клавиатуре показано другое имя.",12,muted),4)
                for(b in GuidedHarmony.score(s,index,f))add(item,ScoreView(this,listOf(b),showMeter=false),8,165)
            }else{
                // Comparisons have separate keyboard illustrations and captions, stacked vertically.
                for((i,g) in f.groups.withIndex()){
                    val k=KeyboardView(this,low,high,true);k.pressed=f.midi[i].toSet();views.add(k)
                    add(item,k,10,104)
                    val label=text((i+1).toString()+". "+written(g)+if(g.size>1)" — вместе" else " — одна нота",15,white,true)
                    names.add(label);add(item,label,5)
                    if(g.size>1){
                        val offsets=f.midi[i].map{it-f.midi[i].minOrNull()!!}
                        add(item,text("От нижней клавиши: "+offsets.joinToString(" · ")+" полутонов",13,muted),3)
                    }
                }
            }
            val status=text("Зелёные клавиши показывают учебный пример.",13,muted);add(item,status,8)
            button(item,"Послушать и проследить",true){
                ensureAudio(item){
                    stopLab();val token=labToken;val start=System.nanoTime()+120_000_000L
                    for((i,g) in f.midi.withIndex()){
                        val t=start+i*750_000_000L
                        at(t,token){
                            if(views.size==1)views[0].pressed=g.toSet() else views.forEachIndexed{j,v->v.pressed=if(i==j)g.toSet() else emptySet()}
                            status.text="Звучит "+(i+1)+"/"+f.groups.size+": "+written(f.groups[i])
                            val streams=g.map{audio.note(it)}
                            at(t+650_000_000L,token){streams.forEach{audio.stop(it)}}
                        }
                    }
                    at(start+f.groups.size*750_000_000L,token){
                        if(views.size==1)views[0].pressed=all.toSet() else views.forEachIndexed{j,v->v.pressed=f.midi[j].toSet()}
                        status.text="Пример закончился. Теперь повтори на инструменте."
                    }
                }
            }
            if(s==Skill.SCALE){
                val fingers=when(index){0->"Правая: 1–2–3–1–2–3–4–5";1->"Левая: 5–4–3–2–1–3–2–1";2->"Правая вниз: 5–4–3–2–1–3–2–1. Левая вниз: 1–2–3–1–2–3–4–5";else->"Сначала одна рука, потом другая."}
                add(item,text(fingers,15,gold,true),8)
            }
            if(s==Skill.KEY_SIGNATURE||s==Skill.FIFTHS)button(item,"Открыть квинтовый круг"){fifths()}
            add(parent,item,10)
        }
    }
    private fun guidedHandFigures(parent:LinearLayout,s:Skill,figures:List<GuidedHands.Figure>){''')
patch(p,'            in HandsCourse.skills->{','''            in HarmonyCourse.skills->{
                val l=Academy.lesson(s);val practice=l.practice
                add(c,text("Сначала повтори пример урока. Проверь, что на Casio выбран один тембр, Trans. = 00, сопровождение остановлено. Не используй педаль вместо удержания клавиш.",16),0)
                button(c,"Повторить наглядные примеры"){guidedHarmonyPractice(s)}
                if(practice==null){
                    button(c,"Квинтовый круг",true){fifths()}
                    button(c,"Справочник гамм и аккордов"){harmonyReference()}
                }else{
                    add(c,text("В зачёте 8 заданий. Играй точные октавы. Одиночные звуки нажимай по одному, аккорды — вместе; между группами полностью отпускай клавиши. Ритм здесь не оценивается. Нужно минимум 7 верных заданий из 8.",15))
                    button(c,"Начать зачёт на Casio",true,midi.ready){harmonyStart(practice)}
                }
            }
            in HandsCourse.skills->{''')
patch(p,"    private fun guidedDuo(d:Duo,s:Skill,stage:Int){",'''    private fun guidedHarmonyPractice(s:Skill){
        page("guidedHarmonyPractice",s.title,"Примеры перед зачётом · без начисления баллов")
        val c=card()
        add(c,text("Послушай, повтори на Casio и сверь физические клавиши с рисунком. Нажатия пальцев и положение кисти проверяй самостоятельно.",15),0)
        for(i in GuidedHarmony.lessons.getValue(s).indices){
            add(c,text(GuidedHarmony.lessons.getValue(s)[i].title,18,gold,true),10)
            guidedHarmonyFigures(c,s,i,GuidedHarmony.figures(s,i))
        }
        val p=Academy.lesson(s).practice
        if(p!=null)button(body,"Зачёт на Casio",true,midi.ready){harmonyStart(p)}
        if(p!=null&&!midi.ready)button(body,"Подключить Casio"){diagnostics()}
        button(body,"К уроку"){guidedStart(s)}
    }
    private fun guidedDuo(d:Duo,s:Skill,stage:Int){''')
# Keep a direct route to practice and new lessons in the existing result screens.
t=p.read_text(encoding="utf-8")
old="if(s in Beginner.worlds[1]||s in Beginner.worlds[2]||s in HandsCourse.skills)button(c,"
assert t.count(old)==2
p.write_text(t.replace(old,"if(s in Beginner.worlds[1]||s in Beginner.worlds[2]||s in HandsCourse.skills||s in HarmonyCourse.skills)button(c,"),encoding="utf-8")
patch(p,'button(body,"Новая тренировка",true){harmonyStart(practice)};button(body,"В лабораторию"){harmonyMenu()}','''val lesson=HarmonyCourse.lessons.firstOrNull{it.practice==practice}
        if(lesson!=null){
            if(saved&&score>=85)button(body,"Продолжить обучение",true){home()}
            button(body,"Разобрать примеры урока"){guidedHarmonyPractice(lesson.skill)}
        }
        button(body,"Новая тренировка",true){harmonyStart(practice)};button(body,"В лабораторию"){harmonyMenu()}''')
# Audits retain existing tests; verify exact written pitches, key signatures, and question coverage.
test=root/"tests/CoreTest.kt"
patch(test,'GuidedCourse.lessons.keys.toList()==Beginner.worlds.flatten()+HandsCourse.skills,"guided course covers first four worlds in order"','GuidedCourse.lessons.keys.toList()==Beginner.worlds.flatten()+HandsCourse.skills+HarmonyCourse.skills,"guided course covers first six worlds in order"')
patch(test,'it.size==320&&it.map{q->q.id}.distinct().size==320},"320 unique guided questions"','it.size==480&&it.map{q->q.id}.distinct().size==480},"480 unique guided questions"')
s=test.read_text(encoding="utf-8")
idx=s.rfind("    println(")
assert idx>0
s=s[:idx]+'''    ok(GuidedHarmony.lessons.keys.toList()==HarmonyCourse.skills,"all 20 tonal and harmonic lessons authored in order")
    val harmonicFigures=HarmonyCourse.skills.flatMap{s->GuidedHarmony.lessons.getValue(s).indices.flatMap{i->GuidedHarmony.figures(s,i).map{Triple(s,i,it)}}}
    ok(harmonicFigures.size==80,"all 80 tonal and harmonic blocks have precise keyboard examples")
    ok(harmonicFigures.all{(_,_,f)->f.caption.isNotBlank()&&f.midi.all{g->g.isNotEmpty()&&g.distinct().size==g.size&&g.all{it in Notes.LOW..Notes.HIGH}}},"all harmony figures use legal simultaneous groups in WK-240 range")
    ok(harmonicFigures.all{(s,i,f)->val bars=GuidedHarmony.score(s,i,f);if(f.groups.any{it.size>1})bars.isEmpty()else bars.flatMap{it.notes}.map{it.pitch}==f.groups.flatten()},"sequential staff examples preserve exact enharmonic spelling; chords not misrepresented")
    ok(GuidedHarmony.figures(Skill.ACCIDENTAL,3).single().midi.let{it[0]==it[1]&&it[2]==it[3]},"enharmonic example uses the same physical keys")
    ok(GuidedHarmony.figures(Skill.MAJOR,0).single().midi.flatten()==Harmony.scale(60),"major example matches the assessed scale formula")
    ok(GuidedHarmony.figures(Skill.MINOR,0).single().midi.flatten()==Harmony.scale(57,true),"minor example matches the assessed scale formula")
    ok(GuidedHarmony.figures(Skill.MAJOR_CHORD,0).single().midi.single()==Harmony.chord(60,Harmony.Chord.MAJOR),"major chord matches engine")
    ok(GuidedHarmony.figures(Skill.MINOR_CHORD,0).single().midi.single()==Harmony.chord(60,Harmony.Chord.MINOR),"minor chord matches engine")
    ok(GuidedHarmony.figures(Skill.INVERSION,2).single().midi==(0..2).map{Harmony.chord(60,Harmony.Chord.MAJOR,it)},"all inversion figures match engine")
    ok(GuidedHarmony.figures(Skill.SEVENTH,1).single().midi.first()==Harmony.chord(55,Harmony.Chord.DOM7),"dominant seventh example matches engine")
    ok(HarmonyCourse.skills.all{s->GuidedCourse.exam(s,Random(11)).all{q->q.explanation in GuidedHarmony.lessons.getValue(s).map{it.remember}}},"harmony exams linked to authored rules")
    ok(Challenge.values().all{b->Game.questions(b,Random(17)).filter{it.skill in HarmonyCourse.skills}.all{it.id.startsWith("guided_")}},"tonal and harmonic bosses use guided questions")
'''+s[idx:]
test.write_text(s,encoding="utf-8")
gradle=root/"app/build.gradle.kts"
patch(gradle,'versionName = "3.6.0-guide-preview1"','versionName = "3.7.0-guide-preview1"')
patch(gradle,"versionCode = 24","versionCode = 25")
print("Worlds 5–6 guided course: 20 lessons, 80 concepts, 160 linked questions and exact harmonic examples")
