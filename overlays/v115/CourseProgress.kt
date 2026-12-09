package ru.keyquest.core

/** A theory exam is the complete current set of four taught checks, not a free-practice subset. */
object CourseProgress {
    fun isCurrentExam(skill:Skill,items:List<Item>):Boolean{
        val expected=GuidedCourse.lessons[skill]?.map{it.check}?:return false
        if(items.size!=expected.size||items.map{it.id}.toSet()!=expected.map{it.id}.toSet())return false
        return items.all{q->
            val actual=expected.first{it.id==q.id}
            q.skill==skill&&q.prompt==actual.prompt&&q.answer==actual.answer&&
                q.options.size==actual.options.size&&q.options.toSet()==actual.options.toSet()
        }
    }

    /** Teaching can proceed without MIDI; pending credit has priority when it can be earned. */
    fun plan(state:AcademyState,now:Long,minutes:Int,midiReady:Boolean):List<Skill>{
        require(minutes in listOf(5,15,30,60))
        val available=Game.worlds.flatMap{it.skills}.filter{Academy.open(state,it)}
        val due=Academy.due(state,now)
        val pending=available.filter{Academy.theoryPassed(state,it)&&!Academy.practicalPassed(state,it)}
        val actionable=pending.filter{midiReady||!Academy.lesson(it).midiRequired}
        val waiting=pending.filterNot{it in actionable}
        val new=available.filter{!Academy.theoryPassed(state,it)}.sortedBy{k->
            state.history.lastOrNull{it.skill==k&&it.diagnostic}?.score?:101
        }
        val refresh=available.filter{Academy.completed(state,it)}.sortedBy{state.mastery[it]?.last?:0}
        return (due+actionable+new+waiting+refresh).distinct().take(when(minutes){5->1;15->2;30->3;else->5})
    }

    fun bossBlockers(a:AcademyState,g:GameState,b:Challenge):List<String>{
        val lessons=Game.missingLessons(a,b).map{s->
            val missing=mutableListOf<String>()
            if(!Academy.open(a,s))missing.add("предыдущие темы")
            if(!Academy.theoryPassed(a,s))missing.add("теория")
            if(!Academy.practicalPassed(a,s))missing.add(if(Academy.lesson(s).midiRequired)"MIDI-практика" else "практика")
            s.title+": "+missing.joinToString(", ")
        }
        val battles=Game.missingBattles(g,b).map{"Победи: "+it.title}
        return lessons+battles
    }
}
