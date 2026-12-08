from pathlib import Path
import re,json,hashlib
from PIL import Image
root=Path("KeyQuest-v2.0")
core=root/"core/src/main/kotlin/ru/keyquest/core"
assets=root/"app/src/main/assets/art_v33"
manifest=json.loads(Path("batch12-preview/manifest.json").read_text(encoding="utf-8"))["files"]
source=(core/"GuidedCreativity.kt").read_text(encoding="utf-8")
lengths={"e":1,"q":2,"h":4,"w":8}
pcs={"C":0,"D":2,"E":4,"F":5,"G":7,"A":9,"B":11}
def midi(n):
    assert re.fullmatch(r"[A-G]b?[45]",n),n
    return (int(n[-1])+1)*12+pcs[n[0]]-int("b" in n)
def parse(score):
    meter,body=score.split(" ",1)
    num,den=map(int,meter.split("/"))
    assert num in (2,3,4) and den==4
    bars=[]
    for bar in body.split("/"):
        events=[]
        for token in bar.split():
            pitches,dur=token.split(":")
            notes=() if pitches=="r" else tuple(midi(n) for n in pitches.split("+"))
            assert len(notes)==len(set(notes)) and all(28<=n<=103 for n in notes)
            events.append((notes,lengths[dur]))
        assert sum(d for _,d in events)==num*2
        bars.append(events)
    assert 1<=len(bars)<=4
    return bars
scores={}
for skill,block in re.findall(r'unit\(Skill\.(CREATE_\w+),"""\s*(.*?)\s*"""\)',source,re.S):
    rows=[line.strip().split("|") for line in block.splitlines() if line.strip()]
    assert len(rows)==4 and all(len(row)==7 for row in rows),skill
    for i,row in enumerate(rows,1):
        name=f"create12_{skill.lower()}_{i}.jpg"
        bars=parse(row[5])
        scores[(skill,i)]=bars
        record=manifest[name]
        height=900 if len(bars)>2 else 620
        assert (record["skill"],record["step"],record["score"],record["caption"],record["bars"],record["height"])==(skill,i,row[5],row[6],len(bars),height),name
        asset=assets/name
        assert hashlib.sha256(asset.read_bytes()).hexdigest()==record["sha256"],name
        assert asset.read_bytes()==(Path("batch12-preview")/name).read_bytes(),name
        with Image.open(asset) as im:
            assert im.size==(1080,height),name
            im.verify()
assert len(scores)==len(manifest)==40
def flat(bars):return [n for bar in bars for ns,_ in bar for n in ns]
def rhythm(bar):return [d for _,d in bar]
# Musical assertions independent of the renderer.
for i in range(1,5):
    assert set(n%12 for n in flat(scores["CREATE_PENTA",i]))<={0,2,4,7,9}
    assert set(n%12 for n in flat(scores["CREATE_BLUES",i]))<={0,3,5,6,7,10}
assert set(n%12 for n in flat(scores["CREATE_PENTA",1]))=={0,2,4,7,9}
assert flat(scores["CREATE_BLUES",1])==[60,63,65,66,67,70,72]
assert flat(scores["CREATE_BLUES",2])==[65,66,67,67,66,65]
a,b=scores["CREATE_VARIATION",1]
assert a[:-1]==b[:-1] and a[-1][0]!=b[-1][0] and rhythm(a)==rhythm(b)
a,b=scores["CREATE_VARIATION",2]
assert flat([a])==flat([b]) and rhythm(a)!=rhythm(b)
a,b=scores["CREATE_VARIATION",3]
assert [n+12 for n in flat([a])]==flat([b]) and rhythm(a)==rhythm(b)
a,b=scores["CREATE_QA",3]
assert rhythm(a)==rhythm(b) and a[-1][0]==(67,) and b[-1][0]==(60,)
a,b=scores["CREATE_MOTIF",3]
assert a==b
a,b,c=scores["CREATE_FORM",3]
assert a==c and a!=b
for skill,i in [("CREATE_FORM",4),("CREATE_SONG",2)]:
    a,b,c,d=scores[skill,i]
    assert a==b==d and a!=c
assert scores["CREATE_ARR",2]==[[((60,64,67),8)],[((67,71,74),8)]]
gradle=root/"app/build.gradle.kts"
s=gradle.read_text(encoding="utf-8")
for old,new in [('versionName = "3.8.38-reading-audit"','versionName = "3.8.39-creative-audit"'),("versionCode = 64","versionCode = 65")]:
    assert s.count(old)==1,old
    s=s.replace(old,new)
gradle.write_text(s,encoding="utf-8")
print("3.8.39: 40 creative cards validated; full ABA and AABA examples; corrected reading pass criterion.")
