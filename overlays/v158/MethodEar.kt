package ru.keyquest.core

object MethodEar {
    data class Cell(val pitch:Int?,val ticks:Int,val tie:Boolean=false)
    val durations=setOf(120,160,240,360,480,720,960,1440,1920)
    fun contour(notes:List<Int>):List<Int> = notes.zipWithNext{a,b->b.compareTo(a)}
    fun naturalPosition(pitch:Int):Int? {
        if(pitch !in 0..127)return null
        val pc=listOf(0,2,4,5,7,9,11).indexOf(pitch%12)
        return if(pc<0)null else pitch/12*7+pc
    }
    fun staffPitch(position:Int,key:String):Int? {
        if(position<0)return null
        val pc=listOf(0,2,4,5,7,9,11)[position%7]
        val alteration=when {key=="G"&&pc==5->1;key=="F"&&pc==11->-1;else->0}
        return (position/7*12+pc+alteration).takeIf{it in 0..127}
    }
    fun fits(used:Int,duration:Int,total:Int,bar:Int):Boolean =
        bar>0&&total>0&&used in 0 until total&&duration in durations&&duration<=total-used&&duration<=bar-used%bar
    fun complete(cells:List<Cell>,total:Int,bar:Int):Boolean {
        var used=0
        for(c in cells){if(!fits(used,c.ticks,total,bar)||c.pitch?.let{it !in 0..127}==true)return false;used+=c.ticks}
        return used==total
    }
    data class Sound(val pitch:Int?,val at:Int,val ticks:Int)
    /** Normalize explicit tie continuations and adjacent rests, not repeated attacks. */
    fun sounds(cells:List<Cell>,total:Int,bar:Int,pitch:Boolean):List<Sound>?{
        if(!complete(cells,total,bar))return null
        val out=mutableListOf<Sound>();var cursor=0
        for(c in cells){
            val n=if(pitch)c.pitch else c.pitch?.let{60}
            val previous=out.lastOrNull()
            if(c.tie){
                if(c.pitch==null||previous==null||previous.pitch!=n||previous.at+previous.ticks!=cursor)return null
                out[out.lastIndex]=previous.copy(ticks=previous.ticks+c.ticks)
            }else if(n==null&&previous!=null&&previous.pitch==null){
                out[out.lastIndex]=previous.copy(ticks=previous.ticks+c.ticks)
            }else out.add(Sound(n,cursor,c.ticks))
            cursor+=c.ticks
        }
        // Even when scoring rhythm only, a tie cannot connect unequal entered pitches.
        if(cells.indices.any{i->cells[i].tie&&(i==0||cells[i].pitch!=cells[i-1].pitch||cells[i].pitch==null)})return null
        return out
    }
    fun controlDictation(expected:List<Cell>,actual:List<Cell>,total:Int,bar:Int,pitch:Boolean,rhythm:Boolean):Boolean{
        if(!pitch&&!rhythm)return false
        val a=sounds(expected,total,bar,pitch)?:return false
        val b=sounds(actual,total,bar,pitch)?:return false
        return if(rhythm)a==b else a.map{it.pitch}==b.map{it.pitch}
    }
    fun mismatch(expected:List<Cell>,actual:List<Cell>,pitch:Boolean,rhythm:Boolean):Int? {
        if(!pitch&&!rhythm)return 0
        for(i in 0 until minOf(expected.size,actual.size)){
            val a=expected[i];val b=actual[i]
            if((a.pitch==null)!=(b.pitch==null)||pitch&&a.pitch!=b.pitch||rhythm&&a.ticks!=b.ticks)return i
        }
        return if(expected.size==actual.size)null else minOf(expected.size,actual.size)
    }
}
