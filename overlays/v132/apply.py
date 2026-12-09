from pathlib import Path
import shutil,re
root=Path("KeyQuest-v2.0")
core=root/"core/src/main/kotlin/ru/keyquest/core"
app=root/"app/src/main/java/ru/keyquest/app"
tests=root/"app/src/androidTest/java/ru/keyquest/app"
def patch(p,old,new,count=1):
    s=p.read_text(encoding="utf-8")
    assert s.count(old)==count,(str(p),old[:150],s.count(old))
    p.write_text(s.replace(old,new),encoding="utf-8")
shutil.copyfile("overlays/v132/RepertoireMidi.kt",core/"RepertoireMidi.kt")
shutil.copyfile("overlays/v132/LocalRepertoire.kt",app/"LocalRepertoire.kt")
p=app/"MainActivity.kt"
patch(p,'    private fun repertoire(){','''    private val localRepertoire by lazy{LocalRepertoire(this)}
    private fun importRepertoire(){
        val intent=android.content.Intent(android.content.Intent.ACTION_OPEN_DOCUMENT).apply{
            addCategory(android.content.Intent.CATEGORY_OPENABLE)
            type="*/*"
        }
        try{startActivityForResult(intent,28132)}
        catch(e:Exception){android.widget.Toast.makeText(this,"Не удалось открыть выбор файлов",android.widget.Toast.LENGTH_LONG).show()}
    }
    private fun receiveRepertoireImport(data:android.content.Intent?){
        val uri=data?.data?:return
        val generation=pageGeneration
        android.widget.Toast.makeText(this,"Проверяем музыкальный файл…",android.widget.Toast.LENGTH_SHORT).show()
        Thread{
            val result=runCatching{
                val name=contentResolver.query(uri,arrayOf(android.provider.OpenableColumns.DISPLAY_NAME),null,null,null)?.use{c->
                    if(c.moveToFirst())c.getString(0) else null
                }?:"Моё произведение"
                val input=contentResolver.openInputStream(uri)?:error("Файл недоступен")
                input.use{localRepertoire.importFile(it,name)}
            }
            runOnUiThread{
                if(!isFinishing&&!isDestroyed){
                    result.onSuccess{
                        android.widget.Toast.makeText(this,"Добавлено: "+it.title,android.widget.Toast.LENGTH_SHORT).show()
                        if(generation==pageGeneration){repertoireSearch="";repertoirePage=0;repertoire()}
                    }.onFailure{
                        android.widget.Toast.makeText(this,"Не удалось добавить: "+(it.message?:"ошибка формата"),android.widget.Toast.LENGTH_LONG).show()
                    }
                }
            }
        }.start()
    }
    private fun repertoireChoices(entry:RepertoireEntry):RepertoireXml.Choices =
        if(entry.url.startsWith("local:"))localRepertoire.open(entry.url.removePrefix("local:"),entry.title)
        else RepertoireXml.fetchChoices(entry.url,entry.title,entry.composer)
    private fun repertoire(){''')
# Preserve the existing Activity result handler (backup, etc.) if present.
s=p.read_text(encoding="utf-8")
m=re.search(r'override\s+fun\s+onActivityResult\s*\(\s*(\w+)\s*:\s*Int\s*,\s*(\w+)\s*:\s*Int\s*,\s*(\w+)\s*:\s*(?:android\.content\.)?Intent\?\s*\)\s*\{',s)
if m:
    request,result,data=m.groups()
    insertion="\n        if("+request+"==28132){if("+result+"==android.app.Activity.RESULT_OK)receiveRepertoireImport("+data+");return}\n"
    s=s[:m.end()]+insertion+s[m.end():]
else:
    assert "fun onActivityResult(" not in s,"Unsupported Activity result signature"
    anchor="    private fun importRepertoire(){"
    s=s.replace(anchor,'''    override fun onActivityResult(requestCode:Int,resultCode:Int,data:android.content.Intent?){
        if(requestCode==28132){if(resultCode==android.app.Activity.RESULT_OK)receiveRepertoireImport(data);return}
        super.onActivityResult(requestCode,resultCode,data)
    }
'''+anchor,1)
p.write_text(s,encoding="utf-8")
patch(p,'        val all=runCatching{assets.open("repertoire.tsv")',
'''        button(intro,"+ Импорт MIDI / MusicXML / MXL",true){importRepertoire()}
        val local=localRepertoire.entries().map{RepertoireEntry(it.title,"Локальный файл","Мои произведения","local:"+it.id)}
        add(intro,text("Мои произведения: "+local.size+" · доступны без интернета",13,muted),4)
        val remote=runCatching{assets.open("repertoire.tsv")''')
