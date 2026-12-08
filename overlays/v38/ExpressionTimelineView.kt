package ru.keyquest.app

import android.content.Context
import android.graphics.*
import android.view.View
import ru.keyquest.core.GuidedExpression
import kotlin.math.*

/** Time positions are proportional to actual example data. Heights denote MIDI velocity,
 * not acoustic loudness. Pedal line denotes CC64 state, not measured sustain. */
class ExpressionTimelineView(context:Context,private val figure:GuidedExpression.Figure):View(context){
    private val paint=Paint(Paint.ANTI_ALIAS_FLAG)
    var active:Int=-1
        set(value){field=value;invalidate()}
    init{contentDescription=figure.caption+". "+figure.tones.joinToString("; "){t->"Клавиши "+t.notes.joinToString()+", удержание "+t.hold+" мс, Velocity "+t.velocity}+
        if(figure.pedal.isEmpty())"" else ". Педаль: "+figure.pedal.joinToString("; "){m->"${m.ms} мс "+if(m.down)"нажата" else "отпущена"}}
    override fun onDraw(canvas:Canvas){
        super.onDraw(canvas);if(width<=0||height<=0)return
        val h=if(figure.pedal.isEmpty())115f else 155f
        canvas.save();canvas.scale(width/320f,height/h)
        val ink=0xffe9e1d3.toInt();val muted=0xffacb7c8.toInt();val gold=0xffdcb16b.toInt();val green=0xff77c4a8.toInt()
        fun fill(color:Int){paint.style=Paint.Style.FILL;paint.color=color}
        fun label(t:String,x:Float,y:Float,size:Float=10f,color:Int=ink){fill(color);paint.textSize=size;paint.textAlign=Paint.Align.CENTER;paint.typeface=Typeface.DEFAULT_BOLD;canvas.drawText(t,x,y,paint)}
        fun rect(x:Float,y:Float,r:Float,b:Float,color:Int){fill(color);canvas.drawRoundRect(x,y,max(x+.5f,r),b,3f,3f,paint)}
        val left=12f;val span=296f;val total=figure.totalMs
        fun x(ms:Long)=left+span*ms/total
        rect(0f,0f,320f,h,0xff152338.toInt())
        label("Высота полосы — Velocity; ширина — удержание",160f,13f,9.5f)
        var cursor=0L
        for((i,t) in figure.tones.withIndex()){
            val l=x(cursor);val end=x(cursor+t.slot);val release=x(cursor+t.hold)
            rect(l+.5f,20f,end-.5f,79f,0xff2b3b50.toInt())
            val top=79f-54f*t.velocity/127f
            rect(l+.7f,top,release-.7f,79f,if(active==i)green else gold)
            if(end-l>=23f)label(t.velocity.toString(),(l+end)/2,89f,10f)
            if(end-l>=32f)label((i+1).toString(),(l+end)/2,102f,9f,muted)
            cursor+=t.slot
        }
        label("0",12f,112f,9f,muted);label("${total/1000.0} с",294f,112f,9f,muted)
        if(figure.pedal.isNotEmpty()){
            label("Педаль CC64 · нажата = зелёная полоса",160f,124f,9.5f)
            rect(left,130f,left+span,143f,0xff49576a.toInt())
            for((i,m) in figure.pedal.withIndex())if(m.down){
                val end=figure.pedal.getOrNull(i+1)?.ms?:total
                rect(x(m.ms),130f,x(end),143f,green)
            }
        }
        canvas.restore()
    }
}
