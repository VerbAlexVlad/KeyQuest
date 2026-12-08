from pathlib import Path
import zipfile, hashlib, json
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
pack=Path("KeyQuest-art-batch05.zip")
assert pack.is_file(),"Upload KeyQuest-art-batch05.zip to repository root."
assert hashlib.sha256(pack.read_bytes()).hexdigest()=="7e53803373f98cee9e3b4f4e05c0d2616f644bae03cc3c4086895155706ba62f","Unexpected batch 05 checksum"
names={"independence","position","shift","mirror","parallel","contrary","bass_melody","different_length","independent_rhythm","duet"}
assets=root/"app/src/main/assets/art_v33"
assert assets.is_dir()
with zipfile.ZipFile(pack) as z:
    assert z.testzip() is None
    assert set(z.namelist())=={n+".jpg" for n in names}|{"manifest.json"}
    manifest=json.loads(z.read("manifest.json"))
    assert manifest["batch"]==5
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
patch(p,"        if(handFigures.isNotEmpty())guidedHandFigures(c,s,handFigures)",'''        if(index==0&&handFigures.isNotEmpty()){
            val illustration=when(s){
                Skill.INDEPENDENCE->VisualScene("independence","У каждой руки своя партия. В первом этюде начинаем с правой, затем отвечает левая.")
                Skill.POSITION->VisualScene("position","Расположи пальцы над своими пятью клавишами. Точные клавиши и номера пальцев показаны ниже.")
                Skill.SHIFT->VisualScene("shift","Отпусти прежнюю клавишу и свободно перенеси кисть в новую позицию. Не растягивай пальцы через боль.")
                Skill.MIRROR->VisualScene("mirror","Зеркальное движение: одна рука идёт вправо, другая влево. В этом этюде начинаем одинаковыми номерами пальцев.")
                Skill.PARALLEL->VisualScene("parallel","При параллельном движении обе партии идут в одном направлении. Номера пальцев у рук могут различаться.")
                Skill.CONTRARY->VisualScene("contrary","При противоположном движении одна партия поднимается, другая опускается. Сверяй точные ноты по двум станам.")
                Skill.BASS_MELODY->VisualScene("bass_melody","Левая рука удерживает бас, правая играет мелодию. Точный момент отпускания каждой клавиши показан ниже.")
                Skill.DIFFERENT_LENGTH->VisualScene("different_length","Одна рука может удерживать длинную ноту, пока другая играет несколько коротких. Следи за общим счётом.")
                Skill.INDEPENDENT_RHYTHM->VisualScene("independent_rhythm","Ритмы рук могут различаться, но пульс у них общий. Пауза одной руки не останавливает другую.")
                Skill.DUET->VisualScene("duet","Сначала разучи правую партию, затем левую, после этого соедини обе по тактам.")
                else->null
            }
            if(illustration!=null){
                lessonPictures(c,listOf(illustration))
                add(c,text("Художественная иллюстрация показывает общий приём. Точные ноты, клавиши, пальцы и время смотри в учебном примере ниже.",13,muted).apply{setLineSpacing(dp(2).toFloat(),1f)},6)
            }
        }
        if(handFigures.isNotEmpty())guidedHandFigures(c,s,handFigures)''')
gradle=root/"app/build.gradle.kts"
patch(gradle,'versionName = "3.8.4-art-batch04"','versionName = "3.8.5-art-batch05"')
patch(gradle,"versionCode = 30","versionCode = 31")
print("Art batch 05: ten verified JPEGs; one distinct illustration for every two-hand lesson 31–40; exact score and practice retained.")
