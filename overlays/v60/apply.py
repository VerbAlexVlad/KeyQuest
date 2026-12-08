from pathlib import Path
root=Path("KeyQuest-v2.0")
core=root/"core/src/main/kotlin/ru/keyquest/core"
app=root/"app/src/main/java/ru/keyquest/app"

def patch(path,old,new):
    s=path.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(path),old[:150],s.count(old))
    path.write_text(s.replace(old,new),encoding="utf-8")

p=core/"GuidedHarmony.kt"
patch(p,"    fun score(s:Skill,index:Int,f:Figure):List<ScoreBar>{",'''    /** Suggested one-octave C-major fingering, not a MIDI measurement.
     * Each sequence includes both endpoints; a continuous turnaround plays C5 only once.
     */
    fun scaleFingers(index:Int,leftHand:Boolean):List<Int>{
        require(index in 0..3)
        val up=if(leftHand)listOf(5,4,3,2,1,3,2,1) else listOf(1,2,3,1,2,3,4,5)
        return if(index==2)up.reversed() else up
    }
    fun score(s:Skill,index:Int,f:Figure,leftHand:Boolean=index==1):List<ScoreBar>{''')
patch(p,"        return pitches.chunked(4).map{chunk->ScoreBar(Meter(chunk.size,4),clef,KeySignature(key),chunk.map{ScoreNote(ScoreLength.QUARTER,it)})}",'''        val fingers=if(s==Skill.SCALE)scaleFingers(index,leftHand)else null
        require(fingers==null||fingers.size==pitches.size)
        return pitches.chunked(4).mapIndexed{barIndex,chunk->
            ScoreBar(Meter(chunk.size,4),clef,KeySignature(key),
                chunk.mapIndexed{i,pitch->ScoreNote(ScoreLength.QUARTER,pitch,finger=fingers?.get(barIndex*4+i))})
        }''')
p=app/"MainActivity.kt"
patch(p,"                for(b in GuidedHarmony.score(s,index,f))add(item,ScoreView(this,listOf(b),showMeter=false),8,165)",'''                if(s==Skill.SCALE){
                    val hands=when(index){0->listOf(false);1->listOf(true);else->listOf(false,true)}
                    for(left in hands){
                        add(item,text(if(left)"Левая рука · номера пальцев" else "Правая рука · номера пальцев",15,gold,true),8)
                        for(b in GuidedHarmony.score(s,index,f,left))add(item,ScoreView(this,listOf(b),showMeter=false),8,165)
                    }
                    add(item,text("Пальцы 1–5: от большого до мизинца. При подкладывании большого пальца свободно перемещай кисть. MIDI проверяет ноты, а не физическую аппликатуру.",13,muted),6)
                }else{
                    for(b in GuidedHarmony.score(s,index,f))add(item,ScoreView(this,listOf(b),showMeter=false),8,165)
                }''')

