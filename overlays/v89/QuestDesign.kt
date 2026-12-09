package ru.keyquest.app

import android.graphics.Canvas
import android.graphics.Color
import android.graphics.ColorFilter
import android.graphics.LinearGradient
import android.graphics.Paint
import android.graphics.Path
import android.graphics.PixelFormat
import android.graphics.Shader
import android.graphics.drawable.Drawable
import android.graphics.drawable.GradientDrawable

/** Approved design brief tokens; independent of all learning and save logic. */
internal object QuestDesign {
    val background=Color.parseColor("#080F23")
    val panel=Color.parseColor("#15233B")
    val inactive=Color.parseColor("#283A52")
    val goldFrame=Color.parseColor("#D4A64E")
    val activeGold=Color.parseColor("#FFD36D")
    val glow=Color.parseColor("#FFF0B3")
    val blueMagic=Color.parseColor("#35C8FF")
    val purpleMagic=Color.parseColor("#A15CFF")
    val play=Color.parseColor("#85D84C")
    val ink=Color.parseColor("#F3E9D5")
    val muted=Color.parseColor("#9BAAC3")
    enum class LessonState { LOCKED, AVAILABLE, STARTED, COMPLETED, THREE_STARS }
    fun lessonState(open:Boolean,done:Boolean,active:Boolean,stars:Int):LessonState{
        require(stars in 0..3)
        return when{
            !open->LessonState.LOCKED
            done&&stars==3->LessonState.THREE_STARS
            done->LessonState.COMPLETED
            active||stars>0->LessonState.STARTED
            else->LessonState.AVAILABLE
        }
    }
    fun plaque(state:LessonState,focus:Boolean,density:Float):Drawable=Plaque(state,focus,density)
    fun nav(active:Boolean,density:Float):Drawable=GradientDrawable(
        GradientDrawable.Orientation.TOP_BOTTOM,
        if(active)intArrayOf(glow,activeGold,goldFrame) else intArrayOf(inactive,panel,background)
    ).apply{
        cornerRadius=14f*density
        setStroke((if(active)2f else 1f).times(density).toInt().coerceAtLeast(1),
            if(active)glow else inactive)
    }
    private class Plaque(val state:LessonState,val focus:Boolean,val density:Float):Drawable(){
        private val paint=Paint(Paint.ANTI_ALIAS_FLAG)
        private val shape=Path()
        override fun draw(canvas:Canvas){
            val b=bounds
            if(b.isEmpty)return
            val l=b.left+2*density;val t=b.top+2*density
            val r=b.right-2*density;val bottom=b.bottom-2*density
            if(r<=l||bottom<=t)return
            val cut=minOf(8*density,(r-l)/4f,(bottom-t)/4f)
            shape.reset()
            shape.moveTo(l+cut,t);shape.lineTo(r-cut,t);shape.lineTo(r,t+cut)
            shape.lineTo(r,bottom-cut);shape.lineTo(r-cut,bottom)
            shape.lineTo(l+cut,bottom);shape.lineTo(l,bottom-cut);shape.lineTo(l,t+cut);shape.close()
            val locked=state==LessonState.LOCKED
            val highlighted=focus&&!locked
            paint.style=Paint.Style.FILL
            paint.shader=LinearGradient(l,t,l,bottom,
                if(locked)inactive else panel,background,Shader.TileMode.CLAMP)
            canvas.drawPath(shape,paint)
            paint.shader=null
            paint.style=Paint.Style.STROKE
            if(highlighted){
                paint.strokeWidth=4*density;paint.color=0x40FFD36D
                canvas.drawPath(shape,paint)
            }
            paint.strokeWidth=if(highlighted)2*density else density
            paint.color=when{
                locked->muted
                highlighted||state==LessonState.THREE_STARS->activeGold
                else->goldFrame
            }
            canvas.drawPath(shape,paint)
        }
        override fun setAlpha(alpha:Int){paint.alpha=alpha;invalidateSelf()}
        override fun setColorFilter(filter:ColorFilter?){paint.colorFilter=filter;invalidateSelf()}
        @Deprecated("Drawable opacity") override fun getOpacity()=PixelFormat.TRANSLUCENT
    }
}
