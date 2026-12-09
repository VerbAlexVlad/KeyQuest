
private fun auditCreativeEditorial(ok:(Boolean,String)->Unit){
    val skills=Game.worlds[10].skills
    val expected=skills.flatMap{s->(0..3).map{s to it}}.toSet()
    ok(skills.size==10&&CreativeEditorial.rows.keys==expected,"all 40 eleventh-world blocks revised")
    ok(CreativeProjects.skills==skills.toSet()&&CreativeProjects.all.size==20,"20 projects in ten topics")
    ok(CreativeProjects.all.map{it.asset}.distinct().size==20,"unique creative assets")
    fun tsv(vararg fields:Any?)=fields.joinToString("\t"){it.toString().replace("\t"," ").replace("\r"," ").replace("\n"," ")}
    val rows=mutableListOf(tsv("skill","step","explanation","rule","action","formative_question","answer","exam_question","exam_answer","score_asset"))
    for(s in skills)for((i,step) in GuidedCourse.lessons.getValue(s).withIndex()){
        val r=CreativeEditorial.rows.getValue(s to i)
        ok(step.explanation==r.explanation&&step.remember==r.rule&&step.action==r.action,"actual creative text "+s.name+" "+(i+1))
        ok(step.practice.explanation==step.remember&&step.check.explanation==step.remember,"same reviewed creative feedback "+step.practice.id)
        ok(step.practice.id=="guided_"+s.name+"_"+(i+1)+"_learn"&&step.check.id=="guided_"+s.name+"_"+(i+1)+"_check","preserve creative IDs "+step.practice.id)
        val score=GuidedCreativity.score(s,i)
        ok(score!=null&&score.asset=="create12_"+s.name.lowercase()+"_"+(i+1),"original creative score "+s.name)
        rows+=tsv(s.name,i+1,step.explanation,step.remember,step.action,step.practice.prompt,step.practice.answer,step.check.prompt,step.check.answer,score?.asset)
    }
    val cardRows=mutableListOf(tsv("skill","asset","title","task","criteria","score","example","reflection"))
    val lengths=mapOf("e" to 1,"q" to 2,"h" to 4,"w" to 8)
    fun midi(p:String):Int{
        val pc=mapOf('C' to 0,'D' to 2,'E' to 4,'F' to 5,'G' to 7,'A' to 9,'B' to 11)
        return (p.last().digitToInt()+1)*12+pc.getValue(p.first())-(if('b' in p)1 else 0)
    }
    for(s in skills){
        val bank=CreativeProjects.bank(s)
        ok(bank.size==2,"two projects "+s.name)
        for(c in bank){
            val bars=c.spec.substringAfter(" ").split(" / ").map{bar->bar.split(" ").map{t->t.split(":").let{it[0] to it[1]}}}
            ok(c.spec.startsWith("4/4 ")&&bars.size in 1..4,"creative setup "+c.title)
            val all=bars.flatten()
            val notes=all.filter{it.first!="r"}.flatMap{it.first.split("+").map(::midi)}
            val pcs=notes.map{it%12}.toSet()
            ok(bars.all{bar->bar.sumOf{lengths.getValue(it.second)}==8},"full creative measures "+c.title)
            ok(notes.all{it in Notes.LOW..Notes.HIGH},"creative note range "+c.title)
            ok(all.filter{it.first=="r"}.all{it.second=="q"},"supported rests "+c.title)
            fun rhythm(i:Int)=bars[i].map{it.second}
            fun pitches(i:Int)=bars[i].map{it.first}
            val a=bars[0];val b=bars.getOrNull(1)
            val valid=when(c.kind){
                "repeat"->a==b
                "rhythm"->rhythm(0)==rhythm(1)&&pitches(0)!=pitches(1)
                "ending"->a.dropLast(1)==b!!.dropLast(1)&&rhythm(0)==rhythm(1)&&a.last().first!=b!!.last().first
                "breath"->a.last()==("r" to "q")&&b!!.last().first=="C4"
                "qa"->rhythm(0)==rhythm(1)&&a.last().first=="G4"&&b!!.last().first=="C4"
                "dialogue"->pitches(0).take(2)==pitches(1).take(2)&&a.last().first=="G4"&&b!!.last()==("C4" to "h")
                "rhythmChange"->pitches(0)==pitches(1)&&rhythm(0)!=rhythm(1)
                "octave"->pitches(0).map{midi(it)+12}==pitches(1).map(::midi)&&rhythm(0)==rhythm(1)
                "penta"->pcs.all{it in setOf(0,2,4,7,9)}&&pcs.size>=3
                "pentaSmall"->pcs.all{it in setOf(0,2,4,7,9)}&&pcs.size in 2..3&&all.count{it.first=="r"}==1
                "bluesPass"->pcs.all{it in setOf(0,3,5,6,7,10)}&&notes.windowed(3).any{it==listOf(65,66,67)}
                "blues"->pcs.all{it in setOf(0,3,5,6,7,10)}&&a.any{it.first=="r"}&&b!!.last().first=="C4"
                "improvTwo"->notes.toSet()==setOf(60,64)
                "improvChord"->pcs.all{it in setOf(0,4,7)}&&all.any{it.first=="r"}
                "aba"->bars.size==3&&a==bars[2]&&a!=b
                "aaba","aabaSong"->bars.size==4&&a==b&&a==bars[3]&&a!=bars[2]&&rhythm(0)!=rhythm(2)
                "chords"->pitches(0)==listOf("C4+E4+G4")&&pitches(1)==listOf("G4+B4+D5")
                "balance"->all.all{it.first!="r"&&!it.first.contains("+")}
                else->false
            }
            ok(valid,"worked creative example meets conditions "+c.title)
            ok(listOf(c.task,c.criteria,c.example,c.reflection).all{it.isNotBlank()},"complete creative project "+c.title)
            cardRows+=tsv(s.name,c.asset,c.title,c.task,c.criteria,c.spec,c.example,c.reflection)
        }
    }
    val directory=System.getenv("KEYQUEST_COURSE_AUDIT_DIR")
    if(!directory.isNullOrBlank()){
        val dir=java.io.File(directory);dir.mkdirs()
        java.io.File(dir,"26-eleventh-world-editorial.tsv").writeText("\uFEFF"+rows.joinToString("\n")+"\n",Charsets.UTF_8)
        java.io.File(dir,"27-creative-projects.tsv").writeText("\uFEFF"+cardRows.joinToString("\n")+"\n",Charsets.UTF_8)
    }
}
