from pathlib import Path
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
tests=root/"app/src/androidTest/java/ru/keyquest/app"

def patch(path,old,new):
    s=path.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(path),old[:150],s.count(old))
    path.write_text(s.replace(old,new),encoding="utf-8")

# HorizontalScrollView measures its child with an unspecified width. Give the
# canvas its own intrinsic width during measurement, not after layout.
p=app/"PatternView.kt"
patch(p,'''    private val score=ScoreCanvas(context,bars,showMeter)
    private val zoomFactor=zoom.coerceIn(1f,2f)''','''    private val score=ScoreCanvas(context,bars,showMeter,zoom.coerceIn(1f,2f))''')
patch(p,'android.widget.FrameLayout.LayoutParams(1,android.view.ViewGroup.LayoutParams.MATCH_PARENT)','android.widget.FrameLayout.LayoutParams(android.view.ViewGroup.LayoutParams.WRAP_CONTENT,android.view.ViewGroup.LayoutParams.MATCH_PARENT)')
patch(p,'''    override fun onSizeChanged(w:Int,h:Int,oldw:Int,oldh:Int){super.onSizeChanged(w,h,oldw,oldh);val target=maxOf(w,ceil(h*score.logicalWidth/score.logicalHeight*zoomFactor).toInt());if(score.layoutParams.width!=target){score.layoutParams=score.layoutParams.apply{width=target}}}
''','')
patch(p,'private class ScoreCanvas(context:Context,private val bars:List<ScoreBar>,private val showMeter:Boolean):View(context){','private class ScoreCanvas(context:Context,private val bars:List<ScoreBar>,private val showMeter:Boolean,private val zoomFactor:Float):View(context){')
patch(p,'    val logicalHeight=bottoms.last()+below.last()','''    val logicalHeight=bottoms.last()+below.last()
    override fun onMeasure(widthMeasureSpec:Int,heightMeasureSpec:Int){
        val naturalHeight=maxOf(suggestedMinimumHeight,ceil(160f*resources.displayMetrics.density*bars.size).toInt())
        val height=if(View.MeasureSpec.getMode(heightMeasureSpec)==View.MeasureSpec.UNSPECIFIED)
            naturalHeight else View.getDefaultSize(naturalHeight,heightMeasureSpec)
        val desiredWidth=maxOf(suggestedMinimumWidth,ceil(height*logicalWidth/logicalHeight*zoomFactor).toInt())
        setMeasuredDimension(View.resolveSize(desiredWidth,widthMeasureSpec),height)
    }''')
# Keep the engraving algorithm, note data, and MIDI checks intact.
p=tests/"NotationInstrumentedTest.kt"
patch(p,'''            repeat(2){v.measure(View.MeasureSpec.makeMeasureSpec(w,View.MeasureSpec.EXACTLY),View.MeasureSpec.makeMeasureSpec(h,View.MeasureSpec.EXACTLY));v.layout(0,0,w,h)}
            assertTrue(v.getChildAt(0).width>w)
            val image=Bitmap.createBitmap(w,h,Bitmap.Config.ARGB_8888);v.draw(Canvas(image));assertTrue(image.getPixel(w/2,h/2)!=0)
            v.scrollTo(v.getChildAt(0).width,0);assertTrue(v.scrollX>0);image.recycle()''','''            fun layoutAt(width:Int,height:Int){
                v.measure(View.MeasureSpec.makeMeasureSpec(width,View.MeasureSpec.EXACTLY),View.MeasureSpec.makeMeasureSpec(height,View.MeasureSpec.EXACTLY))
                v.layout(0,0,width,height)
            }
            layoutAt(w,h)
            val childWidth=v.getChildAt(0).width
            assertTrue("First layout must measure the full score: $childWidth > $w",childWidth>w)
            assertTrue("Can scroll toward end",v.canScrollHorizontally(1))
            val image=Bitmap.createBitmap(w,h,Bitmap.Config.ARGB_8888)
            try{
                v.draw(Canvas(image));assertTrue("Score draws on first layout",image.getPixel(w/2,h/2)!=0)
                v.scrollTo(childWidth,0)
                assertEquals("End of score",childWidth-w,v.scrollX)
                assertTrue("Can scroll toward start",v.canScrollHorizontally(-1))
                assertFalse("No scrolling beyond end",v.canScrollHorizontally(1))
                v.draw(Canvas(image));assertTrue("Score draws at end",image.getPixel(w/2,h/2)!=0)
                v.scrollTo(0,0);assertEquals(0,v.scrollX)
                layoutAt(w,h/2)
                assertTrue("Width follows the new height",v.getChildAt(0).width<childWidth)
                layoutAt(childWidth*2,h)
                assertEquals("Short score fills a wide viewport",childWidth*2,v.getChildAt(0).width)
                assertFalse(v.canScrollHorizontally(1))
            }finally{image.recycle()}''')
