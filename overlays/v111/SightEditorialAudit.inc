
private fun auditSightEditorial(ok:(Boolean,String)->Unit){
    val skills=Game.worlds[9].skills
    val expected=skills.flatMap{s->(0..3).map{s to it}}.toSet()
    ok(skills.size==10&&SightEditorial.rows.keys==expected,"all 40 tenth-world blocks revised")
    ok(SightCards.skills==skills.toSet()&&SightCards.all.size==30,"30 reading cards in ten topics")
    ok(SightCards.all.map{it.spec}.distinct().size==30&&SightCards.all.map{it.asset}.distinct().size==30,"distinct score cards")
    fun tsv(vararg fields:Any?)=fields.joinToString("\t"){it.toString().replace("\t"," ").replace("\r"," ").replace("\n"," ")}
    val rows=mutableListOf(tsv("skill","step","explanation","rule","action","formative_question","answer","exam_question","exam_answer","score_asset"))
    for(s in skills)for((i,step) in GuidedCourse.lessons.getValue(s).withIndex()){
        val r=SightEditorial.rows.getValue(s to i)
        ok(step.explanation==r.explanation&&step.remember==r.rule&&step.action==r.action,"actual reading text "+s.name+" "+(i+1))
        ok(step.practice.explanation==step.remember&&step.check.explanation==step.remember,"same reviewed reading feedback "+step.practice.id)
        ok(step.practice.id=="guided_"+s.name+"_"+(i+1)+"_learn"&&step.check.id=="guided_"+s.name+"_"+(i+1)+"_check","preserve reading IDs "+step.practice.id)
        val score=GuidedReading.score(s,i)
        ok(score!=null&&score.asset=="read11_"+s.name.lowercase()+"_"+(i+1),"original score retained "+s.name)
        rows+=tsv(s.name,i+1,step.explanation,step.remember,step.action,step.practice.prompt,step.practice.answer,step.check.prompt,step.check.answer,score?.asset)
    }
    val cardRows=mutableListOf(tsv("skill","asset","score","bpm","prompt","answer","observation"))
    val lengths=mapOf("e" to 6,"q" to 12,"h" to 24,"w" to 48)
    for(s in skills){
        val bank=SightCards.bank(s)
        ok(bank.size==3,"three reading cards "+s.name)
        for(c in bank){
            val bass=c.spec.startsWith("bass ")
            val spec=c.spec.removePrefix("bass ")
            val meter=spec.substringBefore(" ").substringBefore("/").toInt()
            val bars=spec.substringAfter(" ").split(" / ")
            ok(meter in 2..4&&bars.size in 1..2&&c.bpm in 40..60,"valid reading setup "+c.asset)
            for(bar in bars){
                val tokens=bar.split(" ").map{it.split(":")}
                ok(tokens.sumOf{lengths.getValue(it[1])}==meter*12,"complete written measure "+c.asset)
                for(t in tokens){
                    val p=t[0].split("+")
                    if(p==listOf("r"))ok(t[1]=="q","supported quarter rest "+c.asset)
                    else{
                        val ns=p.map{WrittenPitch.parse(it).midi}
                        ok(ns.distinct().size==ns.size&&ns.all{it in Notes.LOW..Notes.HIGH&&if(bass)it in 36..59 else it in 60..83},"valid written pitches "+c.asset)
                        if(s==Skill.READ_CHORDS)ok(ns.size==3&&ns==ns.sorted(),"simultaneous three-note chord "+c.asset)
                        else ok(ns.size==1,"monophonic reading card "+c.asset)
                    }
                }
            }
            ok(c.answer.isNotBlank()&&c.prompt.isNotBlank()&&c.observation.isNotBlank(),"complete reading answer "+c.asset)
            cardRows+=tsv(s.name,c.asset,c.spec,c.bpm,c.prompt,c.answer,c.observation)
        }
        var previous:String?=null
        val rng=kotlin.random.Random(111)
        repeat(30){
            val next=SightCards.next(s,previous,rng)
            ok(next.asset!=previous&&next in bank,"no immediate repeated reading card "+s.name)
            previous=next.asset
        }
    }
    val directory=System.getenv("KEYQUEST_COURSE_AUDIT_DIR")
    if(!directory.isNullOrBlank()){
        val dir=java.io.File(directory);dir.mkdirs()
        java.io.File(dir,"24-tenth-world-editorial.tsv").writeText("\uFEFF"+rows.joinToString("\n")+"\n",Charsets.UTF_8)
        java.io.File(dir,"25-sight-reading-cards.tsv").writeText("\uFEFF"+cardRows.joinToString("\n")+"\n",Charsets.UTF_8)
    }
}
