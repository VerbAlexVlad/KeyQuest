
private fun auditMusicTermsAndNavigation(ok:(Boolean,String)->Unit){
    val terms=ru.keyquest.core.MusicTerms
    ok(terms.definitions.size==263&&terms.definitions.values.all{it.isNotBlank()},"263 simple glossary definitions")
    val sample="В басовом ключе сыграй аккордами и сохрани ритм."
    val matches=terms.matches(sample)
    ok(matches.map{it.term.title}==listOf("Басовый ключ","Аккорд","Ритм"),"case inflection and multiword priority")
    ok(matches.map{sample.substring(it.start,it.end)}==listOf("басовом ключе","аккордами","ритм"),"exact original text offsets")
    ok(terms.matches("До начала работы").isEmpty(),"preposition do is not a note")
    ok(terms.matches("Диез, диеза и ДИЕЗА").size==3,"all repeated word forms linked")
    ok(terms.matches("Параллельные тональности").single().term.title=="Параллельные тональности","long term has priority")
    ok(terms.matches("Мажорное трезвучие").single().term.title=="Мажорное трезвучие","compound harmony term")
    ok(terms.matches("нотами").single().term.title=="Нота","inflected note")
    ok(terms.matches("MIDI и C4").map{it.term.title}==listOf("MIDI","Первая октава"),"latin terminology")
    ok(terms.matches("аккорд аккорд").size==2,"every occurrence")
    val trail=ru.keyquest.core.NavigationTrail<String>{it}
    trail.enter("world");trail.enter("profile");trail.enter("achievements");trail.enter("detail")
    ok(trail.back()=="achievements"&&trail.back()=="profile"&&trail.back()=="world"&&trail.back()==null,"nested back order")
    trail.clear()
    trail.enter("world");trail.enter("profile");trail.enter("profile")
    ok(trail.depth==1,"refresh does not duplicate route")
    trail.enter("achievements");trail.enter("profile")
    ok(trail.depth==1&&trail.current=="profile","explicit parent navigation unwinds")
    trail.enter(null);trail.enter(null)
    ok(trail.back()=="profile","transient screens do not become replayable")
    trail.clear()
    repeat(200){trail.enter("page-"+it)}
    ok(trail.depth==199&&trail.back()=="page-198","navigation depth not fixed")
    val lines=mutableListOf("lesson\tstep\tmatches\tterms")
    for((skill,steps) in ru.keyquest.core.GuidedCourse.lessons){
        for((i,step) in steps.withIndex()){
            val found=terms.matches(listOf(step.title,step.explanation,step.remember,step.action).joinToString(" "))
            lines.add(listOf(skill.name,(i+1).toString(),found.size.toString(),found.map{it.term.title}.distinct().joinToString("; ")).joinToString("\t"))
        }
    }
    ok(lines.size==481,"all 480 guided step texts audited")
    val covered=lines.drop(1).count{it.split('\t')[2].toInt()>0}
    println("MUSIC GLOSSARY AUDIT: "+terms.definitions.size+" terms, "+covered+"/480 steps with matches")
    System.getenv("KEYQUEST_COURSE_AUDIT_DIR")?.let{path->
        java.io.File(path,"44-glossary-coverage.tsv").writeText(lines.joinToString("\n")+"\n")
    }
}
