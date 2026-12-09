
private fun auditTremoloEndings(ok:(Boolean,String)->Unit){
    fun m(p:String,left:String="",right:String="",extra:String="",attr:String="")="""
        <measure>$left$attr<note><pitch><step>$p</step><octave>4</octave></pitch><duration>4</duration><type>quarter</type>$extra</note>$right</measure>
    """.trimIndent()
    fun parse(body:String)=ru.keyquest.core.RepertoireXml.parse("""
        <score-partwise><part-list><score-part id="P1"><part-name>Piano</part-name></score-part></part-list>
        <part id="P1">$body</part></score-partwise>
    """.trimIndent().toByteArray(),"fixture","KeyQuest","fixture")
    val attr="""<attributes><divisions>4</divisions></attributes><direction><sound tempo="120"/></direction>"""
    val tremolo=parse(m("C",attr=attr,extra="""<notations><ornaments><tremolo type="single">3</tremolo></ornaments></notations>"""))
    ok(tremolo.notes.size==8&&tremolo.notes.all{it.pitch==60}&&tremolo.notes.maxOf{it.end}==500L,"single tremolo eight equal attacks")
    ok(tremolo.warnings.isNotEmpty(),"tremolo realization disclosed")
    val eighth=parse(m("C",attr=attr,extra="""<notations><ornaments><tremolo type="single">1</tremolo></ornaments></notations>""").replace("<duration>4</duration><type>quarter</type>","<duration>2</duration><type>eighth</type>"))
    ok(eighth.notes.size==2&&eighth.notes.maxOf{it.end}==250L,"eighth tremolo combines note flags with added marks")
    val forward="""<barline location="left"><repeat direction="forward"/></barline>"""
    val first="""<barline location="left"><ending number="1" type="start"/></barline>"""
    val firstEnd="""<barline location="right"><ending number="1" type="stop"/><repeat direction="backward"/></barline>"""
    val second="""<barline location="left"><ending number="2" type="start"/></barline>"""
    val secondEnd="""<barline location="right"><ending number="2" type="discontinue"/></barline>"""
    val a=parse(m("C",forward,attr=attr)+m("D",first,firstEnd)+m("E",second,secondEnd)+m("F"))
    ok(a.notes.sortedBy{it.start}.map{it.pitch}==listOf(60,62,60,64,65),"first and second endings played in correct order")
    ok(a.onsets==listOf(0L,500L,1000L,1500L,2000L),"ending traversal keeps time")
    val b=parse(m("C",attr=attr)+m("D",first)+m("E",right=firstEnd)+m("F",second,secondEnd))
    ok(b.notes.sortedBy{it.start}.map{it.pitch}==listOf(60,62,64,60,65),"multi-measure first ending")
    ok(runCatching{parse(m("C",attr=attr)+m("D",first,firstEnd))}.isFailure,"missing second ending rejected")
}
