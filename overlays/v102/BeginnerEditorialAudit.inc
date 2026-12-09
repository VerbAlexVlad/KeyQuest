
private fun auditBeginnerEditorial(ok:(Boolean,String)->Unit){
    val skills=Game.worlds.first().skills
    val expected=skills.flatMap{s->(0..3).map{s to it}}.toSet()
    ok(skills.size==10&&BeginnerEditorial.rows.keys==expected,"all 40 first-world blocks revised")
    val rows=mutableListOf<String>()
    fun tsv(vararg fields:Any?)=fields.joinToString("\t"){it.toString().replace("\t"," ").replace("\r"," ").replace("\n"," ")}
    rows+=tsv("skill","step","explanation","rule","action","formative_question","answer","exam_question","exam_answer")
    for(s in skills)for((i,step) in GuidedCourse.lessons.getValue(s).withIndex()){
        val revised=BeginnerEditorial.rows.getValue(s to i)
        ok(step.explanation==revised.explanation&&step.remember==revised.rule&&step.action==revised.action,
            "actual first-world text "+s.name+" "+(i+1))
        ok(step.practice.prompt==revised.prompt&&step.practice.answer==revised.answer&&step.practice.options==revised.options,
            "actual first-world formative item "+step.practice.id)
        ok(step.practice.explanation==step.remember&&step.check.explanation==step.remember,"same reviewed feedback "+step.practice.id)
        ok(step.practice.id=="guided_"+s.name+"_"+(i+1)+"_learn"&&step.check.id=="guided_"+s.name+"_"+(i+1)+"_check",
            "preserve progress IDs "+step.practice.id)
        rows+=tsv(s.name,i+1,step.explanation,step.remember,step.action,step.practice.prompt,step.practice.answer,step.check.prompt,step.check.answer)
    }
    val first=Patterns.forPractice(Practice.FIRST)!!.expected(50)
    ok(first.map{it.note}==listOf(60,62,64,65,67,65,60),"first motif reviewed pitches")
    val pulse=first[1].startMs-first[0].startMs
    ok(first.map{it.startMs}==(0..6).map{it*pulse},"first motif reviewed attacks")
    ok(first.map{it.durationMs}==List(6){pulse}+listOf(pulse*2),"first motif final C lasts two pulses")
    val directory=System.getenv("KEYQUEST_COURSE_AUDIT_DIR")
    if(!directory.isNullOrBlank()){
        val dir=java.io.File(directory);dir.mkdirs()
        java.io.File(dir,"07-first-world-editorial.tsv").writeText("\uFEFF"+rows.joinToString("\n")+"\n",Charsets.UTF_8)
    }
}
