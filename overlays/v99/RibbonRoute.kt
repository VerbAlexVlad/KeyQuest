package ru.keyquest.app

import android.content.Context
import android.graphics.*
import android.graphics.drawable.GradientDrawable
import android.view.View
import android.view.ViewGroup
import kotlin.math.*

/** A single section of the continuous campaign; its last color equals the next section's first color. */
internal object RibbonStyle {
    private val colors=longArrayOf(0xff101c32,0xff122a35,0xff27213a,0xff172c3c,
        0xff263047,0xff34253c,0xff183139,0xff382a37,0xff203044,0xff252840,
        0xff302a43,0xff17263d)
    fun color(world:Int)=colors[(world-1).coerceIn(0,colors.lastIndex)].toInt()
    fun nav(d:Float,active:Boolean)=GradientDrawable(GradientDrawable.Orientation.TOP_BOTTOM,
        if(active)intArrayOf(0xffffe6a1.toInt(),0xffdca137.toInt(),0xffffd66f.toInt())
        else intArrayOf(Color.TRANSPARENT,Color.TRANSPARENT)).apply{
        cornerRadius=13*d
        if(active)setStroke(max(1,(1.2f*d).roundToInt()),0xffffe9ab.toInt())
    }
    fun navFrame(d:Float)=GradientDrawable(GradientDrawable.Orientation.TOP_BOTTOM,
        intArrayOf(0xff30354e.toInt(),0xff131b30.toInt())).apply{
        cornerRadius=17*d
        setStroke(max(1,d.roundToInt()),0xff727c99.toInt())
    }
    fun boss(d:Float,active:Boolean)=GradientDrawable(GradientDrawable.Orientation.TOP_BOTTOM,
        if(active)intArrayOf(0xff553e72.toInt(),0xff27223d.toInt())
        else intArrayOf(0xff34304b.toInt(),0xff171b2e.toInt())).apply{
        cornerRadius=15*d
        setStroke(max(1,(1.4f*d).roundToInt()),if(active)0xffffd479.toInt() else 0xffa58ab4.toInt())
    }
    fun scenery(context:Context):Bitmap?=runCatching{
        context.assets.open("castle/ribbon_scenery.png").use{BitmapFactory.decodeStream(it)}
    }.getOrNull()
}

