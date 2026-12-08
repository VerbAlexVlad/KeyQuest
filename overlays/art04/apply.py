from pathlib import Path
import zipfile, hashlib, json
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
pack=Path("KeyQuest-art-batch04.zip")
assert pack.is_file(),"Upload KeyQuest-art-batch04.zip to repository root."
assert hashlib.sha256(pack.read_bytes()).hexdigest()=="b070d21cf5212c0b7dfed66ff7c6a888bbecb9e3a5316acf2f4c90c246a5705c","Unexpected batch 04 checksum"
names={"whole","half","quarter","subdivision","rest","meter","accent","dotted","tie","compound"}
assets=root/"app/src/main/assets/art_v33"
assert assets.is_dir()
with zipfile.ZipFile(pack) as z:
    assert z.testzip() is None
    assert set(z.namelist())=={n+".jpg" for n in names}|{"manifest.json"}
    manifest=json.loads(z.read("manifest.json"))
    assert manifest["batch"]==4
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
# Insert individual illustrations at relevant concept steps, not as a gallery.
# Engraving, duration timelines and example playback remain untouched.
patch(p,"        if(figures.isNotEmpty())guidedFigures(c,figures,s in Beginner.worlds[2])",'''        if(figures.isNotEmpty()&&s in Beginner.worlds[2]){
            val art=when(s){
                Skill.LENGTH->when(index){
                    0->listOf(VisualScene("quarter","Четвертная нота: одна четвертная доля. Точный знак и длительность смотри ниже."))
                    1->listOf(VisualScene("whole","Целая нота: четыре четвертные доли."),VisualScene("half","Половинная нота: две четвертные доли."))
                    2->listOf(VisualScene("subdivision","Восьмые и шестнадцатые делят четвертную долю на части. Точные знаки показаны ниже."))
                    else->emptyList()
                }
                Skill.HALVES->when(index){
                    0->listOf(VisualScene("whole","Целая нота: один звук на четыре четвертные доли."))
                    1->listOf(VisualScene("half","Половинная: один звук на две четвертные доли."))
                    else->emptyList()
                }
                Skill.QUARTERS->if(index==0)listOf(VisualScene("quarter","Четверть занимает одну четвертную долю."),VisualScene("subdivision","Две восьмые занимают столько же времени, сколько одна четверть."))else emptyList()
                Skill.SIXTEENTHS->if(index==0)listOf(VisualScene("subdivision","Четыре шестнадцатые занимают одну четвертную долю. Смотри точную нотную схему."))else emptyList()
                Skill.RESTS->if(index==0)listOf(VisualScene("rest","Во время паузы не играем, но продолжаем считать."))else emptyList()
                Skill.METER->if(index==0)listOf(VisualScene("meter","Такт — отрезок между тактовыми чертами. Точные размеры 4/4 и другие примеры показаны нотами ниже."))else emptyList()
                Skill.ACCENTS->if(index==0||index==2)listOf(VisualScene("accent","Яркие огни передают ощущение метрических опор. В 4/4 первая доля сильная, третья относительно сильная. Не бей по клавишам."))else emptyList()
                Skill.DOTS->when(index){
                    0,1->listOf(VisualScene("dotted","Точка справа от ноты добавляет половину её исходной длительности. Здесь художественный образ; точный вид нот показан ниже."))
                    2->listOf(VisualScene("tie","Связующая лига объединяет две ноты одинаковой высоты. Второй раз клавишу не нажимаем."))
                    else->emptyList()
                }
                Skill.COMPOUND->when(index){
                    0->listOf(VisualScene("compound","Размер 6/8: шесть восьмых, обычно две группы по три. Точная запись ниже."))
                    2->listOf(VisualScene("compound","Триоль делит одну четвертную долю на три равные части. Это не то же самое, что три обычные восьмые."))
                    else->emptyList()
                }
                else->emptyList()
            }
            if(art.isNotEmpty())lessonPictures(c,art)
        }
        if(figures.isNotEmpty())guidedFigures(c,figures,s in Beginner.worlds[2])''')
# Captions must match the specific step; 2/4 must not inherit 4/4 accent instruction.
patch(p,'Skill.ACCENTS->if(index==0||index==2)listOf(VisualScene("accent","Яркие огни передают ощущение метрических опор. В 4/4 первая доля сильная, третья относительно сильная. Не бей по клавишам."))else emptyList()',
'''Skill.ACCENTS->when(index){
                    0->listOf(VisualScene("accent","Яркие огни передают ощущение метрических опор. В 2/4 первая доля сильная, вторая слабая."))
                    2->listOf(VisualScene("accent","В 4/4 первая доля сильная, третья относительно сильная. Не бей по клавишам."))
                    else->emptyList()
                }''')
gradle=root/"app/build.gradle.kts"
patch(gradle,'versionName = "3.8.3-art-batch03"','versionName = "3.8.4-art-batch04"')
patch(gradle,"versionCode = 29","versionCode = 30")
print("Art batch 04: ten verified JPEGs; precise step-level mappings for rhythm; original notation, audio and assessments preserved.")
