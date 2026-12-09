from pathlib import Path
import shutil
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
tests=root/"app/src/androidTest/java/ru/keyquest/app"
shutil.copyfile("overlays/v93/AcademyMagicEffects.kt",app/"AcademyMagicEffects.kt")

def patch(path,old,new):
    s=path.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(path),old[:150],s.count(old))
    path.write_text(s.replace(old,new),encoding="utf-8")

p=app/"AcademySceneView.kt"
patch(p,"import android.graphics.RectF\n","import android.graphics.RectF\nimport android.os.SystemClock\n")
patch(p,"    private val rect=RectF()",
'''    private val rect=RectF()
    private val visibleForMotion=Rect()
    private val magic=AcademyMagicEffects()
    private val animationStart=SystemClock.uptimeMillis()
    var motionRequested=AcademyMotion.requested(context)
        private set
    fun setMotion(value:Boolean){
        AcademyMotion.setRequested(context,value)
        motionRequested=value
        invalidate()
    }
    fun setFocusedLesson(lesson:Int){
        magic.focusedLesson=lesson
        invalidate()
    }
    fun setGuardianVisual(tier:Int,state:GuardianState){
        magic.setGuardian(tier,state)
        invalidate()
    }
    private fun moving():Boolean{
        // Re-evaluate system animation and battery-saver settings on visible frames.
        return AcademyMotion.shouldAnimate(AcademyMotion.allowed(context),true,false,isAttachedToWindow,
            isShown&&windowVisibility==View.VISIBLE,hasWindowFocus(),getLocalVisibleRect(visibleForMotion))
    }
    override fun onWindowFocusChanged(hasWindowFocus:Boolean){
        super.onWindowFocusChanged(hasWindowFocus)
        if(hasWindowFocus)invalidate()
    }
    override fun onWindowVisibilityChanged(visibility:Int){
        super.onWindowVisibilityChanged(visibility)
        if(visibility==View.VISIBLE)invalidate()
    }
    override fun onAttachedToWindow(){
        super.onAttachedToWindow()
        invalidate()
    }''')
patch(p,"        canvas.drawBitmap(art,null,rect,paint)",
'''        canvas.drawBitmap(art,null,rect,paint)
        val animate=moving()
        magic.draw(this,canvas,SystemClock.uptimeMillis()-animationStart,animate)
        // 20 fps, one view invalidation only; no worker, repeating callback or animator.
        if(animate)postInvalidateDelayed(50L)''')
patch(p,"            scroll.smoothScrollTo(0,(bounds.centerY()-scroll.height/2).coerceAtLeast(0))",
'''            val y=(bounds.centerY()-scroll.height/2).coerceAtLeast(0)
            if(AcademyMotion.allowed(context))scroll.smoothScrollTo(0,y) else scroll.scrollTo(0,y)''')
p=app/"MainActivity.kt"
patch(p,"                scene.addLesson(local,node)",
'''                scene.addLesson(local,node)
                if(focus)scene.setFocusedLesson(local)''')
patch(p,"                        scene.addGuardian(identity.tier,node)",
'''                        scene.addGuardian(identity.tier,node)
                        scene.setGuardianVisual(identity.tier,status)''')
patch(p,"            add(body,scene,4)\n            val nextIndex=w.skills.indexOf(current)",
'''            val motionToggle=android.widget.Switch(this).apply{
                text="Магические анимации"
                setTextColor(white)
                minHeight=dp(48)
                isChecked=scene.motionRequested
                tag="academy-motion-toggle"
                setOnCheckedChangeListener{_,enabled->scene.setMotion(enabled)}
            }
            add(body,motionToggle,2)
            add(body,scene,4)
            val nextIndex=w.skills.indexOf(current)''')

# Assert actual asset branch selection instead of accepting a silent fallback with installed art.
p=tests/"NavigationInstrumentedTest.kt"
patch(p,"                    if(fullScene!=null){",
'''                    val expectedScene=number==1&&activity.assets.list("worlds").orEmpty().contains("academy_world_01.webp")
                    assertEquals("Illustrated map must load when packaged",expectedScene,fullScene!=null)
                    if(fullScene!=null){
                        assertEquals(1,views().count{it.tag=="academy-motion-toggle"})''')
p=tests/"QuestDesignInstrumentedTest.kt"
patch(p,'    @Test fun sceneCoordinatesScaleTogetherAndAscend(){',
'''    @Test fun motionPolicyAndPulseAreBounded(){
        assertTrue(AcademyMotion.shouldAnimate(true,true,false,true,true,true,true))
        assertFalse(AcademyMotion.shouldAnimate(false,true,false,true,true,true,true))
        assertFalse(AcademyMotion.shouldAnimate(true,false,false,true,true,true,true))
        assertFalse(AcademyMotion.shouldAnimate(true,true,true,true,true,true,true))
        assertFalse(AcademyMotion.shouldAnimate(true,true,false,false,true,true,true))
        assertFalse(AcademyMotion.shouldAnimate(true,true,false,true,false,true,true))
        assertFalse(AcademyMotion.shouldAnimate(true,true,false,true,true,false,true))
        assertFalse(AcademyMotion.shouldAnimate(true,true,false,true,true,true,false))
        assertEquals(0f,AcademyMotion.wave(0),.001f)
        assertEquals(1f,AcademyMotion.wave(1400),.001f)
        assertEquals(0f,AcademyMotion.wave(2800),.001f)
        for(t in -3000L..3000L step 17L)assertTrue(AcademyMotion.wave(t) in 0f..1f)
    }
    @Test fun sceneCoordinatesScaleTogetherAndAscend(){''')

p=root/"app/build.gradle.kts"
patch(p,'versionName = "3.8.66-academy-guardians"','versionName = "3.8.67-academy-magic"')
patch(p,'versionCode = 92','versionCode = 93')
print("3.8.67: bounded scene magic effects, persistent local motion toggle and stricter art branch checks.")
