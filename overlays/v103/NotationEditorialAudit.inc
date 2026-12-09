
private fun auditNotationEditorial(ok:(Boolean,String)->Unit){
    val skills=Game.worlds[1].skills
    val expected=skills.flatMap{s->(0..3).map{s to it}}.toSet()
    ok(skills.size==10&&NotationEditorial.rows.keys==expected,"all 40 second-world blocks revised")
    ok(ReadingTransfer.skills==skills.toSet(),"independent reading for all ten notation lessons")
    fun midi(p:String):Int{
        val pitch=mapOf('C' to 0,'D' to 2,'E' to 4,'F' to 5,'G' to 7,'A' to 9,'B' to 11)
        return (p.last().digitToInt()+1)*12+pitch.getValue(p.first())
    }
    // Independently listed expected pitches and clefs for each existing figure.
    // Comma separates figures; slash separates simultaneous staves.
    val figureSpecs=mapOf(
        Skill.STAFF_LINES to listOf("T:E4","T:E4 F4 G4","T:E4","T:E4 G4 B4,T:D5 F5"),
        Skill.STAFF to listOf("T:G4","T:E4 F4 G4","T:C4 D4 E4","T:C4 D4 E4,T:E4 F4 G4"),
        Skill.STAFF_SPACES to listOf("T:F4","T:A4","T:C5 E5","T:F4 A4 C5 E5"),
        Skill.LEDGER to listOf("T:C4 E4","T:C4","T:C4 D4 E4","T:F5 G5 A5"),
        Skill.BASS to listOf("B:F3","B:G2","B:C3 D3 E3 F3","B:C3 D3 E3,B:F3 G3"),
        Skill.BASS_LINES to listOf("B:G2 B2","B:D3","B:F3","B:G2 B2 D3,B:F3 A3"),
        Skill.BASS_SPACES to listOf("B:A2","B:C3","B:E3","B:A2 C3 E3 G3,B:C4"),
        Skill.GRAND to listOf("T:E4 G4/B:C3 G3","T:C4/B:C4","T:E4/B:C3","T:C4/B:C4"),
        Skill.READ_INTERVAL to listOf("T:C4 D4 E4,T:E4 D4 C4","T:C4 D4","T:C4 E4 G4","T:C4 E4 D4 F4"),
        Skill.READ_FIRST to listOf("T:C4 D4 E4 F4","T:E4 D4 C4 D4","T:G4 E4 F4 D4","T:C4 E4 D4 F4")
    )
    val rows=mutableListOf<String>()
    fun tsv(vararg fields:Any?)=fields.joinToString("\t"){it.toString().replace("\t"," ").replace("\r"," ").replace("\n"," ")}
    rows+=tsv("skill","step","explanation","rule","action","formative_question","answer","exam_question","exam_answer")
    for(s in skills)for((i,step) in GuidedCourse.lessons.getValue(s).withIndex()){
        val r=NotationEditorial.rows.getValue(s to i)
        ok(step.explanation==r.explanation&&step.remember==r.rule&&step.action==r.action,"actual notation text "+s.name+" "+(i+1))
        ok(step.practice.prompt==r.prompt&&step.practice.answer==r.answer&&step.practice.options==r.options,"actual notation formative item "+step.practice.id)
        ok(step.practice.explanation==step.remember&&step.check.explanation==step.remember,"same reviewed notation feedback "+step.practice.id)
        ok(step.practice.id=="guided_"+s.name+"_"+(i+1)+"_learn"&&step.check.id=="guided_"+s.name+"_"+(i+1)+"_check","preserve notation IDs "+step.practice.id)
        val specs=figureSpecs.getValue(s)[i].split(",")
        val figures=GuidedNext.figures(s,i)
        ok(figures.size==specs.size,"expected notation figure count "+s.name+" "+i)
        for((figure,spec) in figures.zip(specs)){
            val staves=spec.split("/")
            ok(figure.bars.size==staves.size,"expected staff count "+s.name+" "+i)
            for((bar,staff) in figure.bars.zip(staves)){
                val pitches=staff.substringAfter(":").split(" ").map(::midi)
                val clef=if(staff.startsWith("T:"))ScoreClef.TREBLE else ScoreClef.BASS
                ok(bar.clef==clef&&Notation.sounding(bar).map{it.midi}==pitches,"reviewed notation pitches and clef "+s.name+" "+i)
                ok(Notation.sounding(bar).map{it.onset}==pitches.indices.map{it*12}&&Notation.sounding(bar).all{it.units==12},"quarter notes aligned "+s.name+" "+i)
            }
        }
        rows+=tsv(s.name,i+1,step.explanation,step.remember,step.action,step.practice.prompt,step.practice.answer,step.check.prompt,step.check.answer)
    }
    val cardRows=mutableListOf(tsv("skill","card","instruction","pitches","answer"))
    for(s in skills){
        val bank=ReadingTransfer.bank(s)
        ok(bank.size>=4&&bank.map{it.key}.distinct().size==bank.size,"distinct reading card bank "+s.name)
        for(c in bank){
            ok(c.bars.isNotEmpty()&&c.answer.isNotBlank()&&c.instruction.isNotBlank(),"complete independent card "+c.key)
            ok(c.bars.all{bar->Notation.sounding(bar).all{it.midi in Notes.LOW..Notes.HIGH&&it.units==12}&&bar.notes.sumOf{it.length.units}==bar.totalUnits},"valid independent notation "+c.key)
            if(s==Skill.GRAND)ok(c.bars.map{it.clef}==listOf(ScoreClef.TREBLE,ScoreClef.BASS),"grand staff reading "+c.key)
            if(s==Skill.READ_FIRST)ok(c.showMeter&&c.bars.single().notes.size==4&&c.bars.single().totalUnits==48,"independent full 4/4 bar "+c.key)
            val pitches=c.bars.flatMap{Notation.sounding(it)}.map{it.midi}
            val names=c.key.substringAfter(":").replace(": ",",").split(':',',')
            val expectedPitches=if(names==listOf("same"))listOf(60,60)else names.map(::midi)
            ok(pitches==expectedPitches,"independent score matches solution "+c.key)
            cardRows+=tsv(s.name,c.key,c.instruction,pitches.joinToString(","),c.answer)
        }
        var previous:String?=null
        val rng=kotlin.random.Random(103)
        repeat(30){
            val next=ReadingTransfer.next(s,previous,rng)
            ok(next.key!=previous&&next in bank,"no immediate repeated reading card "+s.name)
            previous=next.key
        }
    }
    val directory=System.getenv("KEYQUEST_COURSE_AUDIT_DIR")
    if(!directory.isNullOrBlank()){
        val dir=java.io.File(directory);dir.mkdirs()
        java.io.File(dir,"08-second-world-editorial.tsv").writeText("\uFEFF"+rows.joinToString("\n")+"\n",Charsets.UTF_8)
        java.io.File(dir,"09-independent-reading-cards.tsv").writeText("\uFEFF"+cardRows.joinToString("\n")+"\n",Charsets.UTF_8)
    }
}
