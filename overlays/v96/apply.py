from pathlib import Path
import shutil
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
tests=root/"app/src/androidTest/java/ru/keyquest/app"
shutil.copyfile("overlays/v96/AcademyPlacement.kt",app/"AcademyPlacement.kt")
def patch(path,old,new):
    s=path.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(path),old[:150],s.count(old))
    path.write_text(s.replace(old,new),encoding="utf-8")
p=app/"AcademySceneView.kt"
s=p.read_text(encoding="utf-8")
start=s.index("    override fun onMeasure(")
end=s.index("    override fun onDraw(",start)
assert "AcademySceneLayout.guardianAnchors" in s[start:end]
s=s[:start]+'''    private var artHeight=0
    private var positions:List<AcademyPlacement.Box> = emptyList()
    internal var listFallback=false
        private set
    private fun anchorFor(child:View):AcademySceneLayout.Point{
        val index=child.tag.toString().substringAfterLast("-").toInt()
        return if(child.tag.toString().startsWith("academy-guardian-node-"))
            AcademySceneLayout.guardianAnchors[index-1] else AcademySceneLayout.anchors[index-1].plaque
    }
    override fun onMeasure(widthMeasureSpec:Int,heightMeasureSpec:Int){
        val width=MeasureSpec.getSize(widthMeasureSpec).coerceAtLeast(1)
        artHeight=(width.toFloat()*AcademySceneLayout.HEIGHT/AcademySceneLayout.WIDTH).roundToInt()
        val density=resources.displayMetrics.density
        val gap=(4*density).roundToInt().coerceAtLeast(1)
        val nodes=ArrayList<AcademyPlacement.Node>()
        for(i in 0 until childCount){
            val child=getChildAt(i)
            val guardian=child.tag.toString().startsWith("academy-guardian-node-")
            val sprite=child.findViewWithTag<View>("academy-door-"+child.tag.toString().substringAfterLast("-"))!=null
            val fraction=if(guardian) .46f else if(child.tag=="world-route-node-1") .56f else if(sprite) .48f else .43f
            child.measure(MeasureSpec.makeMeasureSpec((width*fraction).roundToInt().coerceAtLeast(1),MeasureSpec.EXACTLY),
                MeasureSpec.makeMeasureSpec(0,MeasureSpec.UNSPECIFIED))
            val point=AcademySceneLayout.scaled(anchorFor(child),width.toFloat())
            nodes.add(AcademyPlacement.Node(point.x.roundToInt(),point.y.roundToInt(),child.measuredWidth,child.measuredHeight))
        }
        val fit=AcademyPlacement.place(width,artHeight,nodes,gap,(width*.17f).roundToInt())
        listFallback=fit==null
        if(fit!=null){
            positions=fit
            setMeasuredDimension(width,artHeight)
        }else{
            // Keep the entire painting at its native aspect. Place all controls in
            // an accessible chronological list underneath instead of hiding text.
            var y=artHeight+gap
            val list=ArrayList<AcademyPlacement.Box>()
            for(i in 0 until childCount){
                val child=getChildAt(i)
                child.measure(MeasureSpec.makeMeasureSpec((width-2*gap).coerceAtLeast(1),MeasureSpec.EXACTLY),
                    MeasureSpec.makeMeasureSpec(0,MeasureSpec.UNSPECIFIED))
                list.add(AcademyPlacement.Box(gap,y,child.measuredWidth,child.measuredHeight))
                y+=child.measuredHeight+gap
            }
            positions=list
            setMeasuredDimension(width,y)
        }
    }
    override fun onLayout(changed:Boolean,l:Int,t:Int,r:Int,b:Int){
        for(i in 0 until childCount){
            val box=positions[i]
            getChildAt(i).layout(box.left,box.top,box.right,box.bottom)
        }
    }
'''+s[end:]
p.write_text(s,encoding="utf-8")
patch(p,"rect.set(0f,0f,width.toFloat(),height.toFloat())","rect.set(0f,0f,width.toFloat(),artHeight.toFloat())")
patch(p,"        val animate=moving()\n        magic.draw(this,canvas,SystemClock.uptimeMillis()-animationStart,animate)",
'''        val animate=moving()&&!listFallback
        if(!listFallback)magic.draw(this,canvas,SystemClock.uptimeMillis()-animationStart,animate)''')
