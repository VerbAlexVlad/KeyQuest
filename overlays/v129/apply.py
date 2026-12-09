from pathlib import Path
import shutil
root=Path("KeyQuest-v2.0")
core=root/"core/src/main/kotlin/ru/keyquest/core"
app=root/"app/src/main/java/ru/keyquest/app"
def patch(p,old,new,count=1):
    s=p.read_text(encoding="utf-8")
    assert s.count(old)==count,(str(p),old[:150],s.count(old))
    p.write_text(s.replace(old,new),encoding="utf-8")
shutil.copyfile("overlays/v129/RepertoireXml.kt",core/"RepertoireXml.kt")
patch(core/"RepertoireRepeat.kt","val warnings:List<String> = emptyList()){",
      "val warnings:List<String> = emptyList(),val partId:String?=null,val partName:String?=null){")

p=app/"MainActivity.kt"
patch(p,'''    private fun loadRepertoire(entry:RepertoireEntry){''','''    private fun chooseRepertoirePart(choices:RepertoireXml.Choices,valid:()->Boolean,
        cancel:()->Unit,selected:(RepertoireScore)->Unit){
        if(!valid())return
        val available=choices.available
        if(available.isEmpty()){
            cancel()
            android.app.AlertDialog.Builder(this).setTitle("Нет доступной партии")
                .setMessage(choices.parts.joinToString("; "){it.name+": "+(it.reason?:"не поддерживается")})
                .setPositiveButton("Понятно",null).show()
            return
        }
        if(choices.parts.size==1){selected(available.single().score!!);return}
        val ordered=listOfNotNull(choices.preferred)+available.filter{it.id!=choices.preferred?.id}
        val labels=ordered.map{p->
            p.name+" · "+p.id+(if(p.id==choices.preferred?.id)" (основная)" else " (отдельная партия)")+
                " · "+p.score!!.onsets.size+" этапов"
        }.toTypedArray()
        val blocked=choices.parts.filter{it.score==null}
        val builder=android.app.AlertDialog.Builder(this)
            .setTitle("Выбери музыкальную партию")
            .setItems(labels){_,which->if(valid())selected(ordered[which].score!!)}
            .setNegativeButton("Отмена"){_,_->if(valid())cancel()}
            .setOnCancelListener{if(valid())cancel()}
        if(blocked.isNotEmpty())builder.setNeutralButton("Недоступные: "+blocked.size){_,_->
            if(valid())android.app.AlertDialog.Builder(this)
                .setTitle("Недоступные партии")
                .setMessage(blocked.joinToString("; "){it.name+": "+(it.reason?:"не поддерживается")})
                .setPositiveButton("К выбору"){_,_->chooseRepertoirePart(choices,valid,cancel,selected)}
                .setOnCancelListener{if(valid())cancel()}.show()
        }
        builder.show()
    }
    private fun loadRepertoire(entry:RepertoireEntry){''')
patch(p,'val result=runCatching{RepertoireXml.fetch(entry.url,entry.title,entry.composer)}',
      'val result=runCatching{RepertoireXml.fetchChoices(entry.url,entry.title,entry.composer)}',2)
patch(p,'''                    result.onSuccess{openRepertoireScore(it)}''','''                    result.onSuccess{choices->
                        chooseRepertoirePart(choices,{generation==pageGeneration&&!isFinishing},
                            {repertoire()},{score->openRepertoireScore(score)})
                    }''')
patch(p,'''                                    result.onSuccess{score->
                                        val startPreview:()->Unit={''','''                                    result.onSuccess{choices->
                                        chooseRepertoirePart(choices,{list.valid(token)},{list.stop()}){score->
                                        val startPreview:()->Unit={''')
patch(p,'''                                            .setOnCancelListener{if(list.valid(token))list.stop()}
                                            .show()
                                    }.onFailure{''','''                                            .setOnCancelListener{if(list.valid(token))list.stop()}
                                            .show()
                                        }
                                    }.onFailure{''')
patch(p,'checked[it.url]?.status in listOf("OPENED","ADAPTED")','checked[it.url]?.status in listOf("OPENED","ADAPTED","CHOICE")')
patch(p,'        val blocked=all.count{checked[it.url]?.status=="BLOCKED"}','        val choice=all.count{checked[it.url]?.status=="CHOICE"}\n        val blocked=all.count{checked[it.url]?.status=="BLOCKED"}')
patch(p,'(direct+adapted+blocked)+" / "+all.size+', '(direct+adapted+choice+blocked)+" / "+all.size+')
patch(p,'" · Открываются: "+direct+" · С адаптацией: "+adapted+" · Несовместимы: "+blocked',
      '" · Открываются: "+direct+" · С адаптацией: "+adapted+" · Выбор партии: "+choice+" · Несовместимы: "+blocked')
patch(p,'                    "BLOCKED"->add(info,text("Пока несовместимо: "+compatibility.detail,12,muted),4)',
      '                    "CHOICE"->add(info,text("Доступна отдельная партия: выбери инструмент",12,gold,true),4)\n                    "BLOCKED"->add(info,text("Пока несовместимо: "+compatibility.detail,12,muted),4)')
p=app/"RepertoirePlayer.kt"
patch(p,'title.text=score.title+" · "+score.composer',
      'title.text=score.title+" · "+(score.partName?:score.composer)')

p=root/"tests/CoreTest.kt"
patch(p,"    auditTremoloEndings { condition,message -> ok(condition,message) }",
      "    auditTremoloEndings { condition,message -> ok(condition,message) }\n    auditPartChoice { condition,message -> ok(condition,message) }")
patch(p,'''        val value=result?.getOrNull()
        val status=when{
            result==null->"UNCHECKED"
            value==null->"BLOCKED"''','''        val automatic=result?.getOrNull()
        val alternatives=if(result!=null&&automatic==null)runCatching{
            ru.keyquest.core.RepertoireXml.choices(java.io.File(cache,a[1]).readBytes(),"Catalogue","OpenScore",url)
        }.getOrNull()?.available.orEmpty() else emptyList()
        val value=automatic?:alternatives.firstOrNull()?.score
        val status=when{
            result==null->"UNCHECKED"
            value==null->"BLOCKED"
            automatic==null->"CHOICE"''')
patch(p,'''        val detail=(value?.warnings?.joinToString("; ")?:result?.exceptionOrNull()?.message?:a[3])''','''        val detail=((if(status=="CHOICE")"Проверенные отдельные партии: "+alternatives.joinToString(", "){it.name} else null)
            ?:value?.warnings?.joinToString("; ")?:result?.exceptionOrNull()?.message?:a[3])''')
with p.open("a",encoding="utf-8") as f:
    f.write(Path("overlays/v129/PartChoiceAudit.inc").read_text(encoding="utf-8"))
p=root/"app/build.gradle.kts"
patch(p,'versionName = "3.8.104-tremolo-endings"','versionName = "3.8.105-part-choice"')
patch(p,"versionCode = 130","versionCode = 131")
print("3.8.105: explicit part choice, separate progress identity and alternative-part catalogue audit.")
