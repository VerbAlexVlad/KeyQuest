from pathlib import Path
root=Path("KeyQuest-v2.0")
core=root/"core/src/main/kotlin/ru/keyquest/core"

def patch(path,old,new):
    s=path.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(path),old[:150],s.count(old))
    path.write_text(s.replace(old,new),encoding="utf-8")

p=core/"Expression.kt"
patch(p,"        fun up(a:Int,b:Int)=b-a>=5",
'''        // A missing attack is represented by zero in the report, not a
        // performed pianissimo. It cannot satisfy a dynamic comparison.
        fun validVelocity(v:Int)=v in 1..127
        fun rises(a:Int,b:Int,minimum:Int)=validVelocity(a)&&validVelocity(b)&&b-a>=minimum
        fun up(a:Int,b:Int)=rises(a,b,5)''')
patch(p,"if(v.takeLast(2).min()-v.take(2).max()>=15)100 else 0",
        "if(v.all(::validVelocity)&&v.takeLast(2).min()-v.take(2).max()>=15)100 else 0")
patch(p,"listOf(v[0]-v[1]>=12,v[2]-v[3]>=12)",
        "listOf(rises(v[1],v[0],12),rises(v[3],v[2],12))")

test=root/"tests/CoreTest.kt"
s=test.read_text(encoding="utf-8")
marker="    auditEarSessions { condition,message -> ok(condition,message) }"
assert s.count(marker)==1
s=s.replace(marker,marker+"\n    auditExpressionPractice { condition,message -> ok(condition,message) }")
s+='''
private fun auditExpressionPractice(ok:(Boolean,String)->Unit){
    fun velocities(p:Practice)=when(p){
        Practice.DYN->listOf(45,45,75,75)
        Practice.CRESC->listOf(40,50,60,70,70,60,50,40)
        Practice.DYN_ACCENT->listOf(80,50,80,50)
        Practice.INTERPRET->listOf(40,50,60,70)
        Practice.PEDAL,Practice.PEDAL_CHANGE->listOf(80,80)
        else->listOf(80,80,80,80)
    }
    fun performance(t:ExpressionTask,vs:List<Int> = velocities(t.practice))=
        t.notes.mapIndexed{i,n->Played(n.note,n.startMs,n.startMs+n.durationMs,vs[i])}
    for(p in ExpressionTraining.practices){
        val t=ExpressionTraining.task(p)
        val played=performance(t)
        val report=ExpressionTraining.assess(t,played,t.pedals)
        ok(report.evidence==100&&report.expressive==100&&report.pedal==100,"ideal expression "+p)
        ok(ExpressionTraining.assess(t,emptyList(),emptyList()).evidence==0,"empty expression "+p)
        val shift=250L
        val shifted=played.map{it.copy(startMs=it.startMs+shift,endMs=it.endMs?.plus(shift))}
        val shiftedMarks=t.pedals.map{it.copy(ms=it.ms+shift)}
        ok(ExpressionTraining.assess(t,shifted,shiftedMarks,shift).evidence==100,"calibrated expression "+p)
    }

    val cresc=ExpressionTraining.task(Practice.CRESC)
    val played=performance(cresc)
    for(i in played.indices){
        val incomplete=played.filterIndexed{j,_->j!=i}
        val report=ExpressionTraining.assess(cresc,incomplete,emptyList())
        ok(report.expressive<=83&&report.evidence<85,"missing crescendo attack cannot pass "+i)
    }
    for(p in listOf(Practice.DYN,Practice.CRESC,Practice.DYN_ACCENT,Practice.INTERPRET)){
        val t=ExpressionTraining.task(p)
        ok(ExpressionTraining.assess(t,performance(t,List(t.notes.size){70}),emptyList()).expressive==0,"flat velocity fails "+p)
    }
    for(p in listOf(Practice.LEGATO,Practice.INTERPRET)){
        val t=ExpressionTraining.task(p)
        val detached=performance(t).map{it.copy(endMs=it.startMs+400)}
        ok(ExpressionTraining.assess(t,detached,emptyList()).expressive==0,"detached notes fail legato "+p)
        ok(ExpressionTraining.assess(t,performance(t),listOf(PedalMark(0,true),PedalMark(3500,false))).pedal==0,"pedal not allowed in finger legato "+p)
    }
    val staccato=ExpressionTraining.task(Practice.STACCATO)
    val longNotes=performance(staccato).map{it.copy(endMs=it.startMs+900)}
    ok(ExpressionTraining.assess(staccato,longNotes,emptyList()).evidence<85,"long holds fail staccato")
    for(p in listOf(Practice.PEDAL,Practice.PEDAL_CHANGE)){
        val t=ExpressionTraining.task(p)
        val played=performance(t)
        ok(ExpressionTraining.assess(t,played,t.pedals.dropLast(1)).pedal==0,"missing pedal release "+p)
        val late=t.pedals.map{it.copy(ms=it.ms+1000)}
        ok(ExpressionTraining.assess(t,played,late).pedal==0,"late pedal "+p)
        val reversed=t.pedals.map{it.copy(down=!it.down)}
        ok(ExpressionTraining.assess(t,played,reversed).pedal==0,"wrong pedal state "+p)
    }
}
'''
test.write_text(s,encoding="utf-8")
gradle=root/"app/build.gradle.kts"
patch(gradle,'versionName = "3.8.35-ear-sessions"','versionName = "3.8.36-expression-practice"')
patch(gradle,"versionCode = 61","versionCode = 62")
print("3.8.36: missing velocity cannot satisfy dynamics; expression and pedal regressions.")
