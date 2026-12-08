from pathlib import Path
import zipfile, hashlib, json
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
pack=Path("KeyQuest-art-batch03.zip")
assert pack.is_file(),"Upload KeyQuest-art-batch03.zip to repository root."
assert hashlib.sha256(pack.read_bytes()).hexdigest()=="bc5b9e75301667a56b63056afee3db75e3acb21fca1c26df8abc9b2dff890916","Unexpected batch 03 checksum"
names={"melody","phrase","pulse","midi","staff","treble","bass","ledger","grand","sight"}
assets=root/"app/src/main/assets/art_v33"
assert assets.is_dir()
with zipfile.ZipFile(pack) as z:
    assert z.testzip() is None
    assert set(z.namelist())=={n+".jpg" for n in names}|{"manifest.json"}
    manifest=json.loads(z.read("manifest.json"))
    assert manifest["batch"]==3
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
# These first-world scenes preserve the exact native diagram as a separate explanation.
patch(p,'val technical=scene.kind in setOf("groups","keys","range","octave","frequency","amplitude","timbre","higher","lower","fingersLeft","fingersRight")',
'val technical=scene.kind in setOf("groups","keys","range","octave","frequency","amplitude","timbre","higher","lower","fingersLeft","fingersRight","melody","phrase","pulse","midi")')
patch(p,'"higher","lower"->"Музыка движется по высоте. Точные звуки смотри ниже."',
'''"higher","lower"->"Музыка движется по высоте. Точные звуки смотри ниже."
                        "melody","phrase"->"Музыкальная академия. Точный порядок нот показан ниже."
                        "pulse"->"Механический метроном помогает держать равномерный пульс. Числа и темп смотри ниже."
                        "midi"->"Художественный образ обмена MIDI-данными. Не используй его как инструкцию по подключению: разъёмы и экран условные."''')
# World 2 illustrations precede actual scores, once at the beginning of each relevant lesson.
patch(p,"if(figures.isNotEmpty())guidedFigures(c,figures,s in Beginner.worlds[2])",
'''if(index==0&&figures.isNotEmpty()){
            val illustration=when(s){
                Skill.STAFF_LINES,Skill.STAFF_SPACES->VisualScene("staff","Нотный стан — пять линеек. Точную запись смотри ниже.")
                Skill.STAFF->VisualScene("treble","Скрипичный ключ помогает определить высоту нот. Точное положение ключа смотри на нотном стане ниже.")
                Skill.BASS,Skill.BASS_LINES,Skill.BASS_SPACES->VisualScene("bass","Басовый ключ используется для записи низких звуков. Точное положение двух точек и нот смотри ниже.")
                Skill.LEDGER->VisualScene("ledger","Добавочная линейка — короткое продолжение нотного стана. Точный пример с нотой смотри ниже.")
                Skill.GRAND->VisualScene("grand","Акколада объединяет два нотных стана. Точная нотная запись приведена ниже.")
                Skill.READ_FIRST->VisualScene("sight","Перед игрой внимательно посмотри на ключ, размер и ноты.")
                Skill.PULSE->VisualScene("pulse","Метроном помогает сохранять ровный пульс.")
                else->null
            }
            if(illustration!=null)lessonPictures(c,listOf(illustration))
        }
        if(figures.isNotEmpty())guidedFigures(c,figures,s in Beginner.worlds[2])''')
gradle=root/"app/build.gradle.kts"
patch(gradle,'versionName = "3.8.2-art-batch02"','versionName = "3.8.3-art-batch03"')
patch(gradle,"versionCode = 28","versionCode = 29")
print("Art batch 03: ten verified JPEGs; first-world scenes and world 2/3 introductions; accurate score diagrams retained.")
