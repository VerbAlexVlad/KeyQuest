package ru.keyquest.app

import androidx.test.ext.junit.runners.AndroidJUnit4
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith

@RunWith(AndroidJUnit4::class)
class PracticeCoachInstrumentedTest {
    @Test fun plansUseLowestRealMetricsAndNeverInventMissingOnes(){
        val plan=PracticeCoach.plan(PracticeReport.expression(100,65,40,84,85))
        assertEquals(listOf("Удержание клавиш","Ритм"),plan.map{it.metric})
        assertEquals(listOf(40,65),plan.map{it.score})
        assertTrue(plan.all{it.instruction.isNotBlank()})
        assertTrue(PracticeCoach.plan(PracticeReport.expression(85,85,85,85,85)).isEmpty())
        assertTrue(PracticeCoach.plan(emptyList()).isEmpty())
        val only=PracticeCoach.plan(listOf(PracticeReport.Metric("Ритм",84,"")))
        assertEquals(listOf("Ритм"),only.map{it.metric})
    }

    @Test fun recurringUsesLastThreeAndCurrentWeakness(){
        val a=PracticeHistory.Attempt(70,80,70,100,100,100)
        val b=a.copy(pitch=100,rhythm=75)
        val c=a.copy(pitch=65,rhythm=80)
        assertNull(PracticeCoach.recurring(listOf(a,b)))
        val weak=PracticeCoach.recurring(listOf(a,b,c))!!
        assertEquals("Ритм",weak.metric)
        assertEquals(3,weak.weakAttempts)
        assertEquals(3,weak.examined)
        assertEquals("Точность нот",PracticeCoach.recurring(listOf(a,b,c.copy(rhythm=85)))!!.metric)
        val fixed=c.copy(pitch=85,rhythm=85)
        assertNull(PracticeCoach.recurring(listOf(a,b,fixed)))
        assertNull(PracticeCoach.recurring(listOf(a,b,fixed,fixed,fixed.copy(rhythm=70))))
    }
}