patch(p,"        if(!AcademyMotion.allowed(context)){\n            finishReveals()","        if(listFallback||!AcademyMotion.allowed(context)){\n            finishReveals()")
# Keep the selected destination after layout. Rect conversion is performed after
# dimensions exist; immediate scroll avoids a reveal expiring during smooth scroll.
patch(p,"            if(AcademyMotion.allowed(context))scroll.smoothScrollTo(0,y) else scroll.scrollTo(0,y)",
'''            if(reveals.isNotEmpty()||!AcademyMotion.allowed(context))scroll.scrollTo(0,y)
            else scroll.smoothScrollTo(0,y)''')
p=tests/"QuestDesignInstrumentedTest.kt"
patch(p,'    @Test fun sceneCoordinatesScaleTogetherAndAscend(){',
'''    @Test fun placementResolvesCollisionsWithoutDistortingArt(){
        val nodes=listOf(AcademyPlacement.Node(90,180,120,70),AcademyPlacement.Node(90,205,120,70),
            AcademyPlacement.Node(260,180,130,80))
        val boxes=AcademyPlacement.place(360,1080,nodes,4,70)!!
        assertEquals(3,boxes.size)
        assertTrue(boxes.all{it.left>=0&&it.top>=0&&it.right<=360&&it.bottom<=1080})
        for(i in boxes.indices)for(j in i+1 until boxes.size)assertFalse(boxes[i].intersects(boxes[j],4))
        assertNull(AcademyPlacement.place(360,1080,listOf(AcademyPlacement.Node(90,180,120,1100)),4,70))
    }
    @Test fun sceneMeasuresWithSyntheticBitmapAtThreeWidths(){
        val ins=androidx.test.platform.app.InstrumentationRegistry.getInstrumentation()
        ins.runOnMainSync{
            val context=ins.targetContext
            val art=android.graphics.Bitmap.createBitmap(12,36,android.graphics.Bitmap.Config.ARGB_8888)
            val scene=AcademySceneView(context,art)
            for(i in 1..10)scene.addLesson(i,android.view.View(context).apply{minimumHeight=64})
            for(i in 1..3)scene.addGuardian(i,android.view.View(context).apply{minimumHeight=60})
            for(width in listOf(320,360,480)){
                scene.measure(android.view.View.MeasureSpec.makeMeasureSpec(width,android.view.View.MeasureSpec.EXACTLY),
                    android.view.View.MeasureSpec.makeMeasureSpec(0,android.view.View.MeasureSpec.UNSPECIFIED))
                scene.layout(0,0,width,scene.measuredHeight)
                assertFalse(scene.listFallback)
                assertEquals(width*3,scene.measuredHeight)
                for(i in 0 until scene.childCount){
                    val a=scene.getChildAt(i)
                    assertTrue(a.left>=0&&a.top>=0&&a.right<=width&&a.bottom<=scene.height)
                    for(j in i+1 until scene.childCount){
                        val b=scene.getChildAt(j)
                        assertFalse(a.left<b.right&&a.right>b.left&&a.top<b.bottom&&a.bottom>b.top)
                    }
                }
            }
            art.recycle()
        }
    }
    @Test fun sceneCoordinatesScaleTogetherAndAscend(){''')
p=root/"app/build.gradle.kts"
patch(p,'versionName = "3.8.69-world-hud"','versionName = "3.8.70-design-check"')
patch(p,'versionCode = 95','versionCode = 96')
with p.open("a",encoding="utf-8") as out:
    out.write("""
System.getenv("KEYQUEST_DESIGN_CHECK_SUFFIX")?.let { suffix ->
    require(Regex("[.]designcheck[.]r[0-9]+[.]a[0-9]+").matches(suffix))
    android {
        buildTypes.getByName("debug").applicationIdSuffix = suffix
    }
}
""")
print("3.8.70: collision-safe map placement, aspect-preserving accessible fallback, isolated design APK option.")
