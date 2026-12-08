from pathlib import Path
import shutil
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
tests=root/"app/src/androidTest/java/ru/keyquest/app"
shutil.copyfile("overlays/v67/RouteStairs.kt",app/"RouteStairs.kt")
p=app/"MainActivity.kt"
s=p.read_text(encoding="utf-8")
start=s.index("        val map=col();add(body,map,2);val generation=pageGeneration")
end=s.index("        val bosses=card();",start)
assert "RasterArt.gate" in s[start:end] and "studyLesson(skill)" in s[start:end]
s=s[:start]+'''        add(body,route,4)
        val map=col();add(body,map,6);val generation=pageGeneration
        val current=QuestAppearance.next(a)
        val pairs=w.skills.chunked(2)
        for((index,pair) in pairs.withIndex()){
            val r=row().apply{gravity=Gravity.CENTER_VERTICAL}
            val ordered=if(index%2==0)pair else pair.reversed()
            for((j,skill) in ordered.withIndex()){
                if(j==1){
                    val next=pair.last()
                    r.addView(RouteStairs(this@MainActivity,if(index%2==0)1 else -1,Academy.open(a,next)),
                        LinearLayout.LayoutParams(dp(54),dp(62)))
                }
                val open=Academy.open(a,skill);val done=Academy.completed(a,skill);val theory=Academy.theoryPassed(a,skill)
                val stars=if(done)3 else if(theory)2 else if(GuidedCourse.contains(skill)&&guidedCursor(skill)>=GuidedCourse.lessons.getValue(skill).size)1 else 0
                val local=w.skills.indexOf(skill)+1
                val focus=open&&skill==current
                val status=when{done->"Освоено";focus->"Следующий урок";open->"Доступно";else->"Закрыто"}
                val v=col().apply{
                    tag="world-route-node-"+local
                    gravity=Gravity.CENTER;minimumHeight=dp(144);setPadding(dp(5),dp(5),dp(5),dp(6))
                    background=CastleSkin.panel(if(focus)0xff433622.toInt() else 0xff20283b.toInt(),
                        if(focus)gold else if(done)0xff88a78a.toInt() else 0xff596176.toInt(),focus,dp(14).toFloat())
                    isFocusable=true;isClickable=true
                    contentDescription=skill.title+", "+stars+" из 3 звёзд"+if(done)", освоено" else if(open)", доступно" else ", закрыто"
                    importantForAccessibility=View.IMPORTANT_FOR_ACCESSIBILITY_YES
                    addView(text("УРОК "+local+" / "+w.skills.size,12,0xfff0d7a2.toInt(),true).apply{
                        gravity=Gravity.CENTER;importantForAccessibility=View.IMPORTANT_FOR_ACCESSIBILITY_NO
                    },LinearLayout.LayoutParams(-1,-2))
                    addView(RasterArt.gate(this@MainActivity,local,open,focus),LinearLayout.LayoutParams(-1,dp(84)))
                    addView(text(skill.title,13,0xff2c231b.toInt(),true).apply{
                        gravity=Gravity.CENTER;minHeight=dp(40);setPadding(dp(3),dp(4),dp(3),dp(4))
                        background=CastleSkin.panel(if(focus)0xfff0cc83.toInt() else if(open)0xffdbc29a.toInt() else 0xffc7b5a1.toInt(),0xff9a7951.toInt(),focus,dp(9).toFloat())
                        importantForAccessibility=View.IMPORTANT_FOR_ACCESSIBILITY_NO
                    },LinearLayout.LayoutParams(-1,-2))
                    addView(text("★".repeat(stars)+"☆".repeat(3-stars),16,if(stars>0)0xfff0cd83.toInt() else 0xffc4c9d6.toInt(),true).apply{
                        gravity=Gravity.CENTER;importantForAccessibility=View.IMPORTANT_FOR_ACCESSIBILITY_NO
                    },LinearLayout.LayoutParams(-1,-2))
                    addView(text(status,12,if(done)0xffb5dfb1.toInt() else 0xffe2d9c8.toInt(),true).apply{
                        gravity=Gravity.CENTER;importantForAccessibility=View.IMPORTANT_FOR_ACCESSIBILITY_NO
                    },LinearLayout.LayoutParams(-1,-2))
                    setOnClickListener{if(generation==pageGeneration){if(open)studyLesson(skill)else AlertDialog.Builder(this@MainActivity).setTitle(skill.title).setMessage("Сначала изучи: "+Academy.lesson(skill).requires.filterNot{Academy.theoryPassed(a,it)}.joinToString{it.title}).setPositiveButton("Понятно",null).show()}}
                }
                r.addView(v,LinearLayout.LayoutParams(0,-2,1f))
            }
            add(map,r,1)
            if(index<pairs.lastIndex){
                val bridge=row().apply{gravity=Gravity.CENTER_VERTICAL}
                val spacer=View(this@MainActivity)
                val side=col().apply{gravity=Gravity.CENTER}
                side.addView(RouteStairs(this@MainActivity,0,Academy.open(a,pairs[index+1].first())),LinearLayout.LayoutParams(dp(62),dp(64)))
                if(index%2==0){
                    bridge.addView(spacer,LinearLayout.LayoutParams(0,dp(1),1f))
                    bridge.addView(View(this@MainActivity),LinearLayout.LayoutParams(dp(54),dp(1)))
                    bridge.addView(side,LinearLayout.LayoutParams(0,-2,1f))
                }else{
                    bridge.addView(side,LinearLayout.LayoutParams(0,-2,1f))
                    bridge.addView(View(this@MainActivity),LinearLayout.LayoutParams(dp(54),dp(1)))
                    bridge.addView(spacer,LinearLayout.LayoutParams(0,dp(1),1f))
                }
                add(map,bridge,0)
            }
        }
        add(map,text("Звёзды: шаги, теория, полный зачёт. Следуй по лестницам от урока 1 к уроку 10.",12,muted),4)
'''+s[end:]
p.write_text(s,encoding="utf-8")
p=tests/"NavigationInstrumentedTest.kt"
s=p.read_text(encoding="utf-8")
anchor='                    assertEquals(number>1,arrow("Предыдущий мир").isEnabled)'
assert s.count(anchor)==1
s=s.replace(anchor,'''                    val nodes=views().filter{it.tag?.toString()?.startsWith("world-route-node-")==true}.toList()
                    assertEquals("Ten route nodes in world "+number,10,nodes.size)
                    assertEquals((1..10).map{"world-route-node-"+it}.toSet(),nodes.map{it.tag.toString()}.toSet())
                    assertEquals(listOf(1,2,4,3,5,6,8,7,9,10),nodes.map{it.tag.toString().substringAfterLast("-").toInt()})
                    assertEquals("Nine connectors in world "+number,9,views().count{it.tag=="world-route-link"})
                    assertTrue(nodes.all{it.isClickable&&it.isFocusable})
'''+anchor)
p.write_text(s,encoding="utf-8")
p=root/"app/build.gradle.kts"
s=p.read_text(encoding="utf-8")
for old,new in [('versionName = "3.8.40-concert-audit"','versionName = "3.8.41-world-route"'),("versionCode = 66","versionCode = 67")]:
    assert s.count(old)==1,old
    s=s.replace(old,new)
p.write_text(s,encoding="utf-8")
print("3.8.41: larger stair links, explicit numbered route cards, world progress header and 12-world route navigation tests.")
