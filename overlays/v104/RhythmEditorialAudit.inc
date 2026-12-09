
private fun auditRhythmEditorial(ok:(Boolean,String)->Unit){
    val skills=Game.worlds[2].skills
    val expected=skills.flatMap{s->(0..3).map{s to it}}.toSet()
    ok(skills.size==10&&RhythmEditorial.rows.keys==expected,"all 40 third-world blocks revised")
    ok(RhythmTransfer.skills==skills.toSet()&&RhythmTransfer.all.size==40,"40 rhythm probes in ten topics")
    fun tsv(vararg fields:Any?)=fields.joinToString("\t"){it.toString().replace("\t"," ").replace("\r"," ").replace("\n"," ")}
    val rows=mutableListOf(tsv("skill","step","explanation","rule","action","formative_question","answer","exam_question","exam_answer"))
    for(s in skills)for((i,step) in GuidedCourse.lessons.getValue(s).withIndex()){
        val r=RhythmEditorial.rows.getValue(s to i)
        ok(step.explanation==r.explanation&&step.remember==r.rule&&step.action==r.action,"actual rhythm text "+s.name+" "+(i+1))
        ok(step.practice.prompt==r.prompt&&step.practice.answer==r.answer&&step.practice.options==r.options,"actual rhythm formative item "+step.practice.id)
        ok(step.practice.explanation==step.remember&&step.check.explanation==step.remember,"same reviewed rhythm feedback "+step.practice.id)
        ok(step.practice.id=="guided_"+s.name+"_"+(i+1)+"_learn"&&step.check.id=="guided_"+s.name+"_"+(i+1)+"_check","preserve rhythm IDs "+step.practice.id)
        val figures=GuidedNext.figures(s,i)
        ok(figures.isNotEmpty()&&figures.all{f->f.bars.all{bar->bar.notes.sumOf{it.length.units}==bar.totalUnits&&Notation.engrave(bar).size==bar.notes.size}},"complete rhythm figures "+s.name+" "+i)
        rows+=tsv(s.name,i+1,step.explanation,step.remember,step.action,step.practice.prompt,step.practice.answer,step.check.prompt,step.check.answer)
    }
    val cardRows=mutableListOf(tsv("skill","card","prompt","units","onsets_durations","answer"))
    for(s in skills){
        val bank=RhythmTransfer.bank(s)
        ok(bank.size==4&&bank.map{it.key}.distinct().size==4,"four independent rhythm cards "+s.name)
        for(c in bank){
            val actual=Notation.sounding(c.bar)
            ok(c.bar.notes.sumOf{it.length.units}==c.bar.totalUnits&&Notation.engrave(c.bar).size==c.bar.notes.size,"full rhythm bar "+c.key)
            ok(actual.map{it.onset to it.units}==c.expected,"actual timing matches independent expected attacks "+c.key)
            ok(actual.all{it.midi==60&&it.onset>=0&&it.units>0&&it.onset+it.units<=c.bar.totalUnits},"valid one-key rhythm "+c.key)
            ok(c.answer.isNotBlank()&&c.prompt.isNotBlank(),"complete rhythm solution "+c.key)
            cardRows+=tsv(s.name,c.key,c.prompt,c.bar.totalUnits,c.expected.joinToString(","){it.first.toString()+":"+it.second},c.answer)
        }
        var previous:String?=null
        val rng=kotlin.random.Random(104)
        repeat(30){
            val next=RhythmTransfer.next(s,previous,rng)
            ok(next.key!=previous&&next in bank,"no immediate repeated rhythm card "+s.name)
            previous=next.key
        }
    }
    val directory=System.getenv("KEYQUEST_COURSE_AUDIT_DIR")
    if(!directory.isNullOrBlank()){
        val dir=java.io.File(directory);dir.mkdirs()
        java.io.File(dir,"10-third-world-editorial.tsv").writeText("\uFEFF"+rows.joinToString("\n")+"\n",Charsets.UTF_8)
        java.io.File(dir,"11-independent-rhythm-cards.tsv").writeText("\uFEFF"+cardRows.joinToString("\n")+"\n",Charsets.UTF_8)
    }
}
