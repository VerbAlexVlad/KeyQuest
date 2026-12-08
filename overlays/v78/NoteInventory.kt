package ru.keyquest.app

/**
 * Pitch-count comparison, intentionally independent of the timing grader.
 * A repeated pitch is counted once per attack, not once per distinct key.
 * No inferred fingering, timing alignment or changes to exam credit.
 */
object NoteInventory {
    data class Difference(val note:Int,val count:Int){
        init{require(note in 0..127&&count>0)}
        val label:String get()=name(note)
    }
    data class Report(val expected:Int,val played:Int,val matched:Int,
                      val missing:List<Difference>,val extra:List<Difference>){
        val missingCount:Int get()=missing.sumOf{it.count}
        val extraCount:Int get()=extra.sumOf{it.count}
    }
    private val names=listOf("До / C","До♯ / C♯","Ре / D","Ре♯ / D♯","Ми / E","Фа / F",
        "Фа♯ / F♯","Соль / G","Соль♯ / G♯","Ля / A","Ля♯ / A♯","Си / B")
    fun name(note:Int):String{
        require(note in 0..127)
        return names[note%12]+(note/12-1)+" (MIDI "+note+")"
    }
    fun compare(expected:List<Int>,played:List<Int>):Report{
        require(expected.all{it in 0..127}&&played.all{it in 0..127})
        val e=expected.groupingBy{it}.eachCount()
        val p=played.groupingBy{it}.eachCount()
        val missing=mutableListOf<Difference>();val extra=mutableListOf<Difference>()
        var matched=0
        for(note in (e.keys+p.keys).sorted()){
            val need=e[note]?:0;val got=p[note]?:0
            matched+=minOf(need,got)
            if(need>got)missing.add(Difference(note,need-got))
            if(got>need)extra.add(Difference(note,got-need))
        }
        return Report(expected.size,played.size,matched,missing,extra)
    }
}
