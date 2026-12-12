from pathlib import Path
import re
root=Path("KeyQuest-v2.0")
p=root/"app/src/main/java/ru/keyquest/app/MainActivity.kt"
s=p.read_text(encoding="utf-8")
def inject(pattern, code):
    global s
    s,n=re.subn(pattern,lambda m:m.group(0)+code,s)
    assert n==1,(pattern,n)
anchor="    private var methodHandsGeneration=-1L"
assert s.count(anchor)==1
s=s.replace(anchor,Path("overlays/v158/MidiAutoPrompt.inc").read_text(encoding="utf-8")+"\n"+anchor)
inject(r"private fun midiChanged\(\)\s*\{","\n        methodMidiSchedule()\n")
inject(r"override fun onStart\(\)\s*\{\s*super\.onStart\(\)\s*;"," methodMidiStart();")
inject(r"override fun onStop\(\)\s*\{"," methodMidiStop();")
p.write_text(s,encoding="utf-8")
