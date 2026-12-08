from pathlib import Path
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
tests=root/"app/src/androidTest/java/ru/keyquest/app"

def patch(path,old,new):
    s=path.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(path),old[:150],s.count(old))
    path.write_text(s.replace(old,new),encoding="utf-8")

# Use exactly the same Android MIDI receiver in production and instrumentation.
# Preserve the existing connection generation and main-thread event delivery.
patch(app/"MidiLink.kt",'''                        val parser=MidiParser { message -> handler.post { if(token==generation) event(message) } }
                        output.connect(object: MidiReceiver() {
                            override fun onSend(msg: ByteArray, offset: Int, count: Int, timestamp: Long) {
                                parser.feed(msg,offset,count,if(timestamp>0) timestamp else System.nanoTime())
                            }
                            override fun onFlush() { parser.reset() }
                        })''','''                        output.connect(MidiStreamReceiver { message ->
                            handler.post { if(token==generation) event(message) }
                        })''')
(app/"MidiStreamReceiver.kt").write_text('''package ru.keyquest.app

import android.media.midi.MidiReceiver
import ru.keyquest.core.MidiEvent
import ru.keyquest.core.MidiParser

/** Byte-stream adapter shared by the physical MIDI connection and tests. */
class MidiStreamReceiver(emit: (MidiEvent)->Unit): MidiReceiver() {
    private val parser=MidiParser(emit)
    override fun onSend(msg: ByteArray, offset: Int, count: Int, timestamp: Long) {
        parser.feed(msg,offset,count,if(timestamp>0) timestamp else System.nanoTime())
    }
    override fun onFlush() { parser.reset() }
}
''',encoding="utf-8")

(tests/"MidiStreamInstrumentedTest.kt").write_text('''package ru.keyquest.app

import org.junit.Test
import org.junit.Assert.*
import ru.keyquest.core.*

class MidiStreamInstrumentedTest {
    private fun bytes(vararg values:Int)=ByteArray(values.size){values[it].toByte()}

    @Test fun receiverOffsetsTimestampsAndFlush() {
        val events=mutableListOf<MidiEvent>()
        val receiver=MidiStreamReceiver{events.add(it)}
        receiver.send(bytes(99,0x92,60,99),1,2,100L)
        assertTrue(events.isEmpty())
        receiver.send(bytes(99,0xF8,100,99),1,2,200L)
        assertEquals(listOf(MidiEvent.NoteOn(60,100,2,200L)),events)
        receiver.send(bytes(61),0,1,300L)
        receiver.flush()
        receiver.send(bytes(80,62,90),0,3,400L)
        assertEquals(1,events.size)
        receiver.send(bytes(0x92,62,90,62,0),0,5,500L)
        assertEquals(MidiEvent.NoteOn(62,90,2,500L),events[1])
        assertEquals(MidiEvent.NoteOff(62,0,2,500L),events[2])
        receiver.send(bytes(0xB2,64,127),0,3,0L)
        val pedal=events.last() as MidiEvent.Control
        assertEquals(64,pedal.number)
        assertEquals(127,pedal.value)
        assertTrue(pedal.timeNs>0L)
    }

    @Test fun simulatedWK240AllKeysAndPedal() {
        val diagnostic=CasioDiagnostics()
        val receiver=MidiStreamReceiver{diagnostic.event(it)}
        fun send(vararg values:Int) {
            val b=bytes(*values)
            receiver.send(b,0,b.size,1000L)
        }
        assertEquals(76,Notes.HIGH-Notes.LOW+1)
        for(n in Notes.LOW..Notes.HIGH) {
            send(0x90,n,30,n,0)
            send(0x90,n,110)
            send(0x80,n,20)
        }
        send(0xB0,64,127)
        assertTrue(diagnostic.report().pedalHeld)
        send(64,0)
        val report=diagnostic.report()
        assertTrue(report.fullKeyboard)
        assertTrue(report.rangeOk)
        assertEquals(76,report.paired)
        assertEquals(80,report.velocitySpread)
        assertEquals(setOf(0),report.channels)
        assertTrue(report.pedalCycle)
        assertFalse(report.pedalHeld)
        assertEquals(0,report.held)
        send(0x90,60,100)
        send(0x91,60,100)
        send(0xB0,123,0)
        assertEquals(1,diagnostic.report().held)
        send(0x81,60,0)
        assertEquals(0,diagnostic.report().held)
    }
}
''',encoding="utf-8")

patch(root/"tests/CoreTest.kt",'fun main(){','''fun main(){
    // Every two-part split and byte-at-a-time stream must produce identical events.
    run {
        val packet=intArrayOf(0x90,60,100,0xF8,62,90,62,0,
            0xC0,10,11,0xD0,40,41,0xF1,7,60,100,
            0xF0,1,2,0xFA,3,0xF7,60,100,
            0x91,64,80,0x81,64,23,0xB1,64,127,64,0,
            0xF2,1,2,65,90,0x90,65,70,0xFF,65,0)
            .map{it.toByte()}.toByteArray()
        val expected=listOf(
            MidiEvent.NoteOn(60,100,0,123L),
            MidiEvent.NoteOn(62,90,0,123L),
            MidiEvent.NoteOff(62,0,0,123L),
            MidiEvent.NoteOn(64,80,1,123L),
            MidiEvent.NoteOff(64,23,1,123L),
            MidiEvent.Control(64,127,1,123L),
            MidiEvent.Control(64,0,1,123L),
            MidiEvent.NoteOn(65,70,0,123L),
            MidiEvent.NoteOff(65,0,0,123L))
        for(split in 0..packet.size) {
            val actual=mutableListOf<MidiEvent>()
            val p=MidiParser{actual.add(it)}
            p.feed(packet,0,split,123L)
            p.feed(packet,split,packet.size-split,123L)
            check(actual==expected){"MIDI packet split $split: $actual"}
        }
        val events=mutableListOf<MidiEvent>()
        val p=MidiParser{events.add(it)}
        for(i in packet.indices)p.feed(packet,i,1,123L)
        check(events==expected)
        p.feed(byteArrayOf(0x90.toByte(),60))
        p.reset()
        p.feed(byteArrayOf(100,62,90))
        check(events==expected){"Reset leaked running status"}
        check(runCatching{p.feed(packet,-1,1)}.isFailure)
        check(runCatching{p.feed(packet,0,packet.size+1)}.isFailure)
        // Actual parsed note-on events drive the same quiz scoring API.
        val q=Quiz(Kind.KEY,Input.MIDI,listOf(Question(60),Question(62)))
        val answers=mutableListOf<Boolean?>()
        val input=MidiParser{e->
            if(e is MidiEvent.NoteOn) {
                val answer=q.answer(e.note,10,Input.MIDI)
                answers.add(answer)
                if(answer!=null)q.next()
            }
        }
        input.feed(byteArrayOf(0x90.toByte(),60,90,60,0,62,90,62,0))
        check(answers==listOf(true,true)&&q.finished){"Parsed MIDI quiz input failed"}
    }''')
gradle=root/"app/build.gradle.kts"
patch(gradle,'versionName = "3.8.22-campaign-audit"','versionName = "3.8.23-midi-audit"')
patch(gradle,"versionCode = 48","versionCode = 49")
print("3.8.23: MIDI stream boundary checks and Android production receiver tests.")
