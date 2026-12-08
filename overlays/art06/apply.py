from pathlib import Path
import zipfile, hashlib, json
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
pack=Path("KeyQuest-art-batch06.zip")
assert pack.is_file(),"Upload KeyQuest-art-batch06.zip to repository root."
assert hashlib.sha256(pack.read_bytes()).hexdigest()=="dff6b9ec0ac38acaa5a90f3f21323ec7e2973ec50bfac82b280d8fc0e27fc9eb","Unexpected batch 06 checksum"
names={"halftone","accidental","interval","degrees","major","minor","scale","key_signature","fifths","transpose"}
assets=root/"app/src/main/assets/art_v33"
assert assets.is_dir()
with zipfile.ZipFile(pack) as z:
    assert z.testzip() is None
    assert set(z.namelist())=={n+".jpg" for n in names}|{"manifest.json"}
    manifest=json.loads(z.read("manifest.json"))
    assert manifest["batch"]==6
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
# Each image contains an illuminated paper example with programmatically engraved notation.
# Insert at the matching concept, not at an unrelated lesson introduction.
# Preserve native exact scores, keyboard views, auditory practice and assessment.
patch(p,"        if(harmonicFigures.isNotEmpty())guidedHarmonyFigures(c,s,index,harmonicFigures)",'''        if(harmonicFigures.isNotEmpty()){
            val illustration=when(s){
                Skill.HALFTONE->if(index==1)VisualScene("halftone","До, до-диез, ре: два перехода по полутону образуют один тон.")else null
                Skill.ACCIDENTAL->if(index==2)VisualScene("accidental","Диез, бекар и бемоль на нотном стане. Бекар отменяет действующий знак.")else null
                Skill.INTERVAL->if(index==2)VisualScene("interval","На нотной странице сравниваем большую терцию и чистую квинту от до.")else null
                Skill.DEGREES->if(index==1)VisualScene("degrees","Семь ступеней до мажора и возвращение к тонике октавой выше.")else null
                Skill.MAJOR->if(index==2)VisualScene("major","Соль мажор в музыкальной тетради. Фа-диез записан при ключе.")else null
                Skill.MINOR->if(index==0)VisualScene("minor","Натуральный ля минор на нотном стане: все белые клавиши.")else null
                Skill.SCALE->if(index==0)VisualScene("scale","Аппликатура до мажора для правой руки: 1–2–3–1–2–3–4–5.")else null
                Skill.KEY_SIGNATURE->if(index==1)VisualScene("key_signature","Ре мажор: при скрипичном ключе записаны фа-диез и до-диез.")else null
                Skill.FIFTHS->if(index==0)VisualScene("fifths","Карта двенадцати мажорных тональных центров. Полный интерактивный круг открывается ниже.")else null
                Skill.TRANSPOSE->if(index==0)VisualScene("transpose","До–ре–ми переносим вверх на тон: ре–ми–фа-диез. Ритм не меняется.")else null
                else->null
            }
            if(illustration!=null)lessonPictures(c,listOf(illustration))
        }
        if(harmonicFigures.isNotEmpty())guidedHarmonyFigures(c,s,index,harmonicFigures)''')
gradle=root/"app/build.gradle.kts"
patch(gradle,'versionName = "3.8.5-art-batch05"','versionName = "3.8.6-art-batch06"')
patch(gradle,"versionCode = 31","versionCode = 32")
print("Art batch 06: ten verified JPEGs; illustrated notebook pages with exact printed examples; matching world 5 concept mappings.")
