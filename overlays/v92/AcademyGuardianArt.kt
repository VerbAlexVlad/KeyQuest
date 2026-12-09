package ru.keyquest.app

import android.content.Context
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.graphics.Canvas
import android.graphics.Paint
import android.graphics.RectF
import android.graphics.RadialGradient
import android.graphics.Shader
import android.view.View
import kotlin.math.min
import ru.keyquest.core.Challenge

/** Visual state only. The existing Game eligibility and victory records remain authoritative. */
internal class AcademyGuardianArt private constructor(private val portraits:List<Bitmap>){
    companion object{
        val names=listOf("boss_guide","boss_octaves","boss_final")
        fun load(context:Context):AcademyGuardianArt?=runCatching{
            AcademyGuardianArt(names.map{name->
                context.assets.open("worlds/sprites/"+name+".webp").use{input->
                    requireNotNull(BitmapFactory.decodeStream(input,null,BitmapFactory.Options().apply{
                        inSampleSize=2
                        inPreferredConfig=Bitmap.Config.ARGB_8888
                    }))
                }
            })
        }.getOrNull()
    }
    fun portrait(tier:Int):Bitmap{
        require(tier in 1..3)
        return portraits[tier-1]
    }
}
internal enum class GuardianState {
    LOCKED, AVAILABLE, WON;
    companion object{
        fun from(eligible:Boolean,won:Boolean)=when{
            won->WON
            eligible->AVAILABLE
            else->LOCKED
        }
    }
}
internal class AcademyGuardianBadge(
    context:Context,private val art:AcademyGuardianArt,
    val challenge:Challenge,val tier:Int,val state:GuardianState
):View(context){
    private val paint=Paint(Paint.ANTI_ALIAS_FLAG or Paint.FILTER_BITMAP_FLAG)
    private val rect=RectF()
    init{
        require(challenge.world==1&&tier in 1..3)
        tag="academy-guardian-"+tier
        importantForAccessibility=IMPORTANT_FOR_ACCESSIBILITY_NO
    }
    override fun onDraw(canvas:Canvas){
        super.onDraw(canvas)
        val size=min(width.toFloat(),height.toFloat())
        if(size<=0f)return
        val x=width/2f
        val y=height/2f
        if(state!=GuardianState.LOCKED){
            val color=if(state==GuardianState.WON)0xAA85D84C.toInt() else 0xAAFFD36D.toInt()
            paint.shader=RadialGradient(x,y,size*.5f,color,0x00000000,Shader.TileMode.CLAMP)
            canvas.drawCircle(x,y,size*.5f,paint)
            paint.shader=null
        }
        val bitmap=art.portrait(tier)
        val scale=min(size*.90f/bitmap.width,size*.90f/bitmap.height)
        val w=bitmap.width*scale
        val h=bitmap.height*scale
        rect.set(x-w/2f,y-h/2f,x+w/2f,y+h/2f)
        paint.alpha=if(state==GuardianState.LOCKED)125 else 255
        canvas.drawBitmap(bitmap,null,rect,paint)
        paint.alpha=255
        if(state==GuardianState.WON){
            paint.color=QuestDesign.play
            paint.style=Paint.Style.STROKE
            paint.strokeWidth=size*.035f
            canvas.drawCircle(x,y,size*.46f,paint)
            paint.style=Paint.Style.FILL
        }
    }
}
