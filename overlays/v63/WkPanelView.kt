package ru.keyquest.app

import android.content.Context
import android.graphics.*
import android.view.View
import kotlin.math.min

/** Original teaching reconstruction of the actual WK-240 control layout.
 * Right panel positions checked against the manufacturer's EN-4/7 guide and product photos.
 * The display is an illustration of the expected result, not a reading from the instrument. */
class WkPanelView(context:Context,private val target:String,private val value:String="001",private val name:String="St.GrPno"):View(context){
    private val p=Paint(Paint.ANTI_ALIAS_FLAG)
    private val gold=0xffffd783.toInt()
    private val pale=0xffe6ecf4.toInt()
    private val targets=target.split("|").toSet()
    private val leftTargets=setOf("INTRO","NORMAL","VAR.","SYNCHRO","START/STOP","ACCOMP","TEMPO","METRONOME")
    private val rightTargets=setOf("DISPLAY","TONE","RHYTHM","SONG BANK","MUSIC PRESET","SPLIT","LAYER","AUTO","PIANO","RECORDER","FUNCTION","−","+")+(0..9).map{it.toString()}
    private val left=targets.all{it in leftTargets}
    init{
        require(targets.isNotEmpty()&&(left||targets.all{it in rightTargets})){"Unknown or mixed WK-240 target: "+target}
        contentDescription="Схема панели WK-240. Выделено: "+target.replace("|",", ")+". Пример экрана: "+value+" "+name
        importantForAccessibility=IMPORTANT_FOR_ACCESSIBILITY_YES
    }
    private fun box(c:Canvas,x:Float,y:Float,w:Float,h:Float,r:Float,a:Int,b:Int=a){
        p.style=Paint.Style.FILL;p.color=Color.WHITE;p.shader=if(a!=b)LinearGradient(x,y,x,y+h,a,b,Shader.TileMode.CLAMP)else null
        if(a==b)p.color=a
        c.drawRoundRect(x,y,x+w,y+h,r,r,p);p.shader=null
    }
    private fun border(c:Canvas,x:Float,y:Float,w:Float,h:Float,r:Float,color:Int){
        p.style=Paint.Style.STROKE;p.strokeWidth=2f;p.color=color;c.drawRoundRect(x,y,x+w,y+h,r,r,p);p.style=Paint.Style.FILL
    }
    private fun text(c:Canvas,s:String,x:Float,y:Float,size:Float,color:Int=pale,bold:Boolean=false){
        p.style=Paint.Style.FILL;p.color=color;p.textAlign=Paint.Align.CENTER;p.textSize=size;p.typeface=Typeface.create("sans-serif",if(bold)Typeface.BOLD else Typeface.NORMAL);c.drawText(s,x,y,p)
    }
    private fun key(c:Canvas,id:String,label:String,x:Float,y:Float,w:Float,h:Float,size:Float=11f){
        val active=id in targets
        box(c,x,y,w,h,4f,if(active)gold else 0xff627080.toInt(),if(active)0xffbc8534.toInt()else 0xff2b3541.toInt())
        border(c,x,y,w,h,4f,if(active)0xffffeead.toInt()else 0xff131c27.toInt())
        text(c,label,x+w/2,y+h/2+size*.35f,size,if(active)0xff332414.toInt()else pale,true)
        if(active)border(c,x-3,y-3,w+6,h+6,6f,gold)
    }
    override fun onDraw(canvas:Canvas){
        val scale=min(width/340f,height/206f);if(scale<=0)return
        canvas.save();canvas.translate((width-340*scale)/2,(height-206*scale)/2);canvas.scale(scale,scale)
        val c=canvas
        // Overview locates the controls on the physical instrument, not just a generic keypad.
        box(c,5f,4f,330f,39f,5f,0xff55606d.toInt(),0xff1a232e.toInt())
        box(c,12f,8f,52f,15f,3f,0xff202936.toInt());box(c,277f,8f,51f,15f,3f,0xff202936.toInt())
        box(c,136f,8f,46f,14f,2f,0xff56b6e3.toInt())
        for(i in 0..44){box(c,10f+i*7.1f,26f,6.6f,12f,0f,0xfff8f2e7.toInt())}
        // 45 white keys: E1 through G7. Draw black keys only between the correct white neighbours.
        val white=(28..103).filter{it%12 in listOf(0,2,4,5,7,9,11)}
        for(n in 28..103)if(n%12 !in listOf(0,2,4,5,7,9,11)){
            val i=white.count{it<n};box(c,10f+i*7.1f-2f,26f,4f,7f,0f,0xff141e28.toInt())
        }
        border(c,if(left)70f else 185f,7f,if(left)59f else 88f,16f,2f,gold)
        text(c,if(left)"Слева от дисплея" else "Справа от дисплея",170f,53f,10f,gold,true)
        box(c,5f,59f,330f,142f,8f,0xff4b5664.toInt(),0xff202b36.toInt())
        if(left){
            box(c,235f,76f,88f,41f,4f,0xff52bbeb.toInt(),0xff227aa7.toInt())
            text(c,value,279f,91f,12f,0xff16374b.toInt(),true)
            text(c,name,279f,108f,10f,0xff16374b.toInt(),true)
            text(c,"Кнопки слева от дисплея",119f,79f,10f)
            key(c,"METRONOME","METRONOME",112f,91f,86f,17f,9f)
            for((i,id) in listOf("INTRO","NORMAL","VAR.","SYNCHRO","START/STOP","ACCOMP","TEMPO").withIndex()){
                val x=10f+i*45f
                text(c,id,x+19f,128f,if(id.length>7)6.5f else 8f)
                if(id=="TEMPO"){
                    key(c,id,"−",x,133f,17f,45f,12f)
                    key(c,id,"+",x+22f,133f,17f,45f,12f)
                }else key(c,id,"",x,133f,39f,45f,9f)
            }
        }else{
            // LCD to the left, mode buttons vertically, 3 x 4 keypad to their right.
            box(c,13f,72f,109f,53f,4f,0xff68cdf9.toInt(),0xff399bc9.toInt())
            text(c,value,36f,90f,12f,0xff173e56.toInt(),true)
            text(c,name,68f,112f,16f,0xff173e56.toInt(),true)
            if("DISPLAY" in targets)border(c,10f,69f,115f,59f,5f,gold)
            val modes=listOf("TONE","RHYTHM","SONG BANK","MUSIC PRESET")
            for((i,label) in modes.withIndex()){
                val y=66f+i*18f
                key(c,label,label,132f,y,73f,15f,8f)
            }
            val nums=listOf("7","8","9","4","5","6","1","2","3","0","−","+")
            for((i,n) in nums.withIndex())key(c,n,n,218f+(i%3)*36f,66f+(i/3)*18f,32f,15f,11f)
            val bottom=listOf("SPLIT","LAYER","AUTO","PIANO","RECORDER","FUNCTION")
            for((i,n) in bottom.withIndex()){
                val x=13f+i*53f
                text(c,n,x+24f,154f,if(n.length>6)7.6f else 9f)
                key(c,n,"",x+5,158f,38f,33f)
            }
        }
        canvas.restore()
    }
}
