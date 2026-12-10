package ru.keyquest.app

import android.content.Context
import android.graphics.Canvas
import android.graphics.Paint
import android.graphics.RectF
import android.view.View
import ru.keyquest.core.PilotMusic

/** A score-independent time diagram. All times are milliseconds from the first beat.
 * For beginners, the moving line is a timing aid, not a second scoring system. */
class PilotTimeView(context:Context, private val tones:List<PilotMusic.Tone>,
    private val bpm:Int, private val ink:Int, private val accent:Int,
    private val success:Int, private val warning:Int):View(context){
    private val paint=Paint(Paint.ANTI_ALIAS_FLAG)
    private val beat=60_000L/bpm
    private val total=tones.sumOf{it.beats}*beat
    private val density=resources.displayMetrics.density
    private var time:Long?=null
    private var hits:List<PilotMusic.Hit> = emptyList()
    private var pending:PilotMusic.Hit?=null
    private var showActual=false
    private val names=mapOf(60 to "До",62 to "Ре",64 to "Ми")
    fun update(elapsed:Long?,played:List<PilotMusic.Hit>,held:PilotMusic.Hit?=null,actual:Boolean=true){
        time=elapsed;hits=played.toList();pending=held;showActual=actual;invalidate()
    }
    private fun color(c:Int,alpha:Int=255){paint.color=c;paint.alpha=alpha;paint.style=Paint.Style.FILL}
    private fun label(canvas:Canvas,value:String,x:Float,y:Float,size:Float,c:Int){
        color(c);paint.textSize=size*density;paint.textAlign=Paint.Align.LEFT
        canvas.drawText(value,x,y,paint)
    }
    override fun onDraw(canvas:Canvas){
        super.onDraw(canvas)
        if(total<=0||width<=0||height<=0)return
        val left=8*density;val right=width-left;val span=right-left
        if(span<=0)return
        val h=height.toFloat()
        fun x(ms:Long)=left+span*ms.coerceIn(0L,total).toFloat()/total
        val top=h*.31f;val mid=h*.48f;val lower=h*.73f;val bottom=h*.90f
        label(canvas,"Образец",left,h*.20f,12f,ink)
        label(canvas,if(showActual)"Твоя игра" else "Нажимай и отпускай по образцу",left,h*.65f,12f,ink)
        val beats=tones.sumOf{it.beats}
        for(i in 0..beats){
            val pos=x(i*beat)
            color(ink,if(i%4==0)130 else 45);paint.strokeWidth=density
            canvas.drawLine(pos,top,pos,bottom,paint)
            if(i<beats&&(beats<=8||i%4==0))label(canvas,(i%4+1).toString(),pos+2*density,top-3*density,10f,ink)
        }
        fun block(a:Long,b:Long,y:Float,end:Float,c:Int){
            if(b<=0||a>=total||b<=a)return
            val l=x(a);val r=x(b)
            if(r<=l)return
            color(c);canvas.drawRoundRect(RectF(l,y,maxOf(l,r-density),end),3*density,3*density,paint)
        }
        var onset=0L
        for(t in tones){
            val end=onset+t.beats*beat
            block(onset,end,top,mid,accent)
            if(x(end)-x(onset)>30*density)label(canvas,names[t.pitch]?:t.pitch.toString(),x(onset)+3*density,mid-3*density,10f,0xff1c1c1c.toInt())
            onset=end
        }
        if(showActual){
            for((i,hit) in (hits+listOfNotNull(pending)).withIndex()){
                val c=if(tones.getOrNull(i)?.pitch==hit.pitch)success else warning
                block(hit.onset,hit.onset+hit.duration,lower,bottom,c)
            }
        }
        val elapsed=time
        if(elapsed!=null&&elapsed in 0..total){
            color(ink);paint.strokeWidth=2*density;canvas.drawLine(x(elapsed),top-4*density,x(elapsed),bottom+2*density,paint)
        }
    }
}
