from pathlib import Path
import shutil,re,xml.etree.ElementTree as ET
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
core=root/"core/src/main/kotlin/ru/keyquest/core"
tests=root/"app/src/androidTest/java/ru/keyquest/app"

def patch(p,old,new,count=1):
    s=p.read_text(encoding="utf-8")
    assert s.count(old)==count,(str(p),old[:150],s.count(old))
    p.write_text(s.replace(old,new),encoding="utf-8")

for filename in ["RepertoirePlayer.kt","RepertoireXml.kt"]:
    shutil.copyfile("overlays/v121/"+filename,app/filename)
shutil.copyfile("overlays/v121/RepertoireRepeat.kt",core/"RepertoireRepeat.kt")
shutil.copyfile("overlays/v121/RepertoireInstrumentedTest.kt",tests/"RepertoireInstrumentedTest.kt")
# Use the original score's note data, not inferred MIDI note durations.
# Explicitly reject internal DTDs/entities before parsing; Android's DOM
# implementations do not uniformly expose desktop Xerces feature switches.
p=app/"RepertoireXml.kt"
s=p.read_text(encoding="utf-8")
a=s.index("        // MusicXML often")
b=s.index("        return f.newDocumentBuilder()",a)
s=s[:a]+'''        val xml=String(bytes,Charsets.UTF_8)
        require(!xml.contains("<!ENTITY",ignoreCase=true)){"Объявления сущностей запрещены"}
        val doctype=Regex("(?is)<!DOCTYPE[^>]*>")
        val clean=doctype.replace(xml){m->
            require(!m.value.contains("[")){"Внутренний DTD запрещён"};""
        }
        require(!clean.contains("<!DOCTYPE",ignoreCase=true))
        f.isExpandEntityReferences=false
'''+s[b:]
s=s.replace("ByteArrayInputStream(bytes)).documentElement","ByteArrayInputStream(clean.toByteArray(Charsets.UTF_8))).documentElement")
p.write_text(s,encoding="utf-8")

p=core/"RepertoireRepeat.kt"
patch(p,"val durations=listOf(1,1,1,1,1,1,1,1,1,1,2,1,1,2,","val durations=listOf<Number>(1,1,1,1,1,1,1,1,1,1,2,1,1,2,")

# Preserve current Activity and connected MIDI through the requested landscape change.
manifest=root/"app/src/main/AndroidManifest.xml"
ns="http://schemas.android.com/apk/res/android"
ET.register_namespace("android",ns)
doc=ET.parse(manifest)
r=doc.getroot()
key="{"+ns+"}name"
if not any(x.get(key)=="android.permission.INTERNET" for x in r.findall("uses-permission")):
    ET.SubElement(r,"uses-permission",{key:"android.permission.INTERNET"})
activity=next(x for x in r.find("application").findall("activity") if x.get(key,"").endswith("MainActivity"))
cfg="{"+ns+"}configChanges"
flags=set(activity.get(cfg,"").split("|"))-set([""])
activity.set(cfg,"|".join(sorted(flags|{"orientation","screenSize"})))
doc.write(manifest,encoding="utf-8",xml_declaration=True)

p=app/"MainActivity.kt"
patch(p,'        destination(2,"campaign-profile","Профиль",name=="profileTab"){if(name!="profileTab")profileTab()}',
'''        destination(2,"campaign-profile","Профиль",name=="profileTab"){if(name!="profileTab")profileTab()}
        destination(3,"campaign-repertoire","Произведения",name=="repertoire"){if(name!="repertoire")repertoire()}''')
patch(p,'    private fun campaignHeader(name:String){','''    private fun campaignHeader(name:String){
        if(name!="repertoirePlay")closeRepertoirePlayer()''')
patch(p,'        val fresh=freshMidiPress(held,e)','''        if(screen=="repertoirePlay"){
            repertoirePlayer?.event(e)
            return
        }
        val fresh=freshMidiPress(held,e)''')
