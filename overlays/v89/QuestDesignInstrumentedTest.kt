package ru.keyquest.app

import androidx.test.ext.junit.runners.AndroidJUnit4
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith

@RunWith(AndroidJUnit4::class)
class QuestDesignInstrumentedTest {
    @Test fun statesFollowRealEvidenceAndKeepThreeStarsMeaning(){
        val s=QuestDesign.LessonState.values()
        assertEquals(s[0],QuestDesign.lessonState(false,false,false,0))
        assertEquals(s[1],QuestDesign.lessonState(true,false,false,0))
        assertEquals(s[2],QuestDesign.lessonState(true,false,true,0))
        assertEquals(s[2],QuestDesign.lessonState(true,false,false,2))
        assertEquals(s[3],QuestDesign.lessonState(true,true,false,2))
        assertEquals(s[4],QuestDesign.lessonState(true,true,false,3))
        assertEquals(s[0],QuestDesign.lessonState(false,false,true,0))
    }
    @Test fun sceneCoordinatesScaleTogetherAndAscend(){
        val a=AcademySceneLayout.anchors
        assertEquals((1..10).toList(),a.map{it.lesson})
        assertTrue(a.zipWithNext().all{(first,next)->first.door.y>next.door.y})
        assertTrue(a.all{it.door.x in 0f..1f&&it.door.y in 0f..1f&&it.plaque.x in 0f..1f&&it.plaque.y==it.door.y})
        assertTrue(a.zipWithNext().all{(first,next)->first.door.x!=next.door.x})
        for(anchor in a){
            val small=AcademySceneLayout.scaled(anchor.door,360f)
            val large=AcademySceneLayout.scaled(anchor.door,720f)
            assertEquals(small.x*2,large.x,0.01f)
            assertEquals(small.y*2,large.y,0.01f)
        }
    }
}
