package ru.keyquest.app

import android.content.Context
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith
import ru.keyquest.core.Input
import ru.keyquest.core.Practice

@RunWith(AndroidJUnit4::class)
class TimingHistoryInstrumentedTest {
    @Test fun historySeparatesConditionsAndBoundsEntries(){
        val context=InstrumentationRegistry.getInstrumentation().targetContext
        val prefs=context.getSharedPreferences("timing_history_test",Context.MODE_PRIVATE)
        prefs.edit().clear().commit()
        val h=TimingHistory(prefs)
        val a=TimingHistory.Attempt(80,90,75,80,75)
        val k=TimingHistory.Series(TimingHistory.Family.RHYTHM,"Тест",Practice.PULSE,Input.MIDI,60,TimingHistory.Mode.GUIDED)
        val variants=listOf(k.copy(bpm=80),k.copy(source=Input.TOUCH),k.copy(mode=TimingHistory.Mode.QUIET),k.copy(exercise="Другой"))
        assertNull(h.record(k,a)!!.previous)
        variants.forEach{assertNull(h.record(it,a)!!.previous)}
        assertEquals(a,h.record(k,a.copy(total=81))!!.previous)
        repeat(25){h.record(k,a.copy(total=it))!!}
        assertEquals(20,h.attempts(k).size)
        assertEquals(5,h.attempts(k).first().total)
        assertEquals(24,TimingHistory(prefs).attempts(k).last().total)
        assertEquals(1,h.attempts(variants.first()).size)
        repeat(81){h.record(k.copy(exercise="Номер "+it),a)!!}
        assertEquals(80,h.latest().size)
        assertTrue(h.attempts(k).isEmpty())
        TimingHistory.validate(prefs.getString(TimingHistory.KEY,"[]")!!)
        assertTrue(runCatching{TimingHistory.validate("[{}]")}.isFailure)
        prefs.edit().clear().commit()
    }
}
