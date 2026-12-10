package ru.keyquest.app

import android.content.Context
import android.graphics.Canvas
import android.graphics.Paint
import android.graphics.RectF
import android.view.View

/** Diagram of finger-to-key mapping, not a medical or anatomical illustration. */
class PilotFingerView(context:Context,private val ink:Int,private val accent:Int):View(context){
    private val paint=Paint(Paint.ANTI_ALIAS_FLAG)
    override fun onDraw(canvas:Canvas){
        super.onDraw(canvas)
        if(width<=0||height<=0)return
        val scale=minOf(width/350f,height/148f)
        canvas.save()
        canvas.translate((width-350*scale)/2,(height-148*scale)/2)
        canvas.scale(scale,scale)
        fun rect(x:Float,y:Float,w:Float,h:Float,c:Int){
            paint.color=c;paint.style=Paint.Style.FILL
            canvas.drawRoundRect(RectF(x,y,x+w,y+h),3f,3f,paint)
        }
        fun label(s:String,x:Float,y:Float,size:Float,c:Int){
            paint.color=c;paint.textSize=size;paint.textAlign=Paint.Align.CENTER
            canvas.drawText(s,x,y,paint)
        }
        val names=listOf("До","Ре","Ми","Фа","Соль","Ля","Си")
        for(i in 0..6){
            rect(1f+i*50,4f,48f,90f,if(i<3)accent else 0xffeeeeee.toInt())
            label(names[i],25f+i*50,84f,12f,0xff202020.toInt())
        }
        for(i in listOf(0,1,3,4,5))rect(34f+i*50,4f,30f,53f,0xff25272b.toInt())
        for(i in 0..2){
            paint.color=accent;canvas.drawCircle(25f+i*50,112f,10f,paint)
            label((i+1).toString(),25f+i*50,116f,12f,0xff202020.toInt())
        }
        label("Большой",25f,140f,10f,ink)
        label("Указат.",75f,140f,10f,ink)
        label("Средний",125f,140f,10f,ink)
        label("Правая рука",255f,118f,14f,ink)
        canvas.restore()
    }
}
