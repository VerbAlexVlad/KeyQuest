from pathlib import Path
import runpy
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
tests=root/"app/src/androidTest/java/ru/keyquest/app"
runpy.run_path("overlays/v69/render.py",run_name="__main__")
def patch(path,old,new):
    s=path.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(path),old[:150],s.count(old))
    path.write_text(s.replace(old,new),encoding="utf-8")
p=app/"MainActivity.kt"
patch(p,"        add(banner,text(atmosphere.name,20,atmosphere.accent,true),0)",'''        RasterArt.illustration(this,VisualScene("world_scene_"+w.number,atmosphere.name))?.let{scene->
            scene.tag="world-scene-"+w.number
            add(banner,scene,0)
        }
        add(banner,text(atmosphere.name,20,atmosphere.accent,true),8)''')
patch(tests/"NavigationInstrumentedTest.kt",'                    assertEquals(1,views().count{it.tag=="world-atmosphere-"+number})',
'''                    assertEquals(1,views().count{it.tag=="world-atmosphere-"+number})
                    assertEquals(1,views().count{it.tag=="world-scene-"+number})''')
p=root/"app/build.gradle.kts"
patch(p,'versionName = "3.8.42-world-atmosphere"','versionName = "3.8.43-world-scenes"')
patch(p,"versionCode = 68","versionCode = 69")
print("3.8.43: twelve local scenic banners; corrected duplicate route attachment.")
