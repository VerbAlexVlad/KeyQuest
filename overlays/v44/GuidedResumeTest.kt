package ru.keyquest.app

import android.content.Context
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith
import ru.keyquest.core.GuidedCourse
import ru.keyquest.core.Skill

@RunWith(AndroidJUnit4::class)
class GuidedResumeTest {
    @Test fun allLessonsPreserveActiveFirstStepAndSummaryAcrossInstances(){
        val context=InstrumentationRegistry.getInstrumentation().targetContext
        val prefs=context.getSharedPreferences("guided_resume_test_v44",Context.MODE_PRIVATE)
        prefs.edit().clear().commit()
        try {
            for((skill,steps) in GuidedCourse.lessons){
                val store=GuidedResume(prefs)
                assertFalse(store.active(skill))
                store.save(skill,0)
                assertTrue(GuidedResume(prefs).active(skill))
                assertEquals(0,GuidedResume(prefs).cursor(skill))
                store.save(skill,2)
                assertEquals(2,GuidedResume(prefs).cursor(skill))
                store.save(skill,steps.size)
                assertTrue(GuidedResume(prefs).active(skill))
                assertEquals(steps.size,GuidedResume(prefs).cursor(skill))
                store.finish(skill)
                assertFalse(GuidedResume(prefs).active(skill))
                assertEquals(0,GuidedResume(prefs).cursor(skill))
            }
        }finally{prefs.edit().clear().commit()}
    }
    @Test fun legacyCursorAndIndependentLessons(){
        val context=InstrumentationRegistry.getInstrumentation().targetContext
        val prefs=context.getSharedPreferences("guided_resume_migration_test_v44",Context.MODE_PRIVATE)
        prefs.edit().clear().commit()
        try{
            prefs.edit().putInt(Skill.SETUP.name,2).commit()
            val store=GuidedResume(prefs)
            assertTrue(store.active(Skill.SETUP))
            assertEquals(2,store.cursor(Skill.SETUP))
            assertFalse(store.active(Skill.POSTURE))
            store.save(Skill.POSTURE,-5)
            assertEquals(0,store.cursor(Skill.POSTURE))
            store.save(Skill.POSTURE,99)
            assertEquals(GuidedCourse.lessons.getValue(Skill.POSTURE).size,store.cursor(Skill.POSTURE))
            store.finish(Skill.POSTURE)
            assertTrue(store.active(Skill.SETUP))
            assertEquals(2,store.cursor(Skill.SETUP))
        }finally{prefs.edit().clear().commit()}
    }
}
