
private fun auditHarmonyEditorial(ok:(Boolean,String)->Unit){
    val skills=Game.worlds[5].skills
    val expected=skills.flatMap{s->(0..3).map{s to it}}.toSet()
    ok(skills.size==10&&HarmonyEditorial.rows.keys==expected,"all 40 sixth-world blocks revised")
    ok(HarmonyTransfer.skills==skills.toSet()&&HarmonyTransfer.all.size==40,"40 harmony construction cards in ten topics")
    fun tsv(vararg fields:Any?)=fields.joinToString("\t"){it.toString().replace("\t"," ").replace("\r"," ").replace("\n"," ")}
    val rows=mutableListOf(tsv("skill","step","explanation","rule","action","formative_question","answer","exam_question","exam_answer"))
    for(s in skills)for((i,step) in GuidedCourse.lessons.getValue(s).withIndex()){
        val r=HarmonyEditorial.rows.getValue(s to i)
        ok(step.explanation==r.explanation&&step.remember==r.rule&&step.action==r.action,"actual harmony text "+s.name+" "+(i+1))
        ok(step.practice.prompt==r.prompt&&step.practice.answer==r.answer&&step.practice.options==r.options,"actual harmony formative item "+step.practice.id)
        ok(step.practice.explanation==step.remember&&step.check.explanation==step.remember,"same reviewed harmony feedback "+step.practice.id)
        ok(step.practice.id=="guided_"+s.name+"_"+(i+1)+"_learn"&&step.check.id=="guided_"+s.name+"_"+(i+1)+"_check","preserve harmony IDs "+step.practice.id)
        rows+=tsv(s.name,i+1,step.explanation,step.remember,step.action,step.practice.prompt,step.practice.answer,step.check.prompt,step.check.answer)
    }
    fun offsets(s:String)=s.split(",").map{it.toInt()}
    fun chord(root:Int,s:String)=offsets(s).map{root+it}
    val cardRows=mutableListOf(tsv("skill","card","type","root","parameter","written_answer","midi_groups","explanation"))
    for(s in skills){
        val bank=HarmonyTransfer.bank(s)
        ok(bank.size==4&&bank.map{it.key}.distinct().size==4,"four independent harmony cards "+s.name)
        for(c in bank){
            val a=c.root.midi;val groups=c.groups.map{g->g.map{it.midi}}
            val target:List<List<Int>> = when(c.kind){
                "chord"->listOf(chord(a,c.parameter))
                "contrast"->{val n=chord(a,c.parameter);n.map{listOf(it)}+listOf(n)}
                "inversion"->{
                    val p=c.parameter.split(";")
                    val n=chord(a,p[0]).toMutableList()
                    repeat(p[1].toInt()){n.add(n.removeAt(0)+12)}
                    listOf(n)
                }
                "progression"->c.parameter.split(";").map{g->
                    val p=g.split(":");chord(a+p[0].toInt(),p[1])
                }
                "contrast7"->c.parameter.split(";").map{chord(a,it)}
                "arp"->{val n=chord(a,c.parameter);(n+listOf(a+12)+n.reversed()).map{listOf(it)}}
                "accomp"->c.parameter.split(";").map{g->
                    val p=g.split(":");chord(WrittenPitch.parse(p[0]).midi,p[1])
                }
                else->emptyList()
            }
            ok(groups==target&&groups.isNotEmpty(),"harmony target formulas and grouping "+c.key)
            ok(groups.all{g->g.isNotEmpty()&&g.distinct().size==g.size&&g==g.sorted()&&g.all{it in Notes.LOW..Notes.HIGH}},"valid voiced keyboard groups "+c.key)
            if(c.kind=="accomp")ok(groups.all{g->g.any{it%12==a%12}},"melody pitch class in all proposed chords "+c.key)
            if(c.kind=="arp")ok(groups.size==7&&groups.count{it==listOf(a+12)}==1,"arpeggio single turning note "+c.key)
            ok(c.prompt.isNotBlank()&&c.answer.isNotBlank(),"complete harmony card "+c.key)
            cardRows+=tsv(s.name,c.key,c.kind,c.root,c.parameter,c.groups.joinToString(" "){it.joinToString("+")},groups.joinToString(" "){it.joinToString("+")},c.answer)
        }
        var previous:String?=null
        val rng=kotlin.random.Random(107)
        repeat(30){
            val next=HarmonyTransfer.next(s,previous,rng)
            ok(next.key!=previous&&next in bank,"no immediate repeated harmony card "+s.name)
            previous=next.key
        }
    }
    val directory=System.getenv("KEYQUEST_COURSE_AUDIT_DIR")
    if(!directory.isNullOrBlank()){
        val dir=java.io.File(directory);dir.mkdirs()
        java.io.File(dir,"16-sixth-world-editorial.tsv").writeText("\uFEFF"+rows.joinToString("\n")+"\n",Charsets.UTF_8)
        java.io.File(dir,"17-harmony-construction.tsv").writeText("\uFEFF"+cardRows.joinToString("\n")+"\n",Charsets.UTF_8)
    }
}
