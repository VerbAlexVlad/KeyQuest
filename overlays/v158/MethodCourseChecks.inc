fun auditMethodCourse(ok:(Boolean,String)->Unit){
    val m=ru.keyquest.core.MethodCourseLogic
    ok(m.phrase(listOf(72,74,76),listOf(60,62,64),"octave_shift"),"course octave")
    ok(!m.phrase(listOf(60,74,64),listOf(60,62,64),"octave_shift"),"course mixed octave")
    ok(m.phrase(listOf(77,55,69,83),listOf(5,7,9,11),"pitch_class"),"course note classes")
    ok(!m.phrase(listOf(77,55,69,82),listOf(5,7,9,11),"pitch_class"),"course wrong note")
    ok(!m.phrase(listOf(79,81,79),listOf(67,69,67),"exact"),"course exact register")
    ok(m.phrase(listOf(71,72),listOf(59,60),"octave_shift"),"course octave boundary")
    ok(m.distinctRegister(listOf(60,62,64),listOf(72,74,76)),"course different groups")
    ok(!m.distinctRegister(listOf(60,62,64),listOf(60,62,64)),"course repeated group")
    ok(!m.phrase(listOf(128),listOf(0),"pitch_class"),"course invalid MIDI")
    ok(!m.phrase(emptyList(),emptyList(),"exact"),"course empty")
    ok(!m.phrase(listOf(60),listOf(60),"unknown"),"course unsupported policy")
    val targets=listOf(0,2,4,5,7,9,11,0)
    ok(m.names(targets,listOf(60,62,64,65,67,69,71,72)).passed,"course seven names")
    ok(m.names(targets,listOf(61,62,64,65,67,69,71,72)).passed,"course duplicate correction")
    ok(!m.names(targets,listOf(60,63,64,65,67,69,71,72)).passed,"course missing unique name")
    ok(!m.names(targets,listOf(60,62,64,65,67,69,71)).passed,"course incomplete")
}
