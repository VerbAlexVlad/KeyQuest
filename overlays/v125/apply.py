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
shutil.copyfile("overlays/v125/RepertoireXml.kt",core/"RepertoireXml.kt")
shutil.copyfile("overlays/v125/RepertoirePreview.kt",app/"RepertoirePreview.kt")
p=app/"MainActivity.kt"
patch(p,'''        val list=col()
        add(body,list,8)
        fun normalize''','''        val previewButtons=mutableMapOf<String,RepertoireAction>()
        val previewStatus=text("",12,muted).apply{visibility=View.GONE}
        add(body,previewStatus,4)
        val list=RepertoirePreview(this,{pitch->
            val stream=audio.note(pitch)
            val release:()->Unit={audio.stop(stream)}
            release
        }){selected,playing->
            for((id,button) in previewButtons){
                button.stopped=id==selected
                button.contentDescription=if(id==selected)"Остановить прослушивание" else "Прослушать произведение"
            }
            previewStatus.visibility=if(selected==null)View.GONE else View.VISIBLE
            previewStatus.text=if(playing)"Воспроизведение клавишной партии" else "Загрузка для прослушивания…"
        }
        add(body,list,8)
        fun normalize''')
patch(p,'''        fun render(){
            list.removeAllViews()
            val q=normalize(repertoireSearch).trim()''','''        fun render(){
            list.stop()
            previewButtons.clear()
            list.removeAllViews()
            val q=normalize(repertoireSearch).trim()''')
patch(p,'''                val c=col().apply{
                    tag="repertoire-entry"''','''                val c=row().apply{
                    gravity=Gravity.CENTER_VERTICAL
                    tag="repertoire-entry"''')
patch(p,'''                add(c,text(entry.title,17,gold,true),0)
                add(c,text(entry.composer+" · "+entry.collection,13,muted),3)
                val compatibility=checked[entry.url]
                when(compatibility?.status){
                    "OPENED"->add(c,text("Проверено: ноты открываются",12,green,true),4)
                    "ADAPTED"->add(c,text("Доступно с учебной адаптацией",12,gold,true),4)
                    "BLOCKED"->add(c,text("Пока несовместимо: "+compatibility.detail,12,muted),4)
                    else->add(c,text("Ещё не проверено; можно попробовать открыть",12,muted),4)
                }
                button(c,if(compatibility?.status=="BLOCKED")"Пока недоступно" else "Открыть ноты",
                    enabled=compatibility?.status!="BLOCKED"){loadRepertoire(entry)}''','''                val info=col()
                c.addView(info,LinearLayout.LayoutParams(0,-2,1f))
                add(info,text(entry.title,17,gold,true),0)
                add(info,text(entry.composer+" · "+entry.collection,13,muted),3)
                val compatibility=checked[entry.url]
                when(compatibility?.status){
                    "OPENED"->add(info,text("Проверено: ноты открываются",12,green,true),4)
                    "ADAPTED"->add(info,text("Доступно с учебной адаптацией",12,gold,true),4)
                    "BLOCKED"->add(info,text("Пока несовместимо: "+compatibility.detail,12,muted),4)
                    else->add(info,text("Ещё не проверено; можно попробовать открыть",12,muted),4)
                }
                val actions=col()
                c.addView(actions,LinearLayout.LayoutParams(dp(48),-2).apply{marginStart=dp(10)})
                val enabled=compatibility?.status!="BLOCKED"
                fun action(note:Boolean,description:String,callback:()->Unit):RepertoireAction{
                    val v=RepertoireAction(this@MainActivity,note,if(note)gold else white).apply{
                        tag=if(note)"repertoire-study" else "repertoire-preview"
                        contentDescription=description
                        background=CastleSkin.panel(panel,palette.outline,radius=dp(10).toFloat())
                        isEnabled=enabled;isFocusable=enabled
                        if(enabled)setOnClickListener{callback()}
                    }
                    actions.addView(v,LinearLayout.LayoutParams(dp(48),dp(48)).apply{if(!note)topMargin=dp(6)})
                    return v
                }
                action(true,"Открыть обучение: "+entry.title){list.stop();loadRepertoire(entry)}
                val play=action(false,"Прослушать произведение"){
                    val token=list.request(entry.url)
                    if(token!=null){
                        Thread{
                            val result=runCatching{RepertoireXml.fetch(entry.url,entry.title,entry.composer)}
                            runOnUiThread{
                                if(list.valid(token)){
                                    result.onSuccess{score->
                                        ensureAudio(list){
                                            if(list.valid(token)){stopLab();list.play(token,score)}
                                        }
                                    }.onFailure{
                                        list.stop()
                                        android.widget.Toast.makeText(this@MainActivity,"Не удалось воспроизвести: "+(it.message?:"ошибка файла"),android.widget.Toast.LENGTH_LONG).show()
                                    }
                                }
                            }
                        }.start()
                    }
                }
                previewButtons[entry.url]=play''')
# Preview is stopped by its own view lifecycle when exiting or backgrounding.
# Search/pagination also cancel outstanding network callbacks via token.
p=tests/"NavigationInstrumentedTest.kt"
patch(p,'''                val initial=views().count{it.tag=="repertoire-entry"}
                assertTrue(initial in 0..30)''','''                val initial=views().count{it.tag=="repertoire-entry"}
                assertTrue(initial in 0..30)
                for(card in views().filter{it.tag=="repertoire-entry"}){
                    val layout=card as android.widget.LinearLayout
                    assertEquals(android.widget.LinearLayout.HORIZONTAL,layout.orientation)
                    assertEquals(2,layout.childCount)
                    val actions=layout.getChildAt(1) as android.widget.LinearLayout
                    assertEquals(android.widget.LinearLayout.VERTICAL,actions.orientation)
                    assertEquals(2,actions.childCount)
                    assertEquals("repertoire-study",actions.getChildAt(0).tag)
                    assertEquals("repertoire-preview",actions.getChildAt(1).tag)
                }''')
p=root/"tests/CoreTest.kt"
patch(p,"    auditRepertoireCatalogue { condition,message -> ok(condition,message) }",
      "    auditRepertoireCatalogue { condition,message -> ok(condition,message) }\n    auditRepertoireRepeats { condition,message -> ok(condition,message) }")
with p.open("a",encoding="utf-8") as f:
    f.write(Path("overlays/v125/RepeatAudit.inc").read_text(encoding="utf-8"))
p=root/"app/build.gradle.kts"
patch(p,'versionName = "3.8.100-catalogue-audit"','versionName = "3.8.101-library-preview"')
patch(p,"versionCode = 126","versionCode = 127")
print("3.8.101: compact study/play controls, cancellable library preview, ordinary repeat expansion.")