s=p.read_text(encoding="utf-8")
pattern=r'override fun onBackPressed\s*\(\)\s*\{'
s,count=re.subn(pattern,lambda m:m.group(0)+'\n        if(screen=="repertoirePlay"){repertoire();return}\n',s)
assert count==1,count
p.write_text(s,encoding="utf-8")
patch(p,'    private var campaignRail:View?=null','''    private data class RepertoireEntry(val title:String,val composer:String,val collection:String,val url:String)
    private var repertoirePlayer:RepertoirePlayer?=null
    private var repertoireOrientation:Int?=null
    private var repertoireSearch=""
    private var repertoirePage=0
    private fun closeRepertoirePlayer(){
        repertoirePlayer?.stop()
        repertoirePlayer=null
        repertoireOrientation?.let{requestedOrientation=it}
        repertoireOrientation=null
    }
    private fun repertoire(){
        page("repertoire","Произведения","Библиотека · накопительное повторение по MIDI")
        val intro=card()
        add(intro,text("Слушай, повторяй, добавляй одну ноту или аккорд.",16),0)
        val demo=RepertoireRepeat.demo()
        button(intro,"Братец Яков · учебная версия",true){openRepertoireScore(demo)}
        add(intro,text("OpenScore Lieder · CC0: партии фортепиано в вокальных произведениях. Ноты загружаются по выбору. Учитывай права на произведение в своей стране.",12,muted),6)
        add(body,intro,0)
        val all=runCatching{assets.open("repertoire.tsv").bufferedReader(Charsets.UTF_8).useLines{lines->
            lines.mapNotNull{line->
                val a=line.split('\\t')
                if(a.size==4)RepertoireEntry(a[0],a[1],a[2],a[3]) else null
            }.toList()
        }}.getOrDefault(emptyList())
        val search=android.widget.EditText(this).apply{
            hint="Название, композитор, сборник"
            setSingleLine(true);setTextColor(white);setHintTextColor(muted)
            setText(repertoireSearch)
            tag="repertoire-search"
        }
        add(body,search,8)
        val list=col()
        add(body,list,8)
        fun normalize(value:String):String{
            var s=java.text.Normalizer.normalize(value.lowercase(),java.text.Normalizer.Form.NFD)
                .replace(Regex("\\\\p{M}+"),"").replace('ё','е')
            val aliases=mapOf("чайковский" to "tchaikovsky","рахманинов" to "rachmanin","бах" to "bach",
                "моцарт" to "mozart","бетховен" to "beethoven","шуберт" to "schubert","шуман" to "schumann",
                "григ" to "grieg","брамс" to "brahms","мусоргский" to "mussorg","римский-корсаков" to "rimsky")
            for((a,b) in aliases)s=s.replace(a,b)
            return s
        }
        fun render(){
            list.removeAllViews()
            val q=normalize(repertoireSearch).trim()
            val found=if(q.isEmpty())all else all.filter{e->q.split(Regex("\\\\s+")).all{word->
                word in normalize(e.title+" "+e.composer+" "+e.collection)
            }}
            val last=((found.size-1).coerceAtLeast(0))/30
            repertoirePage=repertoirePage.coerceIn(0,last)
            add(list,text("Найдено: "+found.size+" из "+all.size,14,gold,true),0)
            if(all.isEmpty())add(list,text("Каталог не загрузился при сборке. Учебная пьеса доступна.",14,muted),4)
            for(entry in found.drop(repertoirePage*30).take(30)){
                val c=card()
                add(c,text(entry.title,17,gold,true),0)
                add(c,text(entry.composer+" · "+entry.collection,13,muted),3)
                button(c,"Открыть ноты"){loadRepertoire(entry)}
                add(list,c,6)
            }
            if(last>0){
                val nav=row()
                button(nav,"‹ Назад",enabled=repertoirePage>0){repertoirePage--;render()}
                button(nav,"Дальше ›",enabled=repertoirePage<last){repertoirePage++;render()}
                add(list,nav,8)
                add(list,text("Страница "+(repertoirePage+1)+" / "+(last+1),13,muted),4)
            }
        }
        render()
        search.addTextChangedListener(object:android.text.TextWatcher{
            override fun beforeTextChanged(s:CharSequence?,start:Int,count:Int,after:Int){}
            override fun onTextChanged(s:CharSequence?,start:Int,before:Int,count:Int){
                repertoireSearch=s?.toString().orEmpty();repertoirePage=0;render()
            }
            override fun afterTextChanged(s:android.text.Editable?){}
        })
    }
    private fun loadRepertoire(entry:RepertoireEntry){
        page("repertoireLoading",entry.title,"Загрузка и проверка MusicXML")
        val c=card()
        val message=text("Загружаем ноты из OpenScore…",16)
        add(c,message,0)
        button(c,"К библиотеке"){repertoire()}
        add(body,c,0)
        val generation=pageGeneration
        Thread{
            val result=runCatching{RepertoireXml.fetch(entry.url,entry.title,entry.composer)}
            runOnUiThread{
                if(generation==pageGeneration&&!isFinishing){
                    result.onSuccess{openRepertoireScore(it)}
                    result.onFailure{message.text="Ноты не открылись: "+(it.message?:"ошибка формата")}
                }
            }
        }.start()
    }
    private fun openRepertoireScore(score:RepertoireScore){
        page("repertoirePlay","","")
        repertoireOrientation=requestedOrientation
        held.clear()
        val player=RepertoirePlayer(this,score,{midi.ready},{pitch->
            val stream=audio.note(pitch)
            val release:()->Unit={audio.stop(stream)}
            release
        },{view->ensureAudio(view){view.begin()}},{repertoire()})
        repertoirePlayer=player
        setContentView(player)
        requestedOrientation=android.content.pm.ActivityInfo.SCREEN_ORIENTATION_SENSOR_LANDSCAPE
    }
    private var campaignRail:View?=null''')
