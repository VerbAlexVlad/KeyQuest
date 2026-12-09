package ru.keyquest.app

import android.content.Context
import android.graphics.Canvas
import android.graphics.Paint
import android.os.Handler
import android.os.Looper
import android.os.SystemClock
import android.view.View
import android.widget.LinearLayout
import ru.keyquest.core.RepertoireScore

/** One library session; invalidated on detachment, navigation, filter or search. */
internal class RepertoirePreview(
    context:Context,
    private val sound:(Int)->()->Unit,
    private val changed:(String?,Boolean)->Unit
):LinearLayout(context){
    private val handler=Handler(Looper.getMainLooper())
    private var generation=0L
    var selected:String?=null
        private set
    var playing=false
        private set
    private val active=mutableMapOf<Int,()->Unit>()
    init{orientation=VERTICAL;tag="repertoire-preview-owner"}
    fun stop(){
        generation++
        handler.removeCallbacksAndMessages(null)
        active.values.toList().forEach{runCatching{it()}}
        active.clear();selected=null;playing=false
        changed(null,false)
    }
    fun request(id:String):Long?{
        if(selected==id){stop();return null}
        stop();selected=id;changed(id,false)
        return generation
    }
    fun valid(token:Long)=generation==token&&selected!=null&&isAttachedToWindow&&windowVisibility==VISIBLE
    fun play(token:Long,score:RepertoireScore){
        if(!valid(token))return
        playing=true;changed(selected,true)
        data class Edge(val at:Long,val pitch:Int,val on:Boolean)
        val edges=score.notes.flatMap{listOf(Edge(it.start,it.pitch,true),Edge(it.end,it.pitch,false))}
            .sortedWith(compareBy<Edge>{it.at}.thenBy{it.on})
        if(edges.isEmpty()){stop();return}
        val origin=SystemClock.uptimeMillis()+80-edges.first().at
        var i=0
        fun next(){
            if(!valid(token))return
            if(i==edges.size){stop();return}
            val time=edges[i].at
            handler.postAtTime({
                if(valid(token)){
                    try{
                        while(i<edges.size&&edges[i].at==time){
                            val edge=edges[i++]
                            active.remove(edge.pitch)?.invoke()
                            if(edge.on)active[edge.pitch]=sound(edge.pitch)
                        }
                        next()
                    }catch(_:Exception){stop()}
                }else stop()
            },origin+time)
        }
        next()
    }
    override fun onDetachedFromWindow(){stop();super.onDetachedFromWindow()}
    override fun onWindowVisibilityChanged(visibility:Int){
        super.onWindowVisibilityChanged(visibility)
        if(visibility!=VISIBLE&&selected!=null)stop()
    }
}
internal class RepertoireAction(context:Context,private val note:Boolean,private val tint:Int):View(context){
    private val p=Paint(Paint.ANTI_ALIAS_FLAG)
    var stopped=false
        set(value){field=value;invalidate()}
    override fun onDraw(c:Canvas){
        val s=minOf(width,height)/48f
        if(s<=0)return
        c.save();c.translate((width-48*s)/2,(height-48*s)/2);c.scale(s,s)
        p.color=tint;p.alpha=if(isEnabled)255 else 90
        p.style=Paint.Style.FILL
        when{
            note->{
                c.drawOval(11f,27f,24f,35f,p)
                c.drawRect(21f,12f,24f,31f,p)
                val flag=android.graphics.Path().apply{moveTo(23f,12f);quadTo(31f,16f,35f,20f);lineTo(35f,24f);quadTo(28f,19f,23f,19f);close()}
                c.drawPath(flag,p)
            }
            stopped->c.drawRoundRect(14f,14f,34f,34f,2f,2f,p)
            else->c.drawPath(android.graphics.Path().apply{moveTo(16f,11f);lineTo(36f,24f);lineTo(16f,37f);close()},p)
        }
        c.restore()
    }
}
