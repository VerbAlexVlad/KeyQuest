from pathlib import Path
import re
root=Path("KeyQuest-v2.0")
core=root/"core/src/main/kotlin/ru/keyquest/core"
app=root/"app/src/main/java/ru/keyquest/app"

def patch(path,old,new):
    s=path.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(path),old[:150],s.count(old))
    path.write_text(s.replace(old,new),encoding="utf-8")

p=core/"Expression.kt"
patch(p,"    fun task(p:Practice,r:Random=Random.Default):EarTask {\n        val root=r.nextInt(55,70)",'''    private val melodyKeys=listOf(60,62,64,65,67)
    private fun melodyBank():List<List<Int>> = melodyKeys.flatMap{a->
        melodyKeys.flatMap{b->melodyKeys.map{c->listOf(60,a,b,c)}}
    }
    fun melodies(count:Int=8,r:Random=Random.Default):List<List<Int>>{
        require(count in 1..125)
        return melodyBank().shuffled(r).take(count)
    }
    fun task(p:Practice,r:Random=Random.Default):EarTask = buildTask(p,r)
    /** A session covers every answer category before revisiting it.
     * Each category receives different roots; fixed rhythm patterns repeat only
     * when the number of questions exceeds the number of patterns.
     */
    fun batch(p:Practice,count:Int=8,r:Random=Random.Default):List<EarTask>{
        require(p in choices && count in 1..15)
        if(p==Practice.EAR_DICTATION)return melodies(count,r).map{buildTask(p,r,forcedMelody=it)}
        val categories=when(p){
            Practice.EAR_DIRECTION,Practice.EAR_COMPARE->3
            Practice.EAR_INTERVAL,Practice.EAR_RHYTHM->5
            Practice.EAR_MODE->2
            Practice.EAR_CHORD->4
            else->error("Unsupported listening practice")
        }
        val schedule=mutableListOf<Int>()
        while(schedule.size<count){
            val round=(0 until categories).shuffled(r).toMutableList()
            if(round.first()==schedule.lastOrNull()){
                val next=round.removeAt(0);round.add(next)
            }
            schedule.addAll(round.take(count-schedule.size))
        }
        val roots=List(categories){(55 until 70).shuffled(r)}
        val used=IntArray(categories)
        return schedule.map{category->buildTask(p,r,category,roots[category][used[category]++])}
    }
    private fun buildTask(p:Practice,r:Random,forcedChoice:Int?=null,forcedRoot:Int?=null,forcedMelody:List<Int>?=null):EarTask {
        val root=forcedRoot?:r.nextInt(55,70)
        fun choice(size:Int)=forcedChoice?.also{require(it in 0 until size)}?:r.nextInt(size)''')
patch(p,'val i=r.nextInt(3);val d=listOf(2,-2,0)[i]','val i=choice(3);val d=listOf(2,-2,0)[i]')
patch(p,'val i=r.nextInt(3);val d=if(i==2)','val i=choice(3);val d=if(i==2)')
# Two branches (interval and rhythm) have this identical expression.
s=p.read_text(encoding="utf-8")
old="val i=r.nextInt(opts.size);make("
assert s.count(old)==2
p.write_text(s.replace(old,"val i=choice(opts.size);make("),encoding="utf-8")
patch(p,"val minor=r.nextBoolean();make(","val minor=choice(2)==1;make(")
patch(p,"val i=r.nextInt(4);make(","val i=choice(4);make(")
patch(p,"val ns=melody(r);val label:","val ns=forcedMelody?:melody(r);val label:")
patch(p,"val other=generateSequence{melody(r)}.filter{it!=ns}.distinct().take(3).toList()","val other=melodyBank().filter{it!=ns}.shuffled(r).take(3)")

p=app/"MainActivity.kt"
patch(p,"private fun advancedEar(p:Practice,index:Int=0,correct:Int=0){","private fun advancedEar(p:Practice,index:Int=0,correct:Int=0,tasks:List<EarTask> = EarTraining.batch(p)){")
patch(p,"val t=EarTraining.task(p);val c=card();","val t=tasks[index];val c=card();")
patch(p,"if(index<7)advancedEar(p,index+1,total)","if(index+1<tasks.size)advancedEar(p,index+1,total,tasks)")
# Replace each independently randomized melody series in the app, including
# guided routes and bosses. Keep the existing size of every assessment.
s=p.read_text(encoding="utf-8")
s,n=re.subn(r"List\((\d+)\)\s*\{\s*EarTraining\.melody\(\)\s*\}",r"EarTraining.melodies(\1)",s)
assert n>=3,n
p.write_text(s,encoding="utf-8")
# Lock playback while in progress (answers already require heard=true).
patch(p,'busy=true;controls.forEach{it.isEnabled=false};playGroups(t.sounds,p==Practice.EAR_RHYTHM){heard=true;busy=false;controls.forEach{it.isEnabled=true}}',
        'busy=true;listen.isEnabled=false;controls.forEach{it.isEnabled=false};playGroups(t.sounds,p==Practice.EAR_RHYTHM){heard=true;busy=false;listen.isEnabled=true;controls.forEach{it.isEnabled=true}}')
