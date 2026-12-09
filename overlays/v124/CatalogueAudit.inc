
private fun auditRepertoireCatalogue(ok:(Boolean,String)->Unit){
    fun score(notes:String,name:String="Piano")="""
        <score-partwise><part-list><score-part id="P1"><part-name>$name</part-name></score-part></part-list>
        <part id="P1"><measure><attributes><divisions>4</divisions></attributes>
        <direction><sound tempo="120"/></direction>$notes</measure></part></score-partwise>
    """.trimIndent()
    fun note(p:String,duration:Int=4,voice:Int=1,extra:String="")=
        """<note>$extra<pitch><step>$p</step><octave>4</octave></pitch><duration>$duration</duration><voice>$voice</voice><type>quarter</type></note>"""
    fun parse(s:String)=ru.keyquest.core.RepertoireXml.parse(s.toByteArray(),"fixture","KeyQuest","fixture")
    val g1="""<note><grace steal-time-following="20"/><pitch><step>D</step><octave>4</octave></pitch><voice>1</voice><type>eighth</type></note>"""
    val g2="""<note><grace/><chord/><pitch><step>F</step><octave>4</octave></pitch><voice>1</voice><type>eighth</type></note>"""
    val chord=parse(score(g1+g2+note("C")))
    ok(chord.onsets==listOf(0L,100L)&&chord.prefix(1).map{it.pitch}.toSet()==setOf(62,65),"grace chord is a simultaneous event")
    ok(chord.prefix(1).all{it.end==100L}&&chord.notes.maxOf{it.end}==500L,"grace chord borrows time once")
    val single=parse(score(note("C"),"Voice"))
    ok(single.notes.single().pitch==60&&single.warnings.isNotEmpty(),"unidentified single pitched part offered with disclosure")
    val overlap=parse(score(note("C",8,1)+"<backup><duration>4</duration></backup>"+note("C",2,2)))
    val n=overlap.notes.sortedBy{it.start}
    ok(n.size==2&&n[0].end==500L&&n[1].start==500L&&n[1].end==1000L,"overlap preserves attacks and physical release")
    ok(overlap.warnings.isNotEmpty(),"overlap adaptation disclosed")
    val dir=System.getenv("KEYQUEST_COURSE_AUDIT_DIR")?.let{java.io.File(it)}?:return
    val manifest=java.io.File(dir,"repertoire-downloads.tsv")
    if(!manifest.isFile){println("REPERTOIRE CATALOGUE: download manifest unavailable");return}
    val cache=java.io.File(dir.parentFile,"repertoire-audit-cache")
    val counts=linkedMapOf<String,Int>()
    val rows=mutableListOf("url\tstatus\tnotes\tonsets\tdetail")
    val reasons=linkedMapOf<String,Int>()
    for(line in manifest.readLines(Charsets.UTF_8).drop(1)){
        val a=line.split('\t',limit=4)
        if(a.size!=4)continue
        val url=a[0]
        val result=if(a[2]=="DOWNLOADED")runCatching{
            require(a[1].matches(Regex("[a-f0-9]{64}\\.mxl")))
            ru.keyquest.core.RepertoireXml.parse(java.io.File(cache,a[1]).readBytes(),"Catalogue","OpenScore",url)
        }else null
        val value=result?.getOrNull()
        val status=when{
            result==null->"UNCHECKED"
            value==null->"BLOCKED"
            value.warnings.isNotEmpty()->"ADAPTED"
            else->"OPENED"
        }
        val detail=(value?.warnings?.joinToString("; ")?:result?.exceptionOrNull()?.message?:a[3]).replace('\t',' ').replace('\n',' ').replace('\r',' ')
        counts[status]=(counts[status]?:0)+1
        if(status=="BLOCKED"){
            val reason=detail.substringBefore(":").take(150)
            reasons[reason]=(reasons[reason]?:0)+1
        }
        rows+=listOf(url,status,value?.notes?.size?:0,value?.onsets?.size?:0,detail).joinToString("\t")
    }
    java.io.File(dir,"38-repertoire-compatibility.tsv").writeText(rows.joinToString("\n")+"\n",Charsets.UTF_8)
    java.io.File(dir,"39-repertoire-blockers.tsv").writeText("reason\tcount\n"+reasons.entries.sortedByDescending{it.value}.joinToString("\n"){it.key+"\t"+it.value}+"\n",Charsets.UTF_8)
    println("REPERTOIRE CATALOGUE AUDIT: "+counts.entries.joinToString(" "){it.key+"="+it.value})
    for((reason,count) in reasons.entries.sortedByDescending{it.value}.take(15))println("REPERTOIRE BLOCKER: "+count+" "+reason)
}