/** Native, scalable emblem for worlds without individual reference artwork. */
internal class RibbonEmblem(context:Context,private val number:Int,private val world:Int,
    private val available:Boolean,private val focus:Boolean):View(context){
    private val p=Paint(Paint.ANTI_ALIAS_FLAG)
    private val path=Path()
    private val r=RectF()
    init{importantForAccessibility=IMPORTANT_FOR_ACCESSIBILITY_NO}
    override fun onDraw(c:Canvas){
        val w=width.toFloat();val h=height.toFloat()
        if(w<=0||h<=0)return
        val cx=w*.5f
        val boss=number==0
        val accent=if(focus)0xffffd574.toInt() else if(boss)0xffb29bd4.toInt() else 0xff8995b5.toInt()
        if(focus){
            p.shader=RadialGradient(cx,h*.62f,max(1f,w*.48f),0xaaffc456.toInt(),0x00ffc456,Shader.TileMode.CLAMP)
            c.drawRect(0f,0f,w,h,p);p.shader=null
        }
        // Separate small door; never stretch an illustration around the whole map.
        path.reset();path.moveTo(w*.08f,h*.96f);path.lineTo(w*.08f,h*.56f)
        path.cubicTo(w*.08f,h*.12f,w*.29f,h*.04f,cx,h*.04f)
        path.cubicTo(w*.71f,h*.04f,w*.92f,h*.12f,w*.92f,h*.56f)
        path.lineTo(w*.92f,h*.96f);path.close()
        p.shader=LinearGradient(0f,0f,0f,h,0xff44485f.toInt(),0xff131b2b.toInt(),Shader.TileMode.CLAMP)
        c.drawPath(path,p);p.shader=null;p.style=Paint.Style.STROKE
        p.color=accent;p.strokeWidth=max(1f,w*.025f);c.drawPath(path,p);p.style=Paint.Style.FILL
        p.color=if(available)0xff252338.toInt() else 0xff141923.toInt()
        r.set(w*.20f,h*.25f,w*.80f,h*.94f);c.drawRoundRect(r,w*.12f,w*.12f,p)
        if(boss){
            p.color=0xff746594.toInt()
            path.reset();path.moveTo(cx,h*.14f);path.quadTo(w*.23f,h*.36f,w*.22f,h*.94f)
            path.lineTo(w*.78f,h*.94f);path.quadTo(w*.77f,h*.36f,cx,h*.14f);path.close()
            c.drawPath(path,p);p.color=0xff1a172c.toInt()
            c.drawOval(w*.36f,h*.36f,w*.64f,h*.73f,p)
            p.color=accent;c.drawCircle(cx,h*.81f,h*.05f,p)
        }else{
            val symbols=listOf("♪","♫","♩","♬","♯","♭","♫","♪","♬","♩","♫","♛")
            p.color=if(available)0xfff0d7a1.toInt() else 0xff8991a5.toInt()
            p.typeface=Typeface.create("serif",Typeface.BOLD);p.textAlign=Paint.Align.CENTER
            p.textSize=h*.50f;c.drawText(symbols[(world-1).coerceIn(0,11)],cx,h*.82f,p)
            r.set(cx-w*.14f,0f,cx+w*.14f,h*.29f)
            p.color=if(focus)0xffffd67f.toInt() else 0xffd0b38c.toInt();c.drawRoundRect(r,5f,5f,p)
            p.color=ReferenceCastleStyle.ink;p.typeface=Typeface.DEFAULT_BOLD
            p.textSize=h*.21f;c.drawText(number.toString(),cx,r.centerY()-(p.ascent()+p.descent())/2,p)
        }
        if(!available){
            val z=h*.19f;val x=cx-z/2;val y=h*.69f
            p.color=0xffffd68b.toInt();p.style=Paint.Style.STROKE;p.strokeWidth=max(1f,z*.13f)
            c.drawRoundRect(x+z*.22f,y-z*.40f,x+z*.78f,y+z*.25f,z*.2f,z*.2f,p)
            p.style=Paint.Style.FILL;c.drawRoundRect(x,y,x+z,y+z*.76f,z*.12f,z*.12f,p)
        }
    }
}

