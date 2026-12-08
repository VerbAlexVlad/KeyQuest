package ru.keyquest.app

import android.content.Context
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.Paint
import android.graphics.RectF
import android.graphics.Typeface
import android.view.View
import ru.keyquest.core.ScoreBar
import ru.keyquest.core.Notation

/** The same score data drives the time diagram and audio.
 * This is a relative-duration diagram, not a live MIDI capture. */
class StudyTimelineView(context:Context,private val bar:ScoreBar):View(context){
    private val paint=Paint(Paint.ANTI_ALIAS_FLAG)
    init {
        contentDescription="Длительности: "+bar.notes.joinToString(", "){n->(if(n.pitch==null)"пауза " else "нота ")+(n.length.units/12.0)+" четвертных долей"}
    }
    override fun onDraw(canvas:Canvas){
        super.onDraw(canvas)
        if(width<=0||height<=0)return
        val sx=width/320f
        val sy=height/78f
        canvas.save();canvas.scale(sx,sy)
        fun fill(color:Int){paint.style=Paint.Style.FILL;paint.color=color}
        fun label(value:String,x:Float,y:Float,size:Float,color:Int){
            fill(color);paint.textSize=size;paint.textAlign=Paint.Align.CENTER;paint.typeface=Typeface.DEFAULT_BOLD
            canvas.drawText(value,x,y,paint)
        }
        val ink=0xfff0e2c4.toInt();val dark=0xff162337.toInt();val gold=0xffe6bc70.toInt();val gray=0xff63748b.toInt()
        fill(dark);canvas.drawRoundRect(0f,0f,320f,78f,7f,7f,paint)
        val start=9f;val span=302f
        val unit=span/bar.totalUnits
        val beat=48/bar.meter.bottom
        for(i in 0..bar.meter.top){
            val x=start+i*beat*unit
            fill(0xff506078.toInt());canvas.drawRect(x-.45f,18f,x+.45f,65f,paint)
            if(i<bar.meter.top)label((i+1).toString(),x+beat*unit/2,13f,10f,ink)
        }
        val engraved=Notation.engrave(bar)
        for(n in engraved){
            val left=start+n.onset*unit
            val right=left+n.note.length.units*unit
            val rest=n.note.pitch==null
            fill(if(rest)gray else gold)
            canvas.drawRoundRect(RectF(left+.65f,24f,right-.65f,56f),3f,3f,paint)
            if(right-left>=32f){
                val units=n.note.length.units
                val number=when(units){3->"¼";4->"⅓";6->"½";12->"1";18->"1½";24->"2";36->"3";48->"4";else->""}
                if(number.isNotEmpty())label(number,(left+right)/2,44f,11f,if(rest)Color.WHITE else dark)
            }
        }
        label("длительность в четвертях",160f,72f,10f,ink)
        canvas.restore()
    }
}
