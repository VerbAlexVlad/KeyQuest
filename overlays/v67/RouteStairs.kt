package ru.keyquest.app

import android.content.Context
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.Paint
import android.graphics.Path
import android.graphics.RectF
import android.view.View
import kotlin.math.min

/** Readable stepped links between native, accessible lesson cards. */
class RouteStairs(context:Context,private val direction:Int,private val active:Boolean):View(context){
    init{importantForAccessibility=IMPORTANT_FOR_ACCESSIBILITY_NO;tag="world-route-link"}
    private val paint=Paint(Paint.ANTI_ALIAS_FLAG)
    override fun onDraw(canvas:Canvas){
        super.onDraw(canvas)
        if(width<=0||height<=0)return
        val scale=min(width/64f,height/64f)
        canvas.save()
        canvas.translate((width-64*scale)/2,(height-64*scale)/2)
        canvas.scale(scale,scale)
        // Direction 0 down, 1 right, -1 left. The tread sequence is always
        // read from the previous lesson toward the next lesson.
        if(direction!=0)canvas.rotate(if(direction==1)-90f else 90f,32f,32f)
        val light=if(active)0xffefd08a.toInt() else 0xff9a9baa.toInt()
        val dark=if(active)0xff8a623a.toInt() else 0xff4c5063.toInt()
        paint.style=Paint.Style.FILL
        for(i in 0..4){
            val y=5f+i*10f
            paint.color=dark
            canvas.drawRoundRect(RectF(12f+i*2,y+4,52f-i*2,y+12),2f,2f,paint)
            paint.color=light
            canvas.drawRoundRect(RectF(12f+i*2,y,52f-i*2,y+5),2f,2f,paint)
        }
        paint.color=light
        val tip=Path().apply{moveTo(24f,55f);lineTo(40f,55f);lineTo(32f,63f);close()}
        canvas.drawPath(tip,paint)
        canvas.restore()
    }
}