/** Real native lesson/guardian children, independently measured; no painted-in text or click targets. */
internal class RibbonSection(context:Context,val world:Int,private val scenery:Bitmap?,
    private val mascot:Bitmap?):ViewGroup(context){
    private data class Slot(val side:Int,val view:View)
    private data class Box(val x:Int,val y:Int,val w:Int,val h:Int)
    private val slots=ArrayList<Slot>()
    private val boxes=ArrayList<Box>()
    private val p=Paint(Paint.ANTI_ALIAS_FLAG or Paint.FILTER_BITMAP_FLAG)
    private val path=Path()
    private val dst=RectF()
    private val d=resources.displayMetrics.density
    private fun dp(v:Int)=(v*d).roundToInt()
    init{tag="ribbon-world-"+world;setWillNotDraw(false);clipChildren=false}
    fun append(view:View,side:Int){
        require(side in -1..1)
        slots.add(Slot(side,view));addView(view,LayoutParams(-2,-2))
    }
    override fun onMeasure(wSpec:Int,hSpec:Int){
        val w=MeasureSpec.getSize(wSpec).coerceAtLeast(1)
        boxes.clear()
        var y=dp(12)
        var leftBottom=0;var rightBottom=0
        for(i in slots.indices){
            val slot=slots[i]
            val centered=slot.side==0
            val fraction=if(i==0).84f else if(centered).65f else .43f
            val cw=(w*fraction).roundToInt().coerceAtLeast(1)
            val x=if(centered)(w-cw)/2 else (w*(if(slot.side<0).045f else .525f)).roundToInt()
            val v=slot.view
            v.measure(MeasureSpec.makeMeasureSpec(cw,MeasureSpec.EXACTLY),
                MeasureSpec.makeMeasureSpec(0,MeasureSpec.UNSPECIFIED))
            if(i>0){
                val prev=boxes.last();val oldSide=slots[i-1].side
                y=if(centered||oldSide==0||oldSide==slot.side)prev.y+prev.h+dp(28)
                else prev.y+max(dp(67),prev.h/2+dp(14))
            }
            if(centered)y=max(y,max(leftBottom,rightBottom)+dp(14))
            else y=max(y,(if(slot.side<0)leftBottom else rightBottom)+dp(12))
            val ch=v.measuredHeight
            boxes.add(Box(x,y,cw,ch))
            if(centered){leftBottom=y+ch;rightBottom=y+ch}
            else if(slot.side<0)leftBottom=y+ch else rightBottom=y+ch
        }
        setMeasuredDimension(w,max(leftBottom,rightBottom)+dp(if(mascot!=null)100 else 38))
    }
    override fun onLayout(changed:Boolean,l:Int,t:Int,r:Int,b:Int){
        for(i in boxes.indices){val q=boxes[i];slots[i].view.layout(q.x,q.y,q.x+q.w,q.y+q.h)}
    }
    private fun stairs(c:Canvas,x0:Float,y0:Float,x1:Float,y1:Float){
        val n=max(5,ceil(abs(y1-y0)/(8*d)).toInt())
        val lean=if(x1>=x0)1f else -1f
        val tread=max(15*d,abs(x1-x0)/n+12*d)
        for(j in 0..n){
            val f=j.toFloat()/n;val x=x0+(x1-x0)*f;val y=y0+(y1-y0)*f
            p.color=0xff293144.toInt();c.drawRect(x-tread/2,y,x+tread/2,y+5*d,p)
            p.color=0xff858399.toInt()
            path.reset();path.moveTo(x-tread/2,y);path.lineTo(x+tread/2,y)
            path.lineTo(x+tread/2+lean*3*d,y-4*d);path.lineTo(x-tread/2+lean*3*d,y-4*d);path.close()
            c.drawPath(path,p);p.color=0xffdbac65.toInt();c.drawRect(x-2*d,y-3*d,x+2*d,y-d,p)
        }
    }
    override fun onDraw(c:Canvas){
        super.onDraw(c)
        val w=width.toFloat();val h=height.toFloat()
        if(w<=0||h<=0)return
        p.shader=LinearGradient(0f,0f,0f,h,intArrayOf(RibbonStyle.color(world),
            RibbonStyle.color(world),RibbonStyle.color(world+1)),floatArrayOf(0f,.65f,1f),Shader.TileMode.CLAMP)
        c.drawRect(0f,0f,w,h,p);p.shader=null
        // Feathered outer scenery crops preserve their aspect ratio; no giant frame.
        scenery?.let{ art->
            val sw=art.width/2;val edge=w*.15f
            val th=edge*art.height/sw
            val stride=th*.88f
            var y=-th*.1f
            p.alpha=125
            while(y<h){
                dst.set(0f,y,edge,y+th);c.drawBitmap(art,Rect(0,0,sw,art.height),dst,p)
                dst.set(w-edge,y,w,y+th);c.drawBitmap(art,Rect(sw,0,art.width,art.height),dst,p)
                y+=stride
            }
            p.alpha=255
        }
        // Quiet middle and tiny distant sparks, not a bright busy painting behind labels.
        for(i in 0..36){
            val x=w*(.16f+((i*73+world*17)%67)/100f)
            val y=h*((i*113+world*31)%997)/997f
            p.color=0x44e5bd75;c.drawCircle(x,y,(.7f+(i%3)*.35f)*d,p)
        }
        if(boxes.isNotEmpty()){
            val first=boxes.first()
            stairs(c,w/2,0f,first.x+first.w/2f,first.y+first.h/2f)
            for(i in 0 until boxes.lastIndex){
                val a=boxes[i];val b=boxes[i+1]
                stairs(c,a.x+a.w/2f,a.y+a.h*.48f,b.x+b.w/2f,b.y+b.h*.48f)
            }
            val last=boxes.last()
            stairs(c,last.x+last.w/2f,last.y+last.h*.55f,w/2,h)
        }
        mascot?.let{b->
            val mw=min(w*.24f,dp(100).toFloat());val mh=mw*b.height/b.width
            val y=h-dp(7)-mh
            dst.set(dp(8).toFloat(),y,dp(8)+mw,y+mh)
            p.color=Color.WHITE;c.drawBitmap(b,null,dst,p)
        }
    }
}
