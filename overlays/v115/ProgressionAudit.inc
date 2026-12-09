
private fun auditProgression(ok:(Boolean,String)->Unit){
    val skills=Game.worlds.flatMap{it.skills}
    val now=100L*DAY_MS
    val known=Mastery(attempts=1,lastScore=100,best=100,due=now+DAY_MS,last=now,passed=true)
    val mastery=skills.associateWith{known}
    var full=AcademyState(mastery=mastery)
    for(s in skills){
        val l=Academy.lesson(s)
        l.practice?.let{p->full=Academy.practice(full,p,if(l.midiRequired)Input.MIDI else Input.TOUCH,100,now)}
    }
    ok(skills.all{Academy.completed(full,it)},"all lesson credits can complete course")
    val rows=mutableListOf("skill\ttheory_required\tpractice\tmidi_required\tactive_exam_questions")
    for(s in skills){
        val l=Academy.lesson(s)
        val missingTheory=full.copy(mastery=full.mastery-s)
        ok(!Academy.completed(missingTheory,s),"no complete lesson without theory "+s.name)
        val exam=GuidedCourse.exam(s,kotlin.random.Random(115))
        ok(CourseProgress.isCurrentExam(s,exam),"actual shuffled exam accepted "+s.name)
        ok(!CourseProgress.isCurrentExam(s,exam.take(1))&&!CourseProgress.isCurrentExam(s,List(4){exam.first()}),"partial or repeated question cannot certify "+s.name)
        ok(!CourseProgress.isCurrentExam(s,exam.mapIndexed{i,q->if(i==0)q.copy(answer=q.options.first{it!=q.answer})else q}),"altered answer rejected "+s.name)
        val good=Academy.record(missingTheory,s,exam,exam.map{it.answer},1000,now)
        ok(Academy.theoryPassed(good,s)&&good.mastery.getValue(s).due==now+DAY_MS,"complete exam establishes mastery "+s.name)
        val diagnostic=Academy.record(missingTheory,s,exam,exam.map{it.answer},1000,now,true)
        ok(!Academy.theoryPassed(diagnostic,s)&&diagnostic.mastery==missingTheory.mastery,"diagnostic cannot certify "+s.name)
        val failed=Academy.record(good,s,exam,exam.mapIndexed{i,q->if(i==0)q.options.first{it!=q.answer}else q.answer},1000,now+DAY_MS)
        ok(Academy.theoryPassed(failed,s)&&failed.mastery.getValue(s).due==now+2*DAY_MS&&Game.xp(failed,GameState())==Game.xp(good,GameState()),"failed repeat preserves mastery and XP "+s.name)
        val p=l.practice
        if(p!=null){
            val missing=full.copy(practical=full.practical-p)
            ok(!Academy.completed(missing,s),"no complete lesson without required practice "+s.name)
            val touch=Academy.practice(missing,p,Input.TOUCH,100,now)
            if(l.midiRequired){
                ok(!Academy.completed(touch,s),"touch cannot substitute MIDI "+s.name)
                ok(!Academy.completed(Academy.practice(touch,p,Input.MIDI,84,now),s),"84 MIDI insufficient "+s.name)
                ok(Academy.completed(Academy.practice(touch,p,Input.MIDI,85,now),s),"85 MIDI sufficient "+s.name)
            }else{
                ok(Academy.completed(touch,s),"non-MIDI practice allowed "+s.name)
            }
        }
        rows+=listOf(s.name,true,p?.name?:"NONE",l.midiRequired,exam.size).joinToString("\t")
    }
    fun win(b:Challenge):BattleResult{
        val total=b.theorySkills.size*4
        return BattleResult(b,total,total,b.midiCount,b.midiCount,now,
            if(b.performanceRequired)100 else null,
            if(b==Challenge.FINAL_MASTER)listOf(100,100,100)else emptyList())
    }
    val history=GameState(Challenge.values().map(::win))
    val bossRows=mutableListOf("boss\tworld\trequired_lessons\tprevious_victories\tmissing_theory_cases\tmissing_practice_cases")
    for(b in Challenge.values()){
        ok(Game.eligible(full,history,b)&&CourseProgress.bossBlockers(full,history,b).isEmpty(),"complete prerequisites admit "+b.name)
        for(s in b.required){
            val missing=full.copy(mastery=full.mastery-s)
            ok(!Game.eligible(missing,history,b)&&s in Game.missingLessons(missing,b),"missing theory blocks "+b.name+" "+s.name)
            val l=Academy.lesson(s)
            l.practice?.let{p->
                val noPractice=full.copy(practical=full.practical-p)
                ok(!Game.eligible(noPractice,history,b)&&s in Game.missingLessons(noPractice,b),"missing practice blocks "+b.name+" "+s.name)
            }
        }
        val prior=Game.missingBattles(GameState(),b)
        for(p in prior){
            val without=GameState(history.history.filter{it.challenge!=p})
            ok(!Game.eligible(full,without,b)&&p in Game.missingBattles(without,b),"missing boss victory blocks "+b.name+" "+p.name)
        }
        bossRows+=listOf(b.name,b.world,b.required.size,prior.size,b.required.size,b.required.count{Academy.lesson(it).practice!=null}).joinToString("\t")
    }
    val guardian=Challenge.GUARDIAN
    ok(guardian.required==Game.worlds.first().skills.toSet(),"guardian requires all ten lessons")
    val legacy=full.copy(mastery=full.mastery.filterKeys{it in setOf(Skill.SETUP,Skill.LETTER,Skill.KEY)})
    val oldWin=GameState(listOf(win(Challenge.GUIDE),win(Challenge.KEYS),win(guardian)))
    ok(Game.won(oldWin,guardian)&&!Game.eligible(legacy,oldWin,guardian)&&Game.xp(legacy,oldWin)==450,"legacy win and XP retained, retry requires new prerequisites")
    val keyLesson=Academy.lesson(Skill.KEY)
    val pending=full.copy(mastery=full.mastery-Skill.FIRST,practical=full.practical-keyLesson.practice!!)
    ok(Academy.plan(pending,now,5,true)==listOf(Skill.KEY),"connected instrument prioritizes pending MIDI")
    ok(Academy.plan(pending,now,5,false)==listOf(Skill.FIRST),"offline plan continues new theory")
    val due=pending.copy(mastery=pending.mastery+(Skill.SETUP to known.copy(due=now)))
    ok(Academy.plan(due,now,5,true)==listOf(Skill.SETUP),"due theory review remains highest priority")
    val directory=System.getenv("KEYQUEST_COURSE_AUDIT_DIR")
    if(!directory.isNullOrBlank()){
        val dir=java.io.File(directory);dir.mkdirs()
        java.io.File(dir,"33-lesson-credit-gates.tsv").writeText("\uFEFF"+rows.joinToString("\n")+"\n",Charsets.UTF_8)
        java.io.File(dir,"34-boss-gate-audit.tsv").writeText("\uFEFF"+bossRows.joinToString("\n")+"\n",Charsets.UTF_8)
    }
}
