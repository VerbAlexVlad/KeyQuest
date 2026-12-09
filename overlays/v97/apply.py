from pathlib import Path
import shutil, zipfile, hashlib, json, io
from PIL import Image
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
tests=root/"app/src/androidTest/java/ru/keyquest/app"
shutil.copyfile("overlays/v97/ReferenceCastle.kt",app/"ReferenceCastle.kt")
pack=Path("KeyQuest-castle-reference-pack.zip")
if pack.exists():
    assert hashlib.sha256(pack.read_bytes()).hexdigest()=="184ee5d919f7026b90882ee6637e9adda83c0319a863c48e414aee77e3e88ffc"
    names={"header","scroll","chest","left_wall","right_wall","cat","lock"}|{f"gate_{i:02}" for i in range(1,11)}
    names={n+".webp" for n in names}
    with zipfile.ZipFile(pack) as z:
        assert len(z.namelist())==18 and set(z.namelist())==names|{"manifest.json"}
        manifest=json.loads(z.read("manifest.json"))
        assert set(manifest["files"])==names
        for name in sorted(names):
            data=z.read(name)
            assert hashlib.sha256(data).hexdigest()==manifest["files"][name]
            with Image.open(io.BytesIO(data)) as im:
                assert im.format=="WEBP"
                im.verify()
            target=root/"app/src/main/assets/castle"/name
            target.parent.mkdir(parents=True,exist_ok=True)
            target.write_bytes(data)
    print("Approved castle reference: all 17 assets packaged.")
else:
    print("Reference pack absent: old map remains available for development, no new design APK.")
def patch(path,old,new):
    s=path.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(path),old[:150],s.count(old))
    path.write_text(s.replace(old,new),encoding="utf-8")
p=app/"MainActivity.kt"
patch(p,'val top=row(); val brand=text("♛  KEY QUEST",23,gold,true)',
'val top=row().apply{tag="quest-page-brand-row"}; val brand=text("♛  KEY QUEST",23,gold,true)')
patch(p,'        page("world","Миры","")',
'''        val reference=if(w.number==1)ReferenceCastleArt.load(this) else null
        if(reference!=null){
            page("world","","")
            referenceCastleWorld(w,reference)
            return
        }
        page("world","Миры","")''')
