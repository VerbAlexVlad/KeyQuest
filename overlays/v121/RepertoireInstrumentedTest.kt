package ru.keyquest.app

import androidx.test.ext.junit.runners.AndroidJUnit4
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith

@RunWith(AndroidJUnit4::class)
class RepertoireInstrumentedTest{
    private val fixture="""
        <?xml version="1.0" encoding="UTF-8"?>
        <!DOCTYPE score-partwise PUBLIC "-//Recordare//DTD MusicXML 4.0 Partwise//EN" "http://www.musicxml.org/dtds/partwise.dtd">
        <score-partwise version="4.0">
          <part-list><score-part id="P1"><part-name>Piano</part-name></score-part></part-list>
          <part id="P1">
            <measure number="1">
              <attributes><divisions>4</divisions><staves>2</staves><clef number="1"><sign>G</sign><line>2</line></clef><clef number="2"><sign>F</sign><line>4</line></clef></attributes>
              <direction><sound tempo="120"/></direction>
              <note><pitch><step>C</step><octave>4</octave></pitch><duration>4</duration><voice>1</voice><type>quarter</type><staff>1</staff></note>
              <note><chord/><pitch><step>E</step><octave>4</octave></pitch><duration>8</duration><voice>1</voice><type>half</type><staff>1</staff></note>
              <backup><duration>4</duration></backup>
              <note><pitch><step>G</step><octave>3</octave></pitch><duration>8</duration><voice>2</voice><type>half</type><staff>2</staff></note>
            </measure>
            <measure number="2">
              <note><rest/><duration>4</duration><voice>1</voice><type>quarter</type><staff>1</staff></note>
              <note><pitch><step>D</step><octave>4</octave></pitch><duration>4</duration><tie type="start"/><voice>1</voice><type>quarter</type><staff>1</staff></note>
            </measure>
            <measure number="3">
              <note><pitch><step>D</step><octave>4</octave></pitch><duration>4</duration><tie type="stop"/><voice>1</voice><type>quarter</type><staff>1</staff></note>
            </measure>
          </part>
        </score-partwise>
    """.trimIndent()
    @Test fun musicXmlChordRestTieAndTempo(){
        val score=RepertoireXml.parse(fixture.toByteArray(),"fixture","KeyQuest","test")
        assertEquals(listOf(0L,1500L),score.onsets)
        assertEquals(4,score.notes.size)
        val chord=score.prefix(1)
        assertEquals(setOf(60,64,55),chord.map{it.pitch}.toSet())
        assertEquals(500L,chord.first{it.pitch==60}.end)
        assertEquals(1000L,chord.first{it.pitch==64}.end)
        assertEquals(2,chord.first{it.pitch==55}.staff)
        assertEquals(2500L,score.notes.first{it.pitch==62}.end)
    }
    @Test fun unsupportedScoreCannotSilentlyChangeMusic(){
        val repeat=fixture.replace("<measure number=\"1\">","<measure number=\"1\"><barline><repeat direction=\"forward\"/></barline>")
        assertTrue(runCatching{RepertoireXml.parse(repeat.toByteArray(),"fixture","KeyQuest","test")}.isFailure)
        val entity=fixture.replace("<!DOCTYPE","<!ENTITY x SYSTEM \"file:///etc/passwd\"><!DOCTYPE")
        assertTrue(runCatching{RepertoireXml.parse(entity.toByteArray(),"fixture","KeyQuest","test")}.isFailure)
    }
}
