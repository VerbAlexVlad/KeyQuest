from pathlib import Path
import shutil
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
tests=root/"app/src/androidTest/java/ru/keyquest/app"
shutil.copyfile("overlays/v94/AcademyRevealTracker.kt",app/"AcademyRevealTracker.kt")
def patch(path,old,new):
    s=path.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(path),old[:150],s.count(old))
    path.write_text(s.replace(old,new),encoding="utf-8")

p=app/"AcademySpriteArt.kt"
patch(p,'    private val dest=RectF()\n    init{\n        require(lesson in 1..10)',
'''    private val dest=RectF()
    private var previousState:QuestDesign.LessonState?=null
    private var revealFraction=1f
    fun reveal(previous:QuestDesign.LessonState?,fraction:Float){
        previousState=previous
        revealFraction=fraction.coerceIn(0f,1f)
        invalidate()
    }
    init{
        require(lesson in 1..10)''')
patch(p,'        bitmap(canvas,art.door(state),w*.5f,h*.43f,w*.96f,h*.84f)',
'''        val prior=previousState
        if(prior!=null&&revealFraction<1f&&AcademySpriteArt.doorName(prior)!=AcademySpriteArt.doorName(state)){
            paint.alpha=(255*(1f-revealFraction)).toInt()
            bitmap(canvas,art.door(prior),w*.5f,h*.43f,w*.96f,h*.84f)
            paint.alpha=(255*revealFraction).toInt()
            bitmap(canvas,art.door(state),w*.5f,h*.43f,w*.96f,h*.84f)
            paint.alpha=255
        }else bitmap(canvas,art.door(state),w*.5f,h*.43f,w*.96f,h*.84f)''')
patch(p,'    private val rect=RectF()\n    init{\n        require(earned in 0..3)',
'''    private val rect=RectF()
    private var priorEarned=earned
    private var revealFraction=1f
    fun reveal(previous:Int,fraction:Float){
        priorEarned=previous.coerceIn(0,earned)
        revealFraction=fraction.coerceIn(0f,1f)
        invalidate()
    }
    init{
        require(earned in 0..3)''')
patch(p,'            paint.alpha=if(i<earned)255 else 65\n            rect.set(start+i*size,top,start+(i+1)*size,top+size)',
'''            val fresh=i in priorEarned until earned
            val local=if(fresh)((revealFraction-(i-priorEarned)*.12f)/.65f).coerceIn(0f,1f) else 1f
            paint.alpha=if(i<earned)(65+190*local).toInt() else 65
            val scale=if(fresh&&local<1f)1f+.15f*kotlin.math.sin(local*Math.PI).toFloat() else 1f
            val center=start+(i+.5f)*size
            val half=size*scale/2f
            rect.set(center-half,top+size/2f-half,center+half,top+size/2f+half)''')

p=app/"AcademySceneView.kt"
patch(p,'    private val magic=AcademyMagicEffects()',
'''    private val magic=AcademyMagicEffects()
    private val revealEffect=AcademyRevealEffect()
    private var reveals:List<AcademyRevealTracker.Event> = emptyList()
    private var revealStart:Long?=null
    fun setReveals(events:List<AcademyRevealTracker.Event>){
        reveals=if(AcademyMotion.allowed(context))events.toList() else emptyList()
        revealStart=null
        invalidate()
    }
    private fun finishReveals(){
        for(event in reveals){
            val node=findViewWithTag<View>(event.tag)?:continue
            val lesson=event.tag.substringAfterLast("-")
            node.findViewWithTag<AcademyPortalBadge>("academy-door-"+lesson)?.reveal(null,1f)
            val strip=node.findViewWithTag<AcademyStarStrip>("academy-stars")
            if(strip!=null)strip.reveal(strip.earned,1f)
        }
        reveals=emptyList()
        revealStart=null
    }''')
patch(p,'        motionRequested=value\n        invalidate()',
'''        motionRequested=value
        if(!value)finishReveals()
        invalidate()''')
patch(p,'        if(hasWindowFocus)invalidate()',
'''        if(hasWindowFocus)invalidate() else if(revealStart!=null)finishReveals()''')
patch(p,'        if(visibility==View.VISIBLE)invalidate()',
'''        if(visibility==View.VISIBLE)invalidate() else if(revealStart!=null)finishReveals()''')
patch(p,'    fun scrollToLesson(lesson:Int){\n        post{',
'''    override fun dispatchDraw(canvas:Canvas){
        if(reveals.isEmpty()){
            super.dispatchDraw(canvas)
            return
        }
        if(!AcademyMotion.allowed(context)){
            finishReveals()
            super.dispatchDraw(canvas)
            return
        }
        if(!moving()){
            if(revealStart!=null)finishReveals()
            super.dispatchDraw(canvas)
            return
        }
        val now=SystemClock.uptimeMillis()
        if(revealStart==null)revealStart=now
        val fraction=AcademyRevealTracker.fraction(now-(revealStart?:now))
        if(fraction>=1f){
            finishReveals()
            super.dispatchDraw(canvas)
            return
        }
        for(event in reveals){
            val prior=event.previous?:continue
            val node=findViewWithTag<View>(event.tag)?:continue
            val lesson=event.tag.substringAfterLast("-")
            node.findViewWithTag<AcademyPortalBadge>("academy-door-"+lesson)?.reveal(prior.state,fraction)
            node.findViewWithTag<AcademyStarStrip>("academy-stars")?.reveal(prior.stars,fraction)
        }
        super.dispatchDraw(canvas)
        for(event in reveals)revealEffect.draw(this,canvas,event,fraction)
    }
    fun scrollToLesson(lesson:Int)=scrollToNode("world-route-node-"+lesson)
    fun scrollToNode(tag:String){
        post{''')
