from pathlib import Path
import hashlib,json,re
from PIL import Image
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
core=root/"core/src/main/kotlin/ru/keyquest/core"
def patch(path,old,new):
    s=path.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(path),old[:120],s.count(old))
    path.write_text(s.replace(old,new),encoding="utf-8")

# Check the actual final lesson sources against the published illustrations.
# This catches future renamed assets, target changes and stale captions.
manifest=json.loads(Path("batch10-preview/manifest.json").read_text(encoding="utf-8"))["files"]
assets=root/"app/src/main/assets/art_v33"
source=(core/"GuidedCasio.kt").read_text(encoding="utf-8")
expected={}
for skill,block in re.findall(r'unit\(Skill\.(CAS_\w+),"""\s*(.*?)\s*"""\)',source,re.S):
    rows=[l.strip().split("|") for l in block.splitlines() if l.strip()]
    assert len(rows)==4 and all(len(row)==7 for row in rows),skill
    for i,row in enumerate(rows,1):
        name=f"cas10_{skill.lower()}_{i}.jpg"
        expected[name]=(skill,i,row[5],row[6])
assert len(expected)==40 and expected.keys()==manifest.keys()
for name,(skill,i,target,caption) in expected.items():
    record=manifest[name]
    assert (record["skill"],record["step"],record["target"],record["caption"])==(skill,i,target,caption),name
    asset=assets/name
    assert hashlib.sha256(asset.read_bytes()).hexdigest()==record["sha256"],name
    assert asset.read_bytes()==(Path("batch10-preview")/name).read_bytes(),name
    with Image.open(asset) as im:
        assert im.size==(1080,670),name
        im.verify()

# Add a distinct action to turn off automatic notes before ordinary exercises.
p=app/"MainActivity.kt"
old='a("START/STOP|ACCOMP","Останови сопровождение","Слева от дисплея в нижнем ряду найди START/STOP и ACCOMP. Если играет ритм, останови его START/STOP. Если горит ACCOMP, выключи его коротким нажатием ACCOMP. Если всё выключено, ничего не нажимай.")'
patch(p,old,old+''',
                a("AUTO","Отключи автоматические ноты","Проверь индикаторы AUTO HARMONIZE и ARPEGGIATOR. Если одна функция включена, коротко нажми общую кнопку справа от LAYER. Если обе выключены, не нажимай.")''')

# Validate every illustrated control target in the beginner walkthrough.
s=p.read_text(encoding="utf-8")
start=s.index("private fun hardwareSteps(")
end=s.index("private fun hardwarePictures(",start)
targets=re.findall(r'a\("([^"]+)"\s*,',s[start:end])
left=set("INTRO NORMAL VAR. SYNCHRO START/STOP ACCOMP TEMPO METRONOME".split())
right={"DISPLAY","TONE","RHYTHM","SONG BANK","MUSIC PRESET","SPLIT","LAYER","AUTO","PIANO","RECORDER","FUNCTION","−","+"}|set("0123456789")
assert len(targets)>=17 and "AUTO" in targets
for target in targets:
    ids=set(target.split("|"))
    assert ids and (ids<=left or ids<=right),target

# Copy the updated panel reconstruction only after validation.
(app/"WkPanelView.kt").write_text(Path("overlays/v63/WkPanelView.kt").read_text(encoding="utf-8"),encoding="utf-8")
gradle=root/"app/build.gradle.kts"
patch(gradle,'versionName = "3.8.36-expression-practice"','versionName = "3.8.37-casio-panels"')
patch(gradle,"versionCode = 62","versionCode = 63")
print("3.8.37: checked 40 final Casio assets; beginner control targets and automatic-note safety step.")
