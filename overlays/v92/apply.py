from pathlib import Path
import shutil
import hashlib
import zipfile
import json
import io
from PIL import Image
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
tests=root/"app/src/androidTest/java/ru/keyquest/app"
shutil.copyfile("overlays/v92/AcademyGuardianArt.kt",app/"AcademyGuardianArt.kt")
pack=Path("KeyQuest-world01-academy-pack-v3.zip")
expected={
    "academy_world_01.webp":("bc052f272dc0f2556d8b0105aca1458fe78eb234c9664001614c9db4f6228057",(1800,5400)),
    "sprites/door_locked.webp":("c336b9190772fed5490549719d67aa71eb443a25bc2e1085ba13d298bdb7b446",(473,498)),
    "sprites/door_available.webp":("24d74784ebaf44179b8a1c85746c78ea1d333772b3e86b028a93d5c3147be4bb",(474,497)),
    "sprites/door_open.webp":("46d1e7dada6b7bfab8e9e8857b20e2ed21f04c9f32916f7466d804a5f272e3ee",(473,497)),
    "sprites/plaque.webp":("1d4f5b24252a6a1f5d63b0916729973dd76d028e4057617aeef34f7818eae72f",(502,225)),
    "sprites/medallion.webp":("7f1e7051976763f8a9bba022a9ef680b81e95141fe1c2e176a941c46bfad819e",(413,411)),
    "sprites/star.webp":("e42f8d0d5abb01d3555b4b706d7fd283b5af8c6ea85b7c486eb5e7697a790282",(400,373)),
    "sprites/boss_guide.webp":("31c4dcec8db93a4f7717bc9aa9f3fe9f1ea73c401fd123785cc36e90987cefa3",(624,640)),
    "sprites/boss_octaves.webp":("68f4eaed9e727ad28892903e869d1d8db8693dbf8ff258eaffde28129eba25d4",(625,640)),
    "sprites/boss_final.webp":("f2702c630b52322ebb0a5d91ccb23920a591eb199d3acc269094871829706a34",(626,640)),
}
if pack.exists():
    with zipfile.ZipFile(pack) as z:
        assert len(z.namelist())==len(expected)+1 and set(z.namelist())==set(expected)|{"manifest.json"}
        assert z.getinfo("manifest.json").file_size<=16000
        manifest=json.loads(z.read("manifest.json"))
        assert manifest["version"]==3 and manifest["world"]==1 and set(manifest["files"])==set(expected)
        validated={}
        for name,(digest,size) in expected.items():
            assert 0<z.getinfo(name).file_size<=8000000
            data=z.read(name)
            assert hashlib.sha256(data).hexdigest()==digest==manifest["files"][name]["sha256"],name
            assert manifest["files"][name]["size"]==list(size)
            with Image.open(io.BytesIO(data)) as im:
                assert im.format=="WEBP" and im.size==size,name
                if name.startswith("sprites/"):
                    assert im.mode=="RGBA" and im.getchannel("A").getextrema()[0]==0,name
                im.verify()
            validated[name]=data
    for name,data in validated.items():
        dest=root/"app/src/main/assets/worlds"/name
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_bytes(data)
    print("World 1 complete art pack: ten WebP assets verified.")
else:
    print("Academy v3 pack missing: retain existing fallback.")
def patch(path,old,new):
    s=path.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(path),old[:150],s.count(old))
    path.write_text(s.replace(old,new),encoding="utf-8")

p=app/"AcademySceneLayout.kt"
patch(p,'    fun scaled(point:Point,width:Float):Point{',
'''    // Draft encounter anchors occupy the free side of the illustrated terraces.
    // These are visual locations, never unlock conditions.
    val guardianAnchors: List<Point> = listOf(Point(.75f,.590f),Point(.74f,.289f),Point(.24f,.050f))
    fun scaled(point:Point,width:Float):Point{''')

p=app/"AcademySceneView.kt"
patch(p,'    override fun onMeasure(widthMeasureSpec:Int,heightMeasureSpec:Int){',
'''    fun addGuardian(tier:Int,node:View){
        require(tier in 1..3&&findViewWithTag<View>("academy-guardian-node-"+tier)==null)
        node.tag="academy-guardian-node-"+tier
        addView(node,LayoutParams(LayoutParams.WRAP_CONTENT,LayoutParams.WRAP_CONTENT))
    }
    override fun onMeasure(widthMeasureSpec:Int,heightMeasureSpec:Int){''')
patch(p,'            val fraction=if(child.tag=="world-route-node-1") .56f else if(hasSprite) .48f else .43f',
'''            val guardian=child.tag.toString().startsWith("academy-guardian-node-")
            val fraction=if(guardian) .46f else if(child.tag=="world-route-node-1") .56f else if(hasSprite) .48f else .43f''')
patch(p,'            val anchor=AcademySceneLayout.anchors[index-1].plaque',
'''            val anchor=if(child.tag.toString().startsWith("academy-guardian-node-"))
                AcademySceneLayout.guardianAnchors[index-1] else AcademySceneLayout.anchors[index-1].plaque''')

p=app/"MainActivity.kt"
patch(p,'        val academyArt=if(w.number==1)AcademySceneView.load(this) else null',
'''        val academyArt=if(w.number==1)AcademySceneView.load(this) else null
        var guardiansOnScene=false''')
