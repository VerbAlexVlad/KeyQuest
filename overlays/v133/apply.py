from pathlib import Path
import shutil
root=Path("KeyQuest-v2.0")
core=root/"core/src/main/kotlin/ru/keyquest/core"
app=root/"app/src/main/java/ru/keyquest/app"
tests=root/"app/src/androidTest/java/ru/keyquest/app"
def patch(p,old,new,count=1):
    s=p.read_text(encoding="utf-8")
    assert s.count(old)==count,(str(p),old[:150],s.count(old))
    p.write_text(s.replace(old,new),encoding="utf-8")
for name in ["RepertoireXml.kt","RepertoireNotation.kt"]:
    shutil.copyfile("overlays/v133/"+name,core/name)
shutil.copyfile("overlays/v133/RepertoireStaff.kt",app/"RepertoireStaff.kt")
patch(core/"RepertoireRepeat.kt","val partName:String?=null){",
    "val partName:String?=null,val notation:RepertoireNotation?=null){")
p=app/"RepertoirePlayer.kt"
s=p.read_text(encoding="utf-8")
anchor="/** Native two-staff timing preview."
assert s.count(anchor)==1
p.write_text(s[:s.index(anchor)].rstrip()+"\n",encoding="utf-8")
p=root/"tests/CoreTest.kt"
patch(p,"    auditMidiImport { condition,message -> ok(condition,message) }",
    "    auditMidiImport { condition,message -> ok(condition,message) }\n    auditWrittenNotation { condition,message -> ok(condition,message) }")
with p.open("a",encoding="utf-8") as f:
    f.write(Path("overlays/v133/NotationAudit.inc").read_text(encoding="utf-8"))
p=tests/"RepertoireInstrumentedTest.kt"
patch(p,"    @Test fun unsupportedScoreCannotSilentlyChangeMusic(){",'''    @Test fun writtenStaffRendersAndRetainsTiedSegments(){
        val context=androidx.test.platform.app.InstrumentationRegistry.getInstrumentation().targetContext
        val score=RepertoireXml.parse(fixture.toByteArray(),"fixture","KeyQuest","notation")
        assertTrue(score.notation!!.sourceWritten)
        assertEquals(3,score.notation!!.bars.size)
        assertEquals(6,score.notation!!.glyphs.size)
        assertEquals(4,score.notes.size)
        androidx.test.platform.app.InstrumentationRegistry.getInstrumentation().runOnMainSync{
            val staff=RepertoireStaff(context,score)
            staff.layout(0,0,900,360)
            val bitmap=android.graphics.Bitmap.createBitmap(900,360,android.graphics.Bitmap.Config.ARGB_8888)
            val canvas=android.graphics.Canvas(bitmap)
            staff.targetEnd=score.notes.maxOf{it.end}
            staff.time=1500L
            staff.draw(canvas)
            assertEquals("Исходная нотная запись",staff.contentDescription.toString())
            assertEquals(0xfffaf7ee.toInt(),bitmap.getPixel(0,0))
            bitmap.recycle()
        }
    }
    @Test fun unsupportedScoreCannotSilentlyChangeMusic(){''')
p=root/"app/build.gradle.kts"
patch(p,'versionName = "3.8.108-local-import"','versionName = "3.8.109-written-notation"')
patch(p,"versionCode = 134","versionCode = 135")
print("3.8.109: separate written notation, measure/rest/clef/key/meter/tie/beam data, native score reader.")
