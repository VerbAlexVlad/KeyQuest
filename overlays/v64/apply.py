from pathlib import Path
import hashlib,json,re
from PIL import Image
root=Path("KeyQuest-v2.0")
core=root/"core/src/main/kotlin/ru/keyquest/core"
assets=root/"app/src/main/assets/art_v33"
manifest=json.loads(Path("batch11-preview/manifest.json").read_text(encoding="utf-8"))["files"]
source=(core/"GuidedReading.kt").read_text(encoding="utf-8")
expected={}
lengths={"e":1,"q":2,"h":4,"w":8}
pcs={"C":0,"D":2,"E":4,"F":5,"G":7,"A":9,"B":11}
def midi(n):return (int(n[1])+1)*12+pcs[n[0]]
def events(score):
    bass=score.startswith("bass ")
    meter,body=(score[5:] if bass else score).split(" ",1)
    num,den=map(int,meter.split("/"))
    assert num in (2,3,4) and den==4
    result=[]
    onset=0
    for bar in body.split("/"):
        start=onset
        for token in bar.split():
            pitches,dur=token.split(":")
            notes=pitches.split("+")
            if notes!=["r"]:
                ns=[midi(n) for n in notes]
                assert len(ns)==len(set(ns)) and all(28<=n<=103 for n in ns)
                assert all(36<=n<=59 if bass else 60<=n<=83 for n in ns)
                result.extend((n,onset,lengths[dur]) for n in ns)
            onset+=lengths[dur]
        assert onset-start==num*2
    return result
for skill,block in re.findall(r'unit\(Skill\.(READ_\w+),"""\s*(.*?)\s*"""\)',source,re.S):
    rows=[line.strip().split("|") for line in block.splitlines() if line.strip()]
    assert len(rows)==4 and all(len(row)==7 for row in rows),skill
    for i,row in enumerate(rows,1):
        name=f"read11_{skill.lower()}_{i}.jpg"
        expected[name]=(skill,i,row[5],row[6])
assert len(expected)==40 and expected.keys()==manifest.keys()
assert sum(score.startswith("bass ") for _,_,score,_ in expected.values())==6
for name,(skill,i,score,caption) in expected.items():
    record=manifest[name]
    assert (record["skill"],record["step"],record["score"],record["caption"])==(skill,i,score,caption),name
    assert record["clef"]==("bass" if score.startswith("bass ") else "treble"),name
    asset=assets/name
    assert hashlib.sha256(asset.read_bytes()).hexdigest()==record["sha256"],name
    assert asset.read_bytes()==(Path("batch11-preview")/name).read_bytes(),name
    with Image.open(asset) as im:
        assert im.size==(1080,620),name
        im.verify()
    assert events(score),name

# Independent expected pitches, onset and duration in eighth units.
assert events(expected["read11_read_fast_3.jpg"][2])==[(48,0,2),(50,2,2),(52,4,2),(53,6,2)]
assert events(expected["read11_read_analyze_1.jpg"][2])==[(48,0,2),(50,2,2),(52,4,2),(53,6,4),(52,10,2)]
assert events(expected["read11_read_rhythm_4.jpg"][2])==[(48,0,1),(50,1,1),(52,2,2),(53,6,2),(55,8,2),(52,10,1),(50,11,1),(48,12,4)]
assert events(expected["read11_read_chords_1.jpg"][2])==[(60,0,8),(64,0,8),(67,0,8)]

# Exercise the real Timing assessment on the monophonic written examples.
# These are teaching scores, not the randomized sight-reading generator.
test=root/"tests/CoreTest.kt"
s=test.read_text(encoding="utf-8")
marker="    auditExpressionPractice { condition,message -> ok(condition,message) }"
assert s.count(marker)==1
s=s.replace(marker,marker+"\n    auditReadingExamples { condition,message -> ok(condition,message) }")
cases=[]
for name,(_,_,score,_) in expected.items():
    es=events(score)
    if len({onset for _,onset,_ in es})!=len(es):continue
    values=",".join(f"Expected({n},{onset*500}L,{duration*500}L,1)" for n,onset,duration in es)
    cases.append(f'        "{name}" to listOf({values})')
s+="\nprivate fun auditReadingExamples(ok:(Boolean,String)->Unit){\n    val cases=listOf(\n"+",\n".join(cases)+"\n    )\n"
s+='''    for((name,expected) in cases){
        val played=expected.map{Played(it.note,it.startMs,it.startMs+it.durationMs,80)}
        ok(Timing.assess(expected,played,60).score==100,"perfect written reading example "+name)
        ok(Timing.assess(expected,emptyList(),60).score==0,"silent reading example "+name)
        val wrong=played.map{it.copy(note=it.note+12)}
        ok(Timing.assess(expected,wrong,60).score<85,"wrong octave cannot pass reading example "+name)
    }
}
'''
test.write_text(s,encoding="utf-8")
gradle=root/"app/build.gradle.kts"
s=gradle.read_text(encoding="utf-8")
for old,new in [('versionName = "3.8.37-casio-panels"','versionName = "3.8.38-reading-audit"'),("versionCode = 63","versionCode = 64")]:
    assert s.count(old)==1,old
    s=s.replace(old,new)
gradle.write_text(s,encoding="utf-8")
print("3.8.38: six bass-clef cards, all forty final reading assets audited, monophonic timing regressions.")
