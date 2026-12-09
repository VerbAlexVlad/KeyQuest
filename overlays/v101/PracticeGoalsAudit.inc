
private fun auditIndependentPractice(ok:(Boolean,String)->Unit){
    val skills=Game.worlds.flatMap{it.skills}
    val goals=LessonPracticeGoals.all
    ok(goals.keys==skills.toSet()&&goals.size==120,"independent practice for every lesson")
    ok(goals.values.map{it.task}.distinct().size==120,"120 individually authored transfer tasks")
    ok(goals.values.map{it.observation}.distinct().size==120,"120 individually authored self-check criteria")
    for(s in skills){
        val goal=LessonPracticeGoals.get(s)
        ok(goal.task.isNotBlank()&&goal.observation.isNotBlank()&&goal.task!=goal.observation,
            "complete independent practice "+s.name)
    }
    val directory=System.getenv("KEYQUEST_COURSE_AUDIT_DIR")
    if(!directory.isNullOrBlank()){
        val dir=java.io.File(directory);dir.mkdirs()
        fun tsv(vararg fields:Any?)=fields.joinToString("\t"){it.toString().replace("\t"," ").replace("\r"," ").replace("\n"," ")}
        val rows=skills.mapIndexed{i,s->
            val g=LessonPracticeGoals.get(s)
            tsv(i/10+1,i+1,s.name,g.task,g.observation,Academy.lesson(s).practice?.name ?: "SELF_CHECK_OR_THEORY")
        }
        java.io.File(dir,"05-independent-practice.tsv").writeText("\uFEFF"+
            (listOf(tsv("world","lesson","skill","task","self_check","existing_required_practice"))+rows).joinToString("\n")+"\n",Charsets.UTF_8)
    }
}