patch(p,'''        }}.getOrDefault(emptyList())
        val search=android.widget.EditText(this).apply{''','''        }}.getOrDefault(emptyList())
        val all=local+remote
        val search=android.widget.EditText(this).apply{''')
patch(p,'val result=runCatching{RepertoireXml.fetchChoices(entry.url,entry.title,entry.composer)}',
      'val result=runCatching{repertoireChoices(entry)}',2)
patch(p,'        val message=text("Загружаем ноты из OpenScore…",16)',
      '        val message=text(if(entry.url.startsWith("local:"))"Проверяем локальный файл…" else "Загружаем ноты из OpenScore…",16)')
patch(p,'(direct+adapted+choice+blocked)+" / "+all.size+', '(direct+adapted+choice+blocked)+" / "+remote.size+')
patch(p,'matches.filter{checked[it.url]?.status in listOf("OPENED","ADAPTED","CHOICE")}',
      'matches.filter{it.url.startsWith("local:")||checked[it.url]?.status in listOf("OPENED","ADAPTED","CHOICE")}')
patch(p,'''                val compatibility=checked[entry.url]
                when(compatibility?.status){''','''                val compatibility=checked[entry.url]
                val isLocal=entry.url.startsWith("local:")
                when(if(isLocal)"LOCAL" else compatibility?.status){
                    "LOCAL"->{
                        add(info,text("Локальный файл · офлайн",12,green,true),4)
                        val remove=text("Удалить",12,muted,true).apply{
                            contentDescription="Удалить локальное произведение "+entry.title
                            setOnClickListener{
                                list.stop()
                                android.app.AlertDialog.Builder(this@MainActivity)
                                    .setTitle("Удалить произведение?")
                                    .setMessage(entry.title+" будет удалено из KeyQuest. Исходный файл на телефоне останется.")
                                    .setPositiveButton("Удалить"){_,_->
                                        if(localRepertoire.remove(entry.url.removePrefix("local:")))repertoire()
                                        else android.widget.Toast.makeText(this@MainActivity,"Не удалось удалить",android.widget.Toast.LENGTH_SHORT).show()
                                    }.setNegativeButton("Отмена",null).show()
                            }
                        }
                        add(info,remove,6)
                    }''')
# nullable compatibility is no longer smart-cast by the computed when subject
patch(p,'"Пока несовместимо: "+compatibility.detail','"Пока несовместимо: "+compatibility?.detail.orEmpty()')
p=root/"tests/CoreTest.kt"
patch(p,"    auditCompoundOrnaments { condition,message -> ok(condition,message) }",
      "    auditCompoundOrnaments { condition,message -> ok(condition,message) }\n    auditMidiImport { condition,message -> ok(condition,message) }")
with p.open("a",encoding="utf-8") as f:
    f.write(Path("overlays/v132/MidiImportAudit.inc").read_text(encoding="utf-8"))
p=tests/"RepertoireInstrumentedTest.kt"
patch(p,"    @Test fun unsupportedScoreCannotSilentlyChangeMusic(){",'''    @Test fun localMusicImportPersistsAndDeduplicates(){
        val context=androidx.test.platform.app.InstrumentationRegistry.getInstrumentation().targetContext
        val store=LocalRepertoire(context)
        val data=(fixture+"\\n<!-- local-import-instrumentation -->").toByteArray()
        val entry=store.importFile(data.inputStream(),"Test score.musicxml")
        try{
            assertEquals("Test score",entry.title)
            assertEquals(entry.id,store.importFile(data.inputStream(),"Duplicate.musicxml").id)
            val reopened=LocalRepertoire(context)
            assertTrue(reopened.entries().any{it.id==entry.id})
            assertEquals(4,reopened.open(entry.id,entry.title).available.single().score!!.notes.size)
        }finally{assertTrue(store.remove(entry.id))}
        assertFalse(store.entries().any{it.id==entry.id})
    }
    @Test fun unsupportedScoreCannotSilentlyChangeMusic(){''')
p=root/"app/build.gradle.kts"
patch(p,'versionName = "3.8.107-compound-ornaments"','versionName = "3.8.108-local-import"')
patch(p,"versionCode = 133","versionCode = 134")
print("3.8.108: local MusicXML/MXL and MIDI import, persistent private storage, offline library.")
