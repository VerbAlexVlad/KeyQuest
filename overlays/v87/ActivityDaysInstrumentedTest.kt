package ru.keyquest.app

import android.content.Context
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith
import ru.keyquest.core.Input
import ru.keyquest.core.Practice
import java.util.TimeZone

@RunWith(AndroidJUnit4::class)
class ActivityDaysInstrumentedTest {
    @Test fun periodsAndStreaksRespectCalendarBoundaries(){
        val k=listOf(1,0,0,0)
        val days=listOf(90,94,95,98,99,100,102).map{ActivityDays.Day(it,k)}
        assertEquals(5,ActivityDays.period(days,100,7).total)
        assertEquals(6,ActivityDays.period(days,100,30).activeDays)
        assertEquals(3,ActivityDays.streak(days,100))
        assertEquals(3,ActivityDays.streak(days,101))
        assertEquals(1,ActivityDays.streak(days,102))
        assertEquals(0,ActivityDays.streak(days,104))
        assertEquals(3,ActivityDays.bestStreak(days,100))
        assertEquals(0,ActivityDays.streak(emptyList(),100))
        assertEquals(1,ActivityDays.localDay(23*3600000L,TimeZone.getTimeZone("GMT+02:00")))
        assertEquals(0,ActivityDays.localDay(23*3600000L,TimeZone.getTimeZone("GMT-02:00")))
    }
    @Test fun savedHistoryCountsOnceAndStorageIsBounded(){
        val context=InstrumentationRegistry.getInstrumentation().targetContext
        val prefs=context.getSharedPreferences("activity_days_test",Context.MODE_PRIVATE)
        prefs.edit().clear().commit()
        val stats=ActivityDays(prefs)
        val h=TimingHistory(prefs)
        val p=PracticeHistory(prefs)
        val key=TimingHistory.Series(TimingHistory.Family.RHYTHM,"Тест",Practice.PULSE,Input.MIDI,60,TimingHistory.Mode.GUIDED)
        val a=TimingHistory.Attempt(80,90,75,80,75)
        assertNotNull(h.record(key,a))
        assertNotNull(h.record(key,a))
        assertNotNull(p.record(Practice.DYN,PracticeHistory.Attempt(80,90,75,80,75,100)))
        val today=ActivityDays.localDay()
        assertEquals(listOf(2,0,0,1),ActivityDays.period(stats.all(),today,1).totals)
        h.all();p.all();stats.all()
        assertEquals(3,ActivityDays.period(stats.all(),today,1).total)
        repeat(370){i->
            val editor=prefs.edit()
            stats.stage(editor,ActivityDays.Kind.READING,10000+i)
            assertTrue(editor.commit())
        }
        assertEquals(ActivityDays.LIMIT,stats.all().size)
        assertTrue(runCatching{ActivityDays.validate("[[100,0,0,0,0]]")}.isFailure)
        assertTrue(runCatching{ActivityDays.validate("[[100,1,0,0,0],[100,1,0,0,0]]")}.isFailure)
        assertTrue(runCatching{ActivityDays.validate("[[100,1.5,0,0,0]]")}.isFailure)
        prefs.edit().clear().commit()
    }
}
