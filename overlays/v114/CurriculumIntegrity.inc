
private fun auditCurriculumIntegrity(ok:(Boolean,String)->Unit){
    val skills=Game.worlds.flatMap{it.skills}
    val index=skills.withIndex().associate{it.value to it.index}
    val deps=skills.associateWith{Academy.lesson(it).requires.toSet()}
    val active=skills.flatMap{GuidedCourse.bank(it)}
    val legacy=skills.flatMap{Academy.bank(it)}
    ok(active.size==960&&active.map{it.id}.distinct().size==active.size,"960 active unique items")
    ok(legacy.isNotEmpty()&&legacy.map{it.id}.distinct().size==legacy.size,"unique legacy item IDs")
    ok(active.map{it.id}.toSet().intersect(legacy.map{it.id}.toSet()).isEmpty(),"active and optional IDs do not collide")
    for(q in active+legacy){
        val options=q.options.map{it.trim()}
        ok(q.prompt.isNotBlank()&&q.explanation.isNotBlank()&&options.size>=2&&options.none{it.isBlank()}&&options.distinct().size==options.size&&q.options.count{it==q.answer}==1,"structurally valid item "+q.id)
    }
    fun closure(initial:Collection<Skill>):Set<Skill>{
        val seen=initial.toMutableSet()
        val pending=initial.toMutableList()
        while(pending.isNotEmpty()){
            val s=pending.removeAt(pending.lastIndex)
            for(p in deps.getValue(s))if(seen.add(p))pending.add(p)
        }
        return seen
    }
    val lines=mutableListOf("lesson\tskill\tprerequisites\ttransitive_prerequisites\tactive_questions\toptional_questions")
    for(s in skills){
        ok(deps.getValue(s).all{p->p in index&&index.getValue(p)<index.getValue(s)},"prerequisite precedes lesson "+s.name)
        ok(s !in closure(deps.getValue(s)),"acyclic prerequisite graph "+s.name)
        val bank=GuidedCourse.bank(s)
        ok(bank.size==8&&bank.map{it.prompt.trim()}.distinct().size==bank.size,"distinct question prompts within lesson "+s.name)
        val expected=GuidedCourse.lessons.getValue(s).map{it.check.id}.toSet()
        for(seed in 0..15){
            val exam=GuidedCourse.exam(s,kotlin.random.Random(seed))
            ok(exam.map{it.id}.toSet()==expected&&exam.size==4,"exam covers all four taught checks "+s.name+" seed "+seed)
            for(q in exam){
                val original=bank.first{it.id==q.id}
                ok(original.prompt==q.prompt&&original.answer==q.answer&&original.options.toSet()==q.options.toSet(),"shuffled question preserves content "+q.id)
            }
        }
        lines+=listOf(index.getValue(s)+1,s.name,deps.getValue(s).joinToString(","){it.name},closure(deps.getValue(s)).size,bank.size,Academy.bank(s).size).joinToString("\t")
    }
    val bossLines=mutableListOf("boss\tworld\tdirect_requirements\tprerequisite_closure\ttheory_questions\tmidi_questions\tworld_skills_not_required")
    for(b in Challenge.values()){
        val ready=closure(b.required)
        ok(b.theorySkills.all{it in ready},"boss theory is included in prerequisite closure "+b.name)
        ok((b.required+b.theorySkills).all{index.getValue(it)/10+1<=b.world},"boss never requires future world skill "+b.name)
        val expected=b.theorySkills.flatMap{GuidedCourse.lessons.getValue(it).map{step->step.check.id}}.toSet()
        for(seed in 0..15){
            val questions=Game.questions(b,kotlin.random.Random(seed))
            ok(questions.size==expected.size&&questions.map{it.id}.toSet()==expected,"boss covers declared taught checks "+b.name+" seed "+seed)
        }
        val missing=Game.worlds[b.world-1].skills.filter{it !in ready}
        bossLines+=listOf(b.name,b.world,b.required.size,ready.size,expected.size,b.midiCount,missing.joinToString(","){it.name}).joinToString("\t")
    }
    // Explicit targeted regressions. Text from the post-overlay runtime, not draft rows.
    fun step(s:Skill,n:Int)=GuidedCourse.lessons.getValue(s)[n-1]
    ok(step(Skill.SIXTEENTHS,1).practice.answer=="4"&&step(Skill.SIXTEENTHS,1).check.answer=="2","sixteenths check different from formative")
    ok(step(Skill.EAR_RHYTHM,2).check.prompt.startsWith("Первый звук")&&step(Skill.EAR_RHYTHM,2).check.answer=="Половинная, четверть, четверть","unambiguous chronological rhythm")
    ok(step(Skill.MINOR,4).remember.contains("обязательном зачёте проверяется натуральный"),"minor exam feedback")
    ok(step(Skill.FIFTHS,4).remember.contains("добавляется диез"),"fifths exam feedback")
    ok(step(Skill.MAJOR_CHORD,4).remember.contains("обе руки")&&step(Skill.SEVENTH,1).remember.contains("обе руки"),"safe chord span feedback")
    ok(step(Skill.EAR_INNER,3).remember.contains("Внутренний слух"),"inner hearing feedback")
    val directory=System.getenv("KEYQUEST_COURSE_AUDIT_DIR")
    if(!directory.isNullOrBlank()){
        val dir=java.io.File(directory);dir.mkdirs()
        java.io.File(dir,"31-prerequisite-graph.tsv").writeText("\uFEFF"+lines.joinToString("\n")+"\n",Charsets.UTF_8)
        java.io.File(dir,"32-boss-requirement-coverage.tsv").writeText("\uFEFF"+bossLines.joinToString("\n")+"\n",Charsets.UTF_8)
    }
    println("COURSE INTEGRITY: "+skills.size+" lessons; "+deps.values.sumOf{it.size}+" prerequisite edges; "+active.size+" active and "+legacy.size+" optional/legacy items; "+Challenge.values().size+" boss definitions; 16 seeds per lesson and boss.")
}
