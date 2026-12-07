package ru.keyquest.app

import android.graphics.Bitmap
import android.graphics.Canvas
import android.view.View
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith

@RunWith(AndroidJUnit4::class)
class CastleSceneryTest {
    @Test fun gatesAndRoomsDrawAtDifferentWidths(){
        val inst=InstrumentationRegistry.getInstrumentation()
        inst.runOnMainSync{
            val ctx=inst.targetContext
            fun hash(v:View,w:Int,h:Int):Int{
                v.measure(View.MeasureSpec.makeMeasureSpec(w,View.MeasureSpec.EXACTLY),View.MeasureSpec.makeMeasureSpec(h,View.MeasureSpec.EXACTLY))
                v.layout(0,0,w,h)
                val image=Bitmap.createBitmap(w,h,Bitmap.Config.ARGB_8888)
                v.draw(Canvas(image))
                assertEquals(View.IMPORTANT_FOR_ACCESSIBILITY_NO,v.importantForAccessibility)
                assertNotEquals(0,image.getPixel(w/2,h/2))
                val pixels=IntArray(w*h);image.getPixels(pixels,0,w,0,0,w,h);image.recycle();return pixels.contentHashCode()
            }
            for(w in listOf(160,320)){
                val gates=(1..10).map{hash(PaintedGate(ctx,it,true,1,it==1),w,112)}
                assertEquals(10,gates.distinct().size)
                val rooms=(0..3).map{hash(RoomPortrait(ctx,it),w,142)}
                assertEquals(4,rooms.distinct().size)
                assertNotEquals(hash(PaintedGate(ctx,1,false,0,false),w,112),hash(PaintedGate(ctx,1,true,3,true),w,112))
                assertEquals(3,(0..2).map{hash(CatMentor(ctx,it),w,110)}.distinct().size)
                val c=CatMentor(ctx,0);val before=hash(c,w,110);c.setExpression(1);assertNotEquals(before,hash(c,w,110))
            }
        }
    }
    @Test fun backgroundsKeepAnOpaqueCenter(){
        val inst=InstrumentationRegistry.getInstrumentation()
        inst.runOnMainSync{
            for(light in listOf(true,false))for(room in listOf("home","world","practiceTab","profileTab")){
                val b=Bitmap.createBitmap(360,760,Bitmap.Config.ARGB_8888)
                PaintedHall(light,room).apply{setBounds(0,0,360,760)}.draw(Canvas(b))
                assertEquals(255,android.graphics.Color.alpha(b.getPixel(180,380)));b.recycle()
            }
        }
    }
}
