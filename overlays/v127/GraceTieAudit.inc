
private fun auditGraceTies(ok:(Boolean,String)->Unit){
    fun note(p:String,duration:Int=4,voice:Int=1,tie:String="")=
        """<note><pitch><step>$p</step><octave>4</octave></pitch><duration>$duration</duration>$tie<voice>$voice</voice><type>quarter</type></note>"""
    fun parse(notes:String)=ru.keyquest.core.RepertoireXml.parse("""
        <score-partwise><part-list><score-part id="P1"><part-name>Piano</part-name></score-part></part-list>
        <part id="P1"><measure><attributes><divisions>4</divisions></attributes>
        <direction><sound tempo="120"/></direction>$notes</measure></part></score-partwise>
    """.trimIndent().toByteArray(),"fixture","KeyQuest","fixture")
    val start="""<tie type="start"/>"""
    val stop="""<tie type="stop"/>"""
    val grace="""<note><grace steal-time-following="20"/><pitch><step>C</step><octave>4</octave></pitch><tie type="start"/><voice>1</voice><type>eighth</type></note>"""
    val tied=parse(grace+note("C",tie=stop))
    ok(tied.notes.size==1&&tied.notes.single().start==0L&&tied.notes.single().end==500L,"grace tie to principal holds one physical key")
    val ordinary=parse(note("D",tie=start)+note("D",tie=stop))
    ok(ordinary.notes.size==1&&ordinary.notes.single().end==1000L&&ordinary.warnings.isEmpty(),"normal tie remains exact")
    val missing=parse(note("C",tie=stop)+note("D"))
    ok(missing.notes.size==2&&missing.notes.first{it.pitch==60}.end==500L&&missing.warnings.isNotEmpty(),"orphan stop retains written note with disclosure")
    val dangling=parse(note("C",tie=start)+note("D"))
    ok(dangling.notes.size==2&&dangling.notes.first{it.pitch==60}.end==500L&&dangling.warnings.isNotEmpty(),"orphan start never invents extension")
    val gap=parse(note("C",tie=start)+"""<note><rest/><duration>4</duration></note>"""+note("C",tie=stop))
    ok(gap.onsets==listOf(0L,1000L)&&gap.notes.minOf{it.end}==500L&&gap.warnings.isNotEmpty(),"tie across rest is not synthesized")
    val wrongPitch=parse(note("C",tie=start)+note("D",tie=stop))
    ok(wrongPitch.notes.map{it.pitch}.toSet()==setOf(60,62)&&wrongPitch.warnings.isNotEmpty(),"different pitches are never merged")
}
