
private fun auditCompoundOrnaments(ok:(Boolean,String)->Unit){
    fun ornament(value:String)="<notations><ornaments>$value</ornaments></notations>"
    fun note(p:String,duration:Int=4,extra:String="",tie:String="")=
        """<note><pitch><step>$p</step><octave>4</octave></pitch><duration>$duration</duration>$tie<voice>1</voice><type>quarter</type>$extra</note>"""
    fun parse(body:String)=ru.keyquest.core.RepertoireXml.parse("""
        <score-partwise><part-list><score-part id="P1"><part-name>Piano</part-name></score-part></part-list>
        <part id="P1"><measure><attributes><divisions>4</divisions></attributes>
        <direction><sound tempo="120"/></direction>$body</measure></part></score-partwise>
    """.trimIndent().toByteArray(),"fixture","KeyQuest","fixture")
    val compound=parse(note("D",extra=ornament("<mordent/><inverted-mordent/>"))+note("F"))
    val first=compound.notes.filter{it.start<500}.sortedBy{it.start}
    ok(first.map{it.pitch}==listOf(62,60,62,62,64,62),"compound ornament follows written order")
    ok(first.minOf{it.start}==0L&&first.maxOf{it.end}==500L&&compound.notes.last{it.pitch==65}.start==500L,"compound preserves following attack")
    ok(first.zipWithNext().all{(a,b)->a.end==b.start},"compound covers original duration without gaps")
    ok(compound.warnings.any{"Сочетание украшений" in it},"compound interpretation explicitly disclosed")
    val tied=parse(note("D",extra=ornament("<trill-mark/>"),tie="""<tie type="start"/>""")+
        note("D",tie="""<tie type="stop"/>""")+note("F"))
    ok(tied.notes.filter{it.start<1000}.size==16&&tied.notes.last{it.pitch==65}.start==1000L,"initial trill spans tied duration")
    ok(tied.warnings.any{"соединительной лиги" in it},"tied ornament interpretation disclosed")
    val grace="""<note><grace steal-time-following="30"/><pitch><step>D</step><octave>4</octave></pitch><voice>1</voice><type>eighth</type>"""+ornament("<mordent/>")+"</note>"
    val g=parse(grace+note("E"))
    ok(g.notes.filter{it.start<150}.sortedBy{it.start}.map{it.pitch}==listOf(62,60,62),"grace ornament stays within grace interval")
    ok(g.notes.first{it.pitch==64}.start==150L&&g.notes.maxOf{it.end}==500L,"grace ornament preserves principal timing")
    ok(runCatching{parse(note("D",tie="""<tie type="start"/>""")+note("D",extra=ornament("<trill-mark/>"),tie="""<tie type="stop"/>"""))}.isFailure,"ornament on continuation not silently discarded")
    ok(runCatching{parse(note("D",extra=ornament("""<mordent/><turn/><accidental-mark placement="above">sharp</accidental-mark>""")))}.isFailure,"ambiguous compound accidental rejected")
    ok(runCatching{parse(note("D",duration=1,extra=ornament("<mordent/><turn/>")))}.isFailure,"too short compound rejected")
    ok(runCatching{parse(note("D",extra=ornament("<mordent/><tremolo>2</tremolo>")))}.isFailure,"mixed tremolo not guessed")
}
