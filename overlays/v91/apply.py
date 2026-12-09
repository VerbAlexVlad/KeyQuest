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
shutil.copyfile("overlays/v91/AcademySpriteArt.kt",app/"AcademySpriteArt.kt")
pack=Path("KeyQuest-world01-academy-pack-v2.zip")
expected={
    "academy_world_01.webp":("bc052f272dc0f2556d8b0105aca1458fe78eb234c9664001614c9db4f6228057",(1800,5400)),
    "sprites/door_locked.webp":("c336b9190772fed5490549719d67aa71eb443a25bc2e1085ba13d298bdb7b446",(473,498)),
    "sprites/door_available.webp":("24d74784ebaf44179b8a1c85746c78ea1d333772b3e86b028a93d5c3147be4bb",(474,497)),
    "sprites/door_open.webp":("46d1e7dada6b7bfab8e9e8857b20e2ed21f04c9f32916f7466d804a5f272e3ee",(473,497)),
    "sprites/plaque.webp":("1d4f5b24252a6a1f5d63b0916729973dd76d028e4057617aeef34f7818eae72f",(502,225)),
    "sprites/medallion.webp":("7f1e7051976763f8a9bba022a9ef680b81e95141fe1c2e176a941c46bfad819e",(413,411)),
    "sprites/star.webp":("e42f8d0d5abb01d3555b4b706d7fd283b5af8c6ea85b7c486eb5e7697a790282",(400,373)),
}
if pack.exists():
    with zipfile.ZipFile(pack) as z:
        assert len(z.namelist())==len(expected)+1 and set(z.namelist())==set(expected)|{"manifest.json"}
        assert z.getinfo("manifest.json").file_size<=16000
        manifest=json.loads(z.read("manifest.json"))
        assert manifest["version"]==2 and manifest["world"]==1 and set(manifest["files"])==set(expected)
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
    print("World 1 complete art pack: seven WebP assets verified.")
else:
    print("Complete academy pack missing: use existing world art or legacy map.")
def patch(path,old,new):
    s=path.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(path),old[:150],s.count(old))
    path.write_text(s.replace(old,new),encoding="utf-8")
p=app/"MainActivity.kt"
patch(p,'            val scene=AcademySceneView(this,academyArt)\n            val current=QuestAppearance.next(a)',
'''            val scene=AcademySceneView(this,academyArt)
            val spriteArt=AcademySpriteArt.load(this)
            val current=QuestAppearance.next(a)''')
old='''                    background=QuestDesign.plaque(visualState,focus,resources.displayMetrics.density)
                    isClickable=true;isFocusable=true
                    contentDescription=skill.title+", "+stars+" из 3 звёзд"+if(done)", освоено" else if(open)", доступно" else ", закрыто"
                    importantForAccessibility=View.IMPORTANT_FOR_ACCESSIBILITY_YES
                    addView(text(local.toString()+" · "+skill.title,13,if(open)QuestDesign.ink else QuestDesign.muted,true).apply{
                        gravity=Gravity.CENTER
                        importantForAccessibility=View.IMPORTANT_FOR_ACCESSIBILITY_NO
                    },LinearLayout.LayoutParams(-1,-2))
                    addView(text("★".repeat(stars)+"☆".repeat(3-stars)+" · "+(if(!open)"🔒 " else if(focus)"▶ " else "")+status,11,if(focus)QuestDesign.play else if(stars>0)QuestDesign.activeGold else QuestDesign.muted,true).apply{
                        gravity=Gravity.CENTER
                        importantForAccessibility=View.IMPORTANT_FOR_ACCESSIBILITY_NO
                    },LinearLayout.LayoutParams(-1,-2))'''
