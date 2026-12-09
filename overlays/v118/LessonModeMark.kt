package ru.keyquest.app

import android.content.Context
import android.graphics.Canvas
import android.graphics.Paint
import android.graphics.Path
import android.view.View
import kotlin.math.min

/** The three glyphs follow the supplied keyboard/book reference. */
internal class LessonModeMark(context:Context,val mode:Int,private val tint:Int):View(context){
    companion object{
        const val BOOK=0
        const val MIDI=1
        const val BOTH=2
        fun mode(practice:Boolean,midiRequired:Boolean)=if(midiRequired)MIDI else if(practice)BOTH else BOOK
        fun label(mode:Int)=when(mode){
            MIDI->"Для полного зачёта нужен MIDI"
            BOTH->"MIDI или экран на выбор"
            else->"Без подключения MIDI"
        }
    }
    private val p=Paint(Paint.ANTI_ALIAS_FLAG)
    init{
        tag="lesson-mode"
        importantForAccessibility=IMPORTANT_FOR_ACCESSIBILITY_NO
    }
    private fun keyboard(c:Canvas,l:Float,t:Float,r:Float,b:Float){
        p.style=Paint.Style.STROKE
        c.drawRoundRect(l,t,r,b,2f,2f,p)
        val step=(r-l)/4f
        for(i in 1..3)c.drawLine(l+i*step,t,l+i*step,b,p)
        p.style=Paint.Style.FILL
        for(i in listOf(1,2)){
            val x=l+i*step
            c.drawRoundRect(x-1.6f,t,x+1.6f,t+(b-t)*.58f,.6f,.6f,p)
        }
        p.style=Paint.Style.STROKE
    }
    override fun onDraw(c:Canvas){
        val s=min(width/44f,height/34f)
        if(s<=0f)return
        c.save();c.translate((width-44*s)/2,(height-34*s)/2);c.scale(s,s)
        p.color=tint;p.strokeWidth=2.2f;p.strokeJoin=Paint.Join.ROUND;p.strokeCap=Paint.Cap.ROUND
        p.style=Paint.Style.STROKE
        if(mode==MIDI)keyboard(c,4f,6f,40f,28f)
        else{
            val outline=Path().apply{
                moveTo(4f,7f);quadTo(13f,1f,22f,8f);quadTo(31f,1f,40f,7f)
                lineTo(40f,28f);quadTo(31f,23f,22f,30f);quadTo(13f,23f,4f,28f);close()
                moveTo(22f,8f);lineTo(22f,30f)
            }
            c.drawPath(outline,p)
            for(y in listOf(12f,17f,22f)){
                c.drawPath(Path().apply{moveTo(27f,y);quadTo(31f,y-2f,35f,y-1f)},p)
                if(mode==BOOK)c.drawPath(Path().apply{moveTo(9f,y-1f);quadTo(13f,y-2f,17f,y)},p)
            }
            if(mode==BOTH){
                c.save()
                c.scale(.72f,.8f,13f,17f)
                keyboard(c,6f,7f,20f,26f)
                c.restore()
            }
        }
        c.restore()
    }
}
