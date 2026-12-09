package ru.keyquest.app

import ru.keyquest.core.RepertoireNote
import ru.keyquest.core.RepertoireScore
import org.w3c.dom.Element
import javax.xml.parsers.DocumentBuilderFactory
import java.io.ByteArrayInputStream
import java.io.InputStream
import java.net.URL
import java.net.HttpURLConnection
import java.util.zip.ZipInputStream
import kotlin.math.roundToLong

internal object RepertoireXml{
    private fun Element.children(name:String?=null)= (0 until childNodes.length).mapNotNull{childNodes.item(it) as? Element}
        .filter{name==null||it.tagName==name}
    private fun Element.child(name:String)=children(name).firstOrNull()
    private fun Element.txt(name:String)=child(name)?.textContent?.trim().orEmpty()
    private fun document(bytes:ByteArray):Element{
        val f=DocumentBuilderFactory.newInstance()
        // MusicXML often contains a DOCTYPE; never resolve external resources.
        f.setFeature("http://xml.org/sax/features/external-general-entities",false)
        f.setFeature("http://xml.org/sax/features/external-parameter-entities",false)
        f.setFeature("http://apache.org/xml/features/nonvalidating/load-external-dtd",false)
        f.isExpandEntityReferences=false
        return f.newDocumentBuilder().apply{
            setEntityResolver{_,_->org.xml.sax.InputSource(java.io.StringReader(""))}
        }.parse(ByteArrayInputStream(bytes)).documentElement
    }
    private fun limited(input:InputStream,max:Int):ByteArray{
        val out=java.io.ByteArrayOutputStream()
        val b=ByteArray(8192)
        while(true){val n=input.read(b);if(n<0)break;require(out.size()+n<=max){"Файл слишком большой"};out.write(b,0,n)}
        return out.toByteArray()
    }
    fun fetch(url:String,title:String,composer:String):RepertoireScore{
        val u=URL(url)
        require(u.protocol=="https"&&u.host=="raw.githubusercontent.com"&&u.path.startsWith("/OpenScore/Lieder/")){"Неизвестный источник нот"}
        val connection=u.openConnection() as HttpURLConnection
        connection.instanceFollowRedirects=false
        connection.connectTimeout=15000;connection.readTimeout=20000
        val data=try{
            require(connection.responseCode==200){"Не удалось загрузить ноты: HTTP "+connection.responseCode}
            connection.inputStream.use{limited(it,8*1024*1024)}
        }finally{connection.disconnect()}
        return parse(data,title,composer,url)
    }
    private fun unpack(bytes:ByteArray):ByteArray{
        if(bytes.size<2||bytes[0]!=80.toByte()||bytes[1]!=75.toByte())return bytes
        val files=linkedMapOf<String,ByteArray>()
        var total=0
        var entries=0
        ZipInputStream(ByteArrayInputStream(bytes)).use{zip->
            while(true){
                val e=zip.nextEntry?:break
                require(++entries<=100){"Слишком много файлов в MXL"}
                if(!e.isDirectory){
                    val data=limited(zip,12*1024*1024-total)
                    total+=data.size
                    if(e.name.endsWith(".xml",true)||e.name.endsWith(".musicxml",true))files[e.name]=data
                }
                zip.closeEntry()
            }
        }
        val manifest=files["META-INF/container.xml"]?:error("Нет описания MXL")
        val root=document(manifest).getElementsByTagName("rootfile").item(0) as? Element?:error("Нет партитуры в MXL")
        return files[root.getAttribute("full-path")]?:error("Партитура не найдена")
    }
    private data class Raw(val pitch:Int,val start:Double,var end:Double,val staff:Int,val step:Int,val octave:Int,
        val alter:Int,val type:String,val dots:Int)
    fun parse(bytes:ByteArray,title:String,composer:String,source:String):RepertoireScore{
        val doc=document(unpack(bytes))
        require(doc.tagName=="score-partwise"){"Нужен MusicXML score-partwise"}
        val list=doc.child("part-list")?.children("score-part").orEmpty()
        val ids=list.filter{it.txt("part-name").lowercase().let{n->"piano" in n||"pianoforte" in n||"klavier" in n||"фортепиано" in n}}
            .map{it.getAttribute("id")}
        require(ids.size==1){"Нужна одна однозначно обозначенная партия фортепиано"}
        val part=doc.children("part").single{it.getAttribute("id")==ids.first()}
        require(part.getElementsByTagName("repeat").length==0&&part.getElementsByTagName("ending").length==0){"Повторы и вольты ещё не поддерживаются"}
        require(part.getElementsByTagName("grace").length==0&&part.getElementsByTagName("transpose").length==0){"Форшлаги и транспонирующие партии ещё не поддерживаются"}
        require(part.getElementsByTagName("ornaments").length==0){"Орнаментика пока не разворачивается"}
        val raw=mutableListOf<Raw>()
        val ties=mutableMapOf<String,Raw>()
        val tempos=sortedMapOf(0.0 to 90.0)
        var measureStart=0.0
        var divisions=1.0
        for(measure in part.children("measure")){
            var cursor=measureStart;var lastStart=cursor;var maxEnd=cursor
            for(e in measure.children()){
                when(e.tagName){
                    "attributes"->{
                        e.txt("divisions").toDoubleOrNull()?.let{require(it>0);divisions=it}
                        require(e.txt("staves").toIntOrNull()?.let{it<=2}?:true)
                        for(clef in e.children("clef"))require(clef.txt("sign") in listOf("G","F")){"Поддерживаются скрипичный и басовый ключи"}
                    }
                    "backup","forward"->{
                        val d=e.txt("duration").toDouble()/divisions
                        cursor+=if(e.tagName=="backup")-d else d
                        require(cursor>=measureStart-0.00001)
                        maxEnd=maxOf(maxEnd,cursor)
                    }
                    "direction","sound"->{
                        val sound=if(e.tagName=="sound")e else e.child("sound")
                        if(sound!=null){
                            require(listOf("dacapo","dalsegno","tocoda","fine","segno","coda").none{sound.hasAttribute(it)}){"Переходы по партитуре пока не поддерживаются"}
                            sound.getAttribute("tempo").toDoubleOrNull()?.let{bpm->
                                require(bpm in 10.0..400.0)
                                val off=e.txt("offset").toDoubleOrNull()?.div(divisions)?:0.0
                                tempos[(cursor+off).coerceAtLeast(0.0)]=bpm
                            }
                        }
                    }
                    "note"->{
                        val duration=e.txt("duration").toDoubleOrNull()?.div(divisions)?:error("Нет длительности ноты")
                        require(duration>0)
                        val chord=e.child("chord")!=null
                        val onset=if(chord)lastStart else cursor
                        if(!chord){lastStart=onset;cursor+=duration}
                        maxEnd=maxOf(maxEnd,cursor,onset+duration)
                        if(e.child("rest")!=null)continue
                        val pitch=e.child("pitch")?:error("Неподдерживаемая высота")
                        val step="CDEFGAB".indexOf(pitch.txt("step"))
                        require(step in 0..6)
                        val octave=pitch.txt("octave").toInt()
                        val alteration=pitch.txt("alter").ifEmpty{"0"}.toDouble()
                        require(alteration in -2.0..2.0&&alteration==alteration.toInt().toDouble()){"Микротональные ноты не поддерживаются"}
                        val alter=alteration.toInt()
                        val midi=(octave+1)*12+listOf(0,2,4,5,7,9,11)[step]+alter
                        val staff=e.txt("staff").toIntOrNull()?:1
                        val voice=e.txt("voice")
                        val k="$staff:$voice:$midi"
                        val types=e.children("tie").map{it.getAttribute("type")}
                        val note=Raw(midi,onset,onset+duration,staff,step,octave,alter,e.txt("type"),e.children("dot").size)
                        if("stop" in types){
                            val prev=ties[k]?:error("Разорванная лига")
                            require(kotlin.math.abs(prev.end-onset)<0.0001)
                            prev.end=note.end
                            if("start" !in types)ties.remove(k)
                        }else{
                            raw.add(note)
                            if("start" in types){require(k !in ties);ties[k]=note}
                        }
                    }
                }
            }
            measureStart=maxEnd
        }
        require(ties.isEmpty()){"Незавершённая лига"}
        require(raw.isNotEmpty()){"В партии нет нот"}
        val tempoList=tempos.entries.toList()
        fun millis(q:Double):Long{
            var total=0.0
            for(i in tempoList.indices){
                val t=tempoList[i];if(q<=t.key)break
                val end=minOf(q,tempoList.getOrNull(i+1)?.key?:q)
                total+=(end-t.key)*60000/t.value
            }
            return total.roundToLong()
        }
        val notes=raw.map{n->
            val start=millis(n.start)
            RepertoireNote(n.pitch,start,maxOf(start+1,millis(n.end)),n.staff,n.step,n.octave,n.alter,n.type,n.dots)
        }
        return RepertoireScore(title,composer,notes,source)
    }
}