# Fully qualify the new core types even if MainActivity uses explicit imports.
s=p.read_text(encoding="utf-8")
for cls in ["RepertoireScore","RepertoireRepeat"]:
    if "import ru.keyquest.core.*" not in s and ("import ru.keyquest.core."+cls) not in s:
        s=s.replace("package ru.keyquest.app","package ru.keyquest.app\n\nimport ru.keyquest.core."+cls,1)
p.write_text(s,encoding="utf-8")

p=app/"RoyalRouteArt.kt"
patch(p,'''            else->{
                c.drawCircle(24f,16f,7f,p)''','''            3->{
                c.drawPath(Path().apply{
                    moveTo(24f,15f);quadTo(15f,8f,8f,13f);lineTo(8f,35f)
                    quadTo(17f,31f,24f,38f);quadTo(31f,31f,40f,35f)
                    lineTo(40f,13f);quadTo(33f,8f,24f,15f)
                    lineTo(24f,38f)
                },p)
                for(y in listOf(19f,25f,30f)){
                    c.drawLine(13f,y,19f,y+1,p);c.drawLine(29f,y+1,35f,y,p)
                }
            }
            else->{
                c.drawCircle(24f,16f,7f,p)''')
p=tests/"NavigationInstrumentedTest.kt"
patch(p,'listOf("campaign-logo","campaign-home","campaign-practice","campaign-midi","campaign-profile")',
        'listOf("campaign-logo","campaign-home","campaign-practice","campaign-midi","campaign-profile","campaign-repertoire")',2)
patch(p,'assertEquals(3,nav.let{n->(0 until n.childCount).count{n.getChildAt(it) is RoyalNavIcon}})',
        'assertEquals(4,nav.let{n->(0 until n.childCount).count{n.getChildAt(it) is RoyalNavIcon}})')
patch(p,'                val first=lessons.first()','''                tab("Произведения")
                title("Произведения")
                assertTrue(views().any{it.tag=="repertoire-search"})
                tab("Миры")
                val first=views().first{it.tag=="ribbon-lesson-1"}''')

p=root/"tests/CoreTest.kt"
patch(p,"    auditPracticeInputModes { condition,message -> ok(condition,message) }",
      "    auditPracticeInputModes { condition,message -> ok(condition,message) }\n    auditRepertoireRepeat { condition,message -> ok(condition,message) }")
with p.open("a",encoding="utf-8") as f:
    f.write("""
private fun auditRepertoireRepeat(ok:(Boolean,String)->Unit){
    val score=RepertoireScore("Fixture","KeyQuest",listOf(
        RepertoireNote(60,0,500),RepertoireNote(64,0,1000),RepertoireNote(67,500,750),
        RepertoireNote(60,1250,1500)),"test")
    ok(score.onsets==listOf(0L,500L,1250L),"chord is one onset")
    ok(score.prefix(1).size==2&&score.prefix(1).maxOf{it.end}==1000L,"chord holds independently")
    val expected=score.prefix(3)
    val played=expected.map{RepertoirePlayed(it.pitch,it.start+900,it.end+900)}
    ok(RepertoireRepeat.assess(expected,played.reversed()).ok,"reaction offset and event order")
    ok(!RepertoireRepeat.assess(expected,played.dropLast(1)).ok,"missing note")
    ok(!RepertoireRepeat.assess(expected,played+RepertoirePlayed(61,1,200)).ok,"extra note")
    ok(!RepertoireRepeat.assess(expected,played.mapIndexed{i,n->if(i==1)n.copy(start=n.start+150,end=n.end+150)else n}).ok,"chord spread")
    ok(!RepertoireRepeat.assess(expected,played.mapIndexed{i,n->if(i==0)n.copy(end=n.start+50)else n}).ok,"wrong hold")
    ok(!RepertoireRepeat.assess(expected,played.mapIndexed{i,n->if(i==3)n.copy(start=n.start-400,end=n.end-400)else n}).ok,"lost rest")
    val demo=RepertoireRepeat.demo()
    ok(demo.onsets.size==32&&demo.notes.size==32,"full traditional round teaching version")
    ok(demo.notes.last().end==19200L,"demo has 32 quarter beats")
}
""")

p=root/"app/build.gradle.kts"
patch(p,'versionName = "3.8.96-practice-mode-audit"','versionName = "3.8.97-repertoire-alpha"')
patch(p,"versionCode = 122","versionCode = 123")
print("3.8.97: searchable OpenScore index, MusicXML piano parser, incremental MIDI repetition, landscape timing preview.")
