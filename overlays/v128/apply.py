from pathlib import Path
import shutil
root=Path("KeyQuest-v2.0")
core=root/"core/src/main/kotlin/ru/keyquest/core"
def patch(p,old,new):
    s=p.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(p),old[:150],s.count(old))
    p.write_text(s.replace(old,new),encoding="utf-8")
shutil.copyfile("overlays/v128/RepertoireXml.kt",core/"RepertoireXml.kt")
p=root/"tests/CoreTest.kt"
patch(p,"    auditGraceTies { condition,message -> ok(condition,message) }",
      "    auditGraceTies { condition,message -> ok(condition,message) }\n    auditTremoloEndings { condition,message -> ok(condition,message) }")
patch(p,'ornament("<tremolo>3</tremolo>")','ornament("<tremolo type=\\"start\\">3</tremolo>")')
with p.open("a",encoding="utf-8") as f:
    f.write(Path("overlays/v128/TremoloEndingAudit.inc").read_text(encoding="utf-8"))
p=root/"app/build.gradle.kts"
patch(p,'versionName = "3.8.103-grace-ties"','versionName = "3.8.104-tremolo-endings"')
patch(p,"versionCode = 129","versionCode = 130")
print("3.8.104: measured single-note tremolo, paired alternative endings, catalogue path recovery.")
