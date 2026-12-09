from pathlib import Path
import shutil
root=Path("KeyQuest-v2.0")
core=root/"core/src/main/kotlin/ru/keyquest/core"
def patch(p,old,new,count=1):
    s=p.read_text(encoding="utf-8")
    assert s.count(old)==count,(str(p),old[:150],s.count(old))
    p.write_text(s.replace(old,new),encoding="utf-8")
shutil.copyfile("overlays/v130/RepertoireXml.kt",core/"RepertoireXml.kt")
p=root/"tests/CoreTest.kt"
patch(p,"    auditPartChoice { condition,message -> ok(condition,message) }",
      "    auditPartChoice { condition,message -> ok(condition,message) }\n    auditRangeAndDoubleTremolo { condition,message -> ok(condition,message) }")
with p.open("a",encoding="utf-8") as f:
    f.write(Path("overlays/v130/RangeTremoloAudit.inc").read_text(encoding="utf-8"))
p=root/"app/build.gradle.kts"
patch(p,'versionName = "3.8.105-part-choice"','versionName = "3.8.106-range-tremolo"')
patch(p,"versionCode = 131","versionCode = 132")
print("3.8.106: Kotlin Result collision fix, independent staff octave adaptation and measured double tremolo.")
