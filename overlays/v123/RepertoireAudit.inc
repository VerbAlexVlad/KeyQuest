
private fun auditRepertoireFiles(ok:(Boolean,String)->Unit){
    fun xml(notes:String, name:String="Cembalo",attributes:String="")="""
        <score-partwise><part-list><score-part id="P1"><part-name>$name</part-name></score-part></part-list>
        <part id="P1"><measure><attributes><divisions>4</divisions>$attributes</attributes>
        <direction><sound tempo="120"/></direction>$notes</measure></part></score-partwise>
    """.trimIndent()
    fun note(p:String,body:String="",voice:Int=1,staff:Int=1,duration:Int=4)=
        """<note><pitch><step>$p</step><octave>4</octave></pitch><duration>$duration</duration>$body<voice>$voice</voice><type>quarter</type><staff>$staff</staff></note>"""
    fun parse(s:String)=ru.keyquest.core.RepertoireXml.parse(s.toByteArray(),"fixture","KeyQuest","fixture")
    val transpose=parse(xml(note("C"),attributes="<transpose><chromatic>2</chromatic></transpose>"))
    ok(transpose.notes.single().pitch==62&&transpose.warnings.isNotEmpty(),"transpose sounds at concert pitch")
    val tie=parse(xml(note("C","<tie type=\"start\"/>")+note("C","<tie type=\"stop\"/>",2,2)))
    ok(tie.notes.size==1&&tie.notes.single().end==1000L,"tie across staff and voice holds once")
    val grace="""<note><grace steal-time-following="20"/><pitch><step>D</step><octave>4</octave></pitch><voice>1</voice><type>eighth</type><staff>1</staff></note>"""
    val g=parse(xml(grace+note("C")))
    ok(g.notes.map{it.pitch}.toSet()==setOf(60,62)&&g.onsets==listOf(0L,100L)&&g.notes.maxOf{it.end}==500L,"grace borrows explicit duration")
    val defaultGrace=parse(xml(grace.replace(" steal-time-following=\"20\"","")+note("C")))
    ok(defaultGrace.warnings.isNotEmpty()&&defaultGrace.notes.size==2,"unspecified grace interpretation disclosed")
    val dir=System.getenv("KEYQUEST_COURSE_AUDIT_DIR")?.let{java.io.File(it)}?:return
    dir.mkdirs()
    val samples=java.io.File(dir,"repertoire-input")
    val rows=mutableListOf("file\tstatus\tnotes\tonsets\tdetail")
    for(name in listOf("crazy-jane","family-quarrel","ah-love-but-a-day")){
        val file=java.io.File(samples,"$name.mxl")
        val result=runCatching{
            require(file.isFile){"Source file unavailable"}
            ru.keyquest.core.RepertoireXml.parse(file.readBytes(),name,"OpenScore",name)
        }
        val score=result.getOrNull()
        val detail=(score?.warnings?.joinToString("; ")?:result.exceptionOrNull()?.message.orEmpty()).replace('\t',' ').replace('\n',' ')
        rows+=listOf(name,if(score!=null)"OPENED" else "BLOCKED",score?.notes?.size?:0,score?.onsets?.size?:0,detail).joinToString("\t")
        println("REPERTOIRE REAL FILE: "+rows.last())
    }
    java.io.File(dir,"37-repertoire-real-files.tsv").writeText("\uFEFF"+rows.joinToString("\n")+"\n",Charsets.UTF_8)
}