new='''                    background=if(spriteArt==null)QuestDesign.plaque(visualState,focus,resources.displayMetrics.density) else null
                    isClickable=true;isFocusable=true
                    contentDescription="Урок "+local+" · "+skill.title+", "+stars+" из 3 звёзд"+if(done)", освоено" else if(open)", доступно" else ", закрыто"
                    importantForAccessibility=View.IMPORTANT_FOR_ACCESSIBILITY_YES
                    if(spriteArt!=null){
                        setPadding(0,0,0,0)
                        val visual=row().apply{gravity=Gravity.CENTER_VERTICAL}
                        val portal=AcademyPortalBadge(this@MainActivity,spriteArt,visualState,local)
                        visual.addView(portal,LinearLayout.LayoutParams(dp(42),dp(56)))
                        val words=col().apply{
                            gravity=Gravity.CENTER
                            minimumHeight=dp(58)
                            background=spriteArt.plaqueBackground(this@MainActivity,visualState)
                            setPadding(dp(9),dp(8),dp(9),dp(8))
                            importantForAccessibility=View.IMPORTANT_FOR_ACCESSIBILITY_NO
                            addView(text(skill.title,12,if(open)QuestDesign.ink else QuestDesign.muted,true).apply{
                                gravity=Gravity.CENTER
                                importantForAccessibility=View.IMPORTANT_FOR_ACCESSIBILITY_NO
                            },LinearLayout.LayoutParams(-1,-2))
                            addView(AcademyStarStrip(this@MainActivity,spriteArt,stars),LinearLayout.LayoutParams(dp(39),dp(13)))
                            addView(text((if(focus)"▶ " else "")+status,11,if(focus)QuestDesign.play else QuestDesign.ink,true).apply{
                                gravity=Gravity.CENTER
                                importantForAccessibility=View.IMPORTANT_FOR_ACCESSIBILITY_NO
                            },LinearLayout.LayoutParams(-1,-2))
                        }
                        visual.addView(words,LinearLayout.LayoutParams(0,-2,1f))
                        addView(visual,LinearLayout.LayoutParams(-1,-2))
                    }else{
                        addView(text(local.toString()+" · "+skill.title,13,if(open)QuestDesign.ink else QuestDesign.muted,true).apply{
                            gravity=Gravity.CENTER
                            importantForAccessibility=View.IMPORTANT_FOR_ACCESSIBILITY_NO
                        },LinearLayout.LayoutParams(-1,-2))
                        addView(text("★".repeat(stars)+"☆".repeat(3-stars)+" · "+(if(!open)"🔒 " else if(focus)"▶ " else "")+status,11,if(focus)QuestDesign.play else if(stars>0)QuestDesign.activeGold else QuestDesign.muted,true).apply{
                            gravity=Gravity.CENTER
                            importantForAccessibility=View.IMPORTANT_FOR_ACCESSIBILITY_NO
                        },LinearLayout.LayoutParams(-1,-2))
                    }'''
patch(p,old,new)
# Expand the tappable group slightly when detailed door artwork is used. Alternate
# scene sides remain separated. Retain the old width when only the v1 art is present.
p=app/"AcademySceneView.kt"
patch(p,'            val fraction=if(child.tag=="world-route-node-1").56f else .43f',
'''            val hasSprite=child.findViewWithTag<View>("academy-door-"+child.tag.toString().substringAfterLast("-"))!=null
            val fraction=if(child.tag=="world-route-node-1") .56f else if(hasSprite) .48f else .43f''')
p=tests/"NavigationInstrumentedTest.kt"
patch(p,'                        assertEquals(0,views().count{it.tag=="world-route-link"})',
'''                        assertEquals(0,views().count{it.tag=="world-route-link"})
                        val packaged=activity.assets.list("worlds/sprites").orEmpty().contains("door_locked.webp")
                        val doors=views().filterIsInstance<AcademyPortalBadge>().toList()
                        val stars=views().filterIsInstance<AcademyStarStrip>().toList()
                        assertEquals(if(packaged)10 else 0,doors.size)
                        assertEquals(if(packaged)10 else 0,stars.size)
                        if(packaged){
                            assertEquals((1..10).toSet(),doors.map{it.lesson}.toSet())
                            for(door in doors){
                                val node=nodes.first{it.tag=="world-route-node-"+door.lesson}
                                val desc=node.contentDescription.toString()
                                assertEquals(desc.endsWith(", закрыто"),door.state==QuestDesign.LessonState.LOCKED)
                                val strip=node.findViewWithTag<AcademyStarStrip>("academy-stars")
                                assertNotNull(strip)
                                assertTrue(desc.contains(", "+strip!!.earned+" из 3 звёзд"))
                            }
                        }''')
p=tests/"QuestDesignInstrumentedTest.kt"
patch(p,'    @Test fun sceneCoordinatesScaleTogetherAndAscend(){',
'''    @Test fun doorArtworkFollowsLessonState(){
        val s=QuestDesign.LessonState
        assertEquals("door_locked",AcademySpriteArt.doorName(QuestDesign.LessonState.LOCKED))
        assertEquals("door_available",AcademySpriteArt.doorName(QuestDesign.LessonState.AVAILABLE))
        assertEquals("door_open",AcademySpriteArt.doorName(QuestDesign.LessonState.STARTED))
        assertEquals("door_open",AcademySpriteArt.doorName(QuestDesign.LessonState.COMPLETED))
        assertEquals("door_open",AcademySpriteArt.doorName(QuestDesign.LessonState.THREE_STARS))
    }
    @Test fun sceneCoordinatesScaleTogetherAndAscend(){'''.replace('        val s=QuestDesign.LessonState\n',''))
p=root/"app/build.gradle.kts"
patch(p,'versionName = "3.8.64-academy-scene"','versionName = "3.8.65-academy-sprites"')
patch(p,'versionCode = 90','versionCode = 91')
print("3.8.65: original transparent door, plaque, medallion and star sprites, complete optional pack and state tests.")
