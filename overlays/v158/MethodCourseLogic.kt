package ru.keyquest.core

/** Training-only evaluation. No course credit or independence claims. */
object MethodCourseLogic {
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
