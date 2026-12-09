
private fun auditExpressionEditorial(ok:(Boolean,String)->Unit){
    val skills=Game.worlds[7].skills
    val expected=skills.flatMap{s->(0..3).map{s to it}}.toSet()
    ok(skills.size==10&&ExpressionEditorial.rows.keys==expected,"all 40 eighth-world blocks revised")
    ok(ExpressionCompare.skills==skills.toSet()&&ExpressionCompare.all.size==20,"20 comparisons in ten topics")
    fun tsv(vararg fields:Any?)=fields.joinToString("\t"){it.toString().replace("\t"," ").replace("\r"," ").replace("\n"," ")}
    val rows=mutableListOf(tsv("skill","step","explanation","rule","action","formative_question","answer","exam_question","exam_answer"))
    for(s in skills)for((i,step) in GuidedCourse.lessons.getValue(s).withIndex()){
        val r=ExpressionEditorial.rows.getValue(s to i)
        ok(step.explanation==r.explanation&&step.remember==r.rule&&step.action==r.action,"actual expression text "+s.name+" "+(i+1))
        ok(step.practice.explanation==step.remember&&step.check.explanation==step.remember,"same reviewed expression feedback "+step.practice.id)
        ok(step.practice.id=="guided_"+s.name+"_"+(i+1)+"_learn"&&step.check.id=="guided_"+s.name+"_"+(i+1)+"_check","preserve expression IDs "+step.practice.id)
        rows+=tsv(s.name,i+1,step.explanation,step.remember,step.action,step.practice.prompt,step.practice.answer,step.check.prompt,step.check.answer)
    }
    val cardRows=mutableListOf(tsv("skill","title","variant","kind","notes","slot_ms","hold_ms","velocity","pedal","instruction","observation"))
    for(s in skills){
        val bank=ExpressionCompare.bank(s)
        ok(bank.size==2&&bank.map{it.title}.distinct().size==2,"two distinct A/B comparisons "+s.name)
        for(c in bank){
            val a=c.a.tones;val b=c.b.tones
            val notes=a.map{it.notes}==b.map{it.notes}
            val time=a.map{it.slot}==b.map{it.slot}
            val hold=a.map{it.hold}==b.map{it.hold}
            val vel=a.map{it.velocity}==b.map{it.velocity}
            val pedal=c.a.pedal==c.b.pedal
            val valid=when(c.kind){
                "velocity"->notes&&time&&hold&&!vel&&pedal
                "hold"->notes&&time&&!hold&&vel&&pedal
                "time"->notes&&!time&&hold&&vel&&pedal&&c.a.totalMs==c.b.totalMs
                "pedal"->notes&&time&&hold&&vel&&!pedal
                "combined"->notes&&time&&!hold&&!vel&&pedal
                else->false
            }
            ok(valid,"isolated comparison parameters "+c.title)
            ok(c.task.isNotBlank()&&c.observation.isNotBlank(),"complete comparison instructions "+c.title)
            for((name,f) in listOf("A" to c.a,"B" to c.b)){
                ok(f.tones.all{it.hold<=it.slot&&it.velocity in 1..127&&it.notes.all{n->n in Notes.LOW..Notes.HIGH}},"valid expression comparison audio "+c.title+name)
                ok(f.pedal.all{it.ms in 0L..f.totalMs}&&f.pedal.zipWithNext().all{(x,y)->x.ms<y.ms&&x.down!=y.down}&&
                   (f.pedal.isEmpty()||f.pedal.first().down&&!f.pedal.last().down),"ordered complete pedal transitions "+c.title+name)
                cardRows+=tsv(s.name,c.title,name,c.kind,f.tones.joinToString(" "){it.notes.joinToString("+")},f.tones.joinToString(" "){it.slot.toString()},f.tones.joinToString(" "){it.hold.toString()},f.tones.joinToString(" "){it.velocity.toString()},f.pedal.joinToString(" "){it.ms.toString()+":"+it.down},c.task,c.observation)
            }
        }
    }
    val directory=System.getenv("KEYQUEST_COURSE_AUDIT_DIR")
    if(!directory.isNullOrBlank()){
        val dir=java.io.File(directory);dir.mkdirs()
        java.io.File(dir,"20-eighth-world-editorial.tsv").writeText("\uFEFF"+rows.joinToString("\n")+"\n",Charsets.UTF_8)
        java.io.File(dir,"21-expression-comparisons.tsv").writeText("\uFEFF"+cardRows.joinToString("\n")+"\n",Charsets.UTF_8)
    }
}
