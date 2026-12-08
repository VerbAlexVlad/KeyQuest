from pathlib import Path
import runpy
root=Path("KeyQuest-v2.0")
runpy.run_path("overlays/art09/render.py",run_name="__main__")
p=root/"app/src/main/java/ru/keyquest/app/MainActivity.kt"
s=p.read_text(encoding="utf-8")
old="            if(earIllustration!=null)lessonPictures(c,listOf(earIllustration))"
new='''            if(earIllustration!=null)lessonPictures(c,listOf(earIllustration))
            val expressionIllustration=when(s){
                Skill.DYN->if(index==2)VisualScene("expr09_dynamics","Три C4 с Velocity 35, 65 и 100. Высота полосы показывает скорость атаки, а не измеренную громкость.")else null
                Skill.CRESC->if(index==0)VisualScene("expr09_crescendo","C4 D4 E4 F4. Velocity постепенно увеличивается: 40, 55, 70, 85. Темп не меняется.")else null
                Skill.LEGATO->if(index==1)VisualScene("expr09_legato","Сравни короткие удержания 350 мс и почти связные 900 мс. Атаки в обеих группах через секунду.")else null
                Skill.STACCATO->if(index==1)VisualScene("expr09_staccato","При учебном темпе 60 BPM держи клавишу около 350 мс, затем оставь 650 мс тишины до следующей атаки.")else null
                Skill.DYN_ACCENT->if(index==2)VisualScene("expr09_accent","Ровная пара 65 и 65, затем выделенная пара 95 и 55. Все атаки через секунду.")else null
                Skill.PHRASE->if(index==1)VisualScene("expr09_phrase","C4 D4 E4 D4 C4. В этом примере вершина фразы на ми: Velocity 80. Затем атаки становятся мягче.")else null
                Skill.PEDAL->if(index==3)VisualScene("expr09_pedal","Учебный план при 60 BPM: до на 1, соль на 3. Каждая клавиша удерживается секунду; педаль отпускается на 4-и. Это схема действий, не запись звука.")else null
                Skill.PEDAL_CHANGE->if(index==2)VisualScene("expr09_pedal_change","Педаль вниз на 0 с, вверх на 1,9 с, вниз на 2,2 с, вверх на 3,5 с. Соль начинается на 2 с. Слушай, как меняется реальное звучание.")else null
                Skill.RUBATO->if(index==1)VisualScene("expr09_rubato","C4 D4 E4 дважды. Сначала интервалы учебных слотов 700, 700, 700 мс, затем 650, 550, 900 мс. Это пример, а не обязательная формула rubato.")else null
                Skill.INTERPRET->if(index==1)VisualScene("expr09_interpret","C4 D4 E4 F4: атаки через секунду, удержание около 900 мс, Velocity 45, 60, 75, 90. Педаль отпущена.")else null
                else->null
            }
            if(expressionIllustration!=null)lessonPictures(c,listOf(expressionIllustration))'''
assert s.count(old)==1,s.count(old)
p.write_text(s.replace(old,new),encoding="utf-8")
gradle=root/"app/build.gradle.kts"
s=gradle.read_text(encoding="utf-8")
assert s.count('versionName = "3.8.11-art-batch08"')==1
assert s.count("versionCode = 37")==1
gradle.write_text(s.replace('versionName = "3.8.11-art-batch08"','versionName = "3.8.12-art-batch09"').replace("versionCode = 37","versionCode = 38"),encoding="utf-8")
print("World 8 art attached to study only; previous art, hotfix, assessments and profile retained.")
