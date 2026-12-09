
private fun auditTonalityEditorial(ok:(Boolean,String)->Unit){
    val skills=Game.worlds[4].skills
    val expected=skills.flatMap{s->(0..3).map{s to it}}.toSet()
    ok(skills.size==10&&TonalityEditorial.rows.keys==expected,"all 40 fifth-world blocks revised")
    ok(TonalityTransfer.skills==skills.toSet()&&TonalityTransfer.all.size==40,"40 construction cards in ten topics")
    fun tsv(vararg fields:Any?)=fields.joinToString("\t"){it.toString().replace("\t"," ").replace("\r"," ").replace("\n"," ")}
    val rows=mutableListOf(tsv("skill","step","explanation","rule","action","formative_question","answer","exam_question","exam_answer"))
    for(s in skills)for((i,step) in GuidedCourse.lessons.getValue(s).withIndex()){
        val r=TonalityEditorial.rows.getValue(s to i)
        ok(step.explanation==r.explanation&&step.remember==r.rule&&step.action==r.action,"actual tonality text "+s.name+" "+(i+1))
        ok(step.practice.prompt==r.prompt&&step.practice.answer==r.answer&&step.practice.options==r.options,"actual tonality formative item "+step.practice.id)
        ok(step.practice.explanation==step.remember&&step.check.explanation==step.remember,"same reviewed tonality feedback "+step.practice.id)
        ok(step.practice.id=="guided_"+s.name+"_"+(i+1)+"_learn"&&step.check.id=="guided_"+s.name+"_"+(i+1)+"_check","preserve tonality IDs "+step.practice.id)
        rows+=tsv(s.name,i+1,step.explanation,step.remember,step.action,step.practice.prompt,step.practice.answer,step.check.prompt,step.check.answer)
    }
    val shifted=GuidedHarmony.figures(Skill.TRANSPOSE,1).single()
    ok(shifted.midi.flatten()==listOf(60,62,64,59,61,63),"transposition preserves actual pitches")
    ok(shifted.groups.flatten().takeLast(3)==listOf("B3","C♯4","D♯4").map(WrittenPitch::parse),"B major written spelling")
    val cardRows=mutableListOf(tsv("skill","card","type","source","parameter","written_answer","midi","explanation"))
    for(s in skills){
        val bank=TonalityTransfer.bank(s)
        ok(bank.size==4&&bank.map{it.key}.distinct().size==4,"four independent construction cards "+s.name)
        for(c in bank){
            val a=c.source.map{it.midi};val b=c.notes.map{it.midi}
            val intervals=b.zipWithNext{p,q->q-p}
            val valid=when(c.kind){
                "step","relative","transpose"->b==a.map{it+c.parameter.toInt()}
                "degree"->b==c.parameter.split(",").map{a.first()+listOf(0,2,4,5,7,9,11,12)[it.toInt()-1]}
                "major"->b.first()==a.first()&&intervals==listOf(2,2,1,2,2,2,1)
                "minor"->b.first()==a.first()&&intervals==listOf(2,1,2,2,1,2,2)
                "harmonic"->b.first()==a.first()&&intervals==listOf(2,1,2,2,1,3,1)
                "melodic"->b.first()==a.first()&&intervals==listOf(2,1,2,2,2,2,1)
                "fingers"->{
                    val up=listOf(60,62,64,65,67,69,71,72)
                    val fingers=c.parameter.split(",").map{it.toInt()}
                    val left=listOf(5,4,3,2,1,3,2,1)
                    val right=listOf(1,2,3,1,2,3,4,5)
                    b.first()==a.first()&&(b==up||b==up.reversed())&&(fingers==left||fingers==right)
                }
                "signature"->{
                    val count=c.parameter.toInt()
                    val signs=if(count>0)listOf("F♯","C♯","G♯","D♯","A♯","E♯","B♯").take(count)
                        else listOf("B♭","E♭","A♭","D♭","G♭","C♭","F♭").take(-count)
                    val classes=signs.map{WrittenPitch.parse(it+"4").midi%12}.toSet()
                    b.map{it%12}.toSet()==classes
                }
                "circle"->(b.first()-a.first()-7*c.parameter.toInt())%12==0
                else->false
            }
            ok(valid&&b.all{it in Notes.LOW..Notes.HIGH},"construction solution "+c.key)
            ok(c.prompt.isNotBlank()&&c.answer.isNotBlank(),"complete construction card "+c.key)
            cardRows+=tsv(s.name,c.key,c.kind,c.source.joinToString(" "),c.parameter,c.notes.joinToString(" "),b.joinToString(","),c.answer)
        }
        var previous:String?=null
        val rng=kotlin.random.Random(106)
        repeat(30){
            val next=TonalityTransfer.next(s,previous,rng)
            ok(next.key!=previous&&next in bank,"no immediate repeated construction card "+s.name)
            previous=next.key
        }
    }
    val directory=System.getenv("KEYQUEST_COURSE_AUDIT_DIR")
    if(!directory.isNullOrBlank()){
        val dir=java.io.File(directory);dir.mkdirs()
        java.io.File(dir,"14-fifth-world-editorial.tsv").writeText("\uFEFF"+rows.joinToString("\n")+"\n",Charsets.UTF_8)
        java.io.File(dir,"15-tonality-construction.tsv").writeText("\uFEFF"+cardRows.joinToString("\n")+"\n",Charsets.UTF_8)
    }
}
