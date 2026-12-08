from pathlib import Path
import shutil
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
tests=root/"app/src/androidTest/java/ru/keyquest/app"
shutil.copyfile("overlays/v68/WorldAtmosphere.kt",app/"WorldAtmosphere.kt")
def patch(path,old,new):
    s=path.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(path),old[:150],s.count(old))
    path.write_text(s.replace(old,new),encoding="utf-8")
p=app/"MainActivity.kt"
patch(p,"        add(body,route,4)\n        val map=col();",'''        val atmosphere=WorldAtmosphere.forWorld(w.number)
        val banner=col().apply{
            tag="world-atmosphere-"+w.number
            setPadding(dp(14),dp(12),dp(14),dp(12))
            background=atmosphere.backdrop(dp(16).toFloat())
        }
        add(banner,text(atmosphere.name,20,atmosphere.accent,true),0)
        add(banner,text(atmosphere.subtitle,14,0xffeee8dc.toInt()),5)
        if(route.parent===body)body.removeView(route)
        add(body,banner,6)
        if(route.parent==null)add(body,route,4)
        val map=col();''')
patch(p,'background=CastleSkin.panel(if(focus)0xff433622.toInt() else 0xff20283b.toInt(),\n                        if(focus)gold else if(done)0xff88a78a.toInt() else 0xff596176.toInt(),focus,dp(14).toFloat())',
'''background=CastleSkin.panel(if(focus)0xff433622.toInt() else atmosphere.bottom,
                        if(focus)gold else if(done)0xff88a78a.toInt() else atmosphere.accent,focus,dp(14).toFloat())''')
patch(tests/"NavigationInstrumentedTest.kt",'                    assertTrue(nodes.all{it.isClickable&&it.isFocusable})',
'''                    assertTrue(nodes.all{it.isClickable&&it.isFocusable})
                    assertEquals(1,views().count{it.tag=="world-atmosphere-"+number})''')
p=root/"app/build.gradle.kts"
patch(p,'versionName = "3.8.41-world-route"','versionName = "3.8.42-world-atmosphere"')
patch(p,"versionCode = 67","versionCode = 68")
with p.open("a",encoding="utf-8") as out:
    out.write("""
if(System.getenv("KEYQUEST_ISOLATED_PREVIEW") == "true"){
    android {
        buildTypes.getByName("debug").applicationIdSuffix = ".preview"
    }
}
""")
print("3.8.42: twelve distinct world palettes, map test compilation fix and isolated preview option.")
