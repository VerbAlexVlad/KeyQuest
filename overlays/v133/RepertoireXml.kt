package ru.keyquest.core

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

object RepertoireXml{
    private fun Element.children(name:String?=null)= (0 until childNodes.length).mapNotNull{childNodes.item(it) as? Element}
        .filter{name==null||it.tagName==name}
    private fun Element.child(name:String)=children(name).firstOrNull()
    private fun Element.txt(name:String)=child(name)?.textContent?.trim().orEmpty()
    private fun document(bytes:ByteArray):Element{
        val f=DocumentBuilderFactory.newInstance()
        val xml=String(bytes,Charsets.UTF_8)
        require(!xml.contains("<!ENTITY",ignoreCase=true)){"Объявления сущностей запрещены"}
        val clean=Regex("(?is)<!DOCTYPE[^>]*>").replace(xml){m->
            require(!m.value.contains("[")){"Внутренний DTD запрещён"};""
        }
        require(!clean.contains("<!DOCTYPE",ignoreCase=true))
        f.isExpandEntityReferences=false
        return f.newDocumentBuilder().apply{
            setEntityResolver{_,_->org.xml.sax.InputSource(java.io.StringReader(""))}
        }.parse(ByteArrayInputStream(clean.toByteArray(Charsets.UTF_8))).documentElement
    }
    private fun limited(input:InputStream,max:Int):ByteArray{
        val out=java.io.ByteArrayOutputStream()
        val b=ByteArray(8192)
        while(true){val n=input.read(b);if(n<0)break;require(out.size()+n<=max){"Файл слишком большой"};out.write(b,0,n)}
        return out.toByteArray()
    }
    private fun download(url:String):ByteArray{
        val u=URL(url)
        require(u.protocol=="https"&&u.host=="raw.githubusercontent.com"&&u.path.startsWith("/OpenScore/Lieder/")){"Неизвестный источник нот"}
        val connection=u.openConnection() as HttpURLConnection
        connection.instanceFollowRedirects=false
        connection.connectTimeout=15000;connection.readTimeout=20000
        val data=try{
            require(connection.responseCode==200){"Не удалось загрузить ноты: HTTP "+connection.responseCode}
            connection.inputStream.use{limited(it,8*1024*1024)}
        }finally{connection.disconnect()}
        return data
    }
    fun fetch(url:String,title:String,composer:String):RepertoireScore =
        parse(download(url),title,composer,url)

