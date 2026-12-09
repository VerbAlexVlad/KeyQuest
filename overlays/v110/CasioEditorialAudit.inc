
private fun auditCasioEditorial(ok:(Boolean,String)->Unit){
    val skills=Game.worlds[8].skills
    val expected=skills.flatMap{s->(0..3).map{s to it}}.toSet()
    ok(skills.size==10&&CasioEditorial.rows.keys==expected,"all 40 ninth-world blocks revised")
    ok(CasioMissions.skills==skills.toSet()&&CasioMissions.all.size==20,"20 hardware scenarios in ten topics")
    fun tsv(vararg fields:Any?)=fields.joinToString("\t"){it.toString().replace("\t"," ").replace("\r"," ").replace("\n"," ")}
    val rows=mutableListOf(tsv("skill","step","manual_pages","explanation","rule","action","formative_question","answer","exam_question","exam_answer","panel"))
    for(s in skills)for((i,step) in GuidedCourse.lessons.getValue(s).withIndex()){
        val r=CasioEditorial.rows.getValue(s to i)
        ok(step.explanation==r.explanation&&step.remember==r.rule&&step.action==r.action,"actual Casio text "+s.name+" "+(i+1))
        ok(step.practice.explanation==step.remember&&step.check.explanation==step.remember,"same reviewed Casio feedback "+step.practice.id)
        ok(step.practice.id=="guided_"+s.name+"_"+(i+1)+"_learn"&&step.check.id=="guided_"+s.name+"_"+(i+1)+"_check","preserve Casio IDs "+step.practice.id)
        val panel=GuidedCasio.panel(s,i)
        ok(panel!=null&&panel.asset=="cas10_"+s.name.lowercase()+"_"+(i+1),"original panel asset "+s.name)
        ok(r.pages.startsWith("EN-"),"manual cross-reference "+s.name)
        rows+=tsv(s.name,i+1,r.pages,step.explanation,step.remember,step.action,step.practice.prompt,step.practice.answer,step.check.prompt,step.check.answer,panel?.asset)
    }
    val cardRows=mutableListOf(tsv("skill","manual_pages","title","task","procedure","observation","cleanup"))
    for(s in skills){
        val bank=CasioMissions.bank(s)
        ok(bank.size==2&&bank.map{it.title}.distinct().size==2,"two unique missions "+s.name)
        ok(Academy.lesson(s).practice==null,"no new MIDI requirement "+s.name)
        for(c in bank){
            ok(listOf(c.pages,c.title,c.task,c.procedure,c.observation,c.cleanup).all{it.isNotBlank()}&&c.pages.startsWith("EN-"),"complete manual scenario "+c.title)
            if(s==Skill.CAS_RECORD||s==Skill.CAS_ARRANGE)ok(
                listOf(c.task,c.procedure,c.cleanup).joinToString(" ").let{v->v.contains("свобод")||v.contains("без STORE")||v.contains("Не начинай")},
                "safe memory instruction "+c.title)
            cardRows+=tsv(s.name,c.pages,c.title,c.task,c.procedure,c.observation,c.cleanup)
        }
    }
    val directory=System.getenv("KEYQUEST_COURSE_AUDIT_DIR")
    if(!directory.isNullOrBlank()){
        val dir=java.io.File(directory);dir.mkdirs()
        java.io.File(dir,"22-ninth-world-editorial.tsv").writeText("\uFEFF"+rows.joinToString("\n")+"\n",Charsets.UTF_8)
        java.io.File(dir,"23-casio-hardware-missions.tsv").writeText("\uFEFF"+cardRows.joinToString("\n")+"\n",Charsets.UTF_8)
    }
}
