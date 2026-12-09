package ru.keyquest.app

import android.content.Context
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.LinearGradient
import android.graphics.Paint
import android.graphics.RectF
import android.graphics.Shader
import android.graphics.drawable.GradientDrawable
import android.view.View

/** Presentation only; no new progression or persistence. */
internal object QuestHud {
    fun stars(completed:Boolean,theory:Boolean,steps:Boolean):Int=when{
        completed->3
        theory->2
        steps->1
        else->0
    }
    fun fraction(value:Int,total:Int):Float=
        if(total<=0)0f else value.coerceIn(0,total).toFloat()/total
    fun frame(density:Float,light:Boolean=false):GradientDrawable=GradientDrawable(
        GradientDrawable.Orientation.TOP_BOTTOM,
        if(light)intArrayOf(0xfff8ecd0.toInt(),0xffe6d5aa.toInt())
        else intArrayOf(QuestDesign.inactive,QuestDesign.panel,QuestDesign.background)
    ).apply{
        cornerRadius=12*density
        setStroke((1.5f*density).toInt().coerceAtLeast(1),QuestDesign.goldFrame)
    }
    fun medallion(density:Float,active:Boolean):GradientDrawable=GradientDrawable(
        GradientDrawable.Orientation.TL_BR,
        if(active)intArrayOf(QuestDesign.glow,QuestDesign.activeGold)
        else intArrayOf(QuestDesign.inactive,QuestDesign.background)
    ).apply{
        shape=GradientDrawable.OVAL
        setStroke(density.toInt().coerceAtLeast(1),if(active)QuestDesign.background else QuestDesign.goldFrame)
    }
}

internal class QuestHudMeter(
    context:Context,val value:Int,val total:Int,private val accent:Int,
    description:String
):View(context){
    private val paint=Paint(Paint.ANTI_ALIAS_FLAG)
    private val bounds=RectF()
    private val fraction=QuestHud.fraction(value,total)
    init{
        contentDescription=description
        importantForAccessibility=IMPORTANT_FOR_ACCESSIBILITY_YES
    }
    override fun onDraw(canvas:Canvas){
        super.onDraw(canvas)
        if(width<=2||height<=2)return
        val r=height*.5f
        bounds.set(0f,0f,width.toFloat(),height.toFloat())
        paint.color=QuestDesign.background
        canvas.drawRoundRect(bounds,r,r,paint)
        if(fraction>0f){
            val right=width*fraction
            bounds.set(0f,0f,right,height.toFloat())
            paint.shader=LinearGradient(0f,0f,right,0f,accent,QuestDesign.glow,Shader.TileMode.CLAMP)
            canvas.drawRoundRect(bounds,r,r,paint)
            paint.shader=null
        }
        bounds.set(.5f,.5f,width-.5f,height-.5f)
        paint.color=QuestDesign.goldFrame
        paint.style=Paint.Style.STROKE
        paint.strokeWidth=1f
        canvas.drawRoundRect(bounds,r,r,paint)
        paint.style=Paint.Style.FILL
    }
}
