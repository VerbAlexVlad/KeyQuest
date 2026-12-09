
/** Checks actual final data after all historical overlays, not the original drafts. */
private fun auditFinalCurriculum(ok:(Boolean,String)->Unit){
    val lessons=GuidedCourse.lessons
    val skills=Game.worlds.flatMap{it.skills}
    val cases=CourseTransfer.cases
    val active=skills.flatMap{GuidedCourse.bank(it)}
    val activeById=active.associateBy{it.id}
    ok(skills.size==120&&skills.distinct().size==120&&lessons.keys.toList()==skills,"all 120 ordered curriculum skills")
    ok(cases.keys==skills.toSet(),"second applied scenario for every lesson")
    ok(active.size==960&&activeById.size==960,"all 960 unique final active question IDs")
    val oldItems=skills.flatMap{s->Academy.bank(s)}
    fun problem(q:Item):String {
        val options=q.options.map{it.trim()}
        return listOfNotNull(
            if(q.prompt.isBlank())"empty prompt" else null,
            if(q.explanation.isBlank())"empty feedback" else null,
            if(options.size<2||options.any{it.isBlank()})"invalid options" else null,
            if(options.distinct().size!=options.size)"duplicate options" else null,
            if(q.options.count{it==q.answer}!=1)"answer not unique among options" else null
        ).joinToString("; ")
    }
    fun tsv(vararg fields:Any?):String=fields.joinToString("\t"){v->
        v.toString().replace("\t"," ").replace("\r"," ").replace("\n"," ")
    }
    val stepRows=mutableListOf(tsv("world","lesson","skill","step","title","explanation","recap","action","notes","required_practice","prerequisites"))
    val questionRows=mutableListOf(tsv("source","skill","id","prompt","correct_answer","options","feedback","structural_issue"))
    val bossRows=mutableListOf(tsv("boss","world","required","theory_skills","midi_count","question_id","question","answer"))
    for((n,s) in skills.withIndex()){
        val steps=lessons.getValue(s)
        val lesson=Academy.lesson(s)
        val c=cases.getValue(s)
        val transfer=steps[c.index].check
        ok(transfer.prompt==c.prompt&&transfer.answer==c.answer&&transfer.options==c.options,
            "applied scenario in final bank "+s.name)
        ok(steps.size==4,"four concept blocks "+s.name)
        val exam=GuidedCourse.exam(s,kotlin.random.Random(100+n))
        ok(exam.size==4&&exam.map{it.id}.toSet()==steps.map{it.check.id}.toSet(),"four taught exam concepts "+s.name)
        ok(exam.any{it.id==transfer.id&&it.answer==c.answer},"second applied check present in actual exam "+s.name)
        for((i,step) in steps.withIndex()){
            ok(step.title.isNotBlank()&&step.explanation.isNotBlank()&&step.remember.isNotBlank()&&step.action.isNotBlank(),
                "complete learning block "+s.name+" "+(i+1))
            stepRows+=tsv(n/10+1,n+1,s.name,i+1,step.title,step.explanation,step.remember,step.action,
                step.notes.joinToString(","),lesson.practice?.name ?: "SELF_CHECK_OR_THEORY",lesson.requires.joinToString(","){it.name})
            for(q in listOf(step.practice,step.check)){
                val issue=problem(q)
                questionRows+=tsv("active",s.name,q.id,q.prompt,q.answer,q.options.joinToString(" / "),q.explanation,issue)
                ok(issue.isEmpty()&&q.skill==s&&q.options.size==3,"valid active item "+q.id+": "+issue)
                ok(q.explanation==step.remember,"active feedback matches taught rule "+q.id)
            }
        }
        for(q in Academy.bank(s)){
            questionRows+=tsv("legacy_or_optional",s.name,q.id,q.prompt,q.answer,q.options.joinToString(" / "),q.explanation,problem(q))
        }
    }
    val bosses=Challenge.values()
    ok(bosses.size==36&&bosses.groupBy{it.world}.values.all{it.size==3},"36 guardians across 12 worlds")
    val overview=mutableListOf(tsv("boss","world","required","theory_skills","midi_count","theory_questions"))
    for(b in bosses){
        val questions=Game.questions(b,kotlin.random.Random(100+b.ordinal))
        ok(questions.isNotEmpty()==b.theorySkills.isNotEmpty(),"boss theory matches declared requirements "+b.name)
        overview+=tsv(b.name,b.world,b.required.joinToString(","){it.name},
            b.theorySkills.joinToString(","){it.name},b.midiCount,questions.size)
        if(questions.isEmpty())bossRows+=tsv(b.name,b.world,b.required.joinToString(","){it.name},
            "",b.midiCount,"","No theory questions","")
        ok(questions.map{it.id}.distinct().size==questions.size,"unique questions in boss "+b.name)
        for(q in questions){
            val original=activeById[q.id]
            ok(original!=null&&original.answer==q.answer&&original.prompt==q.prompt&&q.options.toSet()==original.options.toSet(),
                "boss uses the actual taught current bank "+b.name+" "+q.id)
            bossRows+=tsv(b.name,b.world,b.required.joinToString(","){it.name},
                b.theorySkills.joinToString(","){it.name},b.midiCount,q.id,q.prompt,q.answer)
        }
    }
    val directory=System.getenv("KEYQUEST_COURSE_AUDIT_DIR")
    if(!directory.isNullOrBlank()){
        val dir=java.io.File(directory)
        dir.mkdirs()
        fun write(name:String,rows:List<String>){
            java.io.File(dir,name).writeText("\uFEFF"+rows.joinToString("\n")+"\n",Charsets.UTF_8)
        }
        write("01-learning-blocks.tsv",stepRows)
        write("02-all-question-banks.tsv",questionRows)
        write("03-boss-question-inventory.tsv",bossRows)
        write("06-boss-overview.tsv",overview)
        val legacyIssues=oldItems.filter{problem(it).isNotEmpty()}
        write("04-legacy-issues.tsv",listOf(tsv("id","skill","prompt","issue"))+
            legacyIssues.map{tsv(it.id,it.skill.name,it.prompt,problem(it))})
    }
    println("CURRICULUM AUDIT: "+skills.size+" lessons; "+stepRows.drop(1).size+" blocks; "+active.size+
        " active questions; "+oldItems.size+" optional/legacy bank entries; "+bosses.size+
        " bosses; "+oldItems.count{problem(it).isNotEmpty()}+" legacy entries with structural issues.")
}
