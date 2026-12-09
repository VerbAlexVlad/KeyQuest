
private fun auditRepertoireRepeats(ok:(Boolean,String)->Unit){
    fun m(p:String,left:String="",right:String="",attributes:String="")="""
        <measure>$left$attributes<note><pitch><step>$p</step><octave>4</octave></pitch><duration>4</duration><type>quarter</type></note>$right</measure>
    """.trimIndent()
    fun parse(body:String)=ru.keyquest.core.RepertoireXml.parse("""
        <score-partwise><part-list><score-part id="P1"><part-name>Piano</part-name></score-part></part-list>
        <part id="P1">$body</part></score-partwise>
    """.trimIndent().toByteArray(),"fixture","KeyQuest","fixture")
    val attr="""<attributes><divisions>4</divisions></attributes><direction><sound tempo="120"/></direction>"""
    val forward="""<barline location="left"><repeat direction="forward"/></barline>"""
    val back="""<barline location="right"><repeat direction="backward"/></barline>"""
    val result=parse(m("C",forward,attributes=attr)+m("D",right=back)+m("E"))
    ok(result.notes.sortedBy{it.start}.map{it.pitch}==listOf(60,62,60,62,64),"explicit repeat unfolds in score order")
    ok(result.onsets==listOf(0L,500L,1000L,1500L,2000L),"repeat timing")
    val implicit=parse(m("C",attributes=attr)+m("D",right=back))
    ok(implicit.notes.sortedBy{it.start}.map{it.pitch}==listOf(60,62,60,62),"implicit repeat start")
    val tempo=parse(m("C",forward,attributes=attr)+m("D",right=back,attributes="""<direction><sound tempo="60"/></direction>"""))
    ok(tempo.onsets==listOf(0L,500L,1500L,2000L),"repeat restores initial tempo")
    ok(runCatching{parse(m("C",forward,attributes=attr))}.isFailure,"unclosed repeat rejected")
    ok(runCatching{parse(m("C",attributes=attr,right="""<barline><ending number="1" type="start"/></barline>"""))}.isFailure,"alternative endings remain blocked")
}
