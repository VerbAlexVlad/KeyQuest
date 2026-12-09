
private fun auditEarEditorial(ok:(Boolean,String)->Unit){
    val skills=Game.worlds[6].skills
    val expected=skills.flatMap{s->(0..3).map{s to it}}.toSet()
    ok(skills.size==10&&EarEditorial.rows.keys==expected,"all 40 seventh-world blocks revised")
    ok(EarTransfer.skills==skills.toSet()&&EarTransfer.all.size==42,"42 ear probes in ten topics")
    fun tsv(vararg fields:Any?)=fields.joinToString("\t"){it.toString().replace("\t"," ").replace("\r"," ").replace("\n"," ")}
    val rows=mutableListOf(tsv("skill","step","explanation","rule","action","formative_question","answer","exam_question","exam_answer"))
    for(s in skills)for((i,step) in GuidedCourse.lessons.getValue(s).withIndex()){
        val r=EarEditorial.rows.getValue(s to i)
        ok(step.explanation==r.explanation&&step.remember==r.rule&&step.action==r.action,"actual ear text "+s.name+" "+(i+1))
        ok(step.practice.explanation==step.remember&&step.check.explanation==step.remember,"same reviewed ear feedback "+step.practice.id)
        ok(step.practice.id=="guided_"+s.name+"_"+(i+1)+"_learn"&&step.check.id=="guided_"+s.name+"_"+(i+1)+"_check","preserve ear IDs "+step.practice.id)
        rows+=tsv(s.name,i+1,step.explanation,step.remember,step.action,step.practice.prompt,step.practice.answer,step.check.prompt,step.check.answer)
    }
    val cardRows=mutableListOf(tsv("skill","card","prompt","answer","notes","slot_ms","hold_ms","velocity","explanation"))
    for(s in skills){
        val bank=EarTransfer.bank(s)
        val count=if(s==Skill.EAR_INTERVAL||s==Skill.EAR_RHYTHM)5 else 4
        ok(bank.size==count&&bank.map{it.key}.distinct().size==count,"independent ear cards "+s.name)
        for(c in bank){
            val p=c.tones.flatMap{it.notes}
            val d=p.zipWithNext{a,b->b-a}
            val expectedAnswer=when(s){
                Skill.EAR_DIRECTION->when{d.all{it>0}->"Вверх";d.all{it<0}->"Вниз";d.all{it==0}->"Повтор";else->"INVALID"}
                Skill.EAR_COMPARE->when{d.single()>0->"Второй выше";d.single()<0->"Первый выше";else->"Одинаковые"}
                Skill.EAR_INTERVAL->mapOf(3 to "Малая терция",4 to "Большая терция",5 to "Чистая кварта",7 to "Чистая квинта",12 to "Октава").getValue(d.single())
                Skill.EAR_MODE->when(d){listOf(2,2,1,2,2,2,1)->"Мажор";listOf(2,1,2,2,1,2,2)->"Минор";else->"INVALID"}
                Skill.EAR_CHORD->mapOf(listOf(0,4,7) to "Мажорное",listOf(0,3,7) to "Минорное",listOf(0,3,6) to "Уменьшённое",listOf(0,4,8) to "Увеличенное").getValue(p.map{it-p.first()})
                Skill.EAR_RHYTHM->mapOf(listOf(1000L,500L,500L) to "Половинная, четверть, четверть",listOf(500L,1000L,500L) to "Четверть, половинная, четверть",listOf(500L,500L,1000L) to "Четверть, четверть, половинная",listOf(500L,500L,500L,500L) to "Четыре четверти",listOf(250L,250L,500L,1000L) to "Две восьмых, четверть, половинная").getValue(c.tones.map{it.slot})
                Skill.EAR_DICTATION,Skill.EAR_PICK->p.joinToString(" "){mapOf(60 to "C4",62 to "D4",64 to "E4",65 to "F4",67 to "G4").getValue(it)}
                else->c.answer
            }
            ok(expectedAnswer==c.answer,"ear audio matches answer "+c.key)
            if(s==Skill.EAR_CHORD)ok(c.tones.size==1&&c.tones.single().notes.size==3,"simultaneous ear chord "+c.key)
            if(s==Skill.EAR_RHYTHM)ok(c.tones.sumOf{it.slot}==2000L&&p.all{it==60},"full rhythm bar 120 BPM "+c.key)
            if(s==Skill.EAR_PICK||s==Skill.EAR_DICTATION)ok(p.size==4&&p.first()==60&&c.tones.all{it.notes.size==1},"four note melody anchored on C4 "+c.key)
            ok(c.tones.isNotEmpty()&&c.tones.all{it.notes.all{n->n in Notes.LOW..Notes.HIGH}&&it.hold<=it.slot},"valid ear audio "+c.key)
            ok(c.prompt.isNotBlank()&&c.explanation.isNotBlank(),"complete ear probe "+c.key)
            cardRows+=tsv(s.name,c.key,c.prompt,c.answer,c.tones.joinToString(" "){it.notes.joinToString("+")},c.tones.joinToString(" "){it.slot.toString()},c.tones.joinToString(" "){it.hold.toString()},c.tones.joinToString(" "){it.velocity.toString()},c.explanation)
        }
        var previous:String?=null
        val rng=kotlin.random.Random(108)
        repeat(30){
            val next=EarTransfer.next(s,previous,rng)
            ok(next.key!=previous&&next in bank,"no immediate repeated ear probe "+s.name)
            previous=next.key
        }
    }
    val directory=System.getenv("KEYQUEST_COURSE_AUDIT_DIR")
    if(!directory.isNullOrBlank()){
        val dir=java.io.File(directory);dir.mkdirs()
        java.io.File(dir,"18-seventh-world-editorial.tsv").writeText("\uFEFF"+rows.joinToString("\n")+"\n",Charsets.UTF_8)
        java.io.File(dir,"19-audio-first-practice.tsv").writeText("\uFEFF"+cardRows.joinToString("\n")+"\n",Charsets.UTF_8)
    }
}
