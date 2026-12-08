from pathlib import Path
import runpy

root=Path("KeyQuest-v2.0")
runpy.run_path("overlays/art08/render.py",run_name="__main__")
p=root/"app/src/main/java/ru/keyquest/app/MainActivity.kt"
s=p.read_text(encoding="utf-8")
old="        if(expressiveFigures.isNotEmpty())guidedExpressionFigures(c,s,index,expressiveFigures)"
new='''        if(expressiveFigures.isNotEmpty()){
            val earIllustration=when(s){
                Skill.EAR_DIRECTION->if(index==0)VisualScene("ear08_direction","C4, D4, E4: каждый следующий звук выше. Играй по одной ноте.")else null
                Skill.EAR_COMPARE->if(index==1)VisualScene("ear08_compare","C4 звучит с Velocity 100, E4 с Velocity 38. Ми выше по высоте, хотя атака мягче. Velocity не равна измеренной громкости.")else null
                Skill.EAR_VOICE->if(index==2)VisualScene("ear08_voice","C4 D4 C4: послушай, напой в удобной октаве и сыграй для сравнения.")else null
                Skill.EAR_INTERVAL->if(index==0)VisualScene("ear08_interval","C4–E♭4: малая терция (3 полутона). C4–E4: большая (4 полутона). Сыграй пары по одной ноте.")else null
                Skill.EAR_MODE->if(index==1)VisualScene("ear08_mode","До мажор: C4 D4 E4 F4 G4 A4 B4 C5. На рисунке показаны высоты в порядке звучания.")else null
                Skill.EAR_CHORD->if(index==1)VisualScene("ear08_chord","До мажор C4 E4 G4 и до минор C4 E♭4 G4: три ноты каждого аккорда звучат одновременно. Золотые клавиши показывают общий набор для двух примеров.")else null
                Skill.EAR_RHYTHM->if(index==2)VisualScene("ear08_rhythm","При 120 BPM: две восьмые, четверть, половинная. Считай 1-и-2-3-4; последняя нота держится две доли.")else null
                Skill.EAR_DICTATION->if(index==2)VisualScene("ear08_dictation","C4 G4 G4 E4: подъём, повтор, спуск. Отпусти клавишу между двумя соль.")else null
                Skill.EAR_PICK->if(index==2)VisualScene("ear08_pick","C4 F4 D4 C4. Для подбора важны порядок и точная октава, а не только название нот.")else null
                Skill.EAR_INNER->if(index==1)VisualScene("ear08_inner","C4 D4 E4 D4 C4. Сначала представь фразу мысленно, затем послушай и сравни.")else null
                else->null
            }
            if(earIllustration!=null)lessonPictures(c,listOf(earIllustration))
        }
        if(expressiveFigures.isNotEmpty())guidedExpressionFigures(c,s,index,expressiveFigures)'''
assert s.count(old)==1,s.count(old)
p.write_text(s.replace(old,new),encoding="utf-8")
gradle=root/"app/build.gradle.kts"
s=gradle.read_text(encoding="utf-8")
assert s.count('versionName = "3.8.10-art-batch07-hotfix"')==1
assert s.count("versionCode = 36")==1
gradle.write_text(s.replace('versionName = "3.8.10-art-batch07-hotfix"','versionName = "3.8.11-art-batch08"').replace("versionCode = 36","versionCode = 37"),encoding="utf-8")
print("World 7 art attached to guided lesson content only; hotfix and assessments unchanged.")
