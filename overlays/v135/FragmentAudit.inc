
private fun auditRepertoireFragments(ok:(Boolean,String)->Unit){
    val a=ru.keyquest.core.RepertoireNote(60,0,700,1)
    val b=ru.keyquest.core.RepertoireNote(48,500,900,2)
    val c=ru.keyquest.core.RepertoireNote(64,1000,1500,1)
    val d=ru.keyquest.core.RepertoireNote(50,1500,2000,2)
    val notes=listOf(a,b,c,d)
    val bars=(0..3).map{ru.keyquest.core.WrittenBar(it*500L,(it+1)*500L,(it+1).toString(),"1/4",emptyMap(),emptyMap())}
    val glyphs=notes.map{ru.keyquest.core.WrittenGlyph(it.start,it.end,it.staff,"1",it.step,it.octave,it.alter,it.type,it.dots)}
    val s=ru.keyquest.core.RepertoireScore("Fragment","KeyQuest",notes,"fixture",notation=ru.keyquest.core.RepertoireNotation(bars,glyphs,true))
    val range=ru.keyquest.core.RepertoireRange(2,3)
    val cut=ru.keyquest.core.RepertoireFragments.select(s,range)
    ok(cut.notes==listOf(b,c),"bar range selects attacks in chosen interval")
    ok(cut.prefix(2).map{it.start}==listOf(0L,500L),"range preserves rhythm relative to first attack")
    ok(cut.warnings.isNotEmpty()&&cut.notation?.sourceWritten==false,"carry-in disclosed and not drawn as playable source")
    val ending=ru.keyquest.core.RepertoireFragments.select(s,ru.keyquest.core.RepertoireRange(1,1))
    ok(ending.notes.single().end==700L&&ending.warnings.isNotEmpty(),"carry-out retains full written hold")
    val hand=ru.keyquest.core.RepertoireHand.LEFT
    ok(ru.keyquest.core.RepertoirePractice.select(cut,hand).notes==listOf(b),"range composes with hand choice")
    ok(ru.keyquest.core.RepertoireFragments.progressKey(s,hand,null)==ru.keyquest.core.RepertoirePractice.progressKey(s,hand),"whole-piece key unchanged")
    ok(ru.keyquest.core.RepertoireFragments.progressKey(s,hand,range)!=ru.keyquest.core.RepertoireFragments.progressKey(s,ru.keyquest.core.RepertoireHand.BOTH,range),"range progress independent per hand")
    val midi=s.copy(notation=null)
    ok(!ru.keyquest.core.RepertoireFragments.byBars(midi)&&ru.keyquest.core.RepertoireFragments.select(midi,range).notes==listOf(b,c),"MIDI range uses onsets without invented bars")
    ok(runCatching{ru.keyquest.core.RepertoireFragments.select(s,ru.keyquest.core.RepertoireRange(1,5))}.isFailure,"out of range rejected")
    ok(ru.keyquest.core.RepertoireFragments.select(s,null)===s,"whole piece unchanged")
}
