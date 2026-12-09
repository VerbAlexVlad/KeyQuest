
private fun auditHandsEditorial(ok:(Boolean,String)->Unit){
    val skills=Game.worlds[3].skills
    val expected=skills.flatMap{s->(0..3).map{s to it}}.toSet()
    ok(skills.size==10&&HandsEditorial.rows.keys==expected,"all 40 fourth-world blocks revised")
    fun tsv(vararg fields:Any?)=fields.joinToString("\t"){it.toString().replace("\t"," ").replace("\r"," ").replace("\n"," ")}
    val rows=mutableListOf(tsv("skill","step","explanation","rule","action","formative_question","answer","exam_question","exam_answer"))
    val fragments=mutableListOf(tsv("skill","part","range","units","events"))
    for(s in skills){
        for((i,step) in GuidedCourse.lessons.getValue(s).withIndex()){
            val r=HandsEditorial.rows.getValue(s to i)
            ok(step.explanation==r.explanation&&step.remember==r.rule&&step.action==r.action,"actual hands text "+s.name+" "+(i+1))
            ok(step.practice.prompt==r.prompt&&step.practice.answer==r.answer&&step.practice.options==r.options,"actual hands formative item "+step.practice.id)
            ok(step.practice.explanation==step.remember&&step.check.explanation==step.remember,"same reviewed hands feedback "+step.practice.id)
            ok(step.practice.id=="guided_"+s.name+"_"+(i+1)+"_learn"&&step.check.id=="guided_"+s.name+"_"+(i+1)+"_check","preserve hands IDs "+step.practice.id)
            rows+=tsv(s.name,i+1,step.explanation,step.remember,step.action,step.practice.prompt,step.practice.answer,step.check.prompt,step.check.answer)
        }
        val duo=GuidedHands.duo(s)
        val n=duo.right.bars.size
        val ranges=HandsFragments.ranges(s)
        ok(ranges.size==2*n-1&&ranges.distinct().size==ranges.size,"all individual bars and adjacent pairs "+s.name)
        for(part in listOf(Part.RIGHT,Part.LEFT,Part.BOTH))for(range in ranges){
            val fragment=HandsFragments.get(s,range,part)
            val active=if(part==Part.BOTH)listOf(Part.RIGHT,Part.LEFT)else listOf(part)
            ok(fragment.bars.size==range.last-range.first+1&&fragment.bars.all{it.size==active.size},"fragment score staves "+s.name+" "+range.label)
            val startUnits=(0 until range.first).sumOf{GuidedHands.score(s,it,Part.RIGHT).totalUnits}
            val endUnits=startUnits+fragment.totalUnits
            // Compare against real full-duet scored timing at 60 BPM (4 ticks per quarter).
            val tick=tickMs(1,60)
            fun ms(units:Int)=units/3*tick
            for(p in active){
                val actual=fragment.events.filter{it.part==p}.map{Triple(it.midi,ms(it.onset),ms(it.units))}
                val expectedEvents=duo.expected(60,p).filter{it.startMs>=ms(startUnits)&&it.startMs<ms(endUnits)}
                    .map{Triple(it.note,it.startMs-ms(startUnits),it.durationMs)}
                ok(actual==expectedEvents,"fragment matches assessed notes and timing "+s.name+" "+p.name+" "+range.label)
            }
            ok(fragment.events.all{it.onset>=0&&it.units>0&&it.onset+it.units<=fragment.totalUnits},"fragment event bounds "+s.name)
            fragments+=tsv(s.name,part.name,range.label,fragment.totalUnits,fragment.events.joinToString(";"){it.part.name+":"+it.midi+"@"+it.onset+"+"+it.units})
        }
    }
    val directory=System.getenv("KEYQUEST_COURSE_AUDIT_DIR")
    if(!directory.isNullOrBlank()){
        val dir=java.io.File(directory);dir.mkdirs()
        java.io.File(dir,"12-fourth-world-editorial.tsv").writeText("\uFEFF"+rows.joinToString("\n")+"\n",Charsets.UTF_8)
        java.io.File(dir,"13-hands-fragments.tsv").writeText("\uFEFF"+fragments.joinToString("\n")+"\n",Charsets.UTF_8)
    }
}
