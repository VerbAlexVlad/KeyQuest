from pathlib import Path
import zipfile, hashlib, json
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
pack=Path("KeyQuest-art-batch07.zip")
assert pack.is_file(),"Upload KeyQuest-art-batch07.zip to repository root."
assert hashlib.sha256(pack.read_bytes()).hexdigest()=="7a8fc9b4272df83fee78a91f1db6a6e364cb2baf6d8302580392f1c525bdd48c","Unexpected batch 07 checksum"
names={"triad","major_chord","minor_chord","altered_chord","inversion","functions","progression","seventh","arpeggio","accomp"}
assets=root/"app/src/main/assets/art_v33"
assert assets.is_dir()
with zipfile.ZipFile(pack) as z:
    assert z.testzip() is None
    assert set(z.namelist())=={n+".jpg" for n in names}|{"manifest.json"}
    manifest=json.loads(z.read("manifest.json"))
    assert manifest["batch"]==7
    assert set(manifest["files"])=={n+".jpg" for n in names}
    for name in sorted(names):
        filename=name+".jpg"
        data=z.read(filename)
        assert data.startswith(b"\xff\xd8") and data.endswith(b"\xff\xd9")
        assert hashlib.sha256(data).hexdigest()==manifest["files"][filename]
        (assets/filename).write_bytes(data)

def patch(path,old,new):
    s=path.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(path),old[:150],s.count(old))
    path.write_text(s.replace(old,new),encoding="utf-8")

p=app/"MainActivity.kt"
patch(p,"        if(harmonicFigures.isNotEmpty())guidedHarmonyFigures(c,s,index,harmonicFigures)",'''        if(harmonicFigures.isNotEmpty()){
            val chordIllustration=when(s){
                Skill.TRIAD->if(index==0)VisualScene("triad","До мажор: нажми C4, E4 и G4 одновременно. На нотном стане три звука стоят друг над другом.")else null
                Skill.MAJOR_CHORD->if(index==1)VisualScene("major_chord","Сравни до и ре мажор. В ре мажорном трезвучии нужна чёрная F♯4.")else null
                Skill.MINOR_CHORD->if(index==1)VisualScene("minor_chord","Из до мажора в до минор: замени E4 на E♭4. Остальные клавиши не меняются.")else null
                Skill.ALTERED_CHORD->if(index==1)VisualScene("altered_chord","Си уменьшённое: B3 D4 F4. До увеличенное: C4 E4 G♯4.")else null
                Skill.INVERSION->if(index==2)VisualScene("inversion","Три положения до мажора: C E G, E G C, G C E. Смотри, какая нота находится снизу.")else null
                Skill.FUNCTIONS->if(index==0)VisualScene("functions","В до мажоре I — C, IV — F, V — G. На странице показаны ноты и клавиши каждого трезвучия.")else null
                Skill.PROGRESSION->if(index==0)VisualScene("progression","Сыграй C, F, G, C по порядку. Перед следующим аккордом полностью отпусти предыдущий.")else null
                Skill.SEVENTH->if(index==1)VisualScene("seventh","G7: G3 B3 D4 F4. Затем сыграй C4 E4 G4. При необходимости используй две руки.")else null
                Skill.ARPEGGIO->if(index==1)VisualScene("arpeggio","Сыграй C4 E4 G4 C5 G4 E4 C4 по одной ноте. На клавиатуре выделены используемые клавиши, а не одновременное нажатие.")else null
                Skill.ACCOMP->if(index==0)VisualScene("accomp","Мелодическая E4 входит в C4 E4 G4 и A3 C4 E4. Выбирай сопровождение по контексту.")else null
                else->null
            }
            if(chordIllustration!=null)lessonPictures(c,listOf(chordIllustration))
        }
        if(harmonicFigures.isNotEmpty())guidedHarmonyFigures(c,s,index,harmonicFigures)''')
gradle=root/"app/build.gradle.kts"
patch(gradle,'versionName = "3.8.8-art-fixB"','versionName = "3.8.9-art-batch07"')
patch(gradle,"versionCode = 34","versionCode = 35")
print("Art batch 07: 10 verified JPEGs; exact staff and keyboard examples for lessons 51–60.")
