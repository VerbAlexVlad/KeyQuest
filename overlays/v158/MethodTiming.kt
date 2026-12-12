package ru.keyquest.core

import kotlin.math.*

/** Guided practice only; times are relative monotonic milliseconds, not calibrated MIDI timestamps. */
object MethodTiming {
    data class Note(val pitch:Int,val at:Long,val duration:Long)
    data class Played(val pitch:Int,val on:Long,val off:Long)
    data class Report(val expected:Int,val pitches:Int,val attacks:Int,val holds:Int,val extra:Int,val missing:Int,val pauses:Int,val goodPauses:Int,val valid:Boolean){
        val passed get()=valid&&expected>0&&pitches==expected&&attacks==expected&&holds==expected&&extra==0&&missing==0&&pauses==goodPauses
    }
    data class PedalChange(val at:Long,val down:Boolean)
    class PedalCapture {
        private val events=mutableListOf<PedalChange>()
        var invalid=false;private set
        private var down=false
        private var last=Long.MIN_VALUE
        fun event(value:Int,time:Long){
            if(value !in 0..127||time<last||events.size>=128){invalid=true;return}
            last=time
            val next=value>=64
            if(next!=down){events.add(PedalChange(time,next));down=next}
        }
        val complete get()=!invalid&&!down
        fun snapshot()=events.toList()
    }
    fun pedalMatches(expected:List<PedalChange>,actual:List<PedalChange>,pulse:Long,closed:Boolean):Boolean{
        if(!closed||pulse !in 100..6000||expected.size!=actual.size||expected.size%2!=0)return false
        if(expected.indices.any{i->expected[i].down!=(i%2==0)||actual[i].down!=expected[i].down||
            abs(actual[i].at-expected[i].at)>(pulse*.20).roundToLong()})return false
        return actual.zipWithNext().all{(a,b)->a.at<b.at}
    }
    fun pedalBeforeAttacks(actual:List<Played>,changes:List<PedalChange>):Boolean{
        if(actual.isEmpty()||changes.isEmpty())return false
        return actual.all{n->changes.lastOrNull{it.at<=n.on}?.down!=true}
    }
    class Capture(private val allowPedal:Boolean=false) {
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
        fun control(number:Int){if(number in listOf(120,121,123)||number==64&&!allowPedal)invalid=true}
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
    /** A rest-only exercise is valid only after the entire timed capture closes. */
    fun evaluateSilence(actual:List<Played>,total:Long,pulse:Long,closed:Boolean):Report{
        val valid=closed&&total in 1..180000&&pulse in 100..6000&&actual.all{it.pitch in 0..127&&it.off>it.on}
        return Report(0,0,0,0,actual.size,0,1,if(valid&&actual.isEmpty())1 else 0,valid)
    }
    data class FreeReport(val valid:Boolean,val attacks:Int,val distinct:Int,val longestSilence:Long,val pitchesOk:Boolean,val finalOk:Boolean,val timeOk:Boolean,val monophonic:Boolean)
    fun evaluateFree(actual:List<Played>,total:Long,allowed:Set<Int>,final:Set<Int>,closed:Boolean):FreeReport{
        val sorted=actual.sortedBy{it.on}
        val valid=closed&&total in 1..180000&&sorted.all{it.pitch in 0..127&&it.off>it.on}
        if(!valid)return FreeReport(false,0,0,0,false,false,false,false)
        var cursor=0L;var longest=0L;var mono=true
        for(n in sorted){
            if(n.on<cursor)mono=false
            longest=maxOf(longest,n.on.coerceIn(0,total)-cursor)
            cursor=maxOf(cursor,n.off.coerceIn(0,total))
        }
        longest=maxOf(longest,total-cursor)
        return FreeReport(true,sorted.size,sorted.map{it.pitch}.toSet().size,longest,
            allowed.isEmpty()||sorted.all{it.pitch in allowed},
            final.isEmpty()||sorted.lastOrNull()?.pitch in final,
            sorted.all{it.on>=0&&it.off<=total},mono)
    }
    data class ControlReport(val correctPitch:Int,val attacks:Int,val holds:Int,val requiredHolds:Int,val expected:Int,val valid:Boolean,val passed:Boolean)
    /** Ordered monophonic candidate assessment. No calibration or course credit. */
    fun control(notes:List<Note>,actual:List<Played>,total:Long,pulse:Long,closed:Boolean,minAttacks:Int,requiredHolds:List<Int>):ControlReport{
        val n=notes.size
        val valid=closed&&n>0&&pulse in 100..6000&&total in 1..180000&&minAttacks in 1..n&&requiredHolds.distinct().size==requiredHolds.size&&requiredHolds.all{it in notes.indices}&&
            notes.all{it.pitch in 0..127&&it.at>=0&&it.duration>0&&it.at<=total&&it.duration<=total-it.at}&&notes.zipWithNext().all{(a,b)->a.at+a.duration<=b.at}&&
            actual.size==n&&actual.all{it.pitch in 0..127&&it.off>it.on&&it.off<=total+minOf(250L,pulse/5)}&&actual.zipWithNext().all{(a,b)->a.on<b.on&&a.off<=b.on+minOf(80L,pulse/10)}
        if(!valid)return ControlReport(0,0,0,requiredHolds.size,n,false,false)
        val matching=notes.indices.filter{notes[it].pitch==actual[it].pitch}
        val attacks=matching.count{abs(notes[it].at-actual[it].on)<=minOf(250L,pulse/5)}
        val holds=requiredHolds.count{i->i in matching&&(actual[i].off-actual[i].on)>=notes[i].duration*.65&&(actual[i].off-actual[i].on)<=notes[i].duration*1.20}
        return ControlReport(matching.size,attacks,holds,requiredHolds.size,n,true,matching.size==n&&attacks>=minAttacks&&holds==requiredHolds.size)
    }
    data class Articulation(val pitchesAndAttacks:Boolean,val good:Int,val expected:Int,val required:Int){
        val passed get()=pitchesAndAttacks&&expected>0&&required in 1..expected&&good>=required
    }
    fun articulation(notes:List<Note>,actual:List<Played>,total:Long,pulse:Long,closed:Boolean,kind:String,indices:List<Int>,required:Int):Articulation{
        val expected=indices.size
        val fail=Articulation(false,0,expected,required)
        if(!closed||pulse !in 100..6000||total !in 1..180000||notes.isEmpty()||notes.size!=actual.size||
            indices.isEmpty()||indices.distinct().size!=indices.size||required !in 1..expected)return fail
        val n=notes.sortedBy{it.at};val a=actual.sortedBy{it.on}
        if(n.any{it.pitch !in 0..127||it.at<0||it.duration<=0||it.at+it.duration>total}||
            a.any{it.pitch !in 0..127||it.off<=it.on}||
            n.zipWithNext().any{(x,y)->x.at>=y.at}||
            n.indices.any{i->n[i].pitch!=a[i].pitch||abs(n[i].at-a[i].on)>minOf(250L,pulse/5)}||
            a.any{it.off>total+minOf(250L,pulse/5)})return fail
        val good=when(kind){
            "legato"->{
                if(indices.any{it !in 0 until n.lastIndex})return fail
                // A short gap or overlap is allowed; long overlap is not legato.
                val acceptable=indices.count{i->
                    val gap=a[i+1].on-a[i].off
                    gap in -minOf(150L,(pulse*.12).roundToLong())..minOf(150L,(pulse*.12).roundToLong())
                }
                // Outside the marked slurs do not accept notes held far beyond their own values.
                if(a.indices.filter{it !in indices}.any{i->a[i].off-a[i].on !in (n[i].duration*.65).roundToLong()..(n[i].duration*1.20).roundToLong()})return fail
                acceptable
            }
            "staccato"->{
                if(indices.any{it !in n.indices})return fail
                indices.count{i->
                    val duration=a[i].off-a[i].on
                    val next=if(i<a.lastIndex)a[i+1].on else total
                    duration>=n[i].duration*.25&&duration<=n[i].duration*.65&&next>a[i].off
                }
            }
            else->return fail
        }
        return Articulation(true,good,expected,required)
    }
    data class MixedArticulation(val aligned:Boolean,val legato:Int,val staccato:Int,val ordinaryHolds:Int,val ordinaryExpected:Int)
    fun mixedArticulation(notes:List<Note>,actual:List<Played>,pulse:Long,legato:List<Int>,staccato:List<Int>):MixedArticulation{
        val n=notes.sortedBy{it.at};val a=actual.sortedBy{it.on}
        val ordinary=n.indices.filter{it !in legato&&it !in staccato}
        val fail=MixedArticulation(false,0,0,0,ordinary.size)
        if(n.isEmpty()||n.size!=a.size||pulse !in 100..6000||legato.any{it !in 0 until n.lastIndex}||staccato.any{it !in n.indices}||legato.any{it in staccato}||
            n.zipWithNext().any{(x,y)->x.at>=y.at}||n.indices.any{i->n[i].pitch!=a[i].pitch||abs(n[i].at-a[i].on)>minOf(250L,pulse/5)||a[i].off<=a[i].on})return fail
        val lg=legato.count{i->abs(a[i+1].on-a[i].off)<=minOf(150L,(pulse*.12).roundToLong())}
        val st=staccato.count{i->val d=a[i].off-a[i].on;d>=n[i].duration*.25&&d<=n[i].duration*.65&&(i==a.lastIndex||a[i].off<a[i+1].on)}
        val h=ordinary.count{i->val d=a[i].off-a[i].on;d>=n[i].duration*.65&&d<=n[i].duration*1.20}
        return MixedArticulation(true,lg,st,h,ordinary.size)
    }
    fun pedalAfter(notes:List<Note>,actual:List<Played>,changes:List<PedalChange>,pulse:Long,total:Long,closed:Boolean):Boolean{
        if(!closed||pulse !in 100..6000||notes.isEmpty()||actual.size!=notes.size)return false
        val groups=notes.groupBy{it.at}.toSortedMap().values.toList()
        if(changes.size!=groups.size*2||changes.indices.any{changes[it].down!=(it%2==0)}||changes.zipWithNext().any{(a,b)->a.at>=b.at})return false
        val matched=mutableListOf<List<Played>>();val remaining=actual.toMutableList()
        for(g in groups){
            val current=mutableListOf<Played>()
            for(n in g){
                val i=remaining.indices.filter{remaining[it].pitch==n.pitch&&abs(remaining[it].on-n.at)<=minOf(250L,pulse/5)}.minByOrNull{abs(remaining[it].on-n.at)}?:return false
                current.add(remaining.removeAt(i))
            }
            matched.add(current)
        }
        val firstOn=matched[0].maxOf{it.on}
        if(changes[0].at-firstOn !in (pulse*.02).roundToLong()..(pulse*.5).roundToLong()||matched[0].minOf{it.off}<=changes[0].at)return false
        for(i in 1 until matched.size){
            val g=matched[i];val lastOn=g.maxOf{it.on};val off=changes[i*2-1].at;val on=changes[i*2].at
            if(off-lastOn !in (pulse*.02).roundToLong()..(pulse*.25).roundToLong()||on-off !in (pulse*.05).roundToLong()..(pulse*.3).roundToLong()||g.minOf{it.off}<=on)return false
            if(matched[i-1].maxOf{it.off}>g.minOf{it.on})return false
        }
        return abs(changes.last().at-(total-pulse/4))<=pulse/5
    }
    /** Relative MIDI attack velocity. Not measured acoustic loudness. */
    fun median(values:List<Int>):Double {
        require(values.isNotEmpty())
        val s=values.sorted()
        return (s[(s.size-1)/2]+s[s.size/2])/2.0
    }
    fun velocitySpan(series:List<List<Int>>):Double? {
        if(series.size!=4||series.any{it.size!=4||it.any{v->v !in 1..127}})return null
        val spans=(0..1).map{i->
            val soft=series[i*2];val firm=series[i*2+1]
            val span=median(firm)-median(soft)
            if(span<8||soft.sorted()[2]>=firm.sorted()[1])return null
            span
        }
        return spans.minOrNull()
    }
    fun velocityContrast(groups:List<List<Int>>,directions:List<Int>,span:Double,factor:Double,min:Int):Boolean {
        if(!span.isFinite()||span<8||groups.size!=directions.size+1||directions.isEmpty()||groups.any{it.isEmpty()||it.any{v->v !in 1..127}}||directions.any{it!=1&&it != -1})return false
        val threshold=maxOf(min.toDouble(),ceil(span*factor))
        return directions.indices.all{i->directions[i]*(median(groups[i+1])-median(groups[i]))>=threshold}
    }
    fun velocityAccent(values:List<Int>,index:Int,span:Double):Boolean{
        if(values.size!=4||index !in values.indices||values.any{it !in 1..127}||!span.isFinite()||span<8)return false
        return values[index]-median(values.filterIndexed{i,_->i!=index})>=maxOf(5.0,ceil(span*.25))
    }
    fun velocityTrend(values:List<Int>,direction:Int,span:Double):Boolean {
        if(values.size!=4||values.any{it !in 1..127}||direction !in listOf(-1,1)||!span.isFinite()||span<8)return false
        val delta=values.zipWithNext{a,b->(b-a)*direction}
        return delta.count{it>0}>=2&&delta.none{it < -maxOf(4.0,ceil(span*.20))}&&
            (values.last()-values.first())*direction>=maxOf(6.0,ceil(span*.35))
    }
    class VelocityCapture(private val expected:List<Int>,private val requiredChannel:Int?=null){
        private val inner=Capture()
        private val velocities=mutableListOf<Int>()
        var channel:Int?=requiredChannel;private set
        var wrong=false;private set
        val invalid get()=wrong||inner.invalid
        val complete get()=!invalid&&inner.complete&&velocities.size==expected.size
        fun on(pitch:Int,ch:Int,v:Int,time:Long){
            if(v==0){off(pitch,ch,time);return}
            if(channel!=null&&channel!=ch||velocities.size>=expected.size||expected.getOrNull(velocities.size)!=pitch||!inner.complete){wrong=true;return}
            channel=ch
            inner.on(pitch,ch,v,time)
            if(!inner.invalid)velocities.add(v)
        }
        fun off(pitch:Int,ch:Int,time:Long){inner.off(pitch,ch,time)}
        fun control(number:Int){inner.control(number)}
        fun abort(){inner.abort();wrong=true}
        fun values():List<Int> = if(complete)velocities.toList() else emptyList()
    }
    fun chord(target:List<Int>,actual:List<Played>,closed:Boolean,sync:Long=180L,allowSingle:Boolean=false):Boolean{
        if(!closed||sync !in 1..500||target.size !in (if(allowSingle)1 else 2)..8||target.toSet().size!=target.size||target.any{it !in 0..127}||actual.size!=target.size||actual.map{it.pitch}.sorted()!=target.sorted()||actual.any{it.off<=it.on})return false
        val latest=actual.maxOf{it.on};val earliest=actual.minOf{it.on}
        return latest-earliest<=sync&&actual.minOf{it.off}>latest
    }
}
