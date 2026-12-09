from pathlib import Path
import shutil
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
core=root/"core/src/main/kotlin/ru/keyquest/core"
def patch(p,old,new,count=1):
    s=p.read_text(encoding="utf-8")
    assert s.count(old)==count,(str(p),old[:150],s.count(old))
    p.write_text(s.replace(old,new),encoding="utf-8")
shutil.copyfile("overlays/v124/RepertoireXml.kt",core/"RepertoireXml.kt")

p=root/"tests/CoreTest.kt"
patch(p,"    auditRepertoireFiles { condition,message -> ok(condition,message) }",
      "    auditRepertoireFiles { condition,message -> ok(condition,message) }\n    auditRepertoireCatalogue { condition,message -> ok(condition,message) }")
with p.open("a",encoding="utf-8") as f:
    f.write(Path("overlays/v124/CatalogueAudit.inc").read_text(encoding="utf-8"))

p=app/"MainActivity.kt"
patch(p,'        val indexed=all.map{e->e to normalize(e.title+" "+e.composer+" "+e.collection)}',
'''        data class Compatibility(val status:String,val detail:String)
        val checked=runCatching{
            assets.open("repertoire-compatibility.tsv").bufferedReader(Charsets.UTF_8).useLines{lines->
                lines.drop(1).mapNotNull{line->
                    val a=line.split('\\t',limit=5)
                    if(a.size==5)a[0] to Compatibility(a[1],a[4]) else null
                }.toMap()
            }
        }.getOrDefault(emptyMap())
        val direct=all.count{checked[it.url]?.status=="OPENED"}
        val adapted=all.count{checked[it.url]?.status=="ADAPTED"}
        val blocked=all.count{checked[it.url]?.status=="BLOCKED"}
        add(intro,text("Проверено загрузчиком: "+(direct+adapted+blocked)+" / "+all.size+
            " · Открываются: "+direct+" · С адаптацией: "+adapted+" · Несовместимы: "+blocked,13,muted),6)
        var compatibleOnly=false
        val filter=android.widget.CheckBox(this).apply{
            text="Только проверенные доступные произведения"
            setTextColor(white)
            tag="repertoire-compatible-filter"
        }
        add(body,filter,6)
        val indexed=all.map{e->e to normalize(e.title+" "+e.composer+" "+e.collection)}''')
patch(p,'''            val found=if(terms.isEmpty())all else indexed.filter{(_,haystack)->terms.all{it in haystack}}.map{it.first}''',
'''            val matches=if(terms.isEmpty())all else indexed.filter{(_,haystack)->terms.all{it in haystack}}.map{it.first}
            val found=if(compatibleOnly)matches.filter{checked[it.url]?.status in listOf("OPENED","ADAPTED")} else matches''')
patch(p,'                button(c,"Открыть ноты"){loadRepertoire(entry)}',
'''                val compatibility=checked[entry.url]
                when(compatibility?.status){
                    "OPENED"->add(c,text("Проверено: ноты открываются",12,green,true),4)
                    "ADAPTED"->add(c,text("Доступно с учебной адаптацией",12,gold,true),4)
                    "BLOCKED"->add(c,text("Пока несовместимо: "+compatibility.detail,12,muted),4)
                    else->add(c,text("Ещё не проверено; можно попробовать открыть",12,muted),4)
                }
                button(c,if(compatibility?.status=="BLOCKED")"Пока недоступно" else "Открыть ноты",
                    enabled=compatibility?.status!="BLOCKED"){loadRepertoire(entry)}''')
patch(p,'''        render()
        search.addTextChangedListener(object:android.text.TextWatcher{''',
'''        render()
        filter.setOnCheckedChangeListener{_,selected->
            compatibleOnly=selected;repertoirePage=0;render()
        }
        search.addTextChangedListener(object:android.text.TextWatcher{''')
# Filter belongs above results, not below the result list.
patch(p,'        add(body,filter,6)\n        val indexed=',
'''        body.addView(filter,body.indexOfChild(list),android.widget.LinearLayout.LayoutParams(-1,-2))
        val indexed=''')
p=root/"app/build.gradle.kts"
patch(p,'versionName = "3.8.99-score-compatibility"','versionName = "3.8.100-catalogue-audit"')
patch(p,"versionCode = 125","versionCode = 126")
print("3.8.100: grace chords, single-part keyboard study, same-key adaptation and catalogue audit.")
