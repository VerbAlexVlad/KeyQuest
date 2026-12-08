from pathlib import Path
import shutil
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
tests=root/"app/src/androidTest/java/ru/keyquest/app"
shutil.copyfile("overlays/v70/WorldPortalView.kt",app/"WorldPortalView.kt")
def patch(path,old,new):
    s=path.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(path),old[:150],s.count(old))
    path.write_text(s.replace(old,new),encoding="utf-8")
patch(app/"MainActivity.kt",
      "addView(RasterArt.gate(this@MainActivity,local,open,focus),LinearLayout.LayoutParams(-1,dp(84)))",
      "addView(WorldPortalView(this@MainActivity,w.number,local,open,done,focus),LinearLayout.LayoutParams(-1,dp(98)))")
patch(tests/"NavigationInstrumentedTest.kt",
      '                    assertEquals(1,views().count{it.tag=="world-scene-"+number})',
      '''                    assertEquals(1,views().count{it.tag=="world-scene-"+number})
                    val portals=views().filterIsInstance<WorldPortalView>().toList()
                    assertEquals(10,portals.size)
                    assertTrue(portals.all{it.world==number&&it.lesson in 1..10})
                    assertEquals((1..10).toSet(),portals.map{it.lesson}.toSet())
                    for(portal in portals){
                        val node=nodes.first{it.tag=="world-route-node-"+portal.lesson}
                        val description=node.contentDescription.toString()
                        assertEquals(description.endsWith(", закрыто"),!portal.unlocked)
                        assertEquals(description.endsWith(", освоено"),portal.mastered)
                        assertTrue(!portal.focus||portal.unlocked)
                    }''')
p=root/"app/build.gradle.kts"
patch(p,'versionName = "3.8.43-world-scenes"','versionName = "3.8.44-world-portals"')
patch(p,"versionCode = 69","versionCode = 70")
print("3.8.44: native themed world portals with scene textures, four silhouettes and state-specific motifs.")
