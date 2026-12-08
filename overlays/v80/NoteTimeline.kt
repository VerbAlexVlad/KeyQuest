package ru.keyquest.app

import kotlin.math.abs
import kotlin.math.max

/** Diagnostic alignment, independent of the official timing grader. */
object NoteTimeline {
    const val MATCH_MS=500L
    const val ONSET_MS=80L
    data class Event(val note:Int,val start:Long,val end:Long?){
        init{require(note in 0..127)}
        val duration:Long? get()=end?.let{(it-start).coerceAtLeast(0)}
    }
    data class Entry(val expected:Event?,val played:Event?){
        val note:Int get()=(expected?:played!!).note
        val onset:Long? get()=if(expected!=null&&played!=null)played.start-expected.start else null
        val hold:Long? get(){
            val a=expected?.duration?:return null
            val b=played?.duration?:return null
            return b-a
        }
        val holdTolerance:Long get()=max(100L,(expected?.duration?:0L)/5)
        val state:String get()=when{
            expected==null->"extra"
            played==null->"missing"
            hold==null||abs(onset!!)>ONSET_MS||abs(hold!!)>holdTolerance->"timing"
            else->"ok"
        }
    }
    // Within each pitch, maximize the number of ordered matches within
    // the diagnostic window, then minimize absolute onset differences.
    fun compare(expected:List<Event>,played:List<Event>):List<Entry>{
        val result=mutableListOf<Entry>()
        for(note in (expected.map{it.note}+played.map{it.note}).distinct().sorted()){
            val e=expected.filter{it.note==note}.sortedBy{it.start}
            val p=played.filter{it.note==note}.sortedBy{it.start}
            val n=e.size;val m=p.size
            val count=Array(n+1){IntArray(m+1)}
            val cost=Array(n+1){LongArray(m+1)}
            val choice=Array(n+1){IntArray(m+1)}
            for(i in n downTo 0)for(j in m downTo 0){
                if(i==n&&j==m)continue
                var best=-1;var error=Long.MAX_VALUE;var action=0
                fun offer(c:Int,d:Long,a:Int){
                    if(c>best||(c==best&&d<error)){best=c;error=d;action=a}
                }
                if(i<n&&j<m){
                    val diff=abs(e[i].start-p[j].start)
                    if(diff<=MATCH_MS)offer(1+count[i+1][j+1],diff+cost[i+1][j+1],1)
                }
                if(i<n)offer(count[i+1][j],cost[i+1][j],2)
                if(j<m)offer(count[i][j+1],cost[i][j+1],3)
                count[i][j]=best;cost[i][j]=error;choice[i][j]=action
            }
            var i=0;var j=0
            while(i<n||j<m){
                when(choice[i][j]){
                    1->result.add(Entry(e[i++],p[j++]))
                    2->result.add(Entry(e[i++],null))
                    3->result.add(Entry(null,p[j++]))
                    else->error("Invalid diagnostic alignment")
                }
            }
        }
        return result.sortedWith(compareBy<Entry>{(it.expected?:it.played!!).start}.thenBy{it.note})
    }
}