patch(p,'            val target=findViewWithTag<View>("world-route-node-"+lesson)?:return@post',
'            val target=findViewWithTag<View>(tag)?:return@post')

p=app/"MainActivity.kt"
patch(p,'    private fun worldDetail(w:World){',
'''    private val academyRevealTracker=AcademyRevealTracker()
    private fun worldDetail(w:World){''')
# The profile is the entry point to backup import/reset. Do not compare across profile visits.
patch(p,'    private fun profileTab(){','''    private fun profileTab(){
        academyRevealTracker.reset()''')
patch(p,'            val spriteArt=AcademySpriteArt.load(this)\n            val current=QuestAppearance.next(a)',
'''            val spriteArt=AcademySpriteArt.load(this)
            val lessonVisuals=linkedMapOf<Int,AcademyRevealTracker.Lesson>()
            val guardianVisuals=linkedMapOf<Int,GuardianState>()
            val current=QuestAppearance.next(a)''')
patch(p,'                scene.addLesson(local,node)\n                if(focus)scene.setFocusedLesson(local)',
'''                lessonVisuals[local]=AcademyRevealTracker.Lesson(visualState,stars)
                scene.addLesson(local,node)
                if(focus)scene.setFocusedLesson(local)''')
patch(p,'                        scene.setGuardianVisual(identity.tier,status)',
'''                        scene.setGuardianVisual(identity.tier,status)
                        guardianVisuals[identity.tier]=status''')
patch(p,'            scene.scrollToLesson(if(nextIndex>=0)nextIndex+1 else if(w.skills.all{Academy.completed(a,it)})10 else 1)',
'''            val reveals=academyRevealTracker.observe(AcademyRevealTracker.Snapshot(lessonVisuals,guardianVisuals))
            scene.setReveals(reveals)
            val event=if(AcademyMotion.allowed(this))AcademyRevealTracker.priority(reveals) else null
            if(event!=null)scene.scrollToNode(event.tag)
            else scene.scrollToLesson(if(nextIndex>=0)nextIndex+1 else if(w.skills.all{Academy.completed(a,it)})10 else 1)''')

p=tests/"QuestDesignInstrumentedTest.kt"
patch(p,'    @Test fun sceneCoordinatesScaleTogetherAndAscend(){',
'''    @Test fun revealsOnlyNewPositiveChangesAndNeverReplay(){
        val tracker=AcademyRevealTracker()
        val locked=AcademyRevealTracker.Lesson(QuestDesign.LessonState.LOCKED,0)
        val open=AcademyRevealTracker.Lesson(QuestDesign.LessonState.AVAILABLE,0)
        val started=AcademyRevealTracker.Lesson(QuestDesign.LessonState.STARTED,0)
        val complete=AcademyRevealTracker.Lesson(QuestDesign.LessonState.THREE_STARS,3)
        val old=AcademyRevealTracker.Snapshot(mapOf(1 to open,2 to locked,3 to open),mapOf(1 to GuardianState.AVAILABLE))
        assertTrue(tracker.observe(old).isEmpty())
        assertTrue(tracker.observe(old).isEmpty())
        val now=AcademyRevealTracker.Snapshot(mapOf(1 to complete,2 to open,3 to started),mapOf(1 to GuardianState.WON))
        val events=tracker.observe(now)
        assertEquals(4,events.size)
        assertEquals(setOf(AcademyRevealTracker.Kind.STARS,AcademyRevealTracker.Kind.UNLOCK,AcademyRevealTracker.Kind.OPEN,AcademyRevealTracker.Kind.VICTORY),events.map{it.kind}.toSet())
        assertEquals(AcademyRevealTracker.Kind.VICTORY,AcademyRevealTracker.priority(events)!!.kind)
        assertTrue(tracker.observe(now).isEmpty())
        assertTrue(tracker.observe(old).isEmpty())
        tracker.reset()
        assertTrue(tracker.observe(now).isEmpty())
        assertEquals(0f,AcademyRevealTracker.fraction(-100),.001f)
        assertEquals(1f,AcademyRevealTracker.fraction(2000),.001f)
    }
    @Test fun sceneCoordinatesScaleTogetherAndAscend(){''')

p=root/"app/build.gradle.kts"
patch(p,'versionName = "3.8.67-academy-magic"','versionName = "3.8.68-academy-reveals"')
patch(p,'versionCode = 93','versionCode = 94')
print("3.8.68: finite scene reveals, portal sprite crossfade and earned-star animation.")
