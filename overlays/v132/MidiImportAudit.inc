
private fun auditMidiImport(ok:(Boolean,String)->Unit){
    fun b(vararg values:Int)=values.map{it.toByte()}.toByteArray()
    fun track(events:ByteArray):ByteArray="MTrk".toByteArray()+b(0,0,(events.size shr 8) and 255,events.size and 255)+events
    fun file(vararg tracks:ByteArray):ByteArray="MThd".toByteArray()+b(0,0,0,6,0,if(tracks.size==1)0 else 1,0,tracks.size,1,0xe0)+tracks.fold(ByteArray(0)){a,t->a+track(t)}
    val end=b(0,0xff,0x2f,0)
    val notes=b(0,0x90,60,80,0,64,80,0x83,0x60,60,0,0,64,0)+end
    val c=ru.keyquest.core.RepertoireMidi.choices(file(notes),"test","local:test")
    val s=c.available.single().score!!
    ok(s.onsets==listOf(0L)&&s.notes.map{it.pitch}.toSet()==setOf(60,64),"MIDI running status chord and zero velocity release")
    ok(s.notes.all{it.end==500L}&&s.warnings.isNotEmpty(),"MIDI default tempo and notation warning")
    val tempo=b(0,0xff,0x51,3,7,0xa1,0x20,0x83,0x60,0xff,0x51,3,0x0f,0x42,0x40)+end
    val two=b(0,0x90,60,90,0x83,0x60,0x80,60,0,0,0x90,62,90,0x83,0x60,0x80,62,0)+end
    val changed=ru.keyquest.core.RepertoireMidi.choices(file(tempo,two),"test","local:test").available.single().score!!
    ok(changed.onsets==listOf(0L,500L)&&changed.notes.maxOf{it.end}==1500L,"MIDI format 1 global tempo change")
    val multi=b(0,0x90,60,90,0,0x91,65,90,0x83,0x60,0x80,60,0,0,0x81,65,0)+end
    val parts=ru.keyquest.core.RepertoireMidi.choices(file(multi),"test","local:test")
    ok(parts.available.size==2&&parts.available.map{it.score!!.source}.distinct().size==2,"MIDI channels separate progress identity")
    val drum=b(0,0x99,36,90,0x83,0x60,0x89,36,0)+end
    ok(ru.keyquest.core.RepertoireMidi.choices(file(drum),"test","local:test").available.isEmpty(),"percussion not treated as pitched notes")
    ok(ru.keyquest.core.RepertoireMidi.choices(file(b(0,0x90,60,90)+end),"test","local:test").available.isEmpty(),"unclosed note rejected")
    ok(runCatching{ru.keyquest.core.RepertoireMidi.choices(file(notes).dropLast(1).toByteArray(),"test","local:test")}.isFailure,"truncated file rejected")
}
