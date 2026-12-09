from pathlib import Path
import shutil
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
core=root/"core/src/main/kotlin/ru/keyquest/core"
tests=root/"app/src/androidTest/java/ru/keyquest/app"
def patch(p,old,new,count=1):
    s=p.read_text(encoding="utf-8")
    assert s.count(old)==count,(str(p),old[:150],s.count(old))
    p.write_text(s.replace(old,new),encoding="utf-8")

# Shared JVM/Android parser: the exact same code can check downloaded source
# files in CI without a phone or network-dependent Android tests.
(app/"RepertoireXml.kt").unlink()
shutil.copyfile("overlays/v123/RepertoireXml.kt",core/"RepertoireXml.kt")
patch(core/"RepertoireRepeat.kt","val notes:List<RepertoireNote>,val source:String){",
      "val notes:List<RepertoireNote>,val source:String,val warnings:List<String> = emptyList()){")
for p in [app/"MainActivity.kt",tests/"RepertoireInstrumentedTest.kt"]:
    patch(p,"package ru.keyquest.app","package ru.keyquest.app\n\nimport ru.keyquest.core.RepertoireXml")

p=app/"RepertoirePlayer.kt"
patch(p,'        message("Подключи MIDI. Нажми Старт.")','''        message("Подключи MIDI. Нажми Старт.")
        if(score.warnings.isNotEmpty())post{
            if(isAttachedToWindow)android.app.AlertDialog.Builder(context)
                .setTitle("Особенности исполнения")
                .setMessage(score.warnings.joinToString("\\n\\n"))
                .setPositiveButton("Понятно",null).show()
        }'''.replace('joinToString("\\n\\n")','joinToString("\\\\n\\\\n")'))

# The screenshots show the bottom row overlapping the system gesture strip.
p=app/"MainActivity.kt"
patch(p,'''                    rail.visibility=if(insets.isVisible(android.view.WindowInsets.Type.ime()))View.GONE else View.VISIBLE
                    insets''','''                    rail.visibility=if(insets.isVisible(android.view.WindowInsets.Type.ime()))View.GONE else View.VISIBLE
                    val bottom=insets.getInsets(android.view.WindowInsets.Type.navigationBars()).bottom
                    val lp=rail.layoutParams as android.widget.FrameLayout.LayoutParams
                    val margin=dp(6)+bottom
                    if(lp.bottomMargin!=margin){lp.bottomMargin=margin;rail.layoutParams=lp}
                    insets''')
p=root/"tests/CoreTest.kt"
patch(p,"    auditRepertoireRepeat { condition,message -> ok(condition,message) }",
      "    auditRepertoireRepeat { condition,message -> ok(condition,message) }\n    auditRepertoireFiles { condition,message -> ok(condition,message) }")
with p.open("a",encoding="utf-8") as f:
    f.write(Path("overlays/v123/RepertoireAudit.inc").read_text(encoding="utf-8"))
p=root/"app/build.gradle.kts"
patch(p,'versionName = "3.8.98-floating-bottom"','versionName = "3.8.99-score-compatibility"')
patch(p,"versionCode = 124","versionCode = 125")
print("3.8.99: shared MusicXML parser, keyboard discovery, cross-voice ties, grace timing, real-file audit.")
