package ru.keyquest.core

/** The concert examples use the very same bars as the scored exercise. */
object ConcertStudy {
    fun barIndices(skill:Skill,index:Int,count:Int):List<Int>{
        require(index in 0..3)
        val selected=when(skill){
            Skill.CON_TECH->when(index){0->listOf(0);1->listOf(1);2->listOf(1,2);else->listOf(count-1)}
            Skill.CON_FLOW->when(index){0->listOf(0);1->listOf(0,1);2->listOf(2,3);else->listOf(1)}
            Skill.CON_REHEARSE->when(index){0->listOf(0);1->listOf(2,3);2->listOf(4,5);else->listOf(count-2,count-1)}
            else->emptyList()
        }
        require(selected.all{it in 0 until count})
        return selected
    }
    fun scores(skill:Skill,index:Int):List<Pair<Int,List<ScoreBar>>>{
        val d=ConcertCourse.duos.firstOrNull{it.practice==Academy.lesson(skill).practice}?:return emptyList()
        return barIndices(skill,index,d.right.bars.size).map{i->
            i to listOf(ScoreBar.from(d.meter,d.right.bars[i]),ScoreBar.from(d.meter,d.left.bars[i],true))
        }
    }
}
