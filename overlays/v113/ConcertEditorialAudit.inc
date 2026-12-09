
private fun auditConcertEditorial(ok:(Boolean,String)->Unit){
    val skills=Game.worlds[11].skills
    val expected=skills.flatMap{s->(0..3).map{s to it}}.toSet()
    ok(skills.size==10&&ConcertEditorial.rows.keys==expected,"all 40 twelfth-world blocks revised")
    ok(ConcertWorkshop.plans.keys==skills.toSet(),"ten concert rehearsal plans")
    fun tsv(vararg fields:Any?)=fields.joinToString("\t"){it.toString().replace("\t"," ").replace("\r"," ").replace("\n"," ")}
    val rows=mutableListOf(tsv("skill","step","explanation","rule","action","formative_question","answer","exam_question","exam_answer","score_asset"))
    val plans=mutableListOf(tsv("skill","title","step_1","step_2","step_3","evidence"))
    val fragments=mutableListOf(tsv("skill","part","range","units","events"))
    for(s in skills){
        for((i,step) in GuidedCourse.lessons.getValue(s).withIndex()){
            val r=ConcertEditorial.rows.getValue(s to i)
            ok(step.explanation==r.explanation&&step.remember==r.rule&&step.action==r.action,"actual concert text "+s.name+" "+(i+1))
            ok(step.practice.explanation==step.remember&&step.check.explanation==step.remember,"same reviewed concert feedback "+step.practice.id)
            ok(step.practice.id=="guided_"+s.name+"_"+(i+1)+"_learn"&&step.check.id=="guided_"+s.name+"_"+(i+1)+"_check","preserve concert IDs "+step.practice.id)
            val score=GuidedConcert.score(s,i)
            ok(score!=null&&score.asset=="concert13_"+s.name.lowercase()+"_"+(i+1),"original concert score "+s.name)
            rows+=tsv(s.name,i+1,step.explanation,step.remember,step.action,step.practice.prompt,step.practice.answer,step.check.prompt,step.check.answer,score?.asset)
        }
        val plan=ConcertWorkshop.plans.getValue(s)
        ok(plan.steps.size==3&&plan.steps.all{it.isNotBlank()}&&plan.evidence.isNotBlank(),"complete rehearsal plan "+s.name)
        plans+=tsv(s.name,plan.title,plan.steps[0],plan.steps[1],plan.steps[2],plan.evidence)
        val ranges=ConcertWorkshop.ranges(s)
        if(s !in ConcertWorkshop.duetSkills){
            ok(ranges.isEmpty(),"no invented duet "+s.name)
            continue
        }
        val d=ConcertCourse.duos.first{it.practice==Academy.lesson(s).practice}
        val n=d.right.bars.size
        ok(ranges.size==2*n-1&&ranges.distinct().size==ranges.size,"all individual bars and adjacent pairs "+s.name)
        for(part in listOf(Part.RIGHT,Part.LEFT,Part.BOTH))for(range in ranges){
            val fragment=ConcertWorkshop.fragment(s,range,part)
            val active=if(part==Part.BOTH)listOf(Part.RIGHT,Part.LEFT)else listOf(part)
            ok(fragment.bars.size==range.last-range.first+1&&fragment.bars.all{it.size==active.size},"concert fragment staves "+s.name+" "+range.label)
            val startUnits=(0 until range.first).sumOf{ScoreBar.from(d.meter,d.right.bars[it]).totalUnits}
            val endUnits=startUnits+fragment.totalUnits
            val tick=tickMs(1,60)
            fun ms(units:Int)=units/3*tick
            for(p in active){
                val actual=fragment.events.filter{it.part==p}.map{Triple(it.midi,ms(it.onset),ms(it.units))}
                val exp=d.expected(60,p).filter{it.startMs>=ms(startUnits)&&it.startMs<ms(endUnits)}.map{Triple(it.note,it.startMs-ms(startUnits),it.durationMs)}
                ok(actual==exp,"concert fragment matches assessed notes and timing "+s.name+" "+p.name+" "+range.label)
            }
            ok(fragment.events.all{it.onset>=0&&it.units>0&&it.onset+it.units<=fragment.totalUnits},"concert fragment bounds "+s.name)
            fragments+=tsv(s.name,part.name,range.label,fragment.totalUnits,fragment.events.joinToString(";"){it.part.name+":"+it.midi+"@"+it.onset+"+"+it.units})
        }
    }
    val boss=Challenge.FINAL_MASTER
    val total=Game.questions(boss,kotlin.random.Random(113)).size
    fun result(scores:List<Int>)=BattleResult(boss,total,total,boss.midiCount,boss.midiCount,10000L,scores.minOrNull(),scores)
    ok(!result(listOf(98,86,84)).won,"weak final phase cannot be compensated")
    ok(result(listOf(85,85,85)).won,"all final thresholds satisfied")
    val directory=System.getenv("KEYQUEST_COURSE_AUDIT_DIR")
    if(!directory.isNullOrBlank()){
        val dir=java.io.File(directory);dir.mkdirs()
        java.io.File(dir,"28-twelfth-world-editorial.tsv").writeText("\uFEFF"+rows.joinToString("\n")+"\n",Charsets.UTF_8)
        java.io.File(dir,"29-concert-rehearsal-plans.tsv").writeText("\uFEFF"+plans.joinToString("\n")+"\n",Charsets.UTF_8)
        java.io.File(dir,"30-concert-fragments.tsv").writeText("\uFEFF"+fragments.joinToString("\n")+"\n",Charsets.UTF_8)
    }
}
