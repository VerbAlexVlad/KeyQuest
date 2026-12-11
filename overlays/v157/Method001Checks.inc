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
        Triple("001.08-T01",listOf(62,64,60,62,64,76,74,72),0),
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