    data class PartChoice(val id:String,val name:String,val score:RepertoireScore?,val reason:String?=null)
    data class Choices(val preferred:PartChoice?,val parts:List<PartChoice>){
        val available:List<PartChoice> get()=parts.filter{it.score!=null}
    }
    fun fetchChoices(url:String,title:String,composer:String):Choices =
        choices(download(url),title,composer,url)
    fun choices(bytes:ByteArray,title:String,composer:String,source:String):Choices{
        val doc=document(unpack(bytes))
        require(doc.tagName=="score-partwise"){"Нужен MusicXML score-partwise"}
        val parts=doc.children("part")
        require(parts.size in 1..24){"Поддерживаются партитуры с 1–24 партиями"}
        require(parts.map{it.getAttribute("id")}.distinct().size==parts.size){"Повторяющиеся идентификаторы партий"}
        val definitions=doc.child("part-list")?.children("score-part").orEmpty().associateBy{it.getAttribute("id")}
        val default=runCatching{parseDocument(doc,title,composer,source,null)}.getOrNull()
        val entries=parts.mapIndexed{i,p->
            val id=p.getAttribute("id")
            val name=definitions[id]?.txt("part-name").orEmpty().ifBlank{"Партия "+(i+1)}
            val result=if(default!=null&&default.partId==id)kotlin.Result.success(default) else
                runCatching{parseDocument(doc,title,composer,source,id)}
            PartChoice(id,name,result.getOrNull(),result.exceptionOrNull()?.message)
        }
        return Choices(entries.firstOrNull{it.id==default?.partId},entries)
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
    private data class Raw(val pitch:Int,var start:Double,var end:Double,val staff:Int,val step:Int,val octave:Int,
        val alter:Int,val type:String,val dots:Int,val voice:String,val ties:List<String>,val grace:Element?=null,val graceChord:Boolean=false,val ornament:Element?=null,val fifths:Int=0)
    private fun selectPart(doc:Element,warnings:MutableSet<String>):Element{
        val parts=doc.children("part")
        require(parts.isNotEmpty()){"В партитуре нет партий"}
        val definitions=doc.child("part-list")?.children("score-part").orEmpty().associateBy{it.getAttribute("id")}
        fun score(part:Element):Int{
            val d=definitions[part.getAttribute("id")]
            val names=listOfNotNull(d?.txt("part-name"),d?.txt("part-abbreviation"))+
                d?.children("score-instrument").orEmpty().flatMap{listOf(it.txt("instrument-name"),it.txt("instrument-abbreviation"))}
            val name=names.joinToString(" ").lowercase()
            val keyboard=listOf("piano","klavier","clavier","fortepiano","harpsichord","cembalo","clavecin","фортепиано","клавесин","keyboard","pianoforte").any{it in name}
            val short=names.any{it.trim().lowercase() in listOf("pno.","pno","pf","pf.","pian.","p.f.")}
            val program=d?.children("midi-instrument").orEmpty().any{it.txt("midi-program").toIntOrNull() in 1..8}
            val staffCount=(0 until part.getElementsByTagName("staves").length).mapNotNull{part.getElementsByTagName("staves").item(it).textContent.trim().toIntOrNull()}.maxOrNull()?:1
            val clefs=part.getElementsByTagName("clef")
            val signs=(0 until clefs.length).mapNotNull{(clefs.item(it) as? Element)?.txt("sign")}.toSet()
            val vocal=listOf("voice","vocal","soprano","alto","tenor","baritone","chant","gesang","singstimme").any{it in name}
            return when{
                keyboard||short->100
                program&&!vocal->85
                staffCount==2&&"G" in signs&&"F" in signs&&!vocal->70
                ("accompaniment" in name||"continuo" in name)&&!vocal->60
                else->0
            }
        }
        val scored=parts.map{it to score(it)}
        val best=scored.maxOf{it.second}
        val candidates=scored.filter{it.second==best}
        if(best==0&&parts.size==1){
            val only=parts.single()
            require(only.getElementsByTagName("pitch").length>0&&only.getElementsByTagName("unpitched").length==0){"Одиночная партия не содержит определённых высот"}
            warnings.add("В файле одна партия без подтверждённого клавишного инструмента. Она предложена как учебное переложение для клавиатуры.")
            return only
        }
        require(best>0&&candidates.size==1){"Не удалось однозначно определить клавишную партию. Найдено партий: "+parts.size}
        return candidates.single().first
    }
    private fun expandOrnament(n:Raw,warnings:MutableSet<String>):List<Raw>{
        val ornament=n.ornament?:return listOf(n)
        val symbols=ornament.children().filter{it.tagName!="accidental-mark"}
        if(symbols.isEmpty())return listOf(n)
        if(symbols.size>1){
            val supported=setOf("trill-mark","mordent","inverted-mordent","turn","inverted-turn")
            require(symbols.size<=3&&symbols.all{it.tagName in supported}&&
                ornament.children("accidental-mark").isEmpty()){"Комбинированные музыкальные украшения пока не поддерживаются"}
            val length=n.end-n.start
            require(length>=symbols.size*.25){"Слишком короткая нота для сочетания украшений"}
            val duration=length/symbols.size
            val result=symbols.flatMapIndexed{i,symbol->
                val single=ornament.cloneNode(false) as Element
                single.appendChild(symbol.cloneNode(true))
                expandOrnament(n.copy(start=n.start+i*duration,
                    end=if(i==symbols.lastIndex)n.end else n.start+(i+1)*duration,
                    ornament=single),warnings)
            }
            warnings.add("Сочетание украшений разучивается последовательно: длительность исходной ноты разделена поровну между знаками. Это учебная интерпретация, не авторская расшифровка.")
            return result
        }
        val mark=symbols.single()
        val kind=mark.tagName
        if(kind=="tremolo"){
            require(mark.getAttribute("type").ifEmpty{"single"}=="single"){"Двухнотное или свободное тремоло пока не поддерживается"}
            require(ornament.children("accidental-mark").isEmpty()){"Неоднозначная альтерация тремоло"}
            val marks=mark.textContent.trim().toIntOrNull()?:error("Некорректное тремоло")
            require(marks in 1..5){"Неподдерживаемое число штрихов тремоло"}
            val flags=when(n.type){
                "whole","half","quarter"->0
                "eighth"->1;"16th"->2;"32nd"->3;"64th"->4
                else->error("Неизвестный тип ноты тремоло")
            }
            val subdivision=marks+flags
            require(subdivision in 1..5){"Слишком мелкое деление тремоло для учебного режима"}
            val unit=1.0/(1 shl subdivision)
            val length=n.end-n.start
            val count=(length/unit).roundToLong().toInt()
            require(count in 1..128&&kotlin.math.abs(length-count*unit)<0.00001){"Нерегулярная длительность тремоло"}
            warnings.add("Однонотное тремоло развёрнуто в повторные нажатия; длительности рассчитаны по штрихам.")
            return List(count){i->n.copy(start=n.start+i*unit,end=if(i==count-1)n.end else n.start+(i+1)*unit,
                type=when(subdivision){1->"eighth";2->"16th";3->"32nd";4->"64th";else->"128th"},dots=0,ornament=null)}
        }
        require(kind in listOf("trill-mark","mordent","inverted-mordent","turn","inverted-turn")){"Неподдерживаемое музыкальное украшение: "+kind}
        require(mark.getAttribute("long")!="yes"&&mark.getAttribute("slash")!="yes"&&mark.getAttribute("delayed")!="yes"){"Особый вариант музыкального украшения: "+kind}
        require(listOf("start-note","trill-step","two-note-turn","accelerate","beats","second-beat","last-beat").none{mark.hasAttribute(it)}){"Особые параметры украшения пока не поддерживаются: "+kind}
        val diatonic=listOf(0,2,4,5,7,9,11)
        val transposition=n.pitch-((n.octave+1)*12+diatonic[n.step]+n.alter)
        fun neighbor(direction:Int):Raw{
            val index=n.step+direction
            val step=(index+7)%7
            val octave=n.octave+when{index<0->-1;index>6->1;else->0}
            val accidental=ornament.children("accidental-mark").filter{
                it.getAttribute("placement")==if(direction>0)"above" else "below"
            }
            require(accidental.size<=1){"Неоднозначный знак альтерации украшения"}
            val keyAlter=when{
                n.fifths>0&&step in listOf(3,0,4,1,5,2,6).take(n.fifths)->1
                n.fifths<0&&step in listOf(6,2,5,1,4,0,3).take(-n.fifths)->-1
                else->0
            }
            val alter=if(accidental.isEmpty())keyAlter else when(accidental.single().textContent.trim()){
                "sharp"->1;"flat"->-1;"natural"->0;"double-sharp","sharp-sharp"->2;"flat-flat"->-2
                else->error("Неподдерживаемая альтерация украшения")
            }
            return n.copy(pitch=(octave+1)*12+diatonic[step]+alter+transposition,step=step,octave=octave,alter=alter,ornament=null)
        }
        require(ornament.children("accidental-mark").all{it.getAttribute("placement") in listOf("above","below")}){"Знак альтерации украшения без указания стороны"}
        val base=n.copy(ornament=null)
        val length=n.end-n.start
        require(length>0)
        val pattern=when(kind){
            "mordent"->listOf(base,neighbor(-1),base)
            "inverted-mordent"->listOf(base,neighbor(1),base)
            "turn"->listOf(neighbor(1),base,neighbor(-1),base)
            "inverted-turn"->listOf(neighbor(-1),base,neighbor(1),base)
            else->{
                val count=((length*8).toInt().coerceIn(2,32)/2)*2
                List(count){if(it%2==0)base else neighbor(1)}
            }
        }
        val slice=if(kind=="trill-mark")length/pattern.size else minOf(.125,length/(pattern.size+1))
        val values=pattern.mapIndexed{i,p->
            val start=n.start+i*slice
            val end=if(i==pattern.lastIndex)n.end else start+slice
            val duration=end-start
            p.copy(start=start,end=end,type=when{
                duration>=1.75->"half";duration>=.75->"quarter";duration>=.375->"eighth";duration>=.18->"16th";else->"32nd"
            },dots=0)
        }
        warnings.add("Украшения (трель, мордент, группетто) развёрнуты в учебную последовательность с условными длительностями и соседними нотами по тональности; авторская орнаментика может отличаться.")
        return values
    }
    /** Measured two-note tremolo: each written endpoint occupies half of
     * the notated duration. Keep the sum of the actual MusicXML durations. */
    private fun expandPairedTremolo(notes:List<Raw>,warnings:MutableSet<String>):List<Raw>{
        fun mark(n:Raw)=n.ornament?.children("tremolo")?.singleOrNull()
        fun kind(n:Raw)=mark(n)?.getAttribute("type")
        val out=mutableListOf<Raw>()
        for(group in notes.groupBy{it.staff to it.voice}.values){
            val ordered=group.sortedWith(compareBy<Raw>{it.start}.thenBy{it.pitch})
            var i=0
            while(i<ordered.size){
                val a=ordered[i++]
                when(kind(a)){
                    "stop"->error("Конец двухнотного тремоло без начала")
                    "start"->{
                        val b=ordered.getOrNull(i)?:error("Незавершённое двухнотное тремоло")
                        require(kind(b)=="stop"&&a.pitch!=b.pitch&&a.type==b.type&&a.dots==b.dots){"Неоднозначная пара двухнотного тремоло"}
                        require(a.ornament!!.children().size==1&&b.ornament!!.children().size==1){"Комбинированное двухнотное тремоло"}
                        require(kotlin.math.abs(a.end-b.start)<0.00001&&kotlin.math.abs((a.end-a.start)-(b.end-b.start))<0.00001){"Неравные или разорванные длительности двухнотного тремоло"}
                        require(ordered.none{it!==a&&it!==b&&it.start<b.end&&it.end>a.start}){"Аккордовое двухнотное тремоло пока не поддерживается"}
                        val strokes=mark(a)!!.textContent.trim().toIntOrNull()?:error("Некорректное двухнотное тремоло")
                        require(strokes in 1..5&&mark(b)!!.textContent.trim().toIntOrNull()==strokes){"Неодинаковые штрихи двухнотного тремоло"}
                        val nominal=when(a.type){
                            "whole"->4.0;"half"->2.0;"quarter"->1.0;"eighth"->.5;"16th"->.25;"32nd"->.125
                            else->error("Неподдерживаемая длительность двухнотного тремоло")
                        }
                        val dots=(0..a.dots.coerceIn(0,3)).sumOf{1.0/(1 shl it)}
                        require(a.dots in 0..3&&kotlin.math.abs((b.end-a.start)-nominal*dots)<0.00001){"Длительность пары тремоло не соответствует нотной записи"}
                        val flags=when(a.type){"eighth"->1;"16th"->2;"32nd"->3;else->0}
                        val subdivision=strokes+flags
                        require(subdivision in 1..5){"Слишком мелкое двухнотное тремоло"}
                        val unit=1.0/(1 shl subdivision)
                        val length=b.end-a.start
                        val count=(length/unit).roundToLong().toInt()
                        require(count in 2..128&&count%2==0&&kotlin.math.abs(length-count*unit)<0.00001){"Нерегулярное двухнотное тремоло"}
                        for(j in 0 until count){
                            val n=if(j%2==0)a else b
                            out.add(n.copy(start=a.start+j*unit,end=if(j==count-1)b.end else a.start+(j+1)*unit,
                                type=when(subdivision){1->"eighth";2->"16th";3->"32nd";4->"64th";else->"128th"},dots=0,ornament=null))
                        }
                        warnings.add("Двухнотное тремоло развёрнуто в чередующиеся нажатия с сохранением общего времени пары.")
                        i++
                    }
                    else->out.add(a)
                }
            }
        }
        return out
    }
    private fun fitKeyboard(notes:List<RepertoireNote>,warnings:MutableSet<String>):List<RepertoireNote>{
        if(notes.all{it.pitch in 28..103})return notes
        val shift=listOf(-12,12,-24,24,-36,36).firstOrNull{s->notes.all{it.pitch+s in 28..103}}
        if(shift!=null){
            warnings.add("Всё произведение перенесено на "+(shift/12)+" октав(у/ы), чтобы поместиться на WK-240; интервалы и ритм сохранены.")
            return notes.map{it.copy(pitch=it.pitch+shift,octave=it.octave+shift/12)}
        }
        val byStaff=notes.groupBy{it.staff}
        require(byStaff.keys==setOf(1,2)){"Диапазон произведения не помещается на 76 клавиш даже после переноса целиком на октаву"}
        fun shifts(staff:Int)=(-8..8).map{it*12}.filter{s->byStaff.getValue(staff).all{it.pitch+s in 28..103}}
        val pairs=shifts(1).flatMap{a->shifts(2).map{b->a to b}}
            .sortedWith(compareBy<Pair<Int,Int>>{kotlin.math.abs(it.first-it.second)}.thenBy{kotlin.math.abs(it.first)+kotlin.math.abs(it.second)})
        for((a,b) in pairs){
            val mapped=notes.map{n->
                val s=if(n.staff==1)a else b
                n.copy(pitch=n.pitch+s,octave=n.octave+s/12)
            }
            // Never merge or shorten independent notes as a side effect of range fitting.
            if(mapped.groupBy{it.pitch}.values.any{g->g.sortedBy{it.start}.zipWithNext().any{(p,q)->p.end>q.start}})continue
            warnings.add("Учебное переложение для 76 клавиш: верхний нотный стан перенесён на "+(a/12)+", нижний на "+(b/12)+" октав. Ритм и интервалы внутри каждого стана сохранены, расстояния между станами изменены.")
            return mapped
        }
        error("Диапазон произведения не помещается на 76 клавиш без наложения независимых нот")
    }
    private data class Visit(val index:Int,val replayStart:Boolean=false)
    private data class Ending(val number:Int,val first:Int,val last:Int)
    /** Accept only clearly paired first/second endings on left/right barlines. */
    private fun endings(measures:List<Element>):Map<Int,Pair<Ending,Ending>>{
        val all=mutableListOf<Ending>()
        var open:Pair<Int,Int>?=null
        for((i,m) in measures.withIndex())for(bar in m.children("barline"))for(e in bar.children("ending")){
            val number=e.getAttribute("number").toIntOrNull()
            require(number in 1..2){"Сложная нумерация вольт"}
            when(e.getAttribute("type")){
                "start"->{
                    require(open==null&&bar.getAttribute("location")=="left"){"Неоднозначное начало вольты"}
                    open=number!! to i
                }
                "stop","discontinue"->{
                    val previous=open?:error("Конец вольты без начала")
                    require(previous.first==number&&bar.getAttribute("location") in listOf("","right")){"Неоднозначный конец вольты"}
                    all.add(Ending(previous.first,previous.second,i));open=null
                }
                else->error("Неизвестный тип вольты")
            }
        }
        require(open==null&&all.size%2==0){"Незавершённые вольты"}
        val result=linkedMapOf<Int,Pair<Ending,Ending>>()
        for(pair in all.chunked(2)){
            val a=pair[0];val b=pair[1]
            require(a.number==1&&b.number==2&&a.last+1==b.first){"Поддерживаются только последовательные первая и вторая вольты"}
            fun repeats(i:Int)=measures[i].children("barline").flatMap{it.children("repeat")}
            require(repeats(a.last).any{it.getAttribute("direction")=="backward"}){"Первая вольта без обратного повтора"}
            require((a.first until a.last).none{repeats(it).isNotEmpty()}&&
                (b.first..b.last).none{repeats(it).isNotEmpty()}){"Повторы внутри вольт пока не поддерживаются"}
            result[a.last]=a to b
        }
        return result
    }
    /** Ordinary repeats and strictly paired two-pass alternative endings. */
    private fun order(measures:List<Element>):List<Visit>{
        val visits=mutableListOf<Visit>()
        val alternate=endings(measures)
        var start=0
        var explicit=false
        for((i,measure) in measures.withIndex()){
            val repeats=measure.children("barline").flatMap{bar->bar.children("repeat").map{bar to it}}
            val forward=repeats.filter{it.second.getAttribute("direction")=="forward"}
            val backward=repeats.filter{it.second.getAttribute("direction")=="backward"}
            require(forward.size<=1&&backward.size<=1&&forward.size+backward.size==repeats.size){"Сложная структура повторов"}
            if(forward.isNotEmpty()){
                require(!explicit&&forward.single().first.getAttribute("location") in listOf("","left")){"Вложенные или нестандартные повторы пока не поддерживаются"}
                start=i;explicit=true
            }
            visits.add(Visit(i))
            if(backward.isNotEmpty()){
                val (bar,repeat)=backward.single()
                require(bar.getAttribute("location") in listOf("","right"))
                val times=repeat.getAttribute("times").ifEmpty{"2"}.toIntOrNull()?:error("Некорректное число повторов")
                require(times in 1..8&&start<=i){"Неподдерживаемое число повторов"}
                val ending=alternate[i]?.first
                if(ending!=null)require(times==2&&ending.first>start){"Неподдерживаемая структура повторов с вольтами"}
                val last=ending?.let{it.first-1}?:i
                for(pass in 1 until times)for(j in start..last)visits.add(Visit(j,j==start))
                start=alternate[i]?.second?.let{it.last+1}?:i+1;explicit=false
            }
            require(visits.size<=20000){"Слишком длинная развёрнутая партитура"}
        }
        require(!explicit){"Незакрытый знак повтора"}
        return visits
    }
    fun parse(bytes:ByteArray,title:String,composer:String,source:String,partId:String?=null):RepertoireScore =
        parseDocument(document(unpack(bytes)),title,composer,source,partId)
    private fun parseDocument(doc:Element,title:String,composer:String,source:String,partId:String?):RepertoireScore{
        require(doc.tagName=="score-partwise"){"Нужен MusicXML score-partwise"}
        val warnings=linkedSetOf<String>()
        val part=if(partId==null)selectPart(doc,warnings) else{
            val chosen=doc.children("part").singleOrNull{it.getAttribute("id")==partId}
                ?:error("Выбранная партия не найдена")
            require(chosen.getElementsByTagName("pitch").length>0&&chosen.getElementsByTagName("unpitched").length==0){"Партия не предназначена для клавишного исполнения"}
            warnings.add("Выбрана отдельная партия, остальные инструменты и голоса не воспроизводятся. Исполнение на клавиатуре является учебным переложением.")
            chosen
        }
        val selectedId=part.getAttribute("id")
        val partName=doc.child("part-list")?.children("score-part")?.firstOrNull{it.getAttribute("id")==selectedId}
            ?.txt("part-name").orEmpty().ifBlank{"Партия "+selectedId}



        data class GlyphDraft(val at:Double,val end:Double,val staff:Int,val voice:String,val step:Int,
            val octave:Int,val alter:Int,val type:String,val dots:Int,val rest:Boolean,
            val accidental:String,val tieStart:Boolean,val tieStop:Boolean,val beams:Map<Int,String>)
        data class BarDraft(val at:Double,val end:Double,val number:String,val meter:String?,
            val keys:Map<Int,Int>,val clefs:Map<Int,WrittenClef>)
        val glyphs=mutableListOf<GlyphDraft>()
        val bars=mutableListOf<BarDraft>()
        var writtenSafe=true
        var meter:String?=null
        val clefs=mutableMapOf(1 to WrittenClef("G",2),2 to WrittenClef("F",4))
        val raw=mutableListOf<Raw>()
        val graceNotes=mutableListOf<Raw>()
        val transpositions=mutableMapOf<Int,Int>()
        var defaultTranspose=0
        val tempos=sortedMapOf(0.0 to 90.0)
        var measureStart=0.0
        var divisions=1.0
        val keys=mutableMapOf<Int,Int>()
        var defaultKey=0
        val measures=part.children("measure")
        data class State(val divisions:Double,val transpose:Int,val staff:Map<Int,Int>,val tempo:Double,val key:Int,val keys:Map<Int,Int>,val meter:String?,val clefs:Map<Int,WrittenClef>)
        val states=mutableMapOf<Int,State>()
        for(visit in order(measures)){
            val measure=measures[visit.index]
            if(visit.replayStart){
                val state=states.getValue(visit.index)
                divisions=state.divisions;defaultTranspose=state.transpose
                transpositions.clear();transpositions.putAll(state.staff)
                defaultKey=state.key;keys.clear();keys.putAll(state.keys)
                meter=state.meter;clefs.clear();clefs.putAll(state.clefs)
                tempos[measureStart]=state.tempo
            }else if(visit.index !in states){
                states[visit.index]=State(divisions,defaultTranspose,transpositions.toMap(),
                    tempos.entries.lastOrNull{it.key<=measureStart}?.value?:90.0,defaultKey,keys.toMap(),meter,clefs.toMap())
            }
            var cursor=measureStart;var lastStart=cursor;var maxEnd=cursor
            var barMeter=meter
            var barKeys=(1..2).associateWith{keys[it]?:defaultKey}
            var barClefs=clefs.toMap()
            val accidentals=mutableMapOf<Triple<Int,Int,Int>,Int>()
            fun keyAlter(step:Int,fifths:Int):Int=when{
                fifths>0&&step in listOf(3,0,4,1,5,2,6).take(fifths)->1
                fifths<0&&step in listOf(6,2,5,1,4,0,3).take(-fifths)->-1
                else->0
            }
            for(e in measure.children()){
                when(e.tagName){
                    "attributes"->{
                        e.txt("divisions").toDoubleOrNull()?.let{require(it>0);divisions=it}
                        require(e.txt("staves").toIntOrNull()?.let{it<=2}?:true)
                        for(k in e.children("key")){
                            val fifths=k.txt("fifths").toIntOrNull()
                            require(fifths!=null&&fifths in -7..7){"Нестандартные ключевые знаки пока не поддерживаются"}
                            val staff=k.getAttribute("number").toIntOrNull()
                            if(staff==null){defaultKey=fifths;keys.clear()}else keys[staff]=fifths
                        }
                        for(t in e.children("transpose")){
                            require(t.child("double")==null){"Удвоенное транспонирование пока не поддерживается"}
                            val chromatic=t.txt("chromatic").toIntOrNull()?:error("Некорректное транспонирование")
                            val shift=chromatic+12*(t.txt("octave-change").toIntOrNull()?:0)
                            val staff=t.getAttribute("number").toIntOrNull()
                            if(staff==null){defaultTranspose=shift;transpositions.clear()}else transpositions[staff]=shift
                            if(shift!=0)warnings.add("Звучащие высоты учитывают транспонирование; нотная запись пока показывает исходные позиции.")
                        }
                        for(t in e.children("time")){
                            val beats=t.children("beats").map{it.textContent.trim()}
                            val beatTypes=t.children("beat-type").map{it.textContent.trim()}
                            if(beats.size==1&&beatTypes.size==1&&beats.single().matches(Regex("[0-9+]+"))&&beatTypes.single().matches(Regex("[0-9]+"))&&t.getAttribute("number").isEmpty())
                                meter=beats.single()+"/"+beatTypes.single()
                            else{meter=null;writtenSafe=false}
                        }
                        for(clef in e.children("clef")){
                            val sign=clef.txt("sign")
                            require(sign in listOf("G","F")){"Поддерживаются скрипичный и басовый ключи"}
                            val staff=clef.getAttribute("number").toIntOrNull()?:1
                            val line=clef.txt("line").toIntOrNull()?:if(sign=="G")2 else 4
                            val octave=clef.txt("clef-octave-change").toIntOrNull()?:0
                            if(staff in 1..2&&line in 1..5&&octave in -2..2)clefs[staff]=WrittenClef(sign,line,octave)
                            else writtenSafe=false
                        }
                        if(kotlin.math.abs(cursor-measureStart)<0.00001){
                            barMeter=meter;barKeys=(1..2).associateWith{keys[it]?:defaultKey};barClefs=clefs.toMap()
                        }else if(e.children().any{it.tagName in listOf("key","time","clef")})writtenSafe=false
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
                        val grace=e.child("grace")
                        val duration=if(grace!=null)0.0 else e.txt("duration").toDoubleOrNull()?.div(divisions)?:error("Нет длительности ноты")
                        require(grace!=null||duration>0)
                        val chord=e.child("chord")!=null
                        val onset=if(grace!=null)cursor else if(chord)lastStart else cursor
                        if(grace==null&&!chord){lastStart=onset;cursor+=duration}
                        maxEnd=maxOf(maxEnd,cursor,onset+duration)
                        if(e.child("rest")!=null){
                            val staff=e.txt("staff").toIntOrNull()?:1
                            if(grace==null&&staff in 1..2)
                                glyphs.add(GlyphDraft(onset,onset+duration,staff,e.txt("voice"),0,4,0,
                                    e.txt("type").ifBlank{if(e.child("rest")?.getAttribute("measure")=="yes")"whole" else ""},e.children("dot").size,true,"",false,false,emptyMap()))
                            continue
                        }
                        val pitch=e.child("pitch")?:error("Неподдерживаемая высота")
                        val step="CDEFGAB".indexOf(pitch.txt("step"))
                        require(step in 0..6)
                        val octave=pitch.txt("octave").toInt()
                        val alteration=pitch.txt("alter").ifEmpty{"0"}.toDouble()
                        require(alteration in -2.0..2.0&&alteration==alteration.toInt().toDouble()){"Микротональные ноты не поддерживаются"}
                        val alter=alteration.toInt()
                        val staff=e.txt("staff").toIntOrNull()?:1
                        val midi=(octave+1)*12+listOf(0,2,4,5,7,9,11)[step]+alter+(transpositions[staff]?:defaultTranspose)
                        val voice=e.txt("voice")
                        if(e.child("cue")!=null)continue
                        val types=e.children("tie").map{it.getAttribute("type")}
                        val ornaments=e.children("notations").flatMap{it.children("ornaments")}
                        require(ornaments.size<=1){"Несколько групп украшений на одной ноте"}
                        val ornament=ornaments.firstOrNull()
                        if(ornament!=null&&"stop" in types)
                            error("Украшение на продолжении соединительной лиги пока не поддерживается")
                        if(ornament!=null&&(grace!=null||types.isNotEmpty())){
                            val signs=ornament.children().filter{it.tagName!="accidental-mark"}
                            require(signs.isNotEmpty()&&signs.all{it.tagName in listOf("trill-mark","mordent","inverted-mordent","turn","inverted-turn")}){"Особое украшение на связанной ноте или форшлаге пока не поддерживается"}
                            warnings.add(if(grace!=null)
                                "Украшение форшлага разучивается внутри выделенного ему времени."
                                else "Украшение в начале соединительной лиги развёрнуто на общей длительности связанной ноты.")
                        }
                        if(grace!=null||ornament!=null)writtenSafe=false
                        if(grace==null&&staff in 1..2){
                            val key=Triple(staff,step,octave)
                            val previous=accidentals[key]?:keyAlter(step,keys[staff]?:defaultKey)
                            val explicit=e.txt("accidental")
                            val accidental=explicit.ifBlank{
                                if(previous==alter)"" else when(alter){-2->"flat-flat";-1->"flat";0->"natural";1->"sharp";2->"double-sharp";else->""}
                            }
                            accidentals[key]=alter
                            val beams=e.children("beam").mapNotNull{b->
                                val number=b.getAttribute("number").toIntOrNull()?:1
                                if(number in 1..5)number to b.textContent.trim() else null
                            }.toMap()
                            glyphs.add(GlyphDraft(onset,onset+duration,staff,voice,step,octave,alter,e.txt("type"),e.children("dot").size,false,
                                accidental,"start" in types,"stop" in types,beams))
                        }
                        val note=Raw(midi,onset,onset+duration,staff,step,octave,alter,e.txt("type"),e.children("dot").size,voice,types,grace,chord,ornament,keys[staff]?:defaultKey)
                        if(grace!=null){

                            require(!grace.hasAttribute("make-time")&&!grace.hasAttribute("steal-time-previous")){"Форшлаг с отдельным временем или за счёт предыдущей ноты пока не поддерживается"}
                            graceNotes.add(note)
                        }else raw.add(note)
                    }
                }
            }
            if(maxEnd>measureStart)bars.add(BarDraft(measureStart,maxEnd,measure.getAttribute("number").ifBlank{(visit.index+1).toString()},barMeter,barKeys,barClefs))
            measureStart=maxEnd
        }
        require(raw.isNotEmpty()){"В партии нет нот"}
        // Grace notes borrow time from the following principal note. An
        // unspecified duration is a disclosed practice interpretation.
        val scheduledGrace=mutableListOf<Raw>()
        for((_,group) in graceNotes.groupBy{Triple(it.start,it.staff,it.voice)}){
            val first=group.first()
            val principal=raw.filter{it.staff==first.staff&&it.voice==first.voice&&kotlin.math.abs(it.start-first.start)<0.0001}
            require(principal.isNotEmpty()){"Не найдена основная нота форшлага"}
            val duration=principal.minOf{it.end-it.start}
            // A grace chord is one onset, not a series of independent attacks.
            val clusters=mutableListOf<MutableList<Raw>>()
            for(n in group){
                if(n.graceChord){
                    require(clusters.isNotEmpty()){"Форшлаг-аккорд без начальной ноты"}
                    clusters.last().add(n)
                }else clusters.add(mutableListOf(n))
            }
            val explicit=clusters.map{cluster->
                val values=cluster.mapNotNull{it.grace!!.getAttribute("steal-time-following").toDoubleOrNull()}.distinct()
                require(values.size<=1){"Разные длительности внутри форшлага-аккорда"}
                values.firstOrNull()
            }
            require(explicit.all{it==null||it>0&&it<100})
            val fractions=if(explicit.all{it!=null})explicit.map{it!!/100.0} else{
                warnings.add("Для форшлагов без заданной длительности используется учебная интерпретация: до четверти времени основной ноты.")
                val assigned=explicit.filterNotNull().sum()/100.0
                val missing=explicit.count{it==null}
                val budget=minOf(.25,(1.0-assigned)/2)
                explicit.map{it?.div(100.0)?:minOf(budget/missing,.125/duration)}
            }
            require(fractions.all{it>0}&&fractions.sum()<1.0){"Форшлаги занимают всё время основной ноты"}
            var position=first.start
            for((i,cluster) in clusters.withIndex()){
                val end=position+duration*fractions[i]
                for(n in cluster){n.start=position;n.end=end;scheduledGrace.add(n)}
                position=end
            }
            for(n in principal)n.start=position
        }
        // Resolve ties after grace scheduling, so a tied grace and its
        // principal note meet at the actual performed boundary.
        val sustained=mutableListOf<Raw>()
        val pending=mutableListOf<Raw>()
        for(n in (raw+scheduledGrace).sortedWith(compareBy<Raw>{it.start}.thenBy{it.pitch})){
            if("stop" in n.ties){
                val matches=pending.filter{it.pitch==n.pitch&&kotlin.math.abs(it.end-n.start)<0.0001}
                val ranked=matches.groupBy{(if(it.voice==n.voice)2 else 0)+(if(it.staff==n.staff)1 else 0)}
                val best=ranked[ranked.keys.maxOrNull()].orEmpty()
                if(best.size==1){
                    val prev=best.single()
                    prev.end=n.end
                    if("start" !in n.ties)pending.remove(prev)
                    continue
                }
                // Do not invent a continuation across a gap or choose an
                // ambiguous voice. Keep the written attack and duration.
                warnings.add("Некоторые соединительные лиги неоднозначны или не имеют пары. В учебной версии такие ноты играются отдельно, с записанной длительностью.")
            }
            sustained.add(n)
            if("start" in n.ties)pending.add(n)
        }
        if(pending.isNotEmpty()){
            warnings.add("Некоторые соединительные лиги не завершены. Сохранены записанные длительности без продления звука за пределы найденных нот.")
        }
        // These are explicitly disclosed practice interpretations, not a
        // claim of historically exact ornament realization.
        val decorated=expandPairedTremolo(sustained,warnings).flatMap{n->expandOrnament(n,warnings)}
        // Identical simultaneous unisons correspond to one physical key.
        val physical=mutableListOf<Raw>()
        for(group in decorated.groupBy{it.pitch}.values){
            var prev:Raw?=null
            for(n in group.sortedBy{it.start}){
                val p=prev
                if(p!=null&&kotlin.math.abs(p.start-n.start)<0.0001){
                    p.end=maxOf(p.end,n.end)
                    warnings.add("Одновременные унисоны сведены к одной клавише.")
                }else{
                    if(p!=null&&p.end>n.start){
                        // One physical key cannot sustain two separate attacks.
                        // Preserve the second onset and the union of sounding time.
                        n.end=maxOf(n.end,p.end)
                        p.end=n.start
                        warnings.add("Перекрывающиеся ноты одной высоты адаптированы для одной клавиши: сохранены повторные атаки, изменены длительности удержания.")
                    }
                    physical.add(n);prev=n
                }
            }
        }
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
        val notes=physical.map{n->
            val start=millis(n.start)
            RepertoireNote(n.pitch,start,maxOf(start+1,millis(n.end)),n.staff,n.step,n.octave,n.alter,n.type,n.dots)
        }
        val fitted=fitKeyboard(notes,warnings)
        // Do not display original attacks as though they were the adapted
        // exercise whenever timing or pitches have been changed.
        val sourceWritten=writtenSafe&&warnings.all{it.startsWith("Выбрана отдельная партия,")}
        val notation=RepertoireNotation(
            bars.map{WrittenBar(millis(it.at),millis(it.end),it.number,it.meter,it.keys,it.clefs)},
            glyphs.filter{it.end>it.at}.map{WrittenGlyph(millis(it.at),millis(it.end),it.staff,it.voice,it.step,it.octave,it.alter,it.type,it.dots,it.rest,it.accidental,it.tieStart,it.tieStop,it.beams)},
            sourceWritten)
        return RepertoireScore(title,composer,fitted,
            if(partId==null)source else source+"#part="+java.net.URLEncoder.encode(selectedId,"UTF-8"),
            warnings.toList(),selectedId,partName,notation)
    }
}
