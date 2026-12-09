
private fun auditRangeAndDoubleTremolo(ok:(Boolean,String)->Unit){
    fun note(p:String,oct:Int=4,staff:Int=1,dur:Int=4,type:String="quarter",extra:String="",voice:Int=staff)=
        """<note><pitch><step>$p</step><octave>$oct</octave></pitch><duration>$dur</duration><voice>$voice</voice><type>$type</type><staff>$staff</staff>$extra</note>"""
    fun parse(body:String)=ru.keyquest.core.RepertoireXml.parse("""
        <score-partwise><part-list><score-part id="P1"><part-name>Piano</part-name></score-part></part-list>
        <part id="P1"><measure><attributes><divisions>4</divisions><staves>2</staves></attributes>
        <direction><sound tempo="120"/></direction>$body</measure></part></score-partwise>
    """.trimIndent().toByteArray(),"fixture","KeyQuest","fixture")
    val wide=parse(note("C",8)+note("D",8)+note("C",1,2)+note("D",1,2))
    val upper=wide.notes.filter{it.staff==1}.sortedBy{it.start}
    val lower=wide.notes.filter{it.staff==2}.sortedBy{it.start}
    ok(wide.notes.all{it.pitch in 28..103}&&wide.warnings.isNotEmpty(),"staff range adaptation disclosed")
    ok(upper[1].pitch-upper[0].pitch==2&&lower[1].pitch-lower[0].pitch==2,"staff intervals preserved")
    ok(wide.onsets==listOf(0L,500L,1000L,1500L),"staff shifts preserve rhythm")
    ok(wide.notes.all{it.pitch%12==if(it.step==0)0 else 2},"staff shifts preserve pitch classes")
    ok(runCatching{parse(note("C",1)+note("C",8))}.isFailure,"overwide single staff is not folded")
    fun tremolo(type:String,marks:Int)=
        """<time-modification><actual-notes>2</actual-notes><normal-notes>1</normal-notes></time-modification><notations><ornaments><tremolo type="$type">$marks</tremolo></ornaments></notations>"""
    val a=note("C",dur=2,extra=tremolo("start",3))
    val b=note("E",dur=2,extra=tremolo("stop",3))
    val measured=parse(a+b)
    ok(measured.notes.sortedBy{it.start}.map{it.pitch}==listOf(60,64,60,64,60,64,60,64),"paired tremolo alternates two pitches")
    ok(measured.notes.minOf{it.start}==0L&&measured.notes.maxOf{it.end}==500L,"paired tremolo retains total length")
    ok(measured.notes.size==8&&measured.warnings.isNotEmpty(),"paired tremolo disclosed")
    ok(runCatching{parse(a)}.isFailure,"missing tremolo endpoint rejected")
    ok(runCatching{parse(b)}.isFailure,"orphan tremolo stop rejected")
    ok(runCatching{parse(a+note("E",dur=2,extra=tremolo("stop",2)))}.isFailure,"different tremolo strokes rejected")
    ok(runCatching{parse(a+note("E",dur=4,extra=tremolo("stop",3)))}.isFailure,"unequal tremolo lengths rejected")
}
