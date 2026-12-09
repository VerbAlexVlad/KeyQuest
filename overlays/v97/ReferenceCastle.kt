package ru.keyquest.app

import android.content.Context
import android.graphics.*
import android.graphics.drawable.GradientDrawable
import android.view.View
import android.view.ViewGroup
import android.widget.ImageView
import kotlin.math.*

/** Cropped decorative art from the user's approved reference; no embedded lesson labels. */
internal class ReferenceCastleArt private constructor(private val images:Map<String,Bitmap>){
    companion object{
        val names=listOf("header","scroll","chest","left_wall","right_wall","cat","lock")+
            (1..10).map{"gate_"+it.toString().padStart(2,'0')}
        fun load(context:Context):ReferenceCastleArt?=runCatching{
            ReferenceCastleArt(names.associateWith{name->
                context.assets.open("castle/"+name+".webp").use{requireNotNull(BitmapFactory.decodeStream(it))}
            })
        }.getOrNull()
    }
    fun get(name:String)=images.getValue(name)
    fun gate(n:Int)=get("gate_"+n.toString().padStart(2,'0'))
    fun image(context:Context,name:String)=ImageView(context).apply{
        setImageBitmap(get(name))
        scaleType=ImageView.ScaleType.FIT_CENTER
        importantForAccessibility=View.IMPORTANT_FOR_ACCESSIBILITY_NO
    }
}
internal object ReferenceCastleStyle {
    val navy=0xff0b1528.toInt()
    val light=0xfff7dfb4.toInt()
    val ink=0xff171619.toInt()
    val gold=0xffffcf69.toInt()
    fun plaque(density:Float,active:Boolean,locked:Boolean=false):GradientDrawable=
        GradientDrawable(GradientDrawable.Orientation.TOP_BOTTOM,
            if(active)intArrayOf(0xffffe6a3.toInt(),0xffe6a94e.toInt())
            else if(locked)intArrayOf(0xffdbc2a8.toInt(),0xffad917c.toInt())
            else intArrayOf(0xffffe8bb.toInt(),0xffc7a47f.toInt())).apply{
            cornerRadius=14*density
            setStroke((density*1.5f).roundToInt().coerceAtLeast(1),if(active)0xffffefb9.toInt() else 0xffe5ccb0.toInt())
        }
    fun nav(density:Float,active:Boolean)=GradientDrawable(GradientDrawable.Orientation.TOP_BOTTOM,
        if(active)intArrayOf(0xffffdb83.toInt(),0xffedb748.toInt())
        else intArrayOf(0xff283449.toInt(),0xff1a2539.toInt())).apply{
        cornerRadius=15*density
        setStroke((density*1.5f).roundToInt().coerceAtLeast(1),if(active)0xffffedb9.toInt() else 0xff46556e.toInt())
    }
    fun panel(density:Float)=GradientDrawable(GradientDrawable.Orientation.TOP_BOTTOM,
        intArrayOf(0xff20283a.toInt(),0xff101827.toInt())).apply{
        cornerRadius=14*density
        setStroke((density*1.5f).roundToInt().coerceAtLeast(1),0xffad906c.toInt())
    }
}
internal class ReferenceGate(context:Context,private val art:ReferenceCastleArt,val lesson:Int,val unlocked:Boolean,val focus:Boolean):View(context){
    private val paint=Paint(Paint.ANTI_ALIAS_FLAG or Paint.FILTER_BITMAP_FLAG)
    private val rect=RectF()
    init{importantForAccessibility=IMPORTANT_FOR_ACCESSIBILITY_NO}
    override fun onDraw(canvas:Canvas){
        val w=width.toFloat();val h=height.toFloat()
        if(w<=0||h<=0)return
        val b=art.gate(lesson)
        if(focus){
            paint.shader=RadialGradient(w/2,h*.6f,maxOf(w*.5f,1f),
                0xaaffbf43.toInt(),0x00ffbf43,Shader.TileMode.CLAMP)
            canvas.drawRect(0f,0f,w,h,paint);paint.shader=null
        }
        rect.set(0f,0f,w,h)
        paint.color=Color.WHITE
        paint.alpha=if(unlocked)255 else if(lesson==10)220 else 255
        canvas.drawBitmap(b,null,rect,paint)
        paint.alpha=255
        // Number is always current order, never part of the screenshot.
        val numberSize=min(w*.21f,h*.28f)
        val cx=w*.5f
        val cy=if(lesson==10)h*.24f else h*.15f
        paint.color=if(focus)0xffffd477.toInt() else 0xffd0a785.toInt()
        rect.set(cx-numberSize*.63f,cy-numberSize*.52f,cx+numberSize*.63f,cy+numberSize*.52f)
        canvas.drawRoundRect(rect,numberSize*.18f,numberSize*.18f,paint)
        paint.color=ReferenceCastleStyle.ink
        paint.typeface=Typeface.DEFAULT_BOLD
        paint.textAlign=Paint.Align.CENTER
        paint.textSize=numberSize*.82f
        canvas.drawText(lesson.toString(),cx,cy-(paint.ascent()+paint.descent())/2,paint)
        if(!unlocked){
            val lock=art.get("lock")
            val lh=h*.29f
            val lw=lh*lock.width/lock.height
            val ly=if(lesson==10)h*.88f else h*.72f
            rect.set(cx-lw/2,ly-lh/2,cx+lw/2,ly+lh/2)
            paint.color=Color.WHITE
            canvas.drawBitmap(lock,null,rect,paint)
        }
    }
}
/** Ten native clickable nodes, always ordered left/right, top to bottom. */
internal class ReferenceCastleRoute(context:Context,private val art:ReferenceCastleArt):ViewGroup(context){
    private val paint=Paint(Paint.ANTI_ALIAS_FLAG or Paint.FILTER_BITMAP_FLAG)
    private val rect=RectF()
    private val path=Path()
    private var step=0
    private var nodeWidth=0
    private var footer=0
    private val d=resources.displayMetrics.density
    init{tag="reference-castle-route";setWillNotDraw(false);setBackgroundColor(ReferenceCastleStyle.navy)}
    fun addNode(n:Int,node:View){
        require(n==childCount+1&&n in 1..10)
        node.tag="world-route-node-"+n
        addView(node,LayoutParams(-2,-2))
    }
    override fun onMeasure(wSpec:Int,hSpec:Int){
        val width=MeasureSpec.getSize(wSpec).coerceAtLeast(1)
        nodeWidth=(width*.38f).roundToInt().coerceAtLeast(1)
        var maxH=0
        for(i in 0 until childCount){
            val c=getChildAt(i)
            c.measure(MeasureSpec.makeMeasureSpec(nodeWidth,MeasureSpec.EXACTLY),MeasureSpec.makeMeasureSpec(0,MeasureSpec.UNSPECIFIED))
            maxH=maxOf(maxH,c.measuredHeight)
        }
        step=maxOf((width*.17f).roundToInt(),(maxH+12*d).roundToInt()/2)
        footer=(width*.17f).roundToInt()
        setMeasuredDimension(width,(8*d).roundToInt()+step*(childCount-1).coerceAtLeast(0)+maxH+footer)
    }
    override fun onLayout(changed:Boolean,l:Int,t:Int,r:Int,b:Int){
        for(i in 0 until childCount){
            val c=getChildAt(i)
            val x=(width*(if(i%2==0).075f else .545f)).roundToInt()
            val y=(8*d).roundToInt()+i*step
            c.layout(x,y,x+c.measuredWidth,y+c.measuredHeight)
        }
    }
    private fun drawAsset(c:Canvas,name:String,l:Float,t:Float,r:Float,b:Float){
        rect.set(l,t,r,b);paint.color=Color.WHITE;c.drawBitmap(art.get(name),null,rect,paint)
    }
    override fun onDraw(c:Canvas){
        super.onDraw(c)
        val w=width.toFloat();val h=height.toFloat()
        drawAsset(c,"left_wall",0f,0f,w*.072f,h)
        drawAsset(c,"right_wall",w*.928f,0f,w,h)
        for(i in 0 until childCount-1){
            val a=getChildAt(i);val b=getChildAt(i+1)
            val right=i%2==0
            val x0=if(right)a.right-4*d else a.left+4*d
            val x1=if(right)b.left+4*d else b.right-4*d
            val y0=a.top+a.height*.46f
            val y1=b.top+b.height*.46f
            val tread=maxOf(6*d,abs(x1-x0)*.46f)
            for(j in 0..10){
                val f=j/10f
                val x=x0+(x1-x0)*f
                val y=y0+(y1-y0)*f
                val lean=if(right)1f else -1f
                paint.color=0xff263044.toInt()
                c.drawRect(x-tread/2,y,x+tread/2,y+7*d,paint)
                paint.color=0xff626b82.toInt()
                path.reset();path.moveTo(x-tread/2,y);path.lineTo(x+tread/2,y)
                path.lineTo(x+tread/2+lean*3*d,y-4*d);path.lineTo(x-tread/2+lean*3*d,y-4*d);path.close()
                c.drawPath(path,paint)
                paint.color=0xffffb951.toInt();c.drawCircle(x,y-2*d,1.8f*d,paint)
            }
        }
        if(footer>0)drawAsset(c,"cat",w*.02f,h-footer,w*.28f,h)
    }
}