# Independent musical expectations: verify the actual example groups against
# known interval formulas, engine-generated scales/chords and written finger cues.
test=root/"tests/CoreTest.kt"
s=test.read_text(encoding="utf-8")
marker="    auditPracticeAlignment { condition,message -> ok(condition,message) }"
assert s.count(marker)==1
s=s.replace(marker,marker+"\n    auditHarmonyPractice { condition,message -> ok(condition,message) }")
s+='''
private fun auditHarmonyPractice(ok:(Boolean,String)->Unit){
    fun groups(skill:Skill,index:Int)=GuidedHarmony.figures(skill,index).single().midi
    fun seq(skill:Skill,index:Int)=groups(skill,index).flatten()
    fun intervals(notes:List<Int>)=notes.zipWithNext{a,b->b-a}
    fun offsets(notes:List<Int>)=notes.map{it-notes.first()}
    for((i,root) in listOf(0 to 60,2 to 67,3 to 65)){
        val notes=seq(Skill.MAJOR,i)
        ok(notes==Harmony.scale(root),"major teaching example matches production scale "+root)
        ok(intervals(notes)==listOf(2,2,1,2,2,2,1),"major step formula "+root)
    }
    for((i,root) in listOf(0 to 57,1 to 60)){
        val notes=seq(Skill.MINOR,i)
        ok(notes==Harmony.scale(root,true),"natural minor teaching example matches production scale "+root)
        ok(intervals(notes)==listOf(2,1,2,2,1,2,2),"natural minor step formula "+root)
    }
    ok(intervals(seq(Skill.MINOR,2))==listOf(2,1,2,2,1,3,1),"harmonic minor ascending formula")
    ok(intervals(seq(Skill.MINOR,3))==listOf(2,1,2,2,2,2,1),"melodic minor ascending formula")
    val up=(listOf(60,62,64,65,67,69,71,72))
    val right=listOf(1,2,3,1,2,3,4,5)
    val left=listOf(5,4,3,2,1,3,2,1)
    for(i in 0..3){
        val f=GuidedHarmony.figures(Skill.SCALE,i).single()
        val expectedPitches=if(i==2)up.reversed()else up
        for(lh in listOf(false,true)){
            val notes=GuidedHarmony.score(Skill.SCALE,i,f,lh).flatMap{it.notes}
            val fingers=if(lh)left else right
            ok(notes.map{it.pitch?.midi}==expectedPitches,"scale score pitches "+i)
            ok(notes.map{it.finger}==if(i==2)fingers.reversed()else fingers,"scale score finger mapping "+i+" "+lh)
        }
    }
    for((i,root) in listOf(0 to 60,1 to 62,2 to 67,3 to 65)){
        val chord=groups(Skill.MAJOR_CHORD,i).single()
        ok(chord==Harmony.chord(root,Harmony.Chord.MAJOR),"major chord matches engine "+root)
        ok(offsets(chord)==listOf(0,4,7),"major chord formula "+root)
    }
    for((i,root) in listOf(0 to 60,1 to 60,2 to 62,3 to 57)){
        val chord=groups(Skill.MINOR_CHORD,i).last()
        ok(chord==Harmony.chord(root,Harmony.Chord.MINOR),"minor chord matches engine "+root)
        ok(offsets(chord)==listOf(0,3,7),"minor chord formula "+root)
    }
    ok(offsets(groups(Skill.ALTERED_CHORD,0).single())==listOf(0,3,6),"diminished example formula")
    ok(offsets(groups(Skill.ALTERED_CHORD,1).single())==listOf(0,4,8),"augmented example formula")
    ok(groups(Skill.ALTERED_CHORD,2).map(::offsets)==listOf(listOf(0,3,7),listOf(0,3,6),listOf(0,4,7),listOf(0,4,8)),"four contrasted triad types")
    for((skill,i,root) in listOf(Triple(Skill.INVERSION,2,60),Triple(Skill.INVERSION,3,62))){
        val type=if(root==60)Harmony.Chord.MAJOR else Harmony.Chord.MINOR
        val inversions=groups(skill,i)
        ok(inversions==(0..2).map{Harmony.chord(root,type,it)},"three inversions match engine "+root)
        ok(inversions.map{g->g.map{it%12}.toSet()}.distinct().size==1,"inversions preserve pitch classes "+root)
    }
    ok(offsets(groups(Skill.SEVENTH,1).first())==listOf(0,4,7,10),"dominant seventh formula")
    ok(groups(Skill.SEVENTH,2).map(::offsets)==listOf(listOf(0,4,7,10),listOf(0,4,7,11)),"dominant versus major seventh")
    ok(offsets(groups(Skill.SEVENTH,3).last())==listOf(0,3,7,10),"minor seventh formula")
    for((i,root,type) in listOf(Triple(1,60,Harmony.Chord.MAJOR),Triple(3,57,Harmony.Chord.MINOR))){
        val chord=Harmony.chord(root,type)
        val expected=chord+listOf(root+12)+chord.reversed()
        ok(seq(Skill.ARPEGGIO,i)==expected,"arpeggio up/down no repeated turning note "+root)
    }
    for((i,root) in listOf(0 to 60,1 to 67,3 to 60)){
        ok(groups(Skill.PROGRESSION,i)==listOf(root,root+5,root+7,root).map{Harmony.chord(it,Harmony.Chord.MAJOR)},"I-IV-V-I examples "+i)
    }
}
'''
test.write_text(s,encoding="utf-8")
gradle=root/"app/build.gradle.kts"
patch(gradle,'versionName = "3.8.33-practice-alignment"','versionName = "3.8.34-harmony-practice"')
patch(gradle,"versionCode = 59","versionCode = 60")
print("3.8.34: note-aligned C-major fingering and independent harmonic example audits.")
