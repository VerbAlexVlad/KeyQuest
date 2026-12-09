from pathlib import Path
import shutil
import zipfile
import hashlib
import json
from PIL import Image
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
tests=root/"app/src/androidTest/java/ru/keyquest/app"
# Replace the draft geometry (including Kotlin generic spacing fix).
for name in ("AcademySceneLayout.kt","AcademySceneView.kt"):
    shutil.copyfile("overlays/v90/"+name,app/name)
pack=Path("KeyQuest-world01-academy-art.zip")
if pack.exists():
    with zipfile.ZipFile(pack) as z:
        assert set(z.namelist())=={"academy_world_01.webp","manifest.json"}
        info=z.getinfo("academy_world_01.webp")
        assert 0<info.file_size<=8000000
        assert z.getinfo("manifest.json").file_size<=16000
        art=z.read(info)
        manifest=json.loads(z.read("manifest.json"))
        assert manifest["world"]==1 and manifest["size"]==[1800,5400]
        assert hashlib.sha256(art).hexdigest()==manifest["sha256"]=="bc052f272dc0f2556d8b0105aca1458fe78eb234c9664001614c9db4f6228057"
        import io
        with Image.open(io.BytesIO(art)) as im:
            assert im.format=="WEBP" and im.size==(1800,5400)
            im.verify()
    dest=root/"app/src/main/assets/worlds/academy_world_01.webp"
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_bytes(art)
    print("World 1 original artwork verified and packaged.")
else:
    print("World 1 art archive missing: retain legacy map; no placeholder art installed.")
def patch(path,old,new):
    s=path.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(path),old[:150],s.count(old))
    path.write_text(s.replace(old,new),encoding="utf-8")
p=app/"MainActivity.kt"
patch(p,'        val atmosphere=WorldAtmosphere.forWorld(w.number)',
'''        val academyArt=if(w.number==1)AcademySceneView.load(this) else null
        if(academyArt!=null){
            if(route.parent==null)add(body,route,4)
            val scene=AcademySceneView(this,academyArt)
            val current=QuestAppearance.next(a)
            val generation=pageGeneration
            for((index,skill) in w.skills.withIndex()){
                val local=index+1
                val open=Academy.open(a,skill);val done=Academy.completed(a,skill);val theory=Academy.theoryPassed(a,skill)
                val stars=if(done)3 else if(theory)2 else if(GuidedCourse.contains(skill)&&guidedCursor(skill)>=GuidedCourse.lessons.getValue(skill).size)1 else 0
                val focus=open&&skill==current
                val visualState=QuestDesign.lessonState(open,done,progress.guidedResume.active(skill),stars)
                val status=when{done->"Освоено";!open->"Закрыто";visualState==QuestDesign.LessonState.STARTED->"Продолжить";focus->"Начать";else->"Доступно"}
                val node=col().apply{
                    gravity=Gravity.CENTER
                    minimumHeight=dp(48)
                    setPadding(dp(7),dp(5),dp(7),dp(5))
                    background=QuestDesign.plaque(visualState,focus,resources.displayMetrics.density)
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
                    },LinearLayout.LayoutParams(-1,-2))
                    setOnClickListener{if(generation==pageGeneration){
                        if(open)studyLesson(skill)
                        else AlertDialog.Builder(this@MainActivity).setTitle(skill.title).setMessage("Сначала изучи: "+Academy.lesson(skill).requires.filterNot{Academy.theoryPassed(a,it)}.joinToString{it.title}).setPositiveButton("Понятно",null).show()
                    }}
                }
                scene.addLesson(local,node)
            }
            add(body,scene,4)
            val nextIndex=w.skills.indexOf(current)
            scene.scrollToLesson(if(nextIndex>=0)nextIndex+1 else if(w.skills.all{Academy.completed(a,it)})10 else 1)
        }else{
        val atmosphere=WorldAtmosphere.forWorld(w.number)''')
patch(p,'        add(map,text("Звёзды: шаги, теория, полный зачёт. Следуй по лестницам от урока 1 к уроку 10.",12,muted),4)',
'''        add(map,text("Звёзды: шаги, теория, полный зачёт. Следуй по лестницам от урока 1 к уроку 10.",12,muted),4)
        }''')
p=tests/"NavigationInstrumentedTest.kt"
s=p.read_text(encoding="utf-8")
start=s.index('                    assertEquals(listOf(1,2,4,3,5,6,8,7,9,10)')
end=s.index('                    assertEquals(number>1,arrow("Предыдущий мир").isEnabled)',start)
old=s[start:end]
assert "WorldPortalView" in old and "MentorPortrait" in old and "BossPortrait" in old
new='''                    val fullScene=views().filterIsInstance<AcademySceneView>().firstOrNull()
                    if(fullScene!=null){
                        assertEquals(1,number)
                        assertEquals((1..10).toList(),nodes.map{it.tag.toString().substringAfterLast("-").toInt()})
                        assertEquals(0,views().count{it.tag=="world-route-link"})
                        assertTrue(nodes.all{it.isClickable&&it.isFocusable})
                        assertEquals(3,views().filterIsInstance<BossPortrait>().count())
                    }else{
'''+old+'''                    }
'''
p.write_text(s[:start]+new+s[end:],encoding="utf-8")
p=root/"app/build.gradle.kts"
patch(p,'versionName = "3.8.63-design-foundation"','versionName = "3.8.64-academy-scene"')
patch(p,'versionCode = 89','versionCode = 90')
print("3.8.64: optional original continuous academy scene; corrected generic syntax and calibrated anchors.")
