private fun auditMethod001(ok:(Boolean,String)->Unit){
    val m=ru.keyquest.core.Method001Logic
    val fixtures=listOf(
        Triple("001.03-T02",listOf(60,60,60),0),
        Triple("001.04-T01",listOf(60),0),
        Triple("001.05-T02",listOf(60,62,64,60),0),
        Triple("001.06-T02",listOf(49,51,63,61,66,68,70),0),
        Triple("001.07-T01",listOf(48,60,72),0),
        Triple("001.07-T01",listOf(60,72),1),
        Triple("001.07-T03",listOf(72),0),
        Triple("001.08-T01",listOf(62,64,60,62,64,64,62,60),0),
        Triple("001.09-T01",listOf(72,74,76,74,72),0),
        Triple("001.10-T01",listOf(60,62,64,62,60),0),
        Triple("001.11-T02",listOf(72,60),0)
    )
    for((id,notes,phase) in fixtures){
        val r=m.evaluate(id,notes,phase)
        ok(r.passed&&!r.credit,"method001 ideal "+id)
        ok(!m.evaluate(id,emptyList(),phase).passed,"method001 empty "+id)
    }
    ok(m.evaluate("001.11-T03",listOf(72,76,74,72),target=listOf(60,64,62,60)).passed,"common octave shift")
    ok(!m.evaluate("001.11-T03",listOf(72,64,74,72),target=listOf(60,64,62,60)).passed,"no individual shifts")
    ok(!m.evaluate("001.06-T02",listOf(49,51,51,49,66,68,70)).passed,"two distinct pairs")
    ok(!m.evaluate("001.11-T02",listOf(60,60)).passed,"two distinct C")
    ok(!m.evaluate("001.05-T02",listOf(60,60,64,60)).passed,"direction not equality")
    ok(!m.evaluate("001.08-T01",listOf(62,64,60,62,64,76,74,72)).passed,"ascending and descending share one octave")
    ok(m.evaluate("001.08-T01",listOf(62,64,72,74,76,76,74,72)).passed,"whole phrase transposed together")
    val pattern=listOf(60,62,64,62,60)
    ok(m.matchesPrefix(emptyList(),pattern),"empty guided prefix")
    ok(m.matchesPrefix(listOf(72,74,76),pattern),"correct guided prefix at another octave")
    ok(!m.matchesPrefix(listOf(72,76),pattern),"wrong second note cannot advance hint")
    ok(!m.matchesPrefix(listOf(72,62),pattern),"octave jump cannot advance hint")
    ok(!m.matchesPrefix(listOf(62),pattern),"wrong first note cannot advance hint")
    ok(!m.matchesPrefix(pattern+60,pattern),"extra note cannot advance hint")
    val timed=ru.keyquest.core.Method001Logic.Capture(2)
    timed.on(60,0,64,100L);timed.off(60,0,300L)
    timed.on(62,0,64,500L);timed.on(62,0,0,1100L)
    ok(timed.complete&&timed.holdSnapshot()==listOf(200L,600L),"hold timing incl zero velocity")
    ok(m.finalHoldLonger(timed.holdSnapshot())==true,"last note longer feedback")
    ok(m.finalHoldLonger(listOf(200L,200L))==false,"equal holds feedback")
    ok(m.finalHoldLonger(listOf(200L,0L))==null,"missing timing not assessed")
    val backwards=ru.keyquest.core.Method001Logic.Capture(1)
    backwards.on(60,0,64,100L);backwards.off(60,0,99L)
    ok(backwards.invalid&&!backwards.complete,"backwards timestamp invalid")
    ok(m.evaluate("001.07-T01",listOf(60),2).passed,"initial single C")
    ok(!m.evaluate("001.07-T01",listOf(62),2).passed,"initial wrong note")
    ok(!m.evaluate("001.07-T01",listOf(60),0).passed,"one C not full exercise")
    ok(!m.evaluate("001.07-T01",listOf(60,72),0).passed,"two C not full exercise")
    ok(!m.evaluate("001.07-T01",listOf(72,60),1).passed,"adapted exercise ascending")
    val theory=m.tally(listOf("correct","needs_review","not_checked",""),setOf("correct"))
    ok(theory==ru.keyquest.core.Method001Logic.Tally(1,1,0,2),"theory tally distinguishes review")
    val practice=m.tally(listOf("practice_ok","practice_only","range_limited","self_report","not_checked",""),setOf("practice_ok","practice_only"))
    ok(practice==ru.keyquest.core.Method001Logic.Tally(2,0,1,3),"practice tally excludes self report and limited")
    ok(m.tally(emptyList(),setOf("correct"))==ru.keyquest.core.Method001Logic.Tally(0,0,0,0),"empty tally")
    val expected=listOf(0,1,2,1,0)
    ok(m.theoryReview(expected,expected)?.next=="complete","all five correct")
    ok(m.theoryReview(expected,listOf(0,1,0,1,0))==ru.keyquest.core.Method001Logic.TheoryReview(4,listOf(2),"correct_missed"),"4/5 requires correcting missed component")
    ok(m.theoryReview(expected,listOf(0,1,0,1,0),true)?.next=="review_full","full retry requires 5/5")
    ok(m.theoryReview(expected,listOf(0,0,0,1,0))?.next=="review_full","3/5 requires full retry")
    ok(m.theoryReview(expected,listOf(0,1))==null,"incomplete first attempt cannot pass")
    ok(m.theoryReview(expected,listOf(0,1,-1,1,0))==null,"invalid answer")
    ok(m.unseenCandidate(listOf("A","B"),setOf("A"))=="B","select locally unseen ID")
    ok(m.unseenCandidate(listOf("A","B"),setOf("A","B"))==null,"exhaustion no automatic repeat")
    ok(m.unseenCandidate(emptyList(),emptySet())==null,"empty bank no candidate")
    ok(m.firstPhraseMismatch(listOf(72,76,74,72),listOf(60,64,62,60))==null,"phrase matches at octave")
    ok(m.firstPhraseMismatch(listOf(72,76,62,72),listOf(60,64,62,60))==2,"identify wrong note after complete phrase")
    ok(m.firstPhraseMismatch(listOf(62,64,62,60),listOf(60,64,62,60))==0,"wrong first note")
    ok(m.firstPhraseMismatch(listOf(60,64),listOf(60,64,62,60))==2,"missing next note")
    val cap=ru.keyquest.core.Method001Logic.Capture(2)
    cap.on(60,0,64);cap.off(60,0);cap.on(60,0,64);cap.on(60,0,0)
    ok(cap.complete&&cap.snapshot()==listOf(60,60),"repeat release and zero velocity")
    val wrong=ru.keyquest.core.Method001Logic.Capture(1)
    wrong.on(60,0,64);wrong.off(60,1)
    ok(wrong.invalid&&!wrong.complete,"channel mismatch")
    val overlap=ru.keyquest.core.Method001Logic.Capture(1)
    overlap.on(60,0,64);overlap.on(62,0,64)
    ok(overlap.invalid&&!overlap.complete,"overlap")
    val aborted=ru.keyquest.core.Method001Logic.Capture(1)
    aborted.on(60,0,64);aborted.abort()
    ok(!aborted.complete&&aborted.interrupted,"disconnect")
    val pedal=ru.keyquest.core.Method001Logic.Capture(1)
    pedal.control(64)
    ok(pedal.invalid&&!pedal.complete,"pedal not ignored")
}
