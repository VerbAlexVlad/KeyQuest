package ru.keyquest.app

import android.content.Context
import android.graphics.*
import android.view.View
import kotlin.math.*

/** A themed portal with a scenic raster backdrop and native state decoration.
 * Decoration is separate from the actual lesson state and accessible card.
 */
class WorldPortalView(context:Context,val world:Int,val lesson:Int,
                      val unlocked:Boolean,val mastered:Boolean,val focus:Boolean):View(context){
    init{
        require(world in 1..12 && lesson in 1..10)
        tag="world-portal-"+world+"-"+lesson
        importantForAccessibility=IMPORTANT_FOR_ACCESSIBILITY_NO
    }
    private val theme=WorldAtmosphere.forWorld(world)
    private val scene=RasterArt.bitmap(context,"world_scene_"+world)
    private val paint=Paint(Paint.ANTI_ALIAS_FLAG or Paint.FILTER_BITMAP_FLAG)
    private fun mix(a:Int,b:Int,t:Float)=Color.rgb(
        (Color.red(a)*(1-t)+Color.red(b)*t).roundToInt(),
        (Color.green(a)*(1-t)+Color.green(b)*t).roundToInt(),
        (Color.blue(a)*(1-t)+Color.blue(b)*t).roundToInt())
    private fun shape(inset:Float):Path{
        val l=37f+inset;val r=143f-inset;val t=11f+inset;val b=111f-inset
        val path=Path()
        when((world-1)%4){
            0->{path.moveTo(l,b);path.lineTo(l,53f);path.quadTo(l,29f,90f,t);path.quadTo(r,29f,r,53f);path.lineTo(r,b);path.close()}
            1->{path.addRoundRect(RectF(l,t,r,b),22f,22f,Path.Direction.CW)}
            2->{path.moveTo(l,b);path.lineTo(l,48f);path.lineTo(90f,t);path.lineTo(r,48f);path.lineTo(r,b);path.close()}
            else->{path.moveTo(l,b);path.lineTo(l,47f);path.cubicTo(l,t,r,t,r,47f);path.lineTo(r,b);path.close()}
        }
        return path
    }
    override fun onDraw(canvas:Canvas){
        super.onDraw(canvas)
        if(width<=0||height<=0)return
        val scale=min(width/180f,height/126f)
        canvas.save()
        canvas.translate((width-180f*scale)/2,(height-126f*scale)/2)
        canvas.scale(scale,scale)
        val accent=if(mastered)0xffb5dfb1.toInt() else if(!unlocked)mix(theme.accent,0xff9297a3.toInt(),.70f) else theme.accent
        val frame=shape(0f);val inside=shape(10f)
        paint.style=Paint.Style.FILL
        paint.shader=LinearGradient(0f,0f,180f,126f,theme.top,theme.bottom,Shader.TileMode.CLAMP)
        canvas.drawRoundRect(RectF(1f,1f,179f,125f),10f,10f,paint)
        paint.shader=null
        scene?.let{bitmap->
            canvas.save()
            val clip=Path().apply{addRoundRect(RectF(2f,2f,178f,124f),9f,9f,Path.Direction.CW)}
            canvas.clipPath(clip)
            val h=bitmap.height
            val crop=(h*180f/126f).roundToInt().coerceIn(1,bitmap.width)
            val offset=((bitmap.width-crop)*(lesson-1)/9f).roundToInt()
            paint.alpha=if(unlocked)165 else 105
            canvas.drawBitmap(bitmap,Rect(offset,0,offset+crop,h),RectF(2f,2f,178f,124f),paint)
            paint.alpha=255
            canvas.restore()
        }
        if(focus||mastered){
            paint.shader=RadialGradient(90f,65f,78f,intArrayOf(accent and 0x00ffffff or 0x50000000,Color.TRANSPARENT),null,Shader.TileMode.CLAMP)
            canvas.drawRect(0f,0f,180f,126f,paint);paint.shader=null
        }
        paint.shader=LinearGradient(37f,15f,143f,112f,accent,mix(theme.bottom,accent,.30f),Shader.TileMode.CLAMP)
        canvas.drawPath(frame,paint);paint.shader=null
        paint.color=if(unlocked)theme.bottom else 0xff171c29.toInt()
        canvas.drawPath(inside,paint)
        if(unlocked){
            canvas.save();canvas.clipPath(inside)
            paint.shader=RadialGradient(90f,70f,54f,intArrayOf(mix(theme.top,accent,if(focus).84f else .50f),theme.bottom),null,Shader.TileMode.CLAMP)
            canvas.drawRect(38f,8f,142f,112f,paint);paint.shader=null
            paint.color=accent;paint.alpha=150
            for(i in 0..5){
                val angle=(i*60+lesson*13)*PI/180
                val x=90f+(cos(angle)*24).toFloat();val y=65f+(sin(angle)*24).toFloat()
                canvas.drawCircle(x,y,1.5f,paint)
            }
            paint.alpha=255;canvas.restore()
        }
        paint.color=accent;paint.style=Paint.Style.STROKE;paint.strokeWidth=1.6f
        canvas.drawPath(frame,paint);canvas.drawPath(inside,paint)
        paint.style=Paint.Style.FILL
        // Every world uses a distinct small native motif; no baked-in lock or numeral.
        if(!unlocked){
            paint.color=accent;paint.style=Paint.Style.STROKE;paint.strokeWidth=3f
            canvas.drawRoundRect(RectF(81f,48f,99f,68f),8f,8f,paint)
            paint.style=Paint.Style.FILL
            canvas.drawRoundRect(RectF(77f,60f,103f,80f),4f,4f,paint)
            paint.color=theme.bottom;canvas.drawCircle(90f,68f,2.5f,paint);canvas.drawRect(89f,69f,91f,75f,paint)
        }else{
            paint.color=accent
            val motif=if(mastered)"✓" else listOf("✦","♪","◷","Ⅱ","♮","♫","≈","✧","♯","≋","✺","★")[world-1]
            paint.textSize=30f;paint.typeface=Typeface.DEFAULT_BOLD;paint.textAlign=Paint.Align.CENTER
            canvas.drawText(motif,90f,76f,paint)
        }
        // Treads and side crystals unify all four silhouettes.
        for(i in 0..2){
            paint.color=mix(theme.bottom,accent,.35f+i*.12f)
            canvas.drawRoundRect(RectF(44f-i*6,110f+i*4,136f+i*6,113f+i*4),1.5f,1.5f,paint)
        }
        paint.color=accent
        for(side in listOf(24f,156f)){
            val crystal=Path().apply{moveTo(side,46f);lineTo(side+5f,55f);lineTo(side,64f);lineTo(side-5f,55f);close()}
            canvas.drawPath(crystal,paint)
        }
        canvas.restore()
    }
}
