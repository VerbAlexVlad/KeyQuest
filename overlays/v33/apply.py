from pathlib import Path
import shutil
import zipfile
import hashlib

root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
shutil.copyfile("overlays/v33/RasterArt.kt",app/"RasterArt.kt")
# The artwork is a separate, verified local resource bundle; never silently publish
# a build that has fallen back to the old geometric background.
pack=Path("KeyQuest-art-v33.zip")
assert pack.is_file(),"Upload KeyQuest-art-v33.zip to the repository root."
assert hashlib.sha256(pack.read_bytes()).hexdigest()=="7eacfcc876c2dccf616bf46899a2093977c9b302e9c67e6853caf9a8c36548d7","Wrong or damaged art bundle"
assets=root/"app/src/main/assets/art_v33"
assets.mkdir(parents=True,exist_ok=True)
required={"background.jpg","stand.jpg","center.jpg","feet.jpg","shoulders.jpg","mentor.jpg"}|{f"gate_{i}.jpg" for i in range(1,11)}
with zipfile.ZipFile(pack) as z:
    assert z.testzip() is None
    assert set(z.namelist())==required|{"manifest.json"}
    for name in sorted(required):
        data=z.read(name)
        assert data[:2]==b"\xff\xd8" and len(data)>1000,name
        (assets/name).write_bytes(data)
p=app/"MainActivity.kt"
s=p.read_text(encoding="utf-8")
def change(old,new):
    global s
    assert s.count(old)==1,(old[:90],s.count(old))
    s=s.replace(old,new)
change('background=PaintedHall(appearance.theme==QuestAppearance.Theme.LIGHT,name)', 'background=RasterArt.backdrop(this@MainActivity,appearance.theme==QuestAppearance.Theme.LIGHT)')
# Give the map more vertical space: the world title is already in its own header.
change('add(body,text(title,27,white,true).apply{if(android.os.Build.VERSION.SDK_INT>=28)isAccessibilityHeading=true},10); if(subtitle.isNotEmpty()) add(body,text(subtitle,15,muted),4)',
'''if(name!="world"){add(body,text(title,if(name.startsWith("guided"))23 else 27,white,true).apply{if(android.os.Build.VERSION.SDK_INT>=28)isAccessibilityHeading=true},if(name.startsWith("guided"))4 else 10); if(subtitle.isNotEmpty()) add(body,text(subtitle,15,muted),4)}''')
change('val portrait=CatMentor(this,mood)','val portrait=RasterArt.mentor(this)')
change('private fun mentorLine(parent:LinearLayout,message:String,mood:Int=0):CatMentor{','private fun mentorLine(parent:LinearLayout,message:String,mood:Int=0):View{')
change('val guide=CatMentor(this,0)','val guide=RasterArt.mentor(this)')
change('guide.setExpression(if(correct)1 else 2);guideRow.visibility=View.VISIBLE','guideRow.visibility=View.VISIBLE')
# Use real illustrated gate fragments with state separate from text and scores.
change('addView(PaintedGate(this@MainActivity,Beginner.level(skill),open,stars,open&&skill==current),LinearLayout.LayoutParams(-1,dp(104)))',
'''val local=w.skills.indexOf(skill)+1
                    addView(RasterArt.gate(this@MainActivity,local,open,open&&skill==current),LinearLayout.LayoutParams(-1,dp(84)))''')
