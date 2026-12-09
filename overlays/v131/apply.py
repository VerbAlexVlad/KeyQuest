from pathlib import Path
import shutil
root=Path("KeyQuest-v2.0")
core=root/"core/src/main/kotlin/ru/keyquest/core"
def patch(p,old,new):
    s=p.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(p),old[:150],s.count(old))
    p.write_text(s.replace(old,new),encoding="utf-8")
shutil.copyfile("overlays/v131/RepertoireXml.kt",core/"RepertoireXml.kt")
p=root/"tests/CoreTest.kt"
patch(p,"    auditRangeAndDoubleTremolo { condition,message -> ok(condition,message) }",
      "    auditRangeAndDoubleTremolo { condition,message -> ok(condition,message) }\n    auditCompoundOrnaments { condition,message -> ok(condition,message) }")
with p.open("a",encoding="utf-8") as f:
    f.write(Path("overlays/v131/CompoundOrnamentAudit.inc").read_text(encoding="utf-8"))
p=root/"app/build.gradle.kts"
patch(p,'versionName = "3.8.106-range-tremolo"','versionName = "3.8.107-compound-ornaments"')
patch(p,"versionCode = 132","versionCode = 133")
print("3.8.107: compound ornaments and initial tied-note/grace ornament study interpretations.")
