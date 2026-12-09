package ru.keyquest.app

import ru.keyquest.core.*

/** A read-only route based on saved errors and the latest actual practice reports. */
object ReviewRoute {
    data class Theory(val skill:Skill,val step:Int?,val question:Item?,val count:Long)
    data class Practical(val skill:Skill,val score:Int,val advice:PracticeCoach.Step)
    fun theory(state:AcademyState):List<Theory> {
        val targets=mutableListOf<Theory>()
        for(s in Game.worlds.flatMap{it.skills}){
            if(!Academy.open(state,s))continue
            val errors=state.mastery[s]?.errors.orEmpty().filterValues{it>0}
            if(errors.isEmpty())continue
            val covered=mutableSetOf<String>()
            for((i,step) in GuidedCourse.lessons[s].orEmpty().withIndex()){
                val ids=setOf(step.practice.id,step.check.id)
                covered.addAll(ids)
                val count=ids.sumOf{(errors[it]?:0).toLong()}
                if(count>0)targets.add(Theory(s,i,null,count))
            }
            for(q in Academy.bank(s).distinctBy{it.id}){
                if(q.id in covered)continue
                val count=errors[q.id]?:0
                if(count>0)targets.add(Theory(s,null,q,count.toLong()))
            }
        }
        return targets.sortedByDescending{it.count}
    }
    fun practical(state:AcademyState,history:(Practice)->List<PracticeHistory.Attempt>):List<Practical>{
        return Game.worlds.flatMap{it.skills}.mapNotNull{s->
            if(!Academy.open(state,s)||!Academy.theoryPassed(state,s))return@mapNotNull null
            val p=Academy.lesson(s).practice ?:return@mapNotNull null
            if(p !in ExpressionTraining.practices)return@mapNotNull null
            val last=history(p).lastOrNull() ?:return@mapNotNull null
            val advice=PracticeCoach.plan(PracticeReport.expression(last.pitch,last.rhythm,last.hold,last.expressive,last.pedal)).firstOrNull()
                ?:return@mapNotNull null
            Practical(s,last.total,advice)
        }.sortedBy{it.advice.score}
    }
}
