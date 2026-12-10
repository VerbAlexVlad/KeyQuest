
private fun auditHandPractice(ok:(Boolean,String)->Unit){
    val a=ru.keyquest.core.RepertoireNote(60,0,500,1)
    val b=ru.keyquest.core.RepertoireNote(48,250,750,2)
    val c=ru.keyquest.core.RepertoireNote(64,1000,1500,1)
    val d=ru.keyquest.core.RepertoireNote(50,1250,1750,2)
    val glyphs=listOf(a,b,c,d).map{n->ru.keyquest.core.WrittenGlyph(n.start,n.end,n.staff,"1",n.step,n.octave,n.alter,n.type,n.dots)}
    val notation=ru.keyquest.core.RepertoireNotation(emptyList(),glyphs,true)
    val s=ru.keyquest.core.RepertoireScore("Hands","KeyQuest",listOf(a,b,c,d),"fixture",notation=notation)
    val right=ru.keyquest.core.RepertoirePractice.select(s,ru.keyquest.core.RepertoireHand.RIGHT)
    val left=ru.keyquest.core.RepertoirePractice.select(s,ru.keyquest.core.RepertoireHand.LEFT)
    ok(right.notes==listOf(a,c)&&left.notes==listOf(b,d),"staff assignment retained without pitch splitting")
    ok(right.onsets==listOf(0L,1000L)&&left.onsets==listOf(250L,1250L),"original absolute timing retained")
    ok(left.prefix(2).map{it.start}==listOf(0L,1000L)&&left.prefix(2).all{it.end-it.start==500L},"selected prefix rebases only first onset")
    ok(left.notation!!.glyphs.all{it.staff==2}&&left.notation!!.sourceWritten,"filtered source notation")
    ok(ru.keyquest.core.RepertoirePractice.select(s,ru.keyquest.core.RepertoireHand.BOTH)===s,"both hands unchanged")
    val keys=ru.keyquest.core.RepertoireHand.entries.map{ru.keyquest.core.RepertoirePractice.progressKey(s,it)}
    ok(keys.distinct().size==3&&keys.first()=="fixture|Hands","independent keys retain legacy both-hand key")
    ok(ru.keyquest.core.RepertoirePractice.available(right)==listOf(ru.keyquest.core.RepertoireHand.BOTH,ru.keyquest.core.RepertoireHand.RIGHT),"empty staff disabled")
    ok(runCatching{ru.keyquest.core.RepertoirePractice.select(right,ru.keyquest.core.RepertoireHand.LEFT)}.isFailure,"empty selection rejected")
    val expected=left.prefix(2)
    val played=expected.map{ru.keyquest.core.RepertoirePlayed(it.pitch,it.start+700,it.end+700)}
    ok(ru.keyquest.core.RepertoireRepeat.assess(expected,played).ok,"selected hand assessed at unchanged rhythm")
    ok(!ru.keyquest.core.RepertoireRepeat.assess(expected,played+ru.keyquest.core.RepertoirePlayed(60,700,1200)).ok,"other-hand notes not accepted")
}
