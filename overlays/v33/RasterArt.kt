package ru.keyquest.app

import android.content.Context
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.graphics.Color
import android.graphics.drawable.BitmapDrawable
import android.graphics.drawable.Drawable
import android.graphics.drawable.GradientDrawable
import android.util.LruCache
import android.view.Gravity
import android.view.View
import android.widget.ImageView
import android.widget.FrameLayout
import android.widget.TextView
import android.graphics.Typeface
import android.view.ViewGroup
import kotlin.math.roundToInt

/** Generated artwork is packaged as local JPEGs; labels and state remain native. */
object RasterArt {
    private val cache=object:LruCache<String,Bitmap>(12*1024){
        override fun sizeOf(key:String,value:Bitmap)=(value.allocationByteCount/1024).coerceAtLeast(1)
    }
    fun bitmap(context:Context,name:String):Bitmap?{
        cache.get(name)?.let{return it}
        return try{
            context.assets.open("art_v33/"+name+".jpg").use{stream->
                BitmapFactory.decodeStream(stream)?.also{cache.put(name,it)}
            }
        }catch(e:java.io.IOException){null}
    }
    fun backdrop(context:Context,light:Boolean):Drawable{
        // Quiet light theme; no stone wall, arches or window layer in either theme.
        if(!light)bitmap(context,"background")?.let{return BitmapDrawable(context.resources,it).apply{gravity=Gravity.FILL;isFilterBitmap=true}}
        return GradientDrawable(GradientDrawable.Orientation.TOP_BOTTOM,
            if(light)intArrayOf(0xfffaf4e9.toInt(),0xffe6d9c3.toInt())
            else intArrayOf(0xff111a30.toInt(),0xff111529.toInt(),0xff1a2440.toInt()))
    }
    fun illustration(context:Context,scene:VisualScene):ImageView?{
        val image=bitmap(context,scene.kind)?:return null
        return ImageView(context).apply{
            setImageBitmap(image);adjustViewBounds=true;scaleType=ImageView.ScaleType.FIT_CENTER
            importantForAccessibility=View.IMPORTANT_FOR_ACCESSIBILITY_NO
            // The native caption immediately after this image provides the accessible description.
        }
    }
    fun mentor(context:Context):View{
        val image=bitmap(context,"mentor")?:return CatMentor(context,0)
        return ImageView(context).apply{setImageBitmap(image);scaleType=ImageView.ScaleType.FIT_CENTER;importantForAccessibility=View.IMPORTANT_FOR_ACCESSIBILITY_NO}
    }
    /** The reference art for positions 2..10 depicts locks; never use those pictures for open lessons. */
    fun gate(context:Context,position:Int,open:Boolean,focus:Boolean):View{
        val n=position.coerceIn(1,10)
        val asset=if(open)1 else if(n==1)2 else n
        val image=bitmap(context,"gate_"+asset)?:return PaintedGate(context,n,open,0,focus)
        val density=context.resources.displayMetrics.density
        fun dp(v:Int)=(v*density).roundToInt()
        return FrameLayout(context).apply{
            importantForAccessibility=View.IMPORTANT_FOR_ACCESSIBILITY_NO_HIDE_DESCENDANTS
            addView(ImageView(context).apply{
                setImageBitmap(image);scaleType=ImageView.ScaleType.FIT_XY
                alpha=if(open&&!focus).90f else 1f
                importantForAccessibility=View.IMPORTANT_FOR_ACCESSIBILITY_NO
            },FrameLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT,ViewGroup.LayoutParams.MATCH_PARENT))
            // The original reference has a small numbered plaque. Replace its numeral if
            // the common unlocked illustration is reused for another local lesson number.
            if(asset!=n){
                val badge=TextView(context).apply{
                    text=n.toString();textSize=13f;gravity=Gravity.CENTER
                    setTextColor(0xff36271c.toInt());typeface=Typeface.DEFAULT_BOLD
                    background=CastleSkin.panel(0xffe2b971.toInt(),0xffb6884b.toInt(),true,dp(5).toFloat())
                    importantForAccessibility=View.IMPORTANT_FOR_ACCESSIBILITY_NO
                }
                addView(badge,FrameLayout.LayoutParams(dp(35),dp(24),Gravity.TOP or Gravity.CENTER_HORIZONTAL))
            }
        }
    }
}