patch(p,'            add(body,scene,4)\n            val nextIndex=w.skills.indexOf(current)',
'''            val guardianArt=AcademyGuardianArt.load(this)
            if(guardianArt!=null){
                val challenges=Challenge.values().filter{it.world==w.number}
                if(challenges.size==3){
                    for(b in challenges){
                        val identity=BossGallery.identity(b)
                        val ready=Game.eligible(a,g,b)
                        val won=Game.won(g,b)
                        val status=GuardianState.from(ready,won)
                        val stateLabel=when(status){
                            GuardianState.LOCKED->"Закрыто"
                            GuardianState.AVAILABLE->"Испытание"
                            GuardianState.WON->"Побеждён"
                        }
                        val node=row().apply{
                            gravity=Gravity.CENTER_VERTICAL
                            minimumHeight=dp(48)
                            setPadding(dp(3),dp(2),dp(3),dp(2))
                            background=QuestDesign.plaque(
                                if(won)QuestDesign.LessonState.THREE_STARS else if(ready)QuestDesign.LessonState.AVAILABLE else QuestDesign.LessonState.LOCKED,
                                ready&&!won,resources.displayMetrics.density)
                            isClickable=true;isFocusable=true
                            importantForAccessibility=View.IMPORTANT_FOR_ACCESSIBILITY_YES
                            contentDescription=b.title+" · "+identity.name+" · "+stateLabel
                            addView(AcademyGuardianBadge(this@MainActivity,guardianArt,b,identity.tier,status),LinearLayout.LayoutParams(dp(42),dp(48)))
                            val labels=col().apply{
                                gravity=Gravity.CENTER
                                importantForAccessibility=View.IMPORTANT_FOR_ACCESSIBILITY_NO
                                addView(text(identity.name,12,QuestDesign.ink,true).apply{
                                    gravity=Gravity.CENTER
                                    importantForAccessibility=View.IMPORTANT_FOR_ACCESSIBILITY_NO
                                },LinearLayout.LayoutParams(-1,-2))
                                addView(text((if(won)"✓ " else if(!ready)"🔒 " else "▶ ")+stateLabel,11,
                                    if(won||ready)QuestDesign.play else QuestDesign.muted,true).apply{
                                    gravity=Gravity.CENTER
                                    importantForAccessibility=View.IMPORTANT_FOR_ACCESSIBILITY_NO
                                },LinearLayout.LayoutParams(-1,-2))
                            }
                            addView(labels,LinearLayout.LayoutParams(0,-2,1f))
                            setOnClickListener{
                                if(generation==pageGeneration){
                                    if(Game.eligible(progress.academy,progress.game,b))illustratedBattleIntro(b)
                                    else AlertDialog.Builder(this@MainActivity).setTitle(b.title)
                                        .setMessage(if(won)"Испытание уже пройдено." else "Испытание пока закрыто. Продолжай изучать уроки и выполнять предыдущие испытания.")
                                        .setPositiveButton("Понятно",null).show()
                                }
                            }
                        }
                        scene.addGuardian(identity.tier,node)
                    }
                    guardiansOnScene=true
                }
            }
            add(body,scene,4)
            val nextIndex=w.skills.indexOf(current)''')
patch(p,'        val bosses=card();add(bosses,text("Стражи мира",15,gold,true),0)',
'''        if(guardiansOnScene)return
        val bosses=card();add(bosses,text("Стражи мира",15,gold,true),0)''')

p=tests/"NavigationInstrumentedTest.kt"
patch(p,'                        assertEquals(3,views().filterIsInstance<BossPortrait>().count())',
'''                        val hasGuardians=activity.assets.list("worlds/sprites").orEmpty().contains("boss_guide.webp")
                        val guardians=views().filterIsInstance<AcademyGuardianBadge>().toList()
                        assertEquals(if(hasGuardians)3 else 0,guardians.size)
                        assertEquals(if(hasGuardians)0 else 3,views().filterIsInstance<BossPortrait>().count())
                        if(hasGuardians){
                            assertEquals(setOf(1,2,3),guardians.map{it.tier}.toSet())
                            assertEquals(3,guardians.map{it.challenge}.toSet().size)
                            assertTrue(guardians.all{it.challenge.world==1})
                            for(guardian in guardians){
                                val parent=views().first{it.tag=="academy-guardian-node-"+guardian.tier}
                                assertTrue(parent.isClickable&&parent.isFocusable)
                                assertTrue(parent.contentDescription.toString().contains(guardian.challenge.title))
                            }
                        }''')

p=tests/"QuestDesignInstrumentedTest.kt"
patch(p,'    @Test fun sceneCoordinatesScaleTogetherAndAscend(){',
'''    @Test fun guardianStateAndAnchors(){
        assertEquals(GuardianState.LOCKED,GuardianState.from(false,false))
        assertEquals(GuardianState.AVAILABLE,GuardianState.from(true,false))
        assertEquals(GuardianState.WON,GuardianState.from(false,true))
        assertEquals(GuardianState.WON,GuardianState.from(true,true))
        val points=AcademySceneLayout.guardianAnchors
        assertEquals(3,points.size)
        assertTrue(points.zipWithNext().all{(a,b)->a.y>b.y})
        assertTrue(points.all{it.x in 0f..1f&&it.y in 0f..1f})
    }
    @Test fun sceneCoordinatesScaleTogetherAndAscend(){''')
p=root/"app/build.gradle.kts"
patch(p,'versionName = "3.8.65-academy-sprites"','versionName = "3.8.66-academy-guardians"')
patch(p,'versionCode = 91','versionCode = 92')
print("3.8.66: three illustrated academy guardian nodes with actual eligibility, original rewards and v3 art pack.")
