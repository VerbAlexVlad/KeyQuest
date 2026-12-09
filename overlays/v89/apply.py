from pathlib import Path
import shutil
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
tests=root/"app/src/androidTest/java/ru/keyquest/app"
for name in ("QuestDesign.kt","AcademySceneLayout.kt"):
    shutil.copyfile("overlays/v89/"+name,app/name)
shutil.copyfile("overlays/v89/QuestDesignInstrumentedTest.kt",tests/"QuestDesignInstrumentedTest.kt")
def patch(path,old,new):
    s=path.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(path),old[:150],s.count(old))
    path.write_text(s.replace(old,new),encoding="utf-8")
p=app/"MainActivity.kt"
patch(p,'val (id,title)=item;val active=name==id;val tint=if(active)palette.primaryInk else muted',
'''val (id,title)=item;val active=name==id
            val fantasy=appearance.theme==QuestAppearance.Theme.DARK
            val tint=if(fantasy){if(active)QuestDesign.background else QuestDesign.muted}else if(active)palette.primaryInk else muted''')
patch(p,'background=rounded(if(active)gold else palette.button,13);isFocusable=true;isClickable=true',
'''background=if(fantasy)QuestDesign.nav(active,resources.displayMetrics.density) else rounded(if(active)gold else palette.button,13);isFocusable=true;isClickable=true''')
patch(p,'val focus=open&&skill==current\n                val status=when{done->"Освоено";focus->"Следующий урок";open->"Доступно";else->"Закрыто"}',
'''val focus=open&&skill==current
                val visualState=QuestDesign.lessonState(open,done,progress.guidedResume.active(skill),stars)
                val status=when{done->"Освоено";!open->"Закрыто";visualState==QuestDesign.LessonState.STARTED->"Продолжить";focus->"Следующий урок";else->"Доступно"}''')
patch(p,'addView(text(skill.title,13,0xff2c231b.toInt(),true).apply{',
'''addView(text(skill.title,13,if(open)QuestDesign.ink else QuestDesign.muted,true).apply{''')
patch(p,'background=CastleSkin.panel(if(focus)0xfff0cc83.toInt() else if(open)0xffdbc29a.toInt() else 0xffc7b5a1.toInt(),0xff9a7951.toInt(),focus,dp(9).toFloat())',
'''background=QuestDesign.plaque(visualState,focus,resources.displayMetrics.density)''')
patch(p,'addView(text("УРОК "+local+" / "+w.skills.size,12,0xfff0d7a2.toInt(),true).apply{',
'''addView(text("УРОК "+local+" / "+w.skills.size,12,QuestDesign.activeGold,true).apply{''')
p=root/"app/build.gradle.kts"
patch(p,'versionName = "3.8.62-signing"','versionName = "3.8.63-design-foundation"')
patch(p,'versionCode = 88','versionCode = 89')
print("3.8.63: design tokens, dark navigation, five evidence-based plaque states, draft full-scene coordinate contract.")
