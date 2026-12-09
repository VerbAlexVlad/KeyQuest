from pathlib import Path
root=Path("KeyQuest-v2.0")
def patch(p,old,new):
    s=p.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(p),old[:150],s.count(old))
    p.write_text(s.replace(old,new),encoding="utf-8")
test=root/"tests/CoreTest.kt"
patch(test,'    auditConcertEditorial { condition,message -> ok(condition,message) }',
      '    auditConcertEditorial { condition,message -> ok(condition,message) }\n    auditCurriculumIntegrity { condition,message -> ok(condition,message) }')
with test.open("a",encoding="utf-8") as f:
    f.write(Path("overlays/v114/CurriculumIntegrity.inc").read_text(encoding="utf-8"))
p=root/"app/build.gradle.kts"
patch(p,'versionName = "3.8.89-concert-editorial"','versionName = "3.8.90-course-integrity"')
patch(p,"versionCode = 115","versionCode = 116")
print("3.8.90: cross-world curriculum integrity checks; targeted question and explanation corrections.")