change('addView(text(skill.title,13,if(open)palette.primaryInk else white,true).apply{gravity=Gravity.CENTER;minHeight=dp(39);setPadding(dp(4),dp(4),dp(4),dp(4));background=rounded(if(open)gold else palette.button,10);importantForAccessibility=View.IMPORTANT_FOR_ACCESSIBILITY_NO},LinearLayout.LayoutParams(-1,-2))',
'''addView(text(skill.title,12,0xff2c231b.toInt(),true).apply{
                        gravity=Gravity.CENTER;minHeight=dp(35);setPadding(dp(3),dp(3),dp(3),dp(3))
                        background=CastleSkin.panel(if(open&&skill==current)0xfff0cc83.toInt() else if(open)0xffdbc29a.toInt() else 0xffc7b5a1.toInt(),0xff9a7951.toInt(),open&&skill==current,dp(11).toFloat())
                        importantForAccessibility=View.IMPORTANT_FOR_ACCESSIBILITY_NO
                    },LinearLayout.LayoutParams(-1,-2))
                    addView(text("★".repeat(stars)+"☆".repeat(3-stars),14,if(stars>0)gold else muted,true).apply{gravity=Gravity.CENTER;importantForAccessibility=View.IMPORTANT_FOR_ACCESSIBILITY_NO},LinearLayout.LayoutParams(-1,-2))''')
change('minHeight=dp(110);','minHeight=dp(110);') if False else None
# No duplicate progress headers; keep accurate overall world count and stars.
change('page("world","Миры","Мир "+w.number+" из 12")','page("world","Миры","")')
change('val state=QuestAppearance.status(w,a,g);add(body,text(state.mastered.toString()+"/"+state.total+" уроков · "+state.victories+"/"+state.challenges+" побед",13,muted).apply{gravity=Gravity.CENTER},3);bar(body,state.mastered,state.total)',
'''val state=QuestAppearance.status(w,a,g);add(body,text("Мир "+w.number+" из 12 · "+state.mastered+"/"+state.total+" уроков · "+state.victories+"/"+state.challenges+" побед",12,muted).apply{gravity=Gravity.CENTER},2)''')
# The previous carousel is replaced with a vertical sequence, each image with
# its own immediately-following caption. Precise music diagrams are retained
# until the corresponding new illustrations have been reviewed.
start=s.index("    private fun lessonPictures(")
end=s.index("    private fun guidedQuestion(",start)
s=s[:start]+'''    private fun lessonPictures(parent:LinearLayout,scenes:List<VisualScene>){
        for((i,scene) in scenes.withIndex()){
            val item=col().apply{
                background=CastleSkin.panel(panel,palette.outline,radius=dp(12).toFloat())
                setPadding(dp(5),dp(5),dp(5),dp(8))
            }
            val art=RasterArt.illustration(this,scene)
            if(art!=null)add(item,art,0)else add(item,LessonIllustration(this,scene),0,166)
            add(item,text(if(scenes.size>1)(i+1).toString()+". "+scene.caption else scene.caption,16,white,true),7)
            add(parent,item,if(i==0)0 else 10)
        }
    }
'''+s[end:]
# The home hero uses the actual generated stand art rather than flat vector scenery.
change('add(c,RoomPortrait(this,0),0,140)',
'''val hero=RasterArt.illustration(this,VisualScene("stand","Музыкальная академия"))
        if(hero!=null)add(c,hero,0)else add(c,RoomPortrait(this,0),0,140)''')
# Add all four explicit setup rules to the recap; preserve stable question IDs.
guide=root/"core/src/main/kotlin/ru/keyquest/core/GuidedCourse.kt"
g=guide.read_text(encoding="utf-8")
old="Плечи расслаблены (свободны), стопы на полу."
new="Синтезатор стоит устойчиво. Сиди по центру клавиатуры. Обе стопы на полу. Плечи расслаблены (свободны)."
assert g.count(old)==1
g=g.replace(old,new)
guide.write_text(g,encoding="utf-8")
p.write_text(s,encoding="utf-8")
gradle=root/"app/build.gradle.kts"
t=gradle.read_text(encoding="utf-8")
assert 'versionName = "3.2.0-preview1"' in t
gradle.write_text(t.replace('versionName = "3.2.0-preview1"','versionName = "3.3.0-art-preview1"').replace("versionCode = 20","versionCode = 21"),encoding="utf-8")
print("Raster art overlay applied: 16 verified JPEGs; lesson pictures stacked in reading order")
