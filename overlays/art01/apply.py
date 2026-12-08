from pathlib import Path
import zipfile, hashlib, json
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
pack=Path("KeyQuest-art-batch01.zip")
assert pack.is_file(),"Upload KeyQuest-art-batch01.zip to the repository root."
assert hashlib.sha256(pack.read_bytes()).hexdigest()=="12e84360144974a263e8c2e9ea132878f4c75c9f213b552d4b2de8b27d697a23","Unexpected batch 01 checksum"
names={"stand","center","feet","shoulders","height","wrist","roundedHand","handRight","handLeft","fingersRight"}
assets=root/"app/src/main/assets/art_v33"
with zipfile.ZipFile(pack) as z:
    assert z.testzip() is None
    assert set(z.namelist())=={n+".jpg" for n in names}|{"manifest.json"}
    manifest=json.loads(z.read("manifest.json"))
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

# A relaxed curved hand is a different picture from finger numbering.
p=app/"CastleArt.kt"
patch(p,'v("handRight","Пальцы слегка округлены, не сжимай их.")','v("roundedHand","Пальцы слегка округлены, не сжимай их.")')
# Numbering is native text, not an unreliable generated number.
patch(p,'v("handRight","Правая рука: от большого пальца 1 до мизинца 5.")','v("handRight","Правая рука. Большой — 1, указательный — 2, средний — 3, безымянный — 4, мизинец — 5.")')
patch(p,'v("handLeft","Левая рука: нумерация та же.")','v("handLeft","Левая рука. Большой — 1, указательный — 2, средний — 3, безымянный — 4, мизинец — 5.")')
p=app/"MainActivity.kt"
patch(p,'val art=RasterArt.illustration(this,scene)\n            if(art!=null)add(item,art,0)else add(item,LessonIllustration(this,scene),0,166)',
'''val art=RasterArt.illustration(this,scene)
            if(art!=null)add(item,art,0)else add(item,LessonIllustration(this,scene),0,166)''')
# Keep the exact key/finger mapping, which a generated hand cannot guarantee.
patch(p,'            add(parent,item,if(i==0)0 else 10)\n        }\n    }\n    private fun guidedQuestion',
'''            if(scene.kind=="fingersRight"){
                add(item,text("Точное расположение пальцев на клавишах",14,gold,true),8)
                add(item,LessonIllustration(this,scene),5,166)
                add(item,text("Художественная иллюстрация выше показывает руку, а эта схема — точные клавиши и номера пальцев.",12,muted),4)
            }
            add(parent,item,if(i==0)0 else 10)
        }
    }
    private fun guidedQuestion''')
gradle=root/"app/build.gradle.kts"
patch(gradle,'versionName = "3.8.0-guide-preview1"','versionName = "3.8.1-art-batch01"')
patch(gradle,"versionCode = 26","versionCode = 27")
print("Art batch 01: 10 verified independent JPEGs; separate curved-hand art; exact fingering diagram retained.")
