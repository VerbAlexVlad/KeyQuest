package ru.keyquest.core

import kotlin.math.abs
import kotlin.math.roundToLong

/** All times use the same score clock, in milliseconds. One onset may contain a chord. */
data class RepertoireNote(
    val pitch:Int,val start:Long,val end:Long,val staff:Int=1,
    val step:Int=0,val octave:Int=4,val alter:Int=0,val type:String="quarter",val dots:Int=0
){
    init{require(pitch in 0..127&&start>=0&&end>start&&staff in 1..2&&step in 0..6)}
}
data class RepertoireScore(val title:String,val composer:String,val notes:List<RepertoireNote>,val source:String){
    init{
        require(notes.isNotEmpty()&&notes.size<=30000)
        require(notes.all{it.pitch in 28..103}){"Есть ноты за пределами 76 клавиш WK-240"}
        for(group in notes.groupBy{it.pitch}.values){
            require(group.sortedBy{it.start}.zipWithNext().all{(a,b)->a.end<=b.start}){
                "Перекрывающиеся повторения одной высоты пока не поддерживаются"
            }
        }
    }
    val onsets=notes.map{it.start}.distinct().sorted()
    fun prefix(count:Int):List<RepertoireNote>{
        require(count in 1..onsets.size)
        val start=onsets.first()
        return notes.filter{it.start<=onsets[count-1]}.map{it.copy(start=it.start-start,end=it.end-start)}
            .sortedWith(compareBy<RepertoireNote>{it.start}.thenBy{it.pitch})
    }
}
data class RepertoirePlayed(val pitch:Int,val start:Long,val end:Long)
data class RepertoireVerdict(val ok:Boolean,val message:String)

object RepertoireRepeat{
    // Match exact pitch counts, then same-pitch events in chronological order.
    // The first user attack defines zero; reaction time is not graded.
    fun assess(expected:List<RepertoireNote>,played:List<RepertoirePlayed>):RepertoireVerdict{
        if(expected.isEmpty()||played.isEmpty())return RepertoireVerdict(false,"Нет сыгранных нот")
        if(expected.groupingBy{it.pitch}.eachCount()!=played.groupingBy{it.pitch}.eachCount())
            return RepertoireVerdict(false,"Неверные, лишние или пропущенные клавиши")
        val origin=played.minOf{it.start}
        val base=expected.minOf{it.start}
        val onsets=expected.map{it.start}.distinct().sorted()
        for((pitch,group) in expected.groupBy{it.pitch}){
            val a=played.filter{it.pitch==pitch}.sortedBy{it.start}
            for((e,p) in group.sortedBy{it.start}.zip(a)){
                val i=onsets.binarySearch(e.start)
                val neighbor=listOfNotNull(onsets.getOrNull(i-1)?.let{e.start-it},
                    onsets.getOrNull(i+1)?.let{it-e.start}).minOrNull()?:600L
                val onsetTol=(neighbor*.22).roundToLong().coerceIn(25L,100L)
                if(abs((p.start-origin)-(e.start-base))>onsetTol)
                    return RepertoireVerdict(false,"Ритм или одновременность нажатия: MIDI "+pitch)
                val length=e.end-e.start
                val tolerance=minOf(160L,maxOf(25L,(length*.22).roundToLong()),maxOf(1L,(length*.4).roundToLong()))
                if(p.end<=p.start||abs((p.end-p.start)-length)>tolerance)
                    return RepertoireVerdict(false,"Длительность удержания: MIDI "+pitch)
            }
        }
        return RepertoireVerdict(true,"Верно")
    }
    fun demo():RepertoireScore{
        // Traditional public-domain French round; single-line teaching edition.
        val pitches=listOf(60,62,64,60,60,62,64,60,64,65,67,64,65,67,
            67,69,67,65,64,60,67,69,67,65,64,60,60,55,60,60,55,60)
        val durations=listOf(1,1,1,1,1,1,1,1,1,1,2,1,1,2,
            .5,.5,.5,.5,1,1,.5,.5,.5,.5,1,1,1,1,2,1,1,2)
        val names=listOf(0,0,1,1,2,3,3,4,4,5,5,6)
        var at=0L
        val notes=pitches.zip(durations).map{(p,d)->
            val len=(d.toDouble()*600).roundToLong()
            val n=RepertoireNote(p,at,at+len,1,names[p%12],p/12-1,0,
                when(len){300L->"eighth";1200L->"half";else->"quarter"})
            at+=len;n
        }
        return RepertoireScore("Братец Яков / Frère Jacques","Французская народная песня",notes,"Учебная одноголосная редакция KeyQuest, общественное достояние")
    }
}
