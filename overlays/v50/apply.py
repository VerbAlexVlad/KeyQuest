from pathlib import Path
root=Path("KeyQuest-v2.0")
core=root/"core/src/main/kotlin/ru/keyquest/core"
app=root/"app/src/main/java/ru/keyquest/app"

def patch(path,old,new,count=1):
    s=path.read_text(encoding="utf-8")
    assert s.count(old)==count,(str(path),old[:150],s.count(old))
    path.write_text(s.replace(old,new),encoding="utf-8")

# A single-note trainer must not count duplicate attacks while the physical
# pitch is still held (including a duplicate from a layered MIDI channel).
# Chord, timed capture and studio engines still see the raw events.
patch(core/"Midi.kt","/** MIDI 1.0 byte-stream parser.",'''/** True for a new physical pitch, not a repeated NoteOn or layered echo. */
fun freshMidiPress(held:Set<Pair<Int,Int>>, event:MidiEvent):Boolean =
    event is MidiEvent.NoteOn && event.velocity>0 && held.none{it.second==event.note}

/** MIDI 1.0 byte-stream parser.''')
patch(app/"MainActivity.kt",
      "        val s=when(e){\n            is MidiEvent.NoteOn->{held.add(e.channel to e.note);",
      "        val fresh=freshMidiPress(held,e)\n        val s=when(e){\n            is MidiEvent.NoteOn->{held.add(e.channel to e.note);")
patch(app/"MainActivity.kt",
      "if(e is MidiEvent.NoteOn){if(stepSource==Input.MIDI)",
      "if(fresh && e is MidiEvent.NoteOn){if(stepSource==Input.MIDI)")
patch(app/"MainActivity.kt",
      'if(screen=="quiz" && e is MidiEvent.NoteOn && quiz?.input==Input.MIDI)',
      'if(fresh && screen=="quiz" && e is MidiEvent.NoteOn && quiz?.input==Input.MIDI)')

# CC120/123 are channel-specific. Aborted holds are never proof of a
# correctly released chord, but an unrelated channel must not kill it.
patch(core/"Harmony.kt",
      "is MidiEvent.Control->if(event.number in listOf(120,123)&&down.isNotEmpty()){down.clear();seen.clear();matched=false;invalid=false;results.add(false)}",
      '''is MidiEvent.Control->if(event.number in listOf(120,123)&&down.removeAll{it.first==event.channel}){
                invalid=true
                if(down.isEmpty()){seen.clear();matched=false;invalid=false;results.add(false)}
            }''')

# The production receiver now exposes a stream reset callback. Closing the
# current connection prevents missing note-offs from certifying exercises.
patch(app/"MidiStreamReceiver.kt",
      "class MidiStreamReceiver(emit: (MidiEvent)->Unit): MidiReceiver()",
      "class MidiStreamReceiver(private val flushed:()->Unit={}, emit: (MidiEvent)->Unit): MidiReceiver()")
patch(app/"MidiStreamReceiver.kt",
      "override fun onFlush() { parser.reset() }",
      "override fun onFlush() { parser.reset(); flushed() }")
patch(app/"MidiLink.kt",
      "output.connect(MidiStreamReceiver { message ->",
      '''output.connect(MidiStreamReceiver({
                            handler.post { if(token==generation) disconnect("Поток MIDI сброшен. Подключи инструмент заново.") }
                        }) { message ->''')
patch(app/"MainActivity.kt",
      "midi.stop(); held.clear();pedalHeld.clear(); diagnosticSession.reset()",
      "midi.stop(); held.clear();pedalHeld.clear(); keyboard?.pressed=emptySet(); diagnosticSession.reset()")

