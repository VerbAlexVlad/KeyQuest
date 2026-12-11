package ru.keyquest.app

import android.content.Context
import android.graphics.Canvas
import android.graphics.Paint
import android.graphics.RectF
import android.view.MotionEvent
import android.view.View

/** Small keyboard fragment for the very first lesson. No unintroduced labels. */
class Method001Keys(context:Context,private val first:Int,private val last:Int,
    private val labels:Set<Int> = emptySet(),private val pick:((Int)->Unit)?=null):View(context){
    private val p=Paint(Paint.ANTI_ALIAS_FLAG)
    private val whiteKeys=(first..last).filter{it%12 in listOf(0,2,4,5,7,9,11)}
    private val blackKeys=(first..last).filter{it%12 in listOf(1,3,6,8,10)}
    private val names=mapOf(0 to "До",2 to "Ре",4 to "Ми")
    var marked:Set<Int> = emptySet(); set(value){field=value;invalidate()}
    private fun whiteWidth()=width.toFloat()/whiteKeys.size.coerceAtLeast(1)
    private fun blackRect(n:Int):RectF?{
        val left=whiteKeys.indexOf(n-1)
        if(left<0||left+1>=whiteKeys.size)return null
        val w=whiteWidth();val x=(left+1)*w
        return RectF(x-w*.29f,0f,x+w*.29f,height*.60f)
    }
    override fun onDraw(canvas:Canvas){
        val w=whiteWidth()
        for((i,n) in whiteKeys.withIndex()){
            p.color=if(n in marked)0xffe5c27b.toInt() else 0xfff5f2eb.toInt()
            canvas.drawRect(i*w+1,1f,(i+1)*w-1,height.toFloat()-1,p)
            if(n%12 in labels&&names.containsKey(n%12)){
                p.color=0xff152036.toInt();p.textSize=minOf(w*.35f,22f);p.textAlign=Paint.Align.CENTER
                canvas.drawText(names.getValue(n%12), (i+.5f)*w,height-10f,p)
            }
        }
        for(n in blackKeys){
            val rect=blackRect(n)?:continue
            p.color=if(n in marked)0xffe5c27b.toInt() else 0xff152036.toInt()
            canvas.drawRoundRect(rect,3f,3f,p)
        }
    }
    override fun onTouchEvent(event:MotionEvent):Boolean{
        if(pick==null)return false
        if(event.action==MotionEvent.ACTION_UP){
            val black=blackKeys.firstOrNull{blackRect(it)?.contains(event.x,event.y)==true}
            val n=black?:whiteKeys.getOrNull((event.x/whiteWidth()).toInt())
            if(n!=null){pick.invoke(n);performClick()}
        }
        return true
    }
    override fun performClick():Boolean{super.performClick();return true}
}