# The listen callback above refers to its own button: use lateinit rather than
# a self-referencing initializer.
patch(p,'val listen=button(c,"Прослушать",true){if(!busy&&!answered)',
        'lateinit var listen:Button\n        listen=button(c,"Прослушать",true){if(!busy&&!answered)')

test=root/"tests/CoreTest.kt"
s=test.read_text(encoding="utf-8")
marker="    auditHarmonyPractice { condition,message -> ok(condition,message) }"
assert s.count(marker)==1
s=s.replace(marker,marker+"\n    auditEarSessions { condition,message -> ok(condition,message) }")
s+='''
private fun auditEarSessions(ok:(Boolean,String)->Unit){
    for(seed in 0..79){
        for(p in EarTraining.choices){
            val tasks=EarTraining.batch(p,8,Random(seed))
            ok(tasks.size==8,"eight ear tasks "+p)
            ok(tasks.all{t->t.answer in t.options&&t.options.distinct().size==t.options.size&&t.sounds.all{g->g.notes.all{it in Notes.LOW..Notes.HIGH}}},"valid ear tasks "+p)
            if(p!=Practice.EAR_DICTATION){
                val counts=tasks.groupingBy{it.answer}.eachCount()
                val categories=tasks.first().options.size
                ok(counts.size==categories&&counts.values.maxOrNull()!!-counts.values.minOrNull()!!<=1,"balanced ear categories "+p)
                ok(tasks.zipWithNext().none{(a,b)->a.answer==b.answer},"no consecutive same category "+p)
            }
            if(p!=Practice.EAR_RHYTHM)ok(tasks.map{it.sounds}.distinct().size==8,"distinct sound prompts "+p)
            for(t in tasks){
                val pitches=t.sounds.flatMap{it.notes}
                val expected=when(p){
                    Practice.EAR_DIRECTION->when{pitches[1]>pitches[0]->"Вверх";pitches[1]<pitches[0]->"Вниз";else->"Повтор"}
                    Practice.EAR_COMPARE->when{pitches[0]>pitches[1]->"Первый выше";pitches[0]<pitches[1]->"Второй выше";else->"Одинаковые"}
                    Practice.EAR_INTERVAL->mapOf(3 to "Малая терция",4 to "Большая терция",5 to "Чистая кварта",7 to "Чистая квинта",12 to "Октава").getValue(pitches[1]-pitches[0])
                    Practice.EAR_MODE->if(pitches[2]-pitches[0]==3)"Минор" else "Мажор"
                    Practice.EAR_CHORD->mapOf(listOf(0,4,7) to "Мажорное",listOf(0,3,7) to "Минорное",listOf(0,3,6) to "Уменьшённое",listOf(0,4,8) to "Увеличенное").getValue(pitches.map{it-pitches.first()})
                    Practice.EAR_RHYTHM->mapOf(listOf(1000L,500L,500L) to "Половинная, четверть, четверть",listOf(500L,1000L,500L) to "Четверть, половинная, четверть",listOf(500L,500L,1000L) to "Четверть, четверть, половинная",listOf(500L,500L,500L,500L) to "Четыре четверти",listOf(250L,250L,500L,1000L) to "Две восьмых, четверть, половинная").getValue(t.sounds.map{it.ms})
                    Practice.EAR_DICTATION->pitches.joinToString(" – "){Notes.name(it)}
                    else->error("Unsupported ear task")
                }
                ok(t.answer==expected,"audio data matches answer "+p)
            }
        }
        val melodies=EarTraining.melodies(8,Random(seed))
        ok(melodies.size==8&&melodies.distinct().size==8&&melodies.all{it.size==4&&it.first()==60&&it.all{n->n in listOf(60,62,64,65,67)}},"unique MIDI melody session")
    }
    ok(EarTraining.melodies(125,Random(61)).distinct().size==125,"complete finite melody bank")
}
'''
test.write_text(s,encoding="utf-8")
gradle=root/"app/build.gradle.kts"
patch(gradle,'versionName = "3.8.34-harmony-practice"','versionName = "3.8.35-ear-sessions"')
patch(gradle,"versionCode = 60","versionCode = 61")
print("3.8.35: balanced ear assessment batches, unique melodies and audio-answer audits.")
