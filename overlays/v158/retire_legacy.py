"""Remove only obsolete lesson UI bodies from the distributable project.

Run after historical instrumentation tests. Keep shared MIDI, music playback,
preferences, migration data, library and core models intact.
Fail closed if a known declaration changes shape.
"""
from pathlib import Path
import re
import hashlib
import json

root = Path("KeyQuest-v2.0")
p = root / "app/src/main/java/ru/keyquest/app/MainActivity.kt"
source = p.read_text(encoding="utf-8")
before = source
names = (
    "pilotIntro", "pilotSecondIntro", "pilotThirdIntro", "pilotFourthIntro",
    "pilotFifthIntro", "pilotSixthIntro", "pilotSeventhIntro",
    "pilotStage", "pilotCompose", "studyLesson", "guidedStart", "legacyGuidedStart",
)
report = {}
for name in names:
    pattern = r"(?m)^    private fun " + re.escape(name) + r"\([^\n]*?\)[ \t]*\{[ \t]*$"
    matches = list(re.finditer(pattern, source))
    assert len(matches) == 1, (name, len(matches))
    match = matches[0]
    end = re.search(r"(?m)^    \}[ \t]*$", source[match.end():])
    assert end is not None, name
    body_end = match.end() + end.end()
    old = source[match.end():body_end]
    assert len(old) > 40 and not re.search(r"(?m)^    (?:private |override |fun |class )", old), name
    new = "\n        methodCourseIntro()\n    }"
    report[name] = {"removedCharacters": len(old) - len(new), "oldBodySha256": hashlib.sha256(old.encode()).hexdigest()}
    source = source[:match.end()] + new + source[body_end:]
assert source != before and len(report) == len(names)
for name in names:
    assert re.search(r"(?m)^    private fun " + re.escape(name) + r"\([^\n]*?\)[ \t]*\{[ \t]*\n        methodCourseIntro\(\)\n    \}", source), name
# No removal of storage, shared audio/MIDI or unrelated source files.
p.write_text(source, encoding="utf-8")
Path("legacy-retirement.json").write_text(json.dumps({"retired": report, "scope": "obsolete UI bodies only; shared core and historical data retained"}, indent=2), encoding="utf-8")
print("Distribution: retired", len(names), "obsolete lesson UI implementations.")