patch(p,'    private fun worldDetail(w:World){',
'''    private fun referenceCastleWorld(w:World,art:ReferenceCastleArt){
        val a=progress.academy;val g=progress.game
        val density=resources.displayMetrics.density
        val generation=pageGeneration
        root.setPadding(0,0,0,dp(2))
        root.setBackgroundColor(ReferenceCastleStyle.navy)
        val old=root.findViewWithTag<View>("quest-page-brand-row")
        if(old!=null)(old.parent as? android.view.ViewGroup)?.removeView(old)
        val logo=art.image(this,"header").apply{
            contentDescription="KEY QUEST · Синтез-обучение"
            importantForAccessibility=View.IMPORTANT_FOR_ACCESSIBILITY_YES
            scaleType=android.widget.ImageView.ScaleType.FIT_XY
        }
        root.addView(logo,0,LinearLayout.LayoutParams(-1,dp(70)))
        val state=QuestAppearance.status(w,a,g)
        val stars=w.skills.sumOf{skill->QuestHud.stars(Academy.completed(a,skill),Academy.theoryPassed(a,skill),
            GuidedCourse.contains(skill)&&guidedCursor(skill)>=GuidedCourse.lessons.getValue(skill).size)}
        val progressPanel=row().apply{
            tag="reference-route-progress"
            gravity=Gravity.CENTER_VERTICAL
            background=ReferenceCastleStyle.panel(density)
            setPadding(dp(6),dp(6),dp(6),dp(6))
        }
        progressPanel.addView(art.image(this,"scroll"),LinearLayout.LayoutParams(dp(35),dp(35)))
        val middle=col().apply{setPadding(dp(5),0,dp(5),0)}
        val title=row().apply{gravity=Gravity.CENTER_VERTICAL}
        title.addView(text("Маршрут обучения",13,ReferenceCastleStyle.light,true),LinearLayout.LayoutParams(0,-2,1f))
        title.addView(text(state.mastered.toString()+"/"+state.total+" уроков",11,ReferenceCastleStyle.light))
        add(middle,title,0)
        add(middle,QuestHudMeter(this,state.mastered,state.total,ReferenceCastleStyle.gold,
            "Освоено "+state.mastered+" из "+state.total+" уроков"),3,7)
        progressPanel.addView(middle,LinearLayout.LayoutParams(0,-2,1f))
        val reward=col().apply{gravity=Gravity.CENTER}
        add(reward,art.image(this,"chest"),0,27)
        add(reward,text(stars.toString()+"/"+(w.skills.size*3)+" ★",12,ReferenceCastleStyle.gold,true),0)
        progressPanel.addView(reward,LinearLayout.LayoutParams(dp(57),-2))
        add(body,progressPanel,2)
        val worldHead=row().apply{gravity=Gravity.CENTER_VERTICAL;tag="world-hud-title"}
        fun arrow(previous:Boolean):Button=Button(this).apply{
            text=if(previous)"‹" else "›";textSize=22f
            minimumWidth=0;minWidth=0;minimumHeight=dp(48);minHeight=dp(48)
            setPadding(0,0,0,0)
            background=ReferenceCastleStyle.nav(density,false)
            setTextColor(ReferenceCastleStyle.gold)
            isEnabled=if(previous)w.number>1 else w.number<12
            contentDescription=if(previous)"Предыдущий мир" else "Следующий мир"
            alpha=if(isEnabled)1f else .4f
            setOnClickListener{if(isEnabled&&generation==pageGeneration)worldDetail(Game.worlds[if(previous)w.number-2 else w.number])}
        }
        worldHead.addView(arrow(true),LinearLayout.LayoutParams(dp(48),dp(48)))
        worldHead.addView(text(w.title+" · "+w.number+"/12",13,ReferenceCastleStyle.light,true).apply{gravity=Gravity.CENTER},LinearLayout.LayoutParams(0,-2,1f))
        worldHead.addView(arrow(false),LinearLayout.LayoutParams(dp(48),dp(48)))
        add(body,worldHead,2)
        val route=ReferenceCastleRoute(this,art)
        val current=QuestAppearance.next(a)
        for((i,skill) in w.skills.withIndex()){
            val n=i+1
            val open=Academy.open(a,skill)
            val done=Academy.completed(a,skill)
            val count=QuestHud.stars(done,Academy.theoryPassed(a,skill),
                GuidedCourse.contains(skill)&&guidedCursor(skill)>=GuidedCourse.lessons.getValue(skill).size)
            val focus=open&&skill==current
            val node=col().apply{
                gravity=Gravity.CENTER
                isClickable=true;isFocusable=true
                contentDescription="Урок "+n+" · "+skill.title+", "+count+" из 3 звёзд"+if(done)", освоено" else if(open)", доступно" else ", закрыто"
                importantForAccessibility=View.IMPORTANT_FOR_ACCESSIBILITY_YES
                addView(ReferenceGate(this@MainActivity,art,n,open,focus),LinearLayout.LayoutParams(-1,dp(if(n==10)94 else 72)))
                addView(text(skill.title,13,ReferenceCastleStyle.ink,true).apply{
                    gravity=Gravity.CENTER
                    minimumHeight=dp(34)
                    setPadding(dp(5),dp(4),dp(5),dp(4))
                    background=ReferenceCastleStyle.plaque(density,focus,!open)
                    importantForAccessibility=View.IMPORTANT_FOR_ACCESSIBILITY_NO
                },LinearLayout.LayoutParams(-1,-2))
                addView(text("★".repeat(count)+"☆".repeat(3-count),17,
                    if(count>0||focus)ReferenceCastleStyle.gold else 0xffbcc2cf.toInt(),true).apply{
                    gravity=Gravity.CENTER
                    background=ReferenceCastleStyle.panel(density)
                    setPadding(0,dp(1),0,dp(1))
                    importantForAccessibility=View.IMPORTANT_FOR_ACCESSIBILITY_NO
                },LinearLayout.LayoutParams(-1,-2))
                setOnClickListener{if(generation==pageGeneration){
                    if(Academy.open(progress.academy,skill))studyLesson(skill)
                    else AlertDialog.Builder(this@MainActivity).setTitle(skill.title)
                        .setMessage("Сначала изучи: "+Academy.lesson(skill).requires.filterNot{Academy.theoryPassed(progress.academy,it)}.joinToString{it.title})
                        .setPositiveButton("Понятно",null).show()
                }}
            }
            route.addNode(n,node)
        }
        add(body,route,0)
        val bosses=card()
        add(bosses,text("Стражи мира · "+state.victories+"/"+state.challenges,16,gold,true),0)
        for(b in Challenge.values().filter{it.world==w.number}){
            val ready=Game.eligible(a,g,b)
            val won=Game.won(g,b)
            button(bosses,(if(won)"✓ " else if(!ready)"🔒 " else "")+BossGallery.identity(b).name+" · "+b.title,enabled=ready){illustratedBattleIntro(b)}
        }
        add(bosses,text("Уровень "+Game.level(a,g)+" · "+Game.xp(a,g)+" XP",13,muted),4)
    }
    private fun worldDetail(w:World){''')
