package ru.keyquest.core

/** Written score data is deliberately separate from the performed MIDI timeline. */
data class WrittenGlyph(
    val start:Long,val end:Long,val staff:Int,val voice:String,val step:Int,val octave:Int,
    val alter:Int,val type:String,val dots:Int,val rest:Boolean=false,
    val accidental:String="",val tieStart:Boolean=false,val tieStop:Boolean=false,
    val beams:Map<Int,String> = emptyMap()
)
data class WrittenClef(val sign:String,val line:Int,val octaveChange:Int=0)
data class WrittenBar(
    val start:Long,val end:Long,val number:String,val meter:String?,
    val keys:Map<Int,Int>,val clefs:Map<Int,WrittenClef>
)
data class RepertoireNotation(
    val bars:List<WrittenBar>,val glyphs:List<WrittenGlyph>,val sourceWritten:Boolean
)
