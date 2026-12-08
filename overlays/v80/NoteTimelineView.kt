package ru.keyquest.app

import android.content.Context
import android.graphics.*
import android.view.View
import kotlin.math.*

class NoteTimelineView(context:Context,entries:List<NoteTimeline.Entry>):View(context){
    private val rows=entries.take(24)
    private val paint=Paint(Paint.ANTI_ALIAS_FLAG)
    init{
        tag="note-timeline-chart"
        importantForAccessibility=IMPORTANT_FOR_ACCESSIBILITY_NO
    }
    private fun color(e:NoteTimeline.Entry)=when(e.state){
        "ok"->0xffa4d5a5.toInt()
        "missing"->0xffe6a1a1.toInt()
        "extra"->0xffe7b577.toInt()
        else->0xffe4cf8a.toInt()
    }
    override fun onDraw(c:Canvas){
        super.onDraw(c)
        if(width<=0||height<=0)return
        val den=resources.displayMetrics.density
        val left=46*den;val right=width-9*den
        if(right<=left)return
        val events=rows.flatMap{listOfNotNull(it.expected,it.played)}
        val start=minOf(0L,events.minOfOrNull{it.start}?:0L)
        val end=maxOf(start+1,events.maxOfOrNull{maxOf(it.start+1,it.end?:it.start+1)}?:1L)
        fun x(ms:Long)=left+(right-left)*((ms-start).toDouble()/(end-start)).toFloat()
        paint.style=Paint.Style.FILL
        paint.color=0xff1c2739.toInt();c.drawRoundRect(RectF(0f,0f,width.toFloat(),height.toFloat()),8*den,8*den,paint)
        paint.textSize=10*den;paint.typeface=Typeface.DEFAULT
        val top=24*den
        val h=(height-top-4*den)/maxOf(rows.size,1)
        for(i in 0..4){
            val ms=start+(end-start)*i/4
            val at=x(ms)
            paint.color=0xff435167.toInt();paint.strokeWidth=den;c.drawLine(at,top,at,height.toFloat()-4*den,paint)
            paint.color=0xffd9e0ea.toInt()
            paint.textAlign=when(i){0->Paint.Align.LEFT;4->Paint.Align.RIGHT;else->Paint.Align.CENTER}
            c.drawText((ms/1000f).let{String.format(java.util.Locale.US,"%.1f",it)}+"с",at,15*den,paint)
        }
        paint.textAlign=Paint.Align.LEFT
        for((i,e) in rows.withIndex()){
            val y=top+i*h
            paint.color=0xff334156.toInt();c.drawLine(4*den,y+h,right,y+h,paint)
            paint.color=0xffe7edf5.toInt()
            c.drawText(NoteInventory.name(e.note).substringAfter(" / ").substringBefore(" ("),5*den,y+h*.63f,paint)
            fun bar(event:NoteTimeline.Event,offset:Float,col:Int){
                val a=x(event.start)
                val b=maxOf(a+2*den,x(event.end?:event.start))
                paint.color=col
                c.drawRoundRect(RectF(a,y+h*offset,minOf(right,b),y+h*(offset+.25f)),2*den,2*den,paint)
            }
            e.expected?.let{bar(it,.15f,if(e.played==null)color(e) else 0xff8292ad.toInt())}
            e.played?.let{bar(it,.56f,color(e))}
        }
    }
}
