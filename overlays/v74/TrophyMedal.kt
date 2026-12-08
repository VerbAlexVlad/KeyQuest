package ru.keyquest.app

import android.content.Context
import android.graphics.*
import android.view.View
import kotlin.math.*

/** Pure display arithmetic: never writes experience or changes progression. */
object RewardPresentation {
    fun levelProgress(xp:Int):Int = xp.coerceAtLeast(0)%100
    fun toNextLevel(xp:Int):Int = 100-levelProgress(xp)
    fun worldMedal(mastered:Int,wins:Int,total:Int,bosses:Int):Boolean =
        total>0&&bosses>0&&mastered==total&&wins==bosses
}
class TrophyMedal(context:Context,val world:Int,val earned:Boolean,val tier:Int=0):View(context){
    init{
        require(world in 1..12 && tier in 0..3)
        tag="trophy-medal-"+world+"-"+tier
        importantForAccessibility=IMPORTANT_FOR_ACCESSIBILITY_NO
    }
    private val theme=WorldAtmosphere.forWorld(world)
    private val p=Paint(Paint.ANTI_ALIAS_FLAG)
    override fun onDraw(canvas:Canvas){
        super.onDraw(canvas)
        val scale=min(width,height)/100f
        if(scale<=0f)return
        canvas.save()
        canvas.translate((width-100*scale)/2,(height-100*scale)/2);canvas.scale(scale,scale)
        val edge=if(earned)theme.accent else 0xff8a94a5.toInt()
        val dark=if(earned)theme.bottom else 0xff252d3b.toInt()
        val ribbon=Path().apply{
            moveTo(29f,54f);lineTo(17f,91f);lineTo(34f,84f);lineTo(44f,96f);lineTo(54f,63f);close()
            moveTo(71f,54f);lineTo(83f,91f);lineTo(66f,84f);lineTo(56f,96f);lineTo(46f,63f);close()
        }
        p.style=Paint.Style.FILL;p.color=dark;canvas.drawPath(ribbon,p)
        p.color=edge;p.style=Paint.Style.STROKE;p.strokeWidth=1.5f;canvas.drawPath(ribbon,p)
        p.style=Paint.Style.FILL
        p.shader=RadialGradient(36f,30f,58f,edge,dark,Shader.TileMode.CLAMP)
        canvas.drawCircle(50f,46f,37f,p);p.shader=null
        p.color=edge;p.style=Paint.Style.STROKE;p.strokeWidth=2f;canvas.drawCircle(50f,46f,35f,p)
        p.strokeWidth=1f;canvas.drawCircle(50f,46f,29f,p)
        p.style=Paint.Style.FILL;p.color=dark;canvas.drawCircle(50f,46f,25f,p)
        p.color=edge;p.textAlign=Paint.Align.CENTER;p.typeface=Typeface.DEFAULT_BOLD
        p.textSize=29f
        val motif=if(earned)listOf("✦","♪","◷","Ⅱ","♮","♫","≈","✧","♯","≋","✺","★")[world-1] else "?"
        canvas.drawText(motif,50f,56f,p)
        if(tier>0){
            p.textSize=11f
            canvas.drawText("★".repeat(tier),50f,76f,p)
        }else{
            p.textSize=11f;canvas.drawText(world.toString(),50f,76f,p)
        }
        if(earned){
            p.color=0xffb5dfb1.toInt();canvas.drawCircle(79f,75f,10f,p)
            p.color=0xff23392d.toInt();p.textSize=14f;canvas.drawText("✓",79f,80f,p)
        }
        canvas.restore()
    }
}
