    private fun methodCourseIntro(){
        val data=methodCourseData("index")
        routedPage({methodCourseIntro()},true,"methodCourseIntro","","KEY QUEST")
        val generation=pageGeneration
        body.removeAllViews();body.tag="method-ribbon"
        val scroll=body.parent as android.widget.ScrollView
        scroll.isVerticalScrollBarEnabled=false
        var edge:View?=body
        while(edge!=null){
            val current=edge
            current.setPadding(0,0,0,0)
            val lp=current.layoutParams
            if(lp is android.view.ViewGroup.MarginLayoutParams){lp.setMargins(0,0,0,0);lp.marginStart=0;lp.marginEnd=0;lp.width=-1;current.layoutParams=lp}
            if(current===root)break
            edge=current.parent as? View
        }
        scroll.clipToPadding=false
        val density=resources.displayMetrics.density
        val route=methodRouteTokens()
        val done=route.filter{methodRouteDone(it)}.toSet()
        val focus=route.firstOrNull{it !in done}
        var focusTarget:View?=null
        var ordinal=0
        var side=0
        fun nextSide()=if(++side%2==1)-1 else 1
        fun plaque(active:Boolean,radius:Int=13)=android.graphics.drawable.GradientDrawable(android.graphics.drawable.GradientDrawable.Orientation.TOP_BOTTOM,
            if(active)intArrayOf(0xffffe7a9.toInt(),0xffdba744.toInt())else intArrayOf(0xff43556a.toInt(),0xff202c3b.toInt())).apply{
            cornerRadius=dp(radius).toFloat();setStroke(dp(1),if(active)gold else 0xff627488.toInt())
        }
        val blocks=method001Objects(data.getJSONArray("blocks"))
        for((bi,block) in blocks.withIndex()){
            val world=(bi+1).coerceAtMost(12)
            val section=RibbonSection(this,world,null,null)
            val heading=text(block.getString("title"),17,RibbonStyle.accent(world),true).apply{
                gravity=android.view.Gravity.CENTER;setPadding(dp(9),dp(8),dp(9),dp(8));background=plaque(false,17)
                tag="method-world-"+bi
            }
            section.append(heading,0)
            for(l in method001Objects(block.getJSONArray("lessons"))){
                ordinal++
                val n=ordinal;val id=l.getString("id")
                val complete=id in done
                val open=methodCourseUiFixture||ru.keyquest.core.MethodCourseLogic.sequenceBlocker(id,route,done)==null
                val active=id==focus
                val ids=if(id=="001")methodCourseScoredIds(id)else method001ObjectsForProgress(l.getJSONArray("scoredTrainingIds"))
                val rating=methodCourseTrainingRating(id,ids)
                val count=if(complete)3 else rating.stars.coerceAtMost(2)
                val node=col().apply{
                    gravity=android.view.Gravity.CENTER
                    tag="method-lesson-"+id
                    isClickable=true;isFocusable=true
                    contentDescription="Урок "+n+" · "+l.getString("title")+" · "+(if(complete)"пройден" else if(open)"доступно" else "закрыто")
                    addView(RoyalArch(this@MainActivity,n,world,open,complete,active),android.widget.LinearLayout.LayoutParams(-1,dp(110)))
                    addView(text(l.getString("title"),15,if(active)0xff172030.toInt() else white,true).apply{
                        gravity=android.view.Gravity.CENTER;minimumHeight=dp(48);setPadding(dp(5),dp(6),dp(5),dp(6));background=plaque(active)
                    },android.widget.LinearLayout.LayoutParams(-1,-2))
                    val footer=android.widget.LinearLayout(this@MainActivity).apply{
                        orientation=android.widget.LinearLayout.HORIZONTAL;gravity=android.view.Gravity.CENTER;setPadding(dp(4),0,dp(4),0);background=plaque(false)
                    }
                    val tint=if(active||complete)gold else muted
                    footer.addView(text("★".repeat(count)+"☆".repeat(3-count),18,tint,true).apply{gravity=android.view.Gravity.CENTER},android.widget.LinearLayout.LayoutParams(0,-2,1f))
                    val midi=l.optInt("pitchDrills")+l.optInt("timedDrills")+l.optInt("chordDrills")+l.optInt("echo_drill")+l.optInt("velocity_drill")+l.optInt("pedal_drill")>0
                    footer.addView(LessonModeMark(this@MainActivity,if(id=="001"||midi)LessonModeMark.BOTH else LessonModeMark.BOOK,tint),android.widget.LinearLayout.LayoutParams(dp(35),dp(28)))
                    addView(footer,android.widget.LinearLayout.LayoutParams(-1,-2))
                    setOnClickListener{if(generation==pageGeneration)methodOpenRoute(id)}
                }
                section.append(node,nextSide())
                if(active)focusTarget=node
                if(l.optBoolean("guardian")){
                    val key="g:"+id;val won=key in done
                    val ready=methodCourseUiFixture||ru.keyquest.core.MethodCourseLogic.sequenceBlocker(key,route,done)==null
                    val focused=key==focus
                    val seal=col().apply{
                        gravity=android.view.Gravity.CENTER;tag="method-guardian-node-"+id;isClickable=true;isFocusable=true
                        contentDescription="Страж мира · "+(if(won)"пройден" else if(ready)"доступно" else "закрыто")
                        val old=ru.keyquest.core.Challenge.values().firstOrNull{it.world==world&&BossGallery.identity(it).tier==3}
                        if(old!=null)addView(RoyalBossSeal(this@MainActivity,old,ready,won,focused),android.widget.LinearLayout.LayoutParams(-1,dp(115)))
                        addView(text("Страж мира\n"+(if(won)"✓ Пройден" else if(ready)"▶ Доступен" else "🔒 Закрыт"),15,if(focused)0xff172030.toInt() else gold,true).apply{
                            gravity=android.view.Gravity.CENTER;setPadding(dp(6),dp(10),dp(6),dp(10));background=plaque(focused,17)
                        },android.widget.LinearLayout.LayoutParams(-1,-2))
                        setOnClickListener{if(generation==pageGeneration)methodOpenRoute(key)}
                    }
                    section.append(seal,nextSide())
                    if(focused)focusTarget=seal
                }
            }
            body.addView(section,android.widget.LinearLayout.LayoutParams(-1,-2))
        }
        val target=focusTarget
        if(target!=null)scroll.viewTreeObserver.addOnGlobalLayoutListener(object:android.view.ViewTreeObserver.OnGlobalLayoutListener{
            override fun onGlobalLayout(){
                if(generation!=pageGeneration||scroll.height>0&&target.height>0){
                    if(scroll.viewTreeObserver.isAlive)scroll.viewTreeObserver.removeOnGlobalLayoutListener(this)
                    if(generation==pageGeneration){
                        val rect=android.graphics.Rect(0,0,target.width,target.height)
                        body.offsetDescendantRectToMyCoords(target,rect)
                        scroll.scrollTo(0,(rect.centerY()-scroll.height/2).coerceAtLeast(0))
                    }
                }
            }
        })
    }