# Match reference bottom navigation: plain icons, broad rounded tiles, dark inactive, yellow active.
patch(p,'bar.background=if(appearance.theme==QuestAppearance.Theme.DARK)\n            QuestHud.frame(resources.displayMetrics.density) else CastleSkin.panel(panel,palette.outline,radius=dp(14).toFloat())',
'''bar.background=if(appearance.theme==QuestAppearance.Theme.DARK||name=="world")
            android.graphics.drawable.ColorDrawable(ReferenceCastleStyle.navy) else CastleSkin.panel(panel,palette.outline,radius=dp(14).toFloat())''')
patch(p,'val fantasy=appearance.theme==QuestAppearance.Theme.DARK','val fantasy=appearance.theme==QuestAppearance.Theme.DARK||name=="world"')
patch(p,'minimumHeight=dp(54);setPadding(dp(2),dp(3),dp(2),dp(3));background=if(fantasy)QuestDesign.nav(active,resources.displayMetrics.density)',
'minimumHeight=dp(60);setPadding(dp(2),dp(4),dp(2),dp(4));background=if(fantasy)ReferenceCastleStyle.nav(resources.displayMetrics.density,active)')
patch(p,'                    if(fantasy)background=QuestHud.medallion(resources.displayMetrics.density,active)\n','')
patch(p,'android.widget.FrameLayout.LayoutParams(dp(21),dp(21),Gravity.CENTER)','android.widget.FrameLayout.LayoutParams(dp(27),dp(27),Gravity.CENTER)')
p=tests/"NavigationInstrumentedTest.kt"
s=p.read_text(encoding="utf-8")
start=s.index('                    val fullScene=views().filterIsInstance<AcademySceneView>()')
end=s.index('                    assertEquals(number>1,arrow("Предыдущий мир").isEnabled)',start)
old=s[start:end]
s=s[:start]+'''                    val castle=views().filterIsInstance<ReferenceCastleRoute>().firstOrNull()
                    val expectedCastle=number==1&&activity.assets.list("castle").orEmpty().contains("header.webp")
                    assertEquals(expectedCastle,castle!=null)
                    if(castle!=null){
                        assertEquals((1..10).toList(),nodes.map{it.tag.toString().substringAfterLast("-").toInt()})
                        assertEquals(10,views().filterIsInstance<ReferenceGate>().count())
                        assertEquals(1,views().count{it.tag=="reference-route-progress"})
                        assertTrue(nodes.all{it.isClickable&&it.isFocusable})
                        for(i in 1 until castle.childCount){
                            val prior=castle.getChildAt(i-1);val next=castle.getChildAt(i)
                            assertTrue(next.top>prior.top)
                            assertTrue(if(i%2==1)next.left>prior.left else next.left<prior.left)
                        }
                    }else{
'''+old+'''                    }
'''+s[end:]
p.write_text(s,encoding="utf-8")
p=root/"app/build.gradle.kts"
patch(p,'versionName = "3.8.70-design-check"','versionName = "3.8.71-reference-castle"')
patch(p,'versionCode = 96','versionCode = 97')
print("3.8.71: reference castle art, top-down staggered route, native labels, compact real progress.")
