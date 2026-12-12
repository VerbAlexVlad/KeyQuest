package ru.keyquest.core

/** Training-only evaluation. No course credit or independence claims. */
object MethodCourseLogic {
    data class Progress(val midi:Int=0,val theory:Int=0,val listening:Int=0,val review:Int=0,val other:Int=0){
        val successful:Int get()=midi+theory
        val recorded:Int get()=successful+listening+review+other
        operator fun plus(b:Progress)=Progress(midi+b.midi,theory+b.theory,listening+b.listening,review+b.review,other+b.other)
    }
    fun progress(states:Iterable<String?>):Progress {
        var result=Progress()
        for(state in states) result+=when(state){
            "practice_ok","practice_only","pitch_drill_ok","timed_drill_ok","chord_drill_ok","echo_drill_ok","velocity_drill_ok","articulation_drill_ok","pedal_drill_ok","staff_midi_ok"->Progress(midi=1)
            "correct","quiz_ok","theory_drill_ok","ear_drill_ok","dictation_drill_ok","staff_entry_ok","rhythm_builder_ok"->Progress(theory=1)
            "viewed","listened","audio_example_ok"->Progress(listening=1)
            "needs_review"->Progress(review=1)
            "self_report","range_limited","diagnostic_ok","creative_saved","creative_play_ok","creative_recorded","creative_compared"->Progress(other=1)
            else->Progress()
        }
        return result
    }
    /** Stars describe available scored training only, never mastery or course credit. */
    data class TrainingRating(val passed:Int,val available:Int){
        val stars:Int get()=when{
            available<=0||passed<=0->0
            passed==available->3
            passed.toLong()*2>=available->2
            else->1
        }
        val completed:Boolean get()=available>0&&passed==available
    }
    fun trainingPassed(state:String?):Boolean=progress(listOf(state)).successful==1
    fun stageEvidence(state:String?):Boolean=trainingPassed(state)||state in setOf("viewed","listened","audio_example_ok","self_report","range_limited","diagnostic_ok","creative_saved","creative_play_ok","creative_recorded","creative_compared")
    data class TapResult(val consume:Boolean,val fire:Int?=null)
    class NavigationTap{
        private val held=mutableSetOf<Pair<Int,Int>>()
        private var invalid=false
        fun reset(){held.clear();invalid=false}
        fun down(channel:Int,note:Int,enabled:Boolean,allowFire:Boolean=enabled):TapResult{
            val key=channel to note
            if(!enabled&&held.isEmpty())return TapResult(false)
            if(held.isNotEmpty()||!allowFire)invalid=true
            if(!held.add(key))invalid=true
            return TapResult(true)
        }
        fun up(channel:Int,note:Int,enabled:Boolean):TapResult{
            if(!held.remove(channel to note))return TapResult(false)
            val fire=if(held.isEmpty()&&!invalid&&enabled)note else null
            if(held.isEmpty())invalid=false
            return TapResult(true,fire)
        }
    }
    fun newMidiDevices(seen:Set<Int>,current:Set<Int>):Set<Int> = current-seen
    fun menuMove(current:Int,count:Int,delta:Int):Int{
        if(count<=0)return 0
        return Math.floorMod(current.coerceIn(0,count-1)+delta,count)
    }
    fun navigationChoice(note:Int,count:Int):Int{
        if(note !in 0..127||count !in 1..7)return -1
        if(count==1)return 0
        val white=listOf(0,2,4,5,7,9,11)
        if(count==2)return if(note%12 in white)0 else 1
        return white.indexOf(note%12).takeIf{it in 0 until count}?:-1
    }
    fun pageLines(bottoms:List<Int>,budget:Int):List<Pair<Int,Int>>{
        if(bottoms.isEmpty())return emptyList()
        val out=mutableListOf<Pair<Int,Int>>()
        var start=0
        while(start<bottoms.size){
            val base=if(start==0)0 else bottoms[start-1]
            var end=start+1
            while(end<bottoms.size&&bottoms[end]-base<=budget)end++
            out.add(start to end);start=end
        }
        return out
    }
    fun sequenceBlocker(target:String,ordered:List<String>,done:Set<String>):String?{
        val i=ordered.indexOf(target)
        if(i<0)return ordered.firstOrNull()?:target
        return ordered.take(i).firstOrNull{it !in done}
    }
    fun trainingRating(scoredIds:List<String>,states:Map<String,String?>):TrainingRating {
        val ids=scoredIds.distinct()
        return TrainingRating(ids.count{trainingPassed(states[it])},ids.size)
    }
    fun nextTraining(scoredIds:List<String>,states:Map<String,String?>):String? =
        scoredIds.distinct().firstOrNull{!trainingPassed(states[it])}
    /** A materials-only lesson is never a barrier. This is training order, not mastery. */
    fun trainingBlocker(target:String,ordered:List<Pair<String,TrainingRating>>):String? {
        val i=ordered.indexOfFirst{it.first==target}
        if(i<0||ordered[i].second.available==0)return null
        return ordered.take(i).firstOrNull{it.second.available>0&&!it.second.completed}?.first
    }
    data class ScoreCell(val pitch:Int?,val ticks:Int)
    fun validScore(cells:List<ScoreCell>,bars:Int,allowed:List<Int>,durations:List<Int>,minA:Int,maxA:Int):Boolean{
        if(bars !in 1..12||cells.isEmpty()||cells.size>192||allowed.isEmpty()||minA<1||maxA<minA)return false
        var used=0
        for(c in cells){
            if(c.ticks !in durations||c.ticks<=0||c.ticks>1920-used%1920||c.pitch?.let{it !in allowed}==true)return false
            used+=c.ticks
            if(used>bars*1920)return false
        }
        return used==bars*1920&&cells.count{it.pitch!=null} in minA..maxA
    }
    fun validVariation(base:List<ScoreCell>,v:List<ScoreCell>):Boolean{
        if(base==v||base.sumOf{it.ticks}!=1920||v.sumOf{it.ticks}!=1920)return false
        val a=base.mapNotNull{it.pitch};val b=v.mapNotNull{it.pitch}
        val layoutA=base.map{it.ticks to (it.pitch==null)}
        val layoutB=v.map{it.ticks to (it.pitch==null)}
        if(a==b)return layoutA!=layoutB
        if(a.size!=b.size||layoutA!=layoutB)return false
        val changes=a.indices.filter{a[it]!=b[it]}
        return changes.size==1&&changes[0] in 1 until a.lastIndex
    }
    fun scoreBars(cells:List<ScoreCell>):List<List<ScoreCell>>{
        val out=mutableListOf<List<ScoreCell>>();val current=mutableListOf<ScoreCell>();var ticks=0
        for(c in cells){
            if(c.ticks<=0||ticks+c.ticks>1920)return emptyList()
            current.add(c);ticks+=c.ticks
            if(ticks==1920){out.add(current.toList());current.clear();ticks=0}
        }
        return if(ticks==0)out else emptyList()
    }
    fun repeatedMotif(cells:List<ScoreCell>):Boolean{
        val b=scoreBars(cells)
        return b.size==2&&b[0]==b[1]&&b[0].count{it.pitch!=null} in 3..4
    }
    fun validRhythmVariation(base:List<ScoreCell>,v:List<ScoreCell>):Boolean=
        validVariation(base,v)&&base.mapNotNull{it.pitch}==v.mapNotNull{it.pitch}
    fun validPitchVariation(base:List<ScoreCell>,v:List<ScoreCell>):Boolean=
        validVariation(base,v)&&base.mapNotNull{it.pitch}!=v.mapNotNull{it.pitch}
    fun creativeConstraints(cells:List<ScoreCell>,last:Set<Int>,distinct:Int,restTicks:Int):Boolean{
        val pitches=cells.mapNotNull{it.pitch}
        return pitches.isNotEmpty()&&(last.isEmpty()||pitches.last() in last)&&pitches.toSet().size>=distinct&&
            (restTicks<=0||cells.any{it.pitch==null&&it.ticks>=restTicks})
    }
    fun validAba(cells:List<ScoreCell>):Boolean{
        val parts=List(3){mutableListOf<ScoreCell>()}
        var cursor=0
        for(c in cells){
            val section=cursor/3840
            if(section !in 0..2||c.ticks<=0||cursor%3840+c.ticks>3840)return false
            parts[section].add(c);cursor+=c.ticks
        }
        return cursor==11520&&parts[0]==parts[2]&&parts[0]!=parts[1]&&parts.all{part->part.any{it.pitch!=null}}
    }
    fun projectFormValid(cells:List<ScoreCell>,form:String,meter:Int,key:String):Boolean{
        val bars=when(form){"A"->4;"B"->6;else->return false}
        if(meter !in 3..4||form=="A"&&meter!=4||cells.isEmpty()||cells.size>192)return false
        val allowed=when(key){"C"->listOf(60,62,64,65,67,69,71,72);"Am"->listOf(57,59,60,62,64,65,67,69);"G"->listOf(55,57,59,60,62,64,66,67);"F"->listOf(53,55,57,58,60,62,64,65);else->return false}
        if(form=="A"&&key !in listOf("C","Am"))return false
        val bar=meter*480
        val parts=List(bars/2){mutableListOf<ScoreCell>()}
        var cursor=0
        for(n in cells){
            if(n.ticks !in setOf(240,480,960,1440,1920)||n.ticks>bar-cursor%bar||cursor>=bar*bars||n.pitch?.let{it !in allowed}==true)return false
            parts[cursor/(2*bar)].add(n);cursor+=n.ticks
        }
        if(cursor!=bar*bars||parts.any{p->p.none{it.pitch!=null}})return false
        return if(form=="A")cells.last().pitch?.let{it%12==allowed.first()%12&&cells.last().ticks>=480}==true else parts[0]==parts[2]&&parts[0]!=parts[1]
    }
    fun rhythmPatternAllowed(values:List<Int>,allowed:List<List<Int>>):Boolean =
        values.isNotEmpty()&&values.all{it in listOf(1,2,4)}&&values.sum()==4&&values in allowed
    fun guardianResultKey(guardian:String,task:String):String="guardian_"+guardian+"__"+task
    fun guardianReady(ids:List<String>,states:Map<String,String?>):Boolean =
        ids.isNotEmpty()&&ids.distinct().all{trainingPassed(states[it])}
    fun phrase(actual:List<Int>,target:List<Int>,policy:String):Boolean {
        if(actual.isEmpty()||actual.size!=target.size||
            !Method001Logic.valid(actual)||!Method001Logic.valid(target))return false
        return when(policy){
            "exact"->actual==target
            "pitch_class"->actual.indices.all{actual[it]%12==target[it]%12}
            "octave_shift"->Method001Logic.samePhrase(actual,target)
            else->false
        }
    }
    data class ControlQuizResult(val correct:Int,val missing:Set<String>,val passed:Boolean)
    fun controlQuiz(components:List<String>,answers:List<Boolean>,minimum:Int,required:Set<String>):ControlQuizResult{
        if(components.isEmpty()||components.size!=answers.size||minimum !in 1..components.size||required.isEmpty()||components.toSet()!=required)return ControlQuizResult(0,required,false)
        val correct=answers.count{it}
        val missing=required-components.indices.filter{answers[it]}.map{components[it]}.toSet()
        return ControlQuizResult(correct,missing,correct>=minimum&&missing.isEmpty())
    }
    fun chordClasses(expected:List<Int>,actual:List<Int>,bassClass:Int?):Boolean{
        if(expected.size !in 2..8||actual.size!=expected.size||expected.any{it !in 0..127}||actual.any{it !in 0..127}||actual.toSet().size!=actual.size)return false
        if(expected.map{it%12}.sorted()!=actual.map{it%12}.sorted())return false
        return bassClass==null||bassClass in 0..11&&actual.minOrNull()!!%12==bassClass
    }
    fun earControlPassed(classes:List<String>,answers:List<Boolean>,minimum:Int,minByClass:Int):Boolean{
        if(classes.isEmpty()||classes.size!=answers.size||minimum !in 1..classes.size||minByClass<0)return false
        if(answers.count{it}<minimum)return false
        if(minByClass==0)return true
        return classes.toSet().all{c->c.isNotBlank()&&classes.indices.count{classes[it]==c&&answers[it]}>=minByClass}
    }
    /** First local exposure is not evidence that the material was historically independent. */
    fun firstControlHistory(state:String?,legacySeen:Boolean):String=when{
        state=="recorded"->"recorded"
        state=="started"->"incomplete"
        state==null&&!legacySeen->"unseen"
        else->"legacy"
    }
    fun mayRecordFirstControl(state:String?,firstAttempt:Boolean):Boolean=firstAttempt&&state=="started"
    fun previewAttemptResult(passed:Boolean?):String=when(passed){true->"passed";false->"review";null->"not_evaluated"}
    fun localOutcome(correct:Int,total:Int,minimum:Int):String=
        if(total<=0||correct !in 0..total||minimum !in 1..total)"not_evaluated" else previewAttemptResult(correct>=minimum)
    fun strictScoreOutcome(valid:Boolean,expected:Int,pitches:Int,attacks:Int,holds:Int,extra:Int,missing:Int,pauses:Int,goodPauses:Int):String{
        if(!valid||expected<=0||pitches !in 0..expected||attacks !in 0..expected||holds !in 0..expected||extra<0||missing<0||pauses<0||goodPauses !in 0..pauses)return "not_evaluated"
        return previewAttemptResult(pitches==expected&&attacks==expected&&holds==expected&&extra==0&&missing==0&&goodPauses==pauses)
    }
    fun followUpOutcome(expected:Int,frames:Map<Int,String>):String{
        if(expected<=0||frames.keys!=(0 until expected).toSet()||frames.values.any{it !in setOf("passed","review")})return "not_evaluated"
        return previewAttemptResult(frames.values.all{it=="passed"})
    }
    fun localOutcomeLabel(value:String?):String=when(value){
        "passed"->"условия выполнены";"review"->"повторить";"not_evaluated"->"не оценено";"report_only"->"отчёт без итоговой оценки";else->"нет оценки"
    }
    fun nextControlVariant(ids:List<String>,shown:Set<String>):String? =
        ids.firstOrNull{it.isNotBlank()&&it !in shown}
    fun distinctRegister(first:List<Int>,second:List<Int>):Boolean =
        phrase(first,listOf(60,62,64),"octave_shift")&&
            phrase(second,listOf(60,62,64),"octave_shift")&&first.first()!=second.first()
    data class NamesResult(val correct:Int,val missing:Set<Int>,val passed:Boolean)
    fun names(targets:List<Int>,answers:List<Int>):NamesResult {
        val all=setOf(0,2,4,5,7,9,11)
        if(targets.size!=8||answers.size!=8||targets.toSet()!=all)
            return NamesResult(0,all,false)
        val hits=targets.indices.filter{answers[it] in 0..127&&answers[it]%12==targets[it]}
        val missing=all-hits.map{targets[it]}.toSet()
        return NamesResult(hits.size,missing,hits.size>=7&&missing.isEmpty())
    }
}
