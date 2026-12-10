from pathlib import Path
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
def patch(p,old,new):
    s=p.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(p),old,s.count(old))
    p.write_text(s.replace(old,new),encoding="utf-8")
p=app/"MainActivity.kt"
patch(p,"        Skill.FINGERS->when(index){",'''        Skill.STAFF_LINES->listOf(listOf(64),listOf(64,65,67),listOf(64),listOf(64,67,71,74,77)).getOrNull(index)
        Skill.STAFF->listOf(listOf(67),listOf(64,65,67),listOf(60,62,64),listOf(60,62,64,65,67)).getOrNull(index)
        Skill.STAFF_SPACES->listOf(listOf(65),listOf(69),listOf(72,76),listOf(65,69,72,76)).getOrNull(index)
        Skill.LEDGER->listOf(listOf(60,64),listOf(60),listOf(60,62,64),listOf(77,79,81)).getOrNull(index)
        Skill.BASS->listOf(listOf(53),listOf(43),listOf(48,50,52,53),listOf(48,50,52,53,55)).getOrNull(index)
        Skill.BASS_LINES->listOf(listOf(43,47),listOf(50),listOf(53),listOf(43,47,50,53,57)).getOrNull(index)
        Skill.BASS_SPACES->listOf(listOf(45),listOf(48),listOf(52),listOf(45,48,52,55,60)).getOrNull(index)
        Skill.READ_INTERVAL->listOf(listOf(60,62,64,64,62,60),listOf(60,62),listOf(60,64,67),listOf(60,64,62,65)).getOrNull(index)
        Skill.FINGERS->when(index){''')
patch(p,'        add(c,keyboard,8,112)\n        val names=', '''        val reading=s in setOf(Skill.STAFF_LINES,Skill.STAFF,Skill.STAFF_SPACES,Skill.LEDGER,Skill.BASS,Skill.BASS_LINES,Skill.BASS_SPACES,Skill.READ_INTERVAL)
        val bassReading=s in setOf(Skill.BASS,Skill.BASS_LINES,Skill.BASS_SPACES)
        val scoreSlot=col()
        if(reading)add(c,scoreSlot,8)
        add(c,keyboard,8,112)
        val names=''')
patch(p,'            keyboard.pressed=if(round==0)setOf(note)else emptySet()', '''            keyboard.pressed=if(round==0)setOf(note)else emptySet()
            if(reading){
                scoreSlot.removeAllViews()
                val pitch=letters[note%12]+(note/12-1)
                val bar=ru.keyquest.core.ScoreBar(ru.keyquest.core.Meter(1,4),
                    if(bassReading)ru.keyquest.core.ScoreClef.BASS else ru.keyquest.core.ScoreClef.TREBLE,
                    notes=listOf(ru.keyquest.core.ScoreNote(ru.keyquest.core.ScoreLength.QUARTER,ru.keyquest.core.WrittenPitch.parse(pitch))))
                add(scoreSlot,ScoreView(this,listOf(bar),showMeter=false),0,158)
            }''')
patch(p,'            target.text=(if(round==0)', '''            if(reading&&round==1){
                keyboard.visibility=View.GONE
                target.text="Прочитай ноту · "+(position+1)+"/"+sequence.size
                return
            }
            keyboard.visibility=View.VISIBLE
            target.text=(if(round==0)''')
patch(p,'if(s==Skill.FINGERS)notes else notes.shuffled()', '''if(s==Skill.FINGERS)notes else if(reading)List(maxOf(6,notes.size)){notes.random()} else notes.shuffled()''')
patch(p,'minOf(48,notes.minOrNull()!!),maxOf(72,notes.maxOrNull()!!)','minOf(48,notes.minOrNull()!!),maxOf(72,notes.maxOrNull()!!)')
# Remove the no-credit wording only when the step really requires a MIDI drill.
patch(p,'add(action,text("Практикуй на инструменте. Этот шаг не выдаёт MIDI-зачёт.",12,muted))','add(action,text(if(guidedKeyboardNotes(s,index)!=null)"Для перехода выполни упражнение на MIDI. Итоговый зачёт урока остаётся отдельным." else "Практикуй на инструменте. Этот шаг не выдаёт MIDI-зачёт.",12,muted))')
patch(root/"app/build.gradle.kts",'versionName = "3.8.115-guided-midi"','versionName = "3.8.116-reading-midi"')
patch(root/"app/build.gradle.kts","versionCode = 141","versionCode = 142")
print("3.8.116: 32 guided notation drills with unlabelled staff-based MIDI response.")