# The old test predates the four-tab navigation introduced in v3.
# Click the actual accessible parent of each tab, not its nested label.
p=tests/"NavigationInstrumentedTest.kt"
p.write_text('''package ru.keyquest.app

import android.content.Intent
import android.view.View
import android.view.ViewGroup
import android.widget.TextView
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith

@RunWith(AndroidJUnit4::class)
class NavigationInstrumentedTest {
    private fun allViews(v: View): Sequence<View> = sequence {
        yield(v)
        if(v is ViewGroup) for(i in 0 until v.childCount) yieldAll(allViews(v.getChildAt(i)))
    }
    @Test fun principalScreensOpenAndReturn(){
        val ins=InstrumentationRegistry.getInstrumentation()
        val activity=ins.startActivitySync(Intent(ins.targetContext,MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)) as MainActivity
        fun views()=allViews(activity.window.decorView)
        fun selected(tab:String)=views().any{it.contentDescription?.toString()=="$tab, выбранный раздел"}
        fun tab(tab:String){
            val target=views().firstOrNull{it.isClickable&&it.contentDescription?.toString()==tab}
            assertNotNull("Navigation tab: $tab",target)
            assertTrue("Open tab: $tab",target!!.performClick())
            assertTrue("Selected tab: $tab",selected(tab))
        }
        fun title(value:String){assertTrue("Screen text: $value",views().filterIsInstance<TextView>().any{it.text.toString()==value})}
        fun button(value:String){
            val target=views().filterIsInstance<TextView>().firstOrNull{it.isClickable&&it.text.toString()==value}
            assertNotNull("Button: $value",target)
            assertTrue("Click: $value",target!!.performClick())
        }
        fun main(action:()->Unit){ins.runOnMainSync{action()};ins.waitForIdleSync()}
        fun returnHome(){
            // Secondary screens may return via their parent tab before home.
            repeat(3){if(!selected("Учиться"))activity.onBackPressed()}
            assertTrue("Return to learning home",selected("Учиться"))
        }
        try{
            main{
                assertTrue(selected("Учиться"))
                tab("Миры");title("Миры")
                tab("Практика");title("Практика")
                tab("Профиль");title("Профиль")
                tab("Учиться");title("Учиться")
            }
            main{tab("Практика");button("Слух, ритм и техника");title("Музыкальная лаборатория");returnHome()}
            main{tab("Практика");button("Репертуар и студия");title("Музыкальная студия");returnHome()}
            main{tab("Профиль");button("Мой Casio · справочник");title("Мой Casio WK-240");returnHome()}
            main{tab("Профиль");button("Оформление и доступность");title("Оформление и доступность");returnHome()}
            main{tab("Профиль");button("Дополнительные материалы");button("Все учебные темы");title("Академия");returnHome()}
        }finally{ins.runOnMainSync{activity.finish()}}
    }
}
''',encoding="utf-8")
gradle=root/"app/build.gradle.kts"
patch(gradle,'versionName = "3.8.19-profile-backup"','versionName = "3.8.20-navigation-score"')
patch(gradle,"versionCode = 45","versionCode = 46")
print("3.8.20: intrinsic score measurement and current four-tab navigation tests.")
