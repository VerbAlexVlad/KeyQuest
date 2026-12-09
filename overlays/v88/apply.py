from pathlib import Path
p=Path("KeyQuest-v2.0/app/build.gradle.kts")
s=p.read_text(encoding="utf-8")
for old,new in [
    ('versionName = "3.8.61-activity"','versionName = "3.8.62-signing"'),
    ("versionCode = 87","versionCode = 88"),
]:
    assert s.count(old)==1,old
    s=s.replace(old,new)
p.write_text(s,encoding="utf-8")
print("3.8.62: permanent isolated Preview signing; unchanged app behavior.")
