package ru.keyquest.app

import android.animation.ValueAnimator
import android.content.Context
import android.os.Build
import android.view.View
import android.view.animation.DecelerateInterpolator

/** Cosmetic, one-shot animations. No timers, progress writes or MIDI callbacks. */
object QuestEffects {
    private const val PREFS="keyquest_visual_effects"
    private const val KEY="enabled"
    fun enabled(context:Context)=context.getSharedPreferences(PREFS,Context.MODE_PRIVATE).getBoolean(KEY,true)
    fun setEnabled(context:Context,value:Boolean){
        context.getSharedPreferences(PREFS,Context.MODE_PRIVATE).edit().putBoolean(KEY,value).apply()
    }
    fun allowed(context:Context)=enabled(context)&&(Build.VERSION.SDK_INT<26||ValueAnimator.areAnimatorsEnabled())
    fun reset(view:View){
        view.animate().cancel()
        view.alpha=1f;view.translationY=0f;view.scaleX=1f;view.scaleY=1f
    }
    private fun play(view:View,scale:Float,alpha:Float,dy:Float,duration:Long){
        reset(view)
        if(!allowed(view.context)||!view.isAttachedToWindow)return
        view.alpha=alpha;view.scaleX=scale;view.scaleY=scale;view.translationY=dy
        view.animate().alpha(1f).scaleX(1f).scaleY(1f).translationY(0f)
            .setDuration(duration).setInterpolator(DecelerateInterpolator()).start()
    }
    fun entrance(view:View)=play(view,.98f,.8f,6f*view.resources.displayMetrics.density,220L)
    fun answer(view:View,correct:Boolean)=play(view,if(correct).90f else .97f,.88f,0f,180L)
    fun reward(view:View)=play(view,.94f,.75f,0f,320L)
}
