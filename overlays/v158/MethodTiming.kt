package ru.keyquest.core

import kotlin.math.*

/** Guided practice only; times are relative monotonic milliseconds, not calibrated MIDI timestamps. */
object MethodTiming {
    data class Note(val pitch:Int,val at:Long,val duration:Long)
    data class Played(val pitch:Int,val on:Long,val off:Long)
    data class Report(val expected:Int,val pitches:Int,val attacks:Int,val holds:Int,val extra:Int,val missing:Int,val pauses:Int,val goodPauses:Int,val valid:Boolean){
        val passed get()=valid&&expected>0&&pitches==expected&&attacks==expected&&holds==expected&&extra==0&&missing==0&&pauses==goodPauses
    }
    class Capture {
        private val held=mutableMapOf<Int,Pair<Int,Long>>()
        private val played=mutableListOf<Played>()
        private var last=Long.MIN_VALUE
        var invalid=false; private set
        var aborted=false; private set
        val complete get()=!invalid&&!aborted&&held.isEmpty()
        fun on(pitch:Int,channel:Int,velocity:Int,time:Long){
            if(velocity==0){off(pitch,channel,time);return}
            if(!check(pitch,channel,time)||velocity !in 1..127||held.containsKey(pitch)||played.size>=1024){invalid=true;return}
            held[pitch]=channel to time
        }
        fun off(pitch:Int,channel:Int,time:Long){
            if(!check(pitch,channel,time))return
            val start=held[pitch]
            if(start==null||start.first!=channel||time<=start.second){invalid=true;return}
            held.remove(pitch);played.add(Played(pitch,start.second,time))
        }
        private fun check(pitch:Int,channel:Int,time:Long):Boolean{
            if(aborted||invalid||pitch !in 0..127||channel !in 0..15||time<last){invalid=true;return false}
            last=time;return true
        }
        fun control(number:Int){if(number in listOf(64,120,121,123))invalid=true}
        fun abort(){aborted=true;held.clear()}
        fun snapshot()=played.sortedWith(compareBy<Played>{it.on}.thenBy{it.pitch})
    }
    fun evaluate(notes:List<Note>,actual:List<Played>,total:Long,pulse:Long,closed:Boolean):Report{
        val valid=closed&&notes.isNotEmpty()&&pulse in 100..6000&&total in 1..180000&&notes.all{it.pitch in 0..127&&it.at>=0&&it.duration>0&&it.at<=total&&it.duration<=total-it.at}&&actual.all{it.pitch in 0..127&&it.off>it.on}
        if(!valid)return Report(notes.size,0,0,0,actual.size,notes.size,0,0,false)
        val gaps=mutableListOf<Pair<Long,Long>>()
        var cursor=0L
        for(n in notes.sortedBy{it.at}){if(n.at>cursor)gaps.add(cursor to n.at);cursor=max(cursor,n.at+n.duration)}
        if(cursor<total)gaps.add(cursor to total)
        val good=gaps.count{(start,end)->
            val edge=minOf(80L,pulse/10,(end-start)/5)
            actual.none{it.on<end-edge&&it.off>start+edge}
        }
        val starts=notes.map{it.at}.distinct().sorted()
        var pitch=0;var attack=0;var hold=0;var missing=0;var extra=0
        for(n in 0..127){
            val e=notes.filter{it.pitch==n}.sortedBy{it.at};val a=actual.filter{it.pitch==n}.sortedBy{it.on}
            // Pair by nearest unused attack within non-overlapping, local timing windows. Missing notes cannot shift later matches.
            val used=mutableSetOf<Int>()
            for(x in e){
                val near=starts.filter{it!=x.at}.minOfOrNull{abs(it-x.at)}?:pulse
                val tolerance=minOf(250L,pulse/5,near*2/5).coerceAtLeast(1L)
                val candidate=a.indices.filter{it !in used&&abs(a[it].on-x.at)<=tolerance}.minByOrNull{abs(a[it].on-x.at)}
                if(candidate==null){missing++;continue}
                used.add(candidate);pitch++;attack++
                val y=a[candidate];val length=y.off-y.on
                if(length>=x.duration*0.65&&length<=x.duration*1.20&&y.off<=total+minOf(250L,pulse/5))hold++
            }
            // A correctly ordered pitch outside the onset window is useful pitch feedback, not a timed match.
            val late=minOf(e.size-used.size,a.size-used.size)
            pitch+=late;extra+=a.size-used.size-late;missing-=late
        }
        return Report(notes.size,pitch,attack,hold,extra,missing,gaps.size,good,true)
    }
    fun chord(target:List<Int>,actual:List<Played>,closed:Boolean,sync:Long=180L,allowSingle:Boolean=false):Boolean{
        if(!closed||sync !in 1..500||target.size !in (if(allowSingle)1 else 2)..8||target.toSet().size!=target.size||target.any{it !in 0..127}||actual.size!=target.size||actual.map{it.pitch}.sorted()!=target.sorted()||actual.any{it.off<=it.on})return false
        val latest=actual.maxOf{it.on};val earliest=actual.minOf{it.on}
        return latest-earliest<=sync&&actual.minOf{it.off}>latest
    }
}
