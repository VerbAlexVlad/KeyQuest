package ru.keyquest.app

import android.animation.ValueAnimator
import android.content.Context
import android.graphics.Canvas
import android.graphics.Paint
import android.graphics.RadialGradient
import android.graphics.Rect
import android.graphics.Shader
import android.os.Build
import android.os.PowerManager
import android.view.View
import kotlin.math.PI
import kotlin.math.sin

/** Purely cosmetic. No timers in the learning engine and no persisted progress changes. */
internal object AcademyMotion {
    private const val PREFS="academy_visual_preferences"
    private const val KEY="magic_enabled"
    fun requested(context:Context):Boolean=
        context.getSharedPreferences(PREFS,Context.MODE_PRIVATE).getBoolean(KEY,true)
    fun setRequested(context:Context,value:Boolean){
        context.getSharedPreferences(PREFS,Context.MODE_PRIVATE).edit().putBoolean(KEY,value).apply()
    }
    fun shouldAnimate(requested:Boolean,systemEnabled:Boolean,powerSaving:Boolean,attached:Boolean,shown:Boolean,focused:Boolean,visible:Boolean):Boolean=
        requested&&systemEnabled&&!powerSaving&&attached&&shown&&focused&&visible
    fun allowed(context:Context):Boolean{
        val system=Build.VERSION.SDK_INT<26||ValueAnimator.areAnimatorsEnabled()
        val saver=(context.getSystemService(Context.POWER_SERVICE) as? PowerManager)?.isPowerSaveMode==true
        return requested(context)&&system&&!saver
    }
    fun wave(elapsed:Long,period:Long=2800L):Float{
        require(period>0L)
        val position=((elapsed%period)+period)%period
        return ((1.0-cosWave(position.toDouble()/period))/2.0).toFloat()
    }
    private fun cosWave(fraction:Double)=kotlin.math.cos(2.0*PI*fraction)
}

/** A single scene-level paint pass: no per-node animator, bitmap or delayed transition. */
internal class AcademyMagicEffects {
    private val paint=Paint(Paint.ANTI_ALIAS_FLAG)
    private val gold=RadialGradient(0f,0f,1f,0xCCFFD36D.toInt(),0x00FFD36D,Shader.TileMode.CLAMP)
    private val blue=RadialGradient(0f,0f,1f,0xAA35C8FF.toInt(),0x0035C8FF,Shader.TileMode.CLAMP)
    private val purple=RadialGradient(0f,0f,1f,0xAAA15CFF.toInt(),0x00A15CFF,Shader.TileMode.CLAMP)
    private val victory=RadialGradient(0f,0f,1f,0xAA85D84C.toInt(),0x0085D84C,Shader.TileMode.CLAMP)
    private val visible=Rect()
    private val guardianStates=mutableMapOf<Int,GuardianState>()
    var focusedLesson:Int?=null
        set(value){require(value==null||value in 1..10);field=value}
    fun setGuardian(tier:Int,state:GuardianState){
        require(tier in 1..3)
        guardianStates[tier]=state
    }
    private fun halo(canvas:Canvas,x:Float,y:Float,rx:Float,ry:Float,shader:Shader,alpha:Int){
        if(rx<=0||ry<=0)return
        if(x+rx<visible.left||x-rx>visible.right||y+ry<visible.top||y-ry>visible.bottom)return
        val save=canvas.save()
        canvas.translate(x,y)
        canvas.scale(rx,ry)
        paint.shader=shader
        paint.alpha=alpha.coerceIn(0,255)
        canvas.drawCircle(0f,0f,1f,paint)
        paint.shader=null
        paint.alpha=255
        canvas.restoreToCount(save)
    }
    private fun spark(canvas:Canvas,x:Float,y:Float,r:Float,alpha:Int){
        if(!visible.contains(x.toInt(),y.toInt()))return
        paint.color=QuestDesign.glow
        paint.alpha=alpha.coerceIn(0,255)
        canvas.drawCircle(x,y,r,paint)
        paint.alpha=255
    }
    fun draw(scene:AcademySceneView,canvas:Canvas,elapsed:Long,moving:Boolean){
        if(!scene.getLocalVisibleRect(visible)||scene.width<=0||scene.height<=0)return
        val wave=if(moving)AcademyMotion.wave(elapsed) else .55f
        val width=scene.width.toFloat()
        val height=scene.height.toFloat()
        // Crystal locations are artistic anchors on the first world background.
        halo(canvas,.19f*width,.59f*height,width*.14f,width*.16f,blue,(42+32*wave).toInt())
        halo(canvas,.19f*width,.29f*height,width*.15f,width*.14f,purple,(44+30*(1-wave)).toInt())
        focusedLesson?.let{lesson->
            val node=scene.findViewWithTag<View>("world-route-node-"+lesson)
            if(node!=null&&node.width>0){
                val x=(node.left+node.right)/2f
                val y=(node.top+node.bottom)/2f
                halo(canvas,x,y,node.width*.72f,node.height*.86f,gold,(135+85*wave).toInt())
                // A few restrained drifting points at the current lesson perimeter.
                if(moving){
                    for(i in 0 until 6){
                        val f=((elapsed%4200L)/4200f+i/6f)%1f
                        val direction=if(i%2==0)1f else -1f
                        val px=x+direction*(node.width*.50f+width*.015f*(1+sin((f*PI*2).toDouble()).toFloat()))
                        val py=y+node.height*.55f-f*node.height*1.1f
                        val a=(125*sin(f*PI).toFloat()).toInt()
                        spark(canvas,px,py,(width*.0035f).coerceAtLeast(1f),a)
                    }
                }
            }
        }
        for((tier,state) in guardianStates){
            if(state==GuardianState.LOCKED)continue
            val node=scene.findViewWithTag<View>("academy-guardian-node-"+tier)?:continue
            if(node.width<=0)continue
            val x=(node.left+node.right)/2f
            val y=(node.top+node.bottom)/2f
            halo(canvas,x,y,node.width*.68f,node.height*.82f,
                if(state==GuardianState.WON)victory else gold,
                if(state==GuardianState.WON)125 else (105+65*wave).toInt())
        }
    }
}
