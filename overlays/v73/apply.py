from pathlib import Path
import shutil
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
tests=root/"app/src/androidTest/java/ru/keyquest/app"
shutil.copyfile("overlays/v73/QuestEffects.kt",app/"QuestEffects.kt")
def patch(path,old,new):
    s=path.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(path),old[:150],s.count(old))
    path.write_text(s.replace(old,new),encoding="utf-8")
p=app/"MainActivity.kt"
patch(p,'        add(body,banner,6)',
'''        add(body,banner,6)
        QuestEffects.entrance(banner)''')
patch(p,'        body.addView(encounter,0,LinearLayout.LayoutParams(-1,-2))',
'''        body.addView(encounter,0,LinearLayout.LayoutParams(-1,-2))
        QuestEffects.entrance(encounter)''')
patch(p,'            guide.express(if(correct)1 else 2);guideRow.visibility=View.VISIBLE',
'''            guide.express(if(correct)1 else 2);guideRow.visibility=View.VISIBLE
            QuestEffects.answer(guide,correct)''')
patch(p,'        val saved=progress.recordStudy(s,items,answers,elapsed,false);val wrong=items.zip(answers).filter{it.first.answer!=it.second}',
'''        val alreadyPassed=Academy.theoryPassed(progress.academy,s)
        val saved=progress.recordStudy(s,items,answers,elapsed,false);val wrong=items.zip(answers).filter{it.first.answer!=it.second}''')
patch(p,'            guidedResumeStore().finish(s)',
'''            guidedResumeStore().finish(s)
            if(!alreadyPassed&&Academy.theoryPassed(progress.academy,s)){
                val celebration=text("✦  Теория впервые зачтена",19,gold,true).apply{gravity=Gravity.CENTER;tag="first-theory-celebration"}
                add(c,celebration,8)
                QuestEffects.reward(celebration)
            }''')
patch(p,'button(d,"Оформление и доступность"){appearanceMenu()}',
'''button(d,"Оформление и доступность"){appearanceMenu()};button(d,"Игровые эффекты"){effectsMenu()}''')
patch(p,'    private fun illustratedBattleIntro(b:Challenge){',
'''    private fun effectsMenu(){
        page("effects","Игровые эффекты","Короткие анимации только в учебном интерфейсе")
        val c=card()
        add(c,text("Анимации порталов, вступлений и обратной связи не влияют на MIDI, время исполнения и начисление опыта.",15),0)
        val toggle=android.widget.Switch(this).apply{
            text="Включить игровые эффекты"
            setTextColor(white)
            isChecked=QuestEffects.enabled(this@MainActivity)
            tag="quest-effects-toggle"
            setOnCheckedChangeListener{_,checked->QuestEffects.setEnabled(this@MainActivity,checked)}
        }
        add(c,toggle,10)
        add(c,text("Учитывается системная настройка отключения анимаций Android.",13,muted),8)
        val sample=text("✦  Пример эффекта",20,gold,true).apply{gravity=Gravity.CENTER}
        add(c,sample,10)
        button(c,"Проверить эффект"){QuestEffects.reward(sample)}
        button(body,"К профилю"){profileTab()}
    }
    private fun illustratedBattleIntro(b:Challenge){''')
patch(tests/"NavigationInstrumentedTest.kt",
      '            main{tab("Профиль");button("Оформление и доступность");title("Оформление и доступность");returnHome()}',
      '''            main{tab("Профиль");button("Оформление и доступность");title("Оформление и доступность");returnHome()}
            val prior=QuestEffects.enabled(activity)
            try{
                main{
                    tab("Профиль");button("Игровые эффекты");title("Игровые эффекты")
                    val toggle=views().filterIsInstance<android.widget.Switch>().first{it.tag=="quest-effects-toggle"}
                    toggle.isChecked=false
                    assertFalse(QuestEffects.enabled(activity))
                    val sample=views().filterIsInstance<TextView>().first{it.text.toString()=="✦  Пример эффекта"}
                    button("Проверить эффект")
                    assertEquals(1f,sample.alpha,0.001f)
                    assertEquals(1f,sample.scaleX,0.001f)
                    assertEquals(0f,sample.translationY,0.001f)
                    button("К профилю");button("Игровые эффекты")
                    val reopened=views().filterIsInstance<android.widget.Switch>().first{it.tag=="quest-effects-toggle"}
                    assertFalse(reopened.isChecked)
                    reopened.isChecked=true
                    assertTrue(QuestEffects.enabled(activity))
                    button("К профилю");tab("Учиться")
                }
            }finally{QuestEffects.setEnabled(activity,prior)}''')
p=root/"app/build.gradle.kts"
patch(p,'versionName = "3.8.46-boss-gallery"','versionName = "3.8.47-quest-effects"')
patch(p,"versionCode = 72","versionCode = 73")
print("3.8.47: optional one-shot world, boss and guided feedback effects, first theory celebration; Android preference regression.")
