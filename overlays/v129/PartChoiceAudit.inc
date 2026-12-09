
private fun auditPartChoice(ok:(Boolean,String)->Unit){
    fun part(id:String,p:String,oct:Int=4)="""<part id="$id"><measure><attributes><divisions>4</divisions></attributes><direction><sound tempo="120"/></direction><note><pitch><step>$p</step><octave>$oct</octave></pitch><duration>4</duration><type>quarter</type></note></measure></part>"""
    fun doc(name1:String,name2:String,second:String)=("""
        <score-partwise><part-list><score-part id="P1"><part-name>$name1</part-name></score-part><score-part id="P2"><part-name>$name2</part-name></score-part></part-list>
        ${part("P1","C")}$second</score-partwise>
    """.trimIndent()).toByteArray()
    val xml=doc("Piano","Voice",part("P2","D"))
    val choices=ru.keyquest.core.RepertoireXml.choices(xml,"Song","Composer","source")
    ok(choices.parts.size==2&&choices.available.size==2,"all available parts listed")
    ok(choices.preferred?.id=="P1"&&choices.preferred?.score?.source=="source","preferred keeps original progress identity")
    val voice=choices.available.single{it.id=="P2"}.score!!
    ok(voice.notes.single().pitch==62&&voice.source=="source#part=P2"&&voice.warnings.isNotEmpty(),"explicit voice isolated with distinct progress")
    ok(voice.partName=="Voice"&&voice.partId=="P2","selected part metadata")
    val ambiguous=doc("Voice","Violin",part("P2","D"))
    val alt=ru.keyquest.core.RepertoireXml.choices(ambiguous,"Song","Composer","source")
    ok(alt.preferred==null&&alt.available.size==2,"ambiguous automatic selection offers explicit alternatives")
    val invalid=doc("Piano","Voice",part("P2","D",4).replace("<pitch><step>D</step><octave>4</octave></pitch>","<unpitched/>"))
    val blocked=ru.keyquest.core.RepertoireXml.choices(invalid,"Song","Composer","source")
    ok(blocked.available.size==1&&blocked.parts.single{it.id=="P2"}.reason!=null,"unpitched part rejected without blocking piano")
    ok(runCatching{ru.keyquest.core.RepertoireXml.parse(xml,"Song","Composer","source","P3")}.isFailure,"unknown id rejected")
}
