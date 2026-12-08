from pathlib import Path
import zipfile, hashlib, json
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
pack=Path("KeyQuest-art-fixA.zip")
assert pack.is_file(),"Upload KeyQuest-art-fixA.zip to repository root."
assert hashlib.sha256(pack.read_bytes()).hexdigest()=="264300f59229a50939624cb2c8fa18cc62e491fe84d97b5fb71131983c4689ba","Unexpected fix A checksum"
names={"melody","phrase","pulse","midi","staff","treble","bass","ledger","grand","sight"}
assets=root/"app/src/main/assets/art_v33"
assert assets.is_dir()
with zipfile.ZipFile(pack) as z:
    assert z.testzip() is None
    assert set(z.namelist())=={n+".jpg" for n in names}|{"manifest.json"}
    manifest=json.loads(z.read("manifest.json"))
    assert manifest["batch"]=="fixA" and manifest["replaces"]==3
    assert set(manifest["files"])=={n+".jpg" for n in names}
    for name in sorted(names):
        filename=name+".jpg"
        data=z.read(filename)
        assert data.startswith(b"\xff\xd8") and data.endswith(b"\xff\xd9")
        assert hashlib.sha256(data).hexdigest()==manifest["files"][filename]
        assert (assets/filename).is_file()
        (assets/filename).write_bytes(data)

def patch(path,old,new):
    s=path.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(path),old[:150],s.count(old))
    path.write_text(s.replace(old,new),encoding="utf-8")

p=app/"MainActivity.kt"
# Replace the old floating-note diagram in the melody and phrase scenes.
# The notation is sourced from the real assessed two-bar pattern, including its half note.
patch(p,'''                    add(item,text("Учебная схема",14,gold,true),10)
                    add(item,LessonIllustration(this,scene),5,166)''','''                    if(scene.kind=="melody"||scene.kind=="phrase"){
                        add(item,text("Первый мотив · нотная запись",14,gold,true),10)
                        val pattern=checkNotNull(Patterns.forPractice(Practice.FIRST))
                        for((barIndex,bar) in pattern.bars.withIndex()){
                            add(item,text("Такт "+(barIndex+1),13,muted),5)
                            add(item,ScoreView(this,listOf(ScoreBar.from(pattern.meter,bar))),4,165)
                        }
                    }else{
                        add(item,text("Учебная схема",14,gold,true),10)
                        add(item,LessonIllustration(this,scene),5,166)
                    }''')
# Keep the teaching caption and the exact native score immediately below the engraved page.
patch(p,'Skill.STAFF_LINES,Skill.STAFF_SPACES->VisualScene("staff","Нотный стан — пять линеек. Точную запись смотри ниже.")','Skill.STAFF_LINES,Skill.STAFF_SPACES->VisualScene("staff","На учебном листе пять линеек, пронумерованных снизу вверх. Ниже — пример записи нот.")')
patch(p,'Skill.STAFF->VisualScene("treble","Скрипичный ключ помогает определить высоту нот. Точное положение ключа смотри на нотном стане ниже.")','Skill.STAFF->VisualScene("treble","Соль первой октавы G4 находится на второй линейке снизу. Скрипичный ключ отмечает эту линейку.")')
patch(p,'Skill.BASS,Skill.BASS_LINES,Skill.BASS_SPACES->VisualScene("bass","Басовый ключ используется для записи низких звуков. Точное положение двух точек и нот смотри ниже.")','Skill.BASS,Skill.BASS_LINES,Skill.BASS_SPACES->VisualScene("bass","Две точки басового ключа окружают четвёртую линейку снизу. На ней фа малой октавы F3.")')
gradle=root/"app/build.gradle.kts"
patch(gradle,'versionName = "3.8.6-art-batch06"','versionName = "3.8.7-art-fixA"')
patch(gradle,"versionCode = 32","versionCode = 33")
print("Art correction A: ten replacements for batch 03; exact engraved pages and native first-motif score.")
