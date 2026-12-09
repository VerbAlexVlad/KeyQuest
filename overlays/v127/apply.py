from pathlib import Path
import shutil
root=Path("KeyQuest-v2.0")
core=root/"core/src/main/kotlin/ru/keyquest/core"
def patch(p,old,new):
    s=p.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(p),old[:150],s.count(old))
    p.write_text(s.replace(old,new),encoding="utf-8")
shutil.copyfile("overlays/v127/RepertoireXml.kt",core/"RepertoireXml.kt")
p=root/"tests/CoreTest.kt"
patch(p,"    auditOrnamentsAndRange { condition,message -> ok(condition,message) }",
      "    auditOrnamentsAndRange { condition,message -> ok(condition,message) }\n    auditGraceTies { condition,message -> ok(condition,message) }")
with p.open("a",encoding="utf-8") as f:
    f.write(Path("overlays/v127/GraceTieAudit.inc").read_text(encoding="utf-8"))
p=root/"app/build.gradle.kts"
patch(p,'versionName = "3.8.102-ornaments-range"','versionName = "3.8.103-grace-ties"')
patch(p,"versionCode = 128","versionCode = 129")
print("3.8.103: scheduled grace ties and explicitly disclosed unmatched-tie fallback.")
