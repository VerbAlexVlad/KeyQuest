package ru.keyquest.core

/** Training-only press/release evaluator. Never writes course credit. */
object Method001Logic {
    data class Result(val passed:Boolean,val detail:String,val credit:Boolean=false)
    private fun pc(n:Int)=n%12
    fun valid(notes:List<Int>)=notes.all{it in 0..127}
    fun samePhrase(actual:List<Int>,target:List<Int>):Boolean{
        if(actual.size!=target.size||actual.isEmpty()||!valid(actual))return false
        val shift=actual.first()-target.first()
        return shift%12==0&&actual.indices.all{actual[it]==target[it]+shift}
    }
    /** A guided prefix must match one common octave shift, including the first released note. */
    fun matchesPrefix(actual:List<Int>,target:List<Int>):Boolean =
        target.isNotEmpty()&&actual.size<=target.size&&valid(actual)&&valid(target)&&
            (actual.isEmpty()||samePhrase(actual,target.take(actual.size)))
    /** Descriptive feedback only: never a condition for passing. */
    fun finalHoldLonger(holds:List<Long>):Boolean? =
        if(holds.size<2||holds.any{it<=0L})null else holds.last()>holds.dropLast(1).maxOrNull()!!
    fun evaluate(task:String,notes:List<Int>,phase:Int=0,target:List<Int> = emptyList()):Result{
        if(!valid(notes))return Result(false,"Некорректное сообщение инструмента.")
        val pass=when(task){
            "001.03-T02"->notes.size==3
            "001.04-T01"->notes.size==1
            "001.05-T02"->notes.size==4&&notes[0]<notes[1]&&notes[2]>notes[3]
            "001.06-T02"->notes.size==7&&notes.take(2).map(::pc).sorted()==listOf(1,3)&&
                notes.subList(2,4).map(::pc).sorted()==listOf(1,3)&&
                notes[0]/12==notes[1]/12&&notes[2]/12==notes[3]/12&&notes[0]/12!=notes[2]/12&&
                notes.takeLast(3).map(::pc)==listOf(6,8,10)&&notes.takeLast(3).map{it/12}.distinct().size==1
            "001.07-T01"->phase in 0..2&&notes.size==when(phase){1->2;2->1;else->3}&&notes.all{pc(it)==0}&&notes.zipWithNext().all{it.first<it.second}
            "001.07-T03"->notes.size==1&&pc(notes[0])==0
            "001.08-T01"->notes.size==8&&pc(notes[0])==2&&pc(notes[1])==4&&
                samePhrase(notes.subList(2,8),listOf(60,62,64,64,62,60))
            "001.09-T01","001.10-T01"->samePhrase(notes,listOf(60,62,64,62,60))
            "001.11-T02"->when(phase){
                0->notes.size==2&&notes.all{pc(it)==0}&&notes[0]!=notes[1]
                1->notes.size==1&&pc(notes[0])==0
                else->false
            }
            "001.11-T03"->samePhrase(notes,target)
            else->false
        }
        return Result(pass,if(pass)"Последовательность выполнена. Это результат пробной практики, не зачёт курса." else "Проверь порядок и полностью отпускай каждую клавишу.")
    }
    /** Local candidate selection: absence from local history never proves independent freshness. */
    fun unseenCandidate(ids:List<String>,shown:Set<String>):String? =
        ids.firstOrNull{it.isNotBlank()&&it !in shown}
    data class TheoryReview(val correct:Int,val missed:List<Int>,val next:String)
    /** Five initial answers are retained; remediation is not independent evidence. */
    fun theoryReview(expected:List<Int>,actual:List<Int>,fullRetry:Boolean=false):TheoryReview?{
        if(expected.size!=5||actual.size!=5||expected.any{it<0}||actual.any{it<0})return null
        val missed=expected.indices.filter{expected[it]!=actual[it]}
        val correct=5-missed.size
        val next=when{
            correct==5->"complete"
            correct==4&&!fullRetry->"correct_missed"
            else->"review_full"
        }
        return TheoryReview(correct,missed,next)
    }
    fun firstPhraseMismatch(actual:List<Int>,target:List<Int>):Int?{
        if(target.isEmpty()||!valid(actual)||!valid(target))return null
        if(actual.isEmpty())return 0
        val shift=actual.first()-target.first()
        if(shift%12!=0)return 0
        return (0 until minOf(actual.size,target.size)).firstOrNull{actual[it]!=target[it]+shift}
            ?:if(actual.size!=target.size)minOf(actual.size,target.size)else null
    }
    data class Tally(val completed:Int,val review:Int,val limited:Int,val unchecked:Int)
    fun tally(states:List<String>,success:Set<String>):Tally{
        val completed=states.count{it in success}
        val review=states.count{it=="needs_review"}
        val limited=states.count{it=="range_limited"}
        return Tally(completed,review,limited,states.size-completed-review-limited)
    }
    /** Tracks successful SoundPool stream creation and scheduled stops, not physical audibility. */
    class DemoPlayback(private val expected:Int) {
        init { require(expected>0) }
        private val started=mutableSetOf<Int>()
        private val ended=mutableSetOf<Int>()
        var failed=false; private set
        val complete get()=!failed&&started.size==expected&&ended.size==expected
        fun start(index:Int,stream:Int):Boolean{
            if(failed)return false
            if(index !in 0 until expected||stream==0||!started.add(index)){
                failed=true;return false
            }
            return true
        }
        fun end(index:Int){
            if(index !in started||!ended.add(index))failed=true
        }
        fun abort(){failed=true}
    }
    /** One active note, paired by channel and pitch. Abort rather than infer missing releases. */
    class Capture(private val expected:Int) {
        init { require(expected>0) }
        private var held:Pair<Int,Int>?=null
        private val notes=mutableListOf<Int>()
        private val holds=mutableListOf<Long>()
        private var heldSince=0L
        var invalid=false; private set
        var interrupted=false; private set
        val count get()=notes.size
        val complete get()=notes.size==expected&&held==null&&!invalid&&!interrupted
        fun on(note:Int,channel:Int,velocity:Int,atMs:Long=System.nanoTime()/1_000_000L){
            if(velocity==0){off(note,channel,atMs);return}
            if(note !in 0..127||held!=null||notes.size>=expected){invalid=true;return}
            held=Pair(note,channel);heldSince=atMs
        }
        fun off(note:Int,channel:Int,atMs:Long=System.nanoTime()/1_000_000L){
            if(held!=Pair(note,channel)||atMs<heldSince){invalid=true;return}
            notes.add(note);holds.add(atMs-heldSince);held=null
        }
        fun abort(){interrupted=true;held=null}
        fun control(number:Int){if(number in listOf(64,120,123))invalid=true}
        fun snapshot():List<Int> = notes.toList()
        fun holdSnapshot():List<Long> = holds.toList()
    }
}