# Reproduce the duplicate and channel-reset scenarios. Packet boundary tests
# already exist in v49.
patch(root/"tests/CoreTest.kt",
      '\n    val q=Quiz(Kind.KEY,Input.MIDI,listOf(Question(60),Question(62)))',
      '''
    val presses=mutableSetOf<Pair<Int,Int>>()
    fun press(e:MidiEvent):Boolean{
        val fresh=freshMidiPress(presses,e)
        when(e){
            is MidiEvent.NoteOn->presses.add(e.channel to e.note)
            is MidiEvent.NoteOff->presses.remove(e.channel to e.note)
            is MidiEvent.Control->if(e.number in listOf(120,123))presses.removeAll{it.first==e.channel} else Unit
        }
        return fresh
    }
    ok(press(MidiEvent.NoteOn(60,80,0,1)),"new MIDI pitch")
    ok(!press(MidiEvent.NoteOn(60,90,0,2))&&!press(MidiEvent.NoteOn(60,90,1,3)),"duplicate and layered NoteOn do not advance single-note task")
    press(MidiEvent.NoteOff(60,0,0,4))
    ok(!freshMidiPress(presses,MidiEvent.NoteOn(60,90,0,5)),"pitch still held on second channel")
    press(MidiEvent.NoteOff(60,0,1,6))
    ok(press(MidiEvent.NoteOn(60,90,0,7)),"legitimate repeated pitch after release")
    press(MidiEvent.Control(64,127,0,8));press(MidiEvent.NoteOff(60,0,0,9))
    ok(press(MidiEvent.NoteOn(60,90,0,10)),"sustain does not block physical repetition")
    press(MidiEvent.Control(123,0,0,11))
    ok(press(MidiEvent.NoteOn(60,90,0,12)),"channel reset clears physical hold")
    val q=Quiz(Kind.KEY,Input.MIDI,listOf(Question(60),Question(62)))''')
patch(root/"tests/CoreTest.kt",
      '    ok(!attempt(chordTask,listOf(on(60),on(64),on(67),MidiEvent.Control(123,0,0,3))).correct,"all-notes-off cannot certify chord")',
      '''    ok(!attempt(chordTask,listOf(on(60),on(64),on(67),MidiEvent.Control(123,0,0,3))).correct,"all-notes-off cannot certify chord")
    ok(attempt(chordTask,listOf(on(60),on(64),on(67),MidiEvent.Control(123,0,1,3),off(60),off(64),off(67))).correct,"unrelated channel reset does not interrupt chord")
    val mixed=attempt(chordTask,listOf(on(60),on(64),MidiEvent.NoteOn(67,80,1,1),MidiEvent.Control(120,0,1,2)))
    ok(!mixed.finished,"channel reset does not release other channels")
    mixed.event(off(60));mixed.event(off(64))
    ok(mixed.finished&&!mixed.correct,"partial channel reset cannot certify chord")
    ok(attempt(chordTask,listOf(on(60),on(64),on(67),MidiEvent.Control(64,127,0,2),off(60),off(64),off(67))).correct,"sustain does not substitute physical key release")''')
# Verify flush callback and parser reset using the production Android receiver.
test=root/"app/src/androidTest/java/ru/keyquest/app/MidiStreamInstrumentedTest.kt"
patch(test,
      "    @Test fun receiverOffsetsTimestampsAndFlush() {\n        val events=mutableListOf<MidiEvent>()\n        val receiver=MidiStreamReceiver{events.add(it)}",
      "    @Test fun receiverOffsetsTimestampsAndFlush() {\n        val events=mutableListOf<MidiEvent>()\n        var flushes=0\n        val receiver=MidiStreamReceiver({flushes++}){events.add(it)}")
patch(test,"        receiver.flush()","        receiver.flush()\n        assertEquals(1,flushes)")
gradle=root/"app/build.gradle.kts"
patch(gradle,'versionName = "3.8.23-midi-audit"','versionName = "3.8.24-midi-safety"')
patch(gradle,"versionCode = 49","versionCode = 50")
print("3.8.24: MIDI single-note gating, channel-scoped chord reset, stream flush invalidation and core regression checks.")
