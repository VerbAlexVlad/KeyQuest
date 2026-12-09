package ru.keyquest.app

import ru.keyquest.core.*
import androidx.test.ext.junit.runners.AndroidJUnit4
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith

@RunWith(AndroidJUnit4::class)
class ReviewRouteInstrumentedTest {
    @Test fun onlyKnownErrorsInOpenLessonsAreGroupedAndRanked(){
        val s=Skill.SETUP
        val steps=GuidedCourse.lessons.getValue(s)
        val locked=Game.worlds.last().skills.last()
        val lockedStep=GuidedCourse.lessons.getValue(locked).first()
        val legacy=Academy.bank(s).first()
        val state=AcademyState(mastery=mapOf(
            s to Mastery(errors=mapOf(steps[0].practice.id to 2,steps[0].check.id to 3,
                steps[1].check.id to 1,legacy.id to 2,"unknown_id" to 999)),
            locked to Mastery(errors=mapOf(lockedStep.check.id to 100))
        ))
        assertTrue(Academy.open(state,s))
        val route=ReviewRoute.theory(state)
        assertTrue(route.all{Academy.open(state,it.skill)})
        val first=route.first{it.skill==s}
        assertEquals(0,first.step!!)
        assertEquals(5L,first.count)
        assertEquals(1,route.count{it.skill==s&&it.step==0})
        assertTrue(route.any{it.skill==s&&it.step==1&&it.count==1L})
        assertTrue(route.any{it.skill==s&&it.question?.id==legacy.id})
        assertTrue(route.none{it.question?.id=="unknown_id"})
        assertTrue(route.zipWithNext().all{(a,b)->a.count>=b.count})
    }
    @Test fun emptyProfileHasNoInventedTasks(){
        val state=AcademyState()
        assertTrue(ReviewRoute.theory(state).isEmpty())
        assertTrue(ReviewRoute.practical(state){emptyList()}.isEmpty())
    }
}
