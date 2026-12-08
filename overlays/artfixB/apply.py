from pathlib import Path
import zipfile, hashlib, json
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
pack=Path("KeyQuest-art-fixB.zip")
assert pack.is_file(),"Upload KeyQuest-art-fixB.zip to repository root."
assert hashlib.sha256(pack.read_bytes()).hexdigest()=="9a90b2b341e4197741b73e3f080bc326038b68ea9a791f3392baea18e09c9f03","Unexpected fix B checksum"
names={"whole","half","quarter","subdivision","rest","meter","accent","dotted","tie","compound"}
assets=root/"app/src/main/assets/art_v33"
assert assets.is_dir()
with zipfile.ZipFile(pack) as z:
    assert z.testzip() is None
    assert set(z.namelist())=={n+".jpg" for n in names}|{"manifest.json"}
    manifest=json.loads(z.read("manifest.json"))
    assert manifest["batch"]=="fixB" and manifest["replaces"]==4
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
patch(p,"Яркие огни передают ощущение метрических опор. В 2/4 первая доля сильная, вторая слабая.","На верхней строке тетради размер 2/4: первая доля сильная, вторая слабая. Нижняя строка показывает 4/4.")
patch(p,"В 4/4 первая доля сильная, третья относительно сильная. Не бей по клавишам.","На нижней строке тетради размер 4/4: первая доля сильная, третья относительно сильная. Не бей по клавишам.")
patch(p,"Точка справа от ноты добавляет половину её исходной длительности. Здесь художественный образ; точный вид нот показан ниже.","На верхней строке половинная с точкой занимает три доли, на нижней четверть с точкой — полторы доли. Точка прибавляет половину исходной длительности.")
patch(p,"Размер 6/8: шесть восьмых, обычно две группы по три. Точная запись ниже.","Верхняя строка: 6/8, две группы по три восьмые. Нижняя строка для сравнения показывает триоль на одну четвертную долю.")
patch(p,"Триоль делит одну четвертную долю на три равные части. Это не то же самое, что три обычные восьмые.","Нижняя строка: триоль под цифрой 3 делит четвертную долю на три равные части. Верхняя строка показывает обычные восьмые в 6/8.")
gradle=root/"app/build.gradle.kts"
patch(gradle,'versionName = "3.8.7-art-fixA"','versionName = "3.8.8-art-fixB"')
patch(gradle,"versionCode = 33","versionCode = 34")
print("Art correction B: ten replacements for batch 04; engraved rhythm pages, captions updated, exact native scores retained.")
