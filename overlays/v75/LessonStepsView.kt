package ru.keyquest.app

import android.content.Context
import android.graphics.Color
import android.graphics.Typeface
import android.graphics.drawable.GradientDrawable
import android.view.Gravity
import android.view.View
import android.widget.LinearLayout
import android.widget.TextView
import kotlin.math.roundToInt

/** Current location and recorded steps are independent, especially in review mode. */
class LessonStepsView(context:Context,val total:Int,val current:Int,val recorded:Int,
                      accent:Int):LinearLayout(context){
    init{
        require(total>0&&current in 0 until total&&recorded in 0..total)
        orientation=HORIZONTAL;gravity=Gravity.CENTER_VERTICAL
        tag="lesson-steps"
        contentDescription="Шаг "+(current+1)+" из "+total+". Сохранено шагов: "+recorded
        importantForAccessibility=IMPORTANT_FOR_ACCESSIBILITY_YES
        fun dp(n:Int)=(n*resources.displayMetrics.density).roundToInt()
        for(i in 0 until total){
            val active=i==current
            val done=i<recorded
            val segment=TextView(context).apply{
                text=if(done&&!active)"✓ "+(i+1) else (i+1).toString()
                textSize=14f;gravity=Gravity.CENTER
                typeface=Typeface.DEFAULT_BOLD
                setTextColor(if(active||done)0xff142032.toInt() else 0xffe2e8ef.toInt())
                background=GradientDrawable().apply{
                    cornerRadius=dp(8).toFloat()
                    setColor(if(active)accent else if(done)0xffb5dfb1.toInt() else 0xff30394c.toInt())
                    setStroke(dp(1),if(active)accent else 0xff677189.toInt())
                }
                tag="lesson-step-"+(i+1)
                importantForAccessibility=IMPORTANT_FOR_ACCESSIBILITY_NO
            }
            addView(segment,LayoutParams(0,dp(34),1f).apply{if(i>0)marginStart=dp(5)})
        }
    }
}
