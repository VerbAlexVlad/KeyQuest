
private fun auditOrnamentsAndRange(ok:(Boolean,String)->Unit){
    fun note(p:String,oct:Int=4,ornament:String="",duration:Int=4)=
        """<note><pitch><step>$p</step><octave>$oct</octave></pitch><duration>$duration</duration><type>quarter</type>$ornament</note>"""
    fun parse(notes:String,key:Int=0)=ru.keyquest.core.RepertoireXml.parse("""
        <score-partwise><part-list><score-part id="P1"><part-name>Piano</part-name></score-part></part-list>
        <part id="P1"><measure><attributes><divisions>4</divisions><key><fifths>$key</fifths></key></attributes>
        <direction><sound tempo="120"/></direction>$notes</measure></part></score-partwise>
    """.trimIndent().toByteArray(),"fixture","KeyQuest","fixture")
    fun ornament(xml:String)="<notations><ornaments>$xml</ornaments></notations>"
    val mordent=parse(note("D",ornament=ornament("<mordent/>")))
    ok(mordent.notes.sortedBy{it.start}.map{it.pitch}==listOf(62,60,62),"mordent lower neighbor")
    ok(mordent.notes.maxOf{it.end}==500L&&mordent.warnings.isNotEmpty(),"ornament preserves end and discloses interpretation")
    val trill=parse(note("E",ornament=ornament("<trill-mark/>")),1)
    ok(trill.notes.map{it.pitch}.toSet()==setOf(64,66)&&trill.notes.size==8,"trill respects key signature")
    val natural=parse(note("E",ornament=ornament("""<trill-mark/><accidental-mark placement="above">natural</accidental-mark>""")),1)
    ok(natural.notes.map{it.pitch}.toSet()==setOf(64,65),"ornament accidental overrides key")
    val turn=parse(note("C",ornament=ornament("<turn/>")))
    ok(turn.notes.sortedBy{it.start}.map{it.pitch}==listOf(62,60,59,60),"turn preserves diatonic octave")
    ok(runCatching{parse(note("C",ornament=ornament("<tremolo>3</tremolo>")))}.isFailure,"unsupported ornament explicitly rejected")
    val low=parse(note("C",1)+note("D",4))
    ok(low.notes.sortedBy{it.start}.map{it.pitch}==listOf(36,74)&&low.notes.first{it.pitch==36}.octave==2,"whole-score octave shift retains intervals and displayed octave")
    val high=parse(note("C",4)+note("C",8))
    ok(high.notes.map{it.pitch}.toSet()==setOf(48,96),"whole-score shift down")
    ok(runCatching{parse(note("C",1)+note("C",8))}.isFailure,"too wide score is not silently folded")
}
