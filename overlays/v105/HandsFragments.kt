package ru.keyquest.core

/** Exact excerpts of the production etudes, never an additional scored attempt. */
object HandsFragments {
    data class Range(val first:Int,val last:Int){
        val label:String get()=if(first==last)"Такт "+(first+1) else "Такты "+(first+1)+"–"+(last+1)
    }
    data class Event(val part:Part,val midi:Int,val onset:Int,val units:Int,val velocity:Int)
    data class Fragment(val range:Range,val bars:List<List<ScoreBar>>,val events:List<Event>,val totalUnits:Int)
    fun ranges(s:Skill):List<Range>{
        val n=GuidedHands.duo(s).right.bars.size
        return (0 until n).map{Range(it,it)}+(0 until n-1).map{Range(it,it+1)}
    }
    fun get(s:Skill,range:Range,part:Part):Fragment{
        require(range in ranges(s))
        val active=if(part==Part.BOTH)listOf(Part.RIGHT,Part.LEFT)else listOf(part)
        val bars= (range.first..range.last).map{i->active.map{p->GuidedHands.score(s,i,p)}}
        var offset=0
        val events=mutableListOf<Event>()
        for(group in bars){
            require(group.all{it.totalUnits==group.first().totalUnits})
            for((i,bar) in group.withIndex()){
                for(n in Notation.sounding(bar))events+=Event(active[i],n.midi,offset+n.onset,n.units,n.velocity)
            }
            offset+=group.first().totalUnits
        }
        return Fragment(range,bars,events.sortedWith(compareBy<Event>{it.onset}.thenBy{it.part.ordinal}.thenBy{it.midi}),offset)
    }
}
