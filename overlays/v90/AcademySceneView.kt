package ru.keyquest.app

import android.content.Context
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.graphics.Canvas
import android.graphics.Paint
import android.graphics.Rect
import android.graphics.RectF
import android.view.View
import android.view.ViewGroup
import android.widget.ScrollView
import kotlin.math.roundToInt

/** Single continuous artwork, independently measured native interactive lesson plaques. */
internal class AcademySceneView(context:Context,private val art:Bitmap):ViewGroup(context){
    companion object{
        const val ASSET="worlds/academy_world_01.webp"
        fun load(context:Context):Bitmap?=runCatching{
            context.assets.open(ASSET).use{input->
                BitmapFactory.decodeStream(input,null,BitmapFactory.Options().apply{
                    inSampleSize=2
                    inPreferredConfig=Bitmap.Config.ARGB_8888
                })
            }
        }.getOrNull()
    }
    private val paint=Paint(Paint.ANTI_ALIAS_FLAG or Paint.FILTER_BITMAP_FLAG)
    private val rect=RectF()
    init{
        tag="academy-full-scene"
        setWillNotDraw(false)
        clipChildren=true
        clipToPadding=true
        importantForAccessibility=View.IMPORTANT_FOR_ACCESSIBILITY_NO
    }
    fun addLesson(lesson:Int,node:View){
        require(lesson in 1..10&&findViewWithTag<View>("world-route-node-"+lesson)==null)
        node.tag="world-route-node-"+lesson
        addView(node,LayoutParams(LayoutParams.WRAP_CONTENT,LayoutParams.WRAP_CONTENT))
    }
    override fun onMeasure(widthMeasureSpec:Int,heightMeasureSpec:Int){
        val width=MeasureSpec.getSize(widthMeasureSpec).coerceAtLeast(1)
        val height=(width.toFloat()*AcademySceneLayout.HEIGHT/AcademySceneLayout.WIDTH).roundToInt()
        setMeasuredDimension(width,height)
        for(i in 0 until childCount){
            val child=getChildAt(i)
            val fraction=if(child.tag=="world-route-node-1").56f else .43f
            child.measure(MeasureSpec.makeMeasureSpec((width*fraction).roundToInt().coerceAtLeast(1),MeasureSpec.EXACTLY),
                MeasureSpec.makeMeasureSpec(0,MeasureSpec.UNSPECIFIED))
        }
    }
    override fun onLayout(changed:Boolean,l:Int,t:Int,r:Int,b:Int){
        for(i in 0 until childCount){
            val child=getChildAt(i)
            val index=child.tag.toString().substringAfterLast("-").toInt()
            val anchor=AcademySceneLayout.anchors[index-1].plaque
            val point=AcademySceneLayout.scaled(anchor,width.toFloat())
            val cw=child.measuredWidth
            val ch=child.measuredHeight
            val left=(point.x-cw/2f).roundToInt().coerceIn(0,(width-cw).coerceAtLeast(0))
            val top=(point.y-ch/2f).roundToInt().coerceIn(0,(height-ch).coerceAtLeast(0))
            child.layout(left,top,left+cw,top+ch)
        }
    }
    override fun onDraw(canvas:Canvas){
        super.onDraw(canvas)
        rect.set(0f,0f,width.toFloat(),height.toFloat())
        canvas.drawBitmap(art,null,rect,paint)
    }
    fun scrollToLesson(lesson:Int){
        post{
            if(!isAttachedToWindow)return@post
            val target=findViewWithTag<View>("world-route-node-"+lesson)?:return@post
            var ancestor=parent
            while(ancestor!=null&&ancestor !is ScrollView)ancestor=ancestor.parent
            val scroll=ancestor as? ScrollView?:return@post
            val bounds=Rect(0,0,target.width,target.height)
            scroll.offsetDescendantRectToMyCoords(target,bounds)
            scroll.smoothScrollTo(0,(bounds.centerY()-scroll.height/2).coerceAtLeast(0))
        }
    }
}
