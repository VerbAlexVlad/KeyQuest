package ru.keyquest.app

import android.graphics.Canvas
import android.graphics.Paint
import android.graphics.Rect
import android.view.View
import kotlin.math.PI
import kotlin.math.cos
import kotlin.math.sin

/** A session-only comparison of authoritative visual snapshots; never writes progress. */
internal class AcademyRevealTracker {
    data class Lesson(val state:QuestDesign.LessonState,val stars:Int){
        init{require(stars in 0..3)}
    }
    data class Snapshot(val lessons:Map<Int,Lesson>,val guardians:Map<Int,GuardianState>)
    enum class Kind { UNLOCK, OPEN, STARS, VICTORY }
    data class Event(val tag:String,val kind:Kind,val previous:Lesson?=null)
    private var before:Snapshot?=null
    fun reset(){before=null}
    fun observe(snapshot:Snapshot):List<Event>{
        val current=Snapshot(snapshot.lessons.toMap(),snapshot.guardians.toMap())
        val old=before
        before=current
        if(old==null)return emptyList()
        val events=mutableListOf<Event>()
        for((id,now) in current.lessons.toSortedMap()){
            val prior=old.lessons[id]?:continue
            val tag="world-route-node-"+id
            val kind=when{
                now.state==QuestDesign.LessonState.LOCKED->null
                prior.state==QuestDesign.LessonState.LOCKED->Kind.UNLOCK
                now.stars>prior.stars->Kind.STARS
                prior.state==QuestDesign.LessonState.AVAILABLE&&now.state.ordinal>prior.state.ordinal->Kind.OPEN
                else->null
            }
            if(kind!=null)events.add(Event(tag,kind,prior))
        }
        for((id,now) in current.guardians.toSortedMap()){
            val prior=old.guardians[id]?:continue
            val kind=when{
                now==GuardianState.WON&&prior!=GuardianState.WON->Kind.VICTORY
                now==GuardianState.AVAILABLE&&prior==GuardianState.LOCKED->Kind.UNLOCK
                else->null
            }
            if(kind!=null)events.add(Event("academy-guardian-node-"+id,kind))
        }
        return events
    }
    companion object{
        const val DURATION=1050L
        fun fraction(elapsed:Long)=(elapsed.toFloat()/DURATION).coerceIn(0f,1f)
        fun priority(events:List<Event>):Event?=events.maxByOrNull{
            when(it.kind){
                Kind.VICTORY->4
                Kind.STARS->3
                Kind.OPEN->2
                Kind.UNLOCK->1
            }
        }
    }
}

/** Finite effect, painted over the scene without changing hit areas or text layout. */
internal class AcademyRevealEffect{
    private val paint=Paint(Paint.ANTI_ALIAS_FLAG)
    private val visible=Rect()
    fun draw(scene:AcademySceneView,canvas:Canvas,event:AcademyRevealTracker.Event,fraction:Float){
        if(fraction>=1f||!scene.getLocalVisibleRect(visible))return
        val node=scene.findViewWithTag<View>(event.tag)?:return
        if(node.width<=0||node.height<=0)return
        val x=(node.left+node.right)/2f
        val y=(node.top+node.bottom)/2f
        val radius=maxOf(node.width*.48f,node.height*.55f)
        if(x+radius*1.6f<visible.left||x-radius*1.6f>visible.right||
            y+radius*1.6f<visible.top||y-radius*1.6f>visible.bottom)return
        val fade=1f-fraction
        val density=scene.resources.displayMetrics.density
        paint.color=if(event.kind==AcademyRevealTracker.Kind.VICTORY)QuestDesign.play else QuestDesign.activeGold
        paint.style=Paint.Style.STROKE
        paint.strokeWidth=2f*density
        paint.alpha=(185*fade).toInt()
        canvas.drawOval(x-radius*(.65f+.65f*fraction),y-node.height*(.5f+.45f*fraction),
            x+radius*(.65f+.65f*fraction),y+node.height*(.5f+.45f*fraction),paint)
        paint.style=Paint.Style.FILL
        val count=if(event.kind==AcademyRevealTracker.Kind.VICTORY)12 else 8
        for(i in 0 until count){
            val angle=2*PI*i/count
            val distance=radius*(.55f+fraction*.95f)
            val px=x+cos(angle).toFloat()*distance
            val py=y+sin(angle).toFloat()*distance*.62f
            if(!visible.contains(px.toInt(),py.toInt()))continue
            paint.alpha=(220*fade).toInt()
            canvas.drawCircle(px,py,(2.3f*fade+.5f)*density,paint)
        }
        paint.alpha=255
    }
}
