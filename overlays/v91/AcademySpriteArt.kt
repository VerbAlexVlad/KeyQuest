package ru.keyquest.app

import android.content.Context
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.graphics.Canvas
import android.graphics.Paint
import android.graphics.RectF
import android.graphics.Typeface
import android.graphics.drawable.BitmapDrawable
import android.graphics.drawable.Drawable
import android.view.View
import kotlin.math.min

/** Original transparent assets; one decoded set shared by all lesson nodes of a scene. */
internal class AcademySpriteArt private constructor(
    private val locked:Bitmap,
    private val available:Bitmap,
    private val opened:Bitmap,
    private val plaque:Bitmap,
    internal val medallion:Bitmap,
    internal val star:Bitmap
){
    companion object{
        val names=listOf("door_locked","door_available","door_open","plaque","medallion","star")
        fun load(context:Context):AcademySpriteArt?=runCatching{
            val assets=names.map{name->
                context.assets.open("worlds/sprites/"+name+".webp").use{input->
                    requireNotNull(BitmapFactory.decodeStream(input,null,BitmapFactory.Options().apply{
                        inSampleSize=2
                        inPreferredConfig=Bitmap.Config.ARGB_8888
                    }))
                }
            }
            AcademySpriteArt(assets[0],assets[1],assets[2],assets[3],assets[4],assets[5])
        }.getOrNull()
        fun doorName(state:QuestDesign.LessonState):String=when(state){
            QuestDesign.LessonState.LOCKED->"door_locked"
            QuestDesign.LessonState.AVAILABLE->"door_available"
            QuestDesign.LessonState.STARTED,
            QuestDesign.LessonState.COMPLETED,
            QuestDesign.LessonState.THREE_STARS->"door_open"
        }
    }
    fun door(state:QuestDesign.LessonState):Bitmap=when(doorName(state)){
        "door_locked"->locked
        "door_available"->available
        else->opened
    }
    fun plaqueBackground(context:Context,state:QuestDesign.LessonState):Drawable=
        BitmapDrawable(context.resources,plaque).apply{
            setFilterBitmap(true)
            alpha=if(state==QuestDesign.LessonState.LOCKED)210 else 255
        }
}

/** Visual only: the accessible native parent owns all navigation and clicks. */
internal class AcademyPortalBadge(
    context:Context,private val art:AcademySpriteArt,
    val state:QuestDesign.LessonState,val lesson:Int
):View(context){
    private val paint=Paint(Paint.ANTI_ALIAS_FLAG or Paint.FILTER_BITMAP_FLAG)
    private val dest=RectF()
    init{
        require(lesson in 1..10)
        importantForAccessibility=IMPORTANT_FOR_ACCESSIBILITY_NO
        tag="academy-door-"+lesson
    }
    private fun bitmap(canvas:Canvas,bitmap:Bitmap,cx:Float,cy:Float,maxW:Float,maxH:Float){
        val scale=min(maxW/bitmap.width,maxH/bitmap.height)
        val w=bitmap.width*scale
        val h=bitmap.height*scale
        dest.set(cx-w/2f,cy-h/2f,cx+w/2f,cy+h/2f)
        canvas.drawBitmap(bitmap,null,dest,paint)
    }
    override fun onDraw(canvas:Canvas){
        super.onDraw(canvas)
        if(width<=0||height<=0)return
        val w=width.toFloat()
        val h=height.toFloat()
        bitmap(canvas,art.door(state),w*.5f,h*.43f,w*.96f,h*.84f)
        val size=min(w*.64f,h*.40f)
        val centerX=w*.69f
        val centerY=h-size*.5f
        bitmap(canvas,art.medallion,centerX,centerY,size,size)
        paint.color=QuestDesign.ink
        paint.typeface=Typeface.DEFAULT_BOLD
        paint.textAlign=Paint.Align.CENTER
        paint.textSize=size*.48f
        canvas.drawText(lesson.toString(),centerX,centerY-(paint.ascent()+paint.descent())*.5f,paint)
    }
}

internal class AcademyStarStrip(context:Context,private val art:AcademySpriteArt,val earned:Int):View(context){
    private val paint=Paint(Paint.ANTI_ALIAS_FLAG or Paint.FILTER_BITMAP_FLAG)
    private val rect=RectF()
    init{
        require(earned in 0..3)
        importantForAccessibility=IMPORTANT_FOR_ACCESSIBILITY_NO
        tag="academy-stars"
    }
    override fun onDraw(canvas:Canvas){
        super.onDraw(canvas)
        val size=min(height.toFloat(),width/3f)
        if(size<=0f)return
        val start=(width-3*size)/2f
        val top=(height-size)/2f
        for(i in 0..2){
            paint.alpha=if(i<earned)255 else 65
            rect.set(start+i*size,top,start+(i+1)*size,top+size)
            canvas.drawBitmap(art.star,null,rect,paint)
        }
        paint.alpha=255
    }
}
