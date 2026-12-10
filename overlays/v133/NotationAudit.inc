
private fun auditWrittenNotation(ok:(Boolean,String)->Unit){
    fun parse(body:String)=ru.keyquest.core.RepertoireXml.parse("""
        <score-partwise><part-list><score-part id="P1"><part-name>Piano</part-name></score-part></part-list>
        <part id="P1">$body</part></score-partwise>
    """.trimIndent().toByteArray(),"fixture","KeyQuest","notation")
    val attr="""<attributes><divisions>4</divisions><key><fifths>1</fifths></key><time><beats>4</beats><beat-type>4</beat-type></time><clef><sign>G</sign><line>2</line></clef></attributes><direction><sound tempo="120"/></direction>"""
    fun note(p:String,duration:Int=4,type:String="quarter",alter:Int=0,extra:String="")=
        """<note><pitch><step>$p</step><alter>$alter</alter><octave>4</octave></pitch><duration>$duration</duration><voice>1</voice><type>$type</type>$extra</note>"""
    val s=parse("""<measure number="1">$attr"""+
        note("F",2,"eighth",1,"""<beam number="1">begin</beam>""")+
        note("G",2,"eighth",0,"""<beam number="1">end</beam>""")+
        """<note><rest/><duration>4</duration><type>quarter</type><voice>1</voice></note>"""+
        note("F",4,alter=0,extra="""<accidental>natural</accidental>""")+
        note("C",4,extra="""<tie type="start"/>""")+"</measure>"+
        """<measure number="2">"""+note("C",4,extra="""<tie type="stop"/>""")+"</measure>")
    val n=s.notation!!
    ok(n.sourceWritten,"unadapted MusicXML retains written notation")
    ok(n.bars.map{it.start}==listOf(0L,2000L)&&n.bars.last().end==2500L,"measure boundaries use playback tempo")
    ok(n.bars.first().meter=="4/4"&&n.bars.first().keys[1]==1&&n.bars.first().clefs[1]?.line==2,"meter key clef retained")
    ok(n.glyphs.single{it.rest}.let{it.start==500L&&it.end==1000L&&it.type=="quarter"},"written rest retained")
    ok(n.glyphs.first().accidental==""&&n.glyphs.any{it.accidental=="natural"},"key signature and natural sign retained")
    ok(n.glyphs.take(2).map{it.beams[1]}==listOf("begin","end"),"beam grouping retained")
    ok(n.glyphs.count{it.tieStart}==1&&n.glyphs.count{it.tieStop}==1&&s.notes.count{it.pitch==60}==1,"ties retain two written segments and one played note")
    ok(s.notes.single{it.pitch==60}.end==2500L,"written layer does not change note timing")
    val adapted=parse("<measure>"+attr+note("C",extra="""<notations><ornaments><mordent/></ornaments></notations>""")+"</measure>")
    ok(adapted.notation?.sourceWritten==false&&adapted.notes.size==3,"adapted playback distinguished from written source")
    ok(ru.keyquest.core.RepertoireRepeat.demo().notation==null,"generated exercise does not claim written source")
}
