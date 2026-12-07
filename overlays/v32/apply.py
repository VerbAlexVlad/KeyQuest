from pathlib import Path
import shutil
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
shutil.copyfile("overlays/v32/PaintedHall.kt",app/"PaintedHall.kt")
p=app/"MainActivity.kt"
s=p.read_text(encoding="utf-8")
def change(old,new):
    global s
    assert s.count(old)==1,(old[:90],s.count(old))
    s=s.replace(old,new)

change('background=CastleBackdrop(appearance.theme==QuestAppearance.Theme.LIGHT)', 'background=PaintedHall(appearance.theme==QuestAppearance.Theme.LIGHT,name)')
change('add(c,CastleGate(this,skill?.let{Beginner.level(it)}?:120,true,if(skill==null)3 else 0,(world.number-1)%4),0,155)','add(c,RoomPortrait(this,0),0,140)')
change('        val p=card();add(p,text("Мой прогресс",16,gold,true),0);','''        val p=card();mentorLine(p,if(skill==null)"Ты завершил курс. Выбирай произведение для свободной практики." else if(deferred)"Не спеши. Без MIDI можно изучать доступную теорию, но зачёт исполнения требует инструмента." else "Один небольшой шаг за раз. Я покажу, что нужно запомнить, а затем проверим это на практике.",0)
        add(p,text("Мой прогресс",16,gold,true),8);''')
change('        val c=card();button(c,"Ноты и клавиши",true){notePracticeTab()};','        val c=card();add(c,RoomPortrait(this,2),0,105);button(c,"Ноты и клавиши",true){notePracticeTab()};')
change('val a=progress.academy;val g=progress.game;val c=card();add(c,text(Game.rank(a,g),21,gold,true),0);','val a=progress.academy;val g=progress.game;val c=card();add(c,RoomPortrait(this,3),0,105);add(c,text(Game.rank(a,g),21,gold,true),5);')
# Guide is intentionally not an always-on floating overlay and does not intercept touches.
change('    private fun bottomNavigation(name:String){','''    private fun mentorLine(parent:LinearLayout,message:String,mood:Int=0):CatMentor{
        val line=row()
        val portrait=CatMentor(this,mood)
        line.addView(portrait,LinearLayout.LayoutParams(dp(64),dp(68)))
        val words=col().apply{setPadding(dp(7),0,0,0)}
        add(words,text("Маэстро",12,gold,true),0)
        add(words,text(message,14,white),2)
        line.addView(words,LinearLayout.LayoutParams(0,-2,1f))
        add(parent,line,3)
        return portrait
    }
    private fun bottomNavigation(name:String){''')
# The 12 worlds keep the original progression, but each row has a visual route connector.
change('        val map=col();add(body,map,4);val generation=pageGeneration','''        val routeStars=w.skills.map{skill->if(Academy.completed(a,skill))3 else if(Academy.theoryPassed(a,skill))2 else if(GuidedCourse.contains(skill)&&guidedCursor(skill)>=GuidedCourse.lessons.getValue(skill).size)1 else 0}.sum()
        val route=card();val line=row()
        line.addView(text("Маршрут обучения",15,gold,true),LinearLayout.LayoutParams(0,-2,1f))
        line.addView(text(routeStars.toString()+" / "+(w.skills.size*3)+" ★",15,gold,true))
        add(route,line,0);bar(route,routeStars,w.skills.size*3)
        val map=col();add(body,map,2);val generation=pageGeneration
        val current=QuestAppearance.next(a)''')
change('if(j==1)r.addView(text("• •",13,gold,true).apply{gravity=Gravity.CENTER},LinearLayout.LayoutParams(dp(22),-2))','if(j==1)r.addView(StairConnector(this@MainActivity,index%2),LinearLayout.LayoutParams(dp(24),dp(27)))')
change('addView(CastleGate(this@MainActivity,Beginner.level(skill),open,stars,(Beginner.level(skill)-1)%4),LinearLayout.LayoutParams(-1,dp(102)))','addView(PaintedGate(this@MainActivity,Beginner.level(skill),open,stars,open&&skill==current),LinearLayout.LayoutParams(-1,dp(104)))')
change('if(index<4)add(map,text("•  •  •",13,gold,true).apply{gravity=if(index%2==0)Gravity.END else Gravity.START;setPadding(dp(40),0,dp(40),0)},0)','''if(index<4){
                val stairs=row().apply{gravity=if(index%2==0)Gravity.END else Gravity.START;setPadding(dp(35),0,dp(35),0)}
                stairs.addView(StairConnector(this@MainActivity,index%2),LinearLayout.LayoutParams(dp(96),dp(24)));add(map,stairs,0)
            }''')
change('Свечение показывает доступные уровни.','Свечение отмечает следующий незачтённый урок. Замок означает, что нужны предыдущие знания.')
change('        val c=card();add(c,text(if(passed)"Теория зачтена" else "Что ты сегодня узнаешь",20,gold,true),0)','''        val c=card();mentorLine(c,if(passed)"Повтори правило или перейди к практике." else "Сначала посмотри на рисунки. Затем повтори действие сам. Вопрос будет только по изученному.",0)
        add(c,text(if(passed)"Теория зачтена" else "Что ты сегодня узнаешь",20,gold,true),6)''')
# Update the guide in place on feedback; no modal animation or new navigation.
change('        val feedback=text("",16);val choices=mutableListOf<Button>()','''        val feedback=text("",16);val choices=mutableListOf<Button>()
        val guide=CatMentor(this,0)
        val guideRow=row();guideRow.addView(guide,LinearLayout.LayoutParams(dp(48),dp(53)))
        guideRow.addView(feedback,LinearLayout.LayoutParams(0,-2,1f))
        guideRow.visibility=View.GONE''')
change('            feedback.setTextColor(if(correct)green else red)','''            feedback.setTextColor(if(correct)green else red)
            guide.setExpression(if(correct)1 else 2);guideRow.visibility=View.VISIBLE''')
change('        add(c,feedback);add(body,advance)','        add(c,guideRow);add(body,advance)')
change('        val c=card();for((i,step) in steps.withIndex()){add(c,text((i+1).toString()+". "+step.title,15,gold,true));add(c,text(step.remember,17))}','''        val c=card();mentorLine(c,"Это твоя короткая шпаргалка. Перед зачётом вспомни эти правила.",0)
        for((i,step) in steps.withIndex()){add(c,text((i+1).toString()+". "+step.title,15,gold,true));add(c,text(step.remember,17))}''')
# Fix low contrast at the bottom of dark primary buttons without altering the light palette.
art=app/"CastleArt.kt"
t=art.read_text(encoding="utf-8");assert t.count('color("#B87826")')==1
art.write_text(t.replace('color("#B87826")','color("#D6A351")'),encoding="utf-8")
p.write_text(s,encoding="utf-8")
gradle=root/"app/build.gradle.kts"
t=gradle.read_text(encoding="utf-8")
assert 'versionName = "3.1.0-preview1"' in t
gradle.write_text(t.replace('versionName = "3.1.0-preview1"','versionName = "3.2.0-preview1"').replace("versionCode = 19","versionCode = 20"),encoding="utf-8")
test=root/"app/src/androidTest/java/ru/keyquest/app/CastleSceneryTest.kt"
shutil.copyfile("overlays/v32/CastleSceneryTest.kt",test)
print("Detailed visual academy overlay applied; guide, progress stars and shared room art")
