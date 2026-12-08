from pathlib import Path
import shutil
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
tests=root/"app/src/androidTest/java/ru/keyquest/app"
shutil.copyfile("overlays/v71/WorldMentors.kt",app/"WorldMentors.kt")
def patch(path,old,new):
    s=path.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(path),old[:150],s.count(old))
    path.write_text(s.replace(old,new),encoding="utf-8")
p=app/"MainActivity.kt"
patch(p,"private fun mentorLine(parent:LinearLayout,message:String,mood:Int=0):View{",
        "private fun mentorLine(parent:LinearLayout,message:String,mood:Int=0,world:Int?=null):View{")
patch(p,"        val portrait=RasterArt.mentor(this)",
        "        val portrait=if(world==null)RasterArt.mentor(this) else MentorPortrait(this,world,mood)")
patch(p,'        add(words,text("Маэстро",12,gold,true),0)',
'''        val mentor=world?.let{WorldMentors.guide(it)}
        add(words,text(mentor?.name?:"Маэстро",14,gold,true),0)
        if(mentor!=null)add(words,text(mentor.role,12,muted),2)''')
patch(p,'        add(body,banner,6)',
'''        add(body,banner,6)
        val welcome=card()
        mentorLine(welcome,WorldMentors.guide(w.number).greeting,world=w.number)
        add(body,welcome,4)''')
patch(p,'mentorLine(c,if(passed)"Повтори правило или перейди к практике." else "Сначала посмотри на рисунки. Затем повтори действие сам. Вопрос будет только по изученному.",0)',
'''mentorLine(c,if(passed)"Повтори правило или перейди к практике." else "Сначала посмотри на рисунки. Затем повтори действие сам. Вопрос будет только по изученному.",world=Game.worlds.first{ s in it.skills }.number)''')
patch(p,'mentorLine(c,"Это твоя короткая шпаргалка. Перед зачётом вспомни эти правила.",0)',
'''mentorLine(c,"Это твоя короткая шпаргалка. Перед зачётом вспомни эти правила.",world=Game.worlds.first{ s in it.skills }.number)''')
patch(p,'        val guide=RasterArt.mentor(this)',
'''        val guide=MentorPortrait(this,Game.worlds.first{ s in it.skills }.number)''')
patch(p,'            guideRow.visibility=View.VISIBLE',
'''            guide.express(if(correct)1 else 2);guideRow.visibility=View.VISIBLE''')
patch(tests/"NavigationInstrumentedTest.kt",
      '                    assertEquals(1,views().count{it.tag=="world-scene-"+number})',
      '''                    assertEquals(1,views().count{it.tag=="world-scene-"+number})
                    val mentors=views().filterIsInstance<MentorPortrait>().toList()
                    assertEquals(1,mentors.size)
                    assertEquals(number,mentors.first().world)
                    assertEquals(0,mentors.first().mood)
                    assertTrue(views().filterIsInstance<TextView>().any{it.text.toString()==WorldMentors.guide(number).name})''')
p=root/"app/build.gradle.kts"
patch(p,'versionName = "3.8.44-world-portals"','versionName = "3.8.45-world-mentors"')
patch(p,"versionCode = 70","versionCode = 71")
print("3.8.45: 12 named guides, themed portraits, world greeting, guided feedback moods; existing home mentor retained.")
