from pathlib import Path
import shutil
root=Path("KeyQuest-v2.0")
core=root/"core/src/main/kotlin/ru/keyquest/core"
app=root/"app/src/main/java/ru/keyquest/app"
def patch(p,old,new,count=1):
    s=p.read_text(encoding="utf-8")
    assert s.count(old)==count,(str(p),old[:150],s.count(old))
    p.write_text(s.replace(old,new),encoding="utf-8")
shutil.copyfile("overlays/v126/RepertoireXml.kt",core/"RepertoireXml.kt")

p=root/"tests/CoreTest.kt"
patch(p,"    auditRepertoireRepeats { condition,message -> ok(condition,message) }",
      "    auditRepertoireRepeats { condition,message -> ok(condition,message) }\n    auditOrnamentsAndRange { condition,message -> ok(condition,message) }")
with p.open("a",encoding="utf-8") as f:
    f.write(Path("overlays/v126/OrnamentAudit.inc").read_text(encoding="utf-8"))
# Both preview and learning disclose adaptations. Preview still requires an
# affirmative choice for an adapted arrangement, not just a small label.
p=app/"MainActivity.kt"
patch(p,'''                                    result.onSuccess{score->
                                        ensureAudio(list){
                                            if(list.valid(token)){stopLab();list.play(token,score)}
                                        }
                                    }.onFailure{''','''                                    result.onSuccess{score->
                                        val startPreview:()->Unit={
                                            if(list.valid(token))ensureAudio(list){
                                                if(list.valid(token)){stopLab();list.play(token,score)}
                                            }
                                        }
                                        if(score.warnings.isEmpty())startPreview()
                                        else android.app.AlertDialog.Builder(this@MainActivity)
                                            .setTitle("Учебная версия")
                                            .setMessage(score.warnings.joinToString("\\\\n\\\\n"))
                                            .setPositiveButton("Прослушать"){_,_->startPreview()}
                                            .setNegativeButton("Отмена"){_,_->if(list.valid(token))list.stop()}
                                            .setOnCancelListener{if(list.valid(token))list.stop()}
                                            .show()
                                    }.onFailure{''')
p=root/"app/build.gradle.kts"
patch(p,'versionName = "3.8.101-library-preview"','versionName = "3.8.102-ornaments-range"')
patch(p,"versionCode = 127","versionCode = 128")
print("3.8.102: common ornament practice realizations, whole-score octave fitting, disclosed preview adaptation.")
