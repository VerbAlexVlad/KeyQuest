from pathlib import Path
import zipfile, hashlib, json
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
pack=Path("KeyQuest-art-batch02.zip")
assert pack.is_file(),"Upload KeyQuest-art-batch02.zip to repository root."
assert hashlib.sha256(pack.read_bytes()).hexdigest()=="0a1b1ab5fe7922b4df37027d805095762d932d55e8c118e23078867b9ad5d0c8","Unexpected batch 02 checksum"
names={"groups","keys","range","octave","frequency","amplitude","timbre","higher","lower","fingersLeft"}
assets=root/"app/src/main/assets/art_v33"
assert assets.is_dir()
with zipfile.ZipFile(pack) as z:
    assert z.testzip() is None
    assert set(z.namelist())=={n+".jpg" for n in names}|{"manifest.json"}
    manifest=json.loads(z.read("manifest.json"))
    assert manifest["batch"]==2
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

# Generated pictures convey atmosphere and the general concept only.
# The precise native diagram always remains, including selected keys and pitch names.
p=app/"MainActivity.kt"
patch(p,'''            val art=RasterArt.illustration(this,scene)
            if(art!=null)add(item,art,0)else add(item,LessonIllustration(this,scene),0,166)
            add(item,text(if(scenes.size>1)(i+1).toString()+". "+scene.caption else scene.caption,15,white,true).apply{setPadding(dp(2),dp(3),dp(2),dp(2));setLineSpacing(dp(2).toFloat(),1f)},9)
            if(scene.kind=="fingersRight"){
                add(item,text("Точное расположение пальцев на клавишах",14,gold,true),8)
                add(item,LessonIllustration(this,scene),5,166)
                add(item,text("Художественная иллюстрация выше показывает руку, а эта схема — точные клавиши и номера пальцев.",12,muted),4)
            }''',
'''            val art=RasterArt.illustration(this,scene)
            val technical=scene.kind in setOf("groups","keys","range","octave","frequency","amplitude","timbre","higher","lower","fingersLeft","fingersRight")
            if(art!=null){
                add(item,art,0)
                if(technical){
                    add(item,text(when(scene.kind){
                        "groups","keys","range","octave"->"Клавиатура в музыкальной академии. Точные клавиши смотри на схеме ниже."
                        "frequency","amplitude","timbre"->"Художественный образ звука. Точное сравнение на схеме ниже."
                        "higher","lower"->"Музыка движется по высоте. Точные звуки смотри ниже."
                        else->"Положение руки. Точные номера пальцев и клавиши смотри ниже."
                    },12,muted).apply{setPadding(dp(2),dp(3),dp(2),dp(2));setLineSpacing(dp(2).toFloat(),1f)},6)
                    add(item,text("Учебная схема",14,gold,true),10)
                    add(item,LessonIllustration(this,scene),5,166)
                }
            }else add(item,LessonIllustration(this,scene),0,166)
            add(item,text(if(scenes.size>1)(i+1).toString()+". "+scene.caption else scene.caption,15,white,true).apply{setPadding(dp(2),dp(3),dp(2),dp(2));setLineSpacing(dp(2).toFloat(),1f)},9)''')
gradle=root/"app/build.gradle.kts"
patch(gradle,'versionName = "3.8.1-art-batch01"','versionName = "3.8.2-art-batch02"')
patch(gradle,"versionCode = 27","versionCode = 28")
print("Art batch 02: 10 verified JPEGs; illustrative art separated from exact keyboard, waveform and fingering diagrams.")
