package ru.keyquest.core

/** Bounded Standard MIDI File reader, independent of javax.sound.midi (not on Android). */
object RepertoireMidi{
    private class Reader(val data:ByteArray){
        var at=0
        fun byte():Int{require(at<data.size){"Обрезанный MIDI"};return data[at++].toInt() and 255}
        fun number(n:Int):Long{var v=0L;repeat(n){v=(v shl 8) or byte().toLong()};return v}
        fun take(n:Int):ByteArray{require(n>=0&&n<=data.size-at){"Обрезанный MIDI-блок"};return data.copyOfRange(at,at+n).also{at+=n}}
        fun vlq():Long{var v=0L;repeat(4){val b=byte();v=(v shl 7) or (b and 127).toLong();if(b<128)return v};error("Некорректная MIDI-длительность")}
        fun text(n:Int)=String(take(n),Charsets.US_ASCII)
    }
    private data class Event(val tick:Long,val track:Int,val channel:Int,val pitch:Int,val on:Boolean)
    private data class TickNote(val pitch:Int,val start:Long,val end:Long)
    fun choices(bytes:ByteArray,title:String,source:String):RepertoireXml.Choices{
        require(bytes.size in 14..8*1024*1024){"Недопустимый размер MIDI"}
        val r=Reader(bytes)
        require(r.text(4)=="MThd"){"Не MIDI-файл"}
        val header=r.number(4);require(header in 6..1024)
        val format=r.number(2).toInt();val tracks=r.number(2).toInt();val ppq=r.number(2).toInt()
        require(format in 0..1&&tracks in 1..64&&(format!=0||tracks==1)){"Поддерживаются MIDI формата 0 и 1, до 64 дорожек"}
        require(ppq in 1..32767){"SMPTE-время MIDI пока не поддерживается"}
        r.take(header.toInt()-6)
        val events=mutableListOf<Event>()
        val tempos=sortedMapOf(0L to 500000)
        val explicitTempos=mutableMapOf<Long,Int>()
        val names=mutableMapOf<Int,String>()
        val controls=mutableSetOf<Pair<Int,Int>>()
        var totalEvents=0
        repeat(tracks){track->
            require(r.text(4)=="MTrk"){"Нет MIDI-дорожки"}
            val size=r.number(4);require(size<=bytes.size)
            val t=Reader(r.take(size.toInt()))
            var tick=0L;var running=0;var ended=false
            while(t.at<t.data.size){
                require(++totalEvents<=400000){"Слишком много MIDI-событий"}
                tick+=t.vlq();require(tick<=1000000000L){"Слишком длинная MIDI-дорожка"}
                var status=t.byte();var first:Int?=null
                if(status<128){require(running in 128..239){"Нет running status"};first=status;status=running}
                fun value():Int{val v=first?.also{first=null}?:t.byte();require(v<128){"Некорректные данные MIDI"};return v}
                when{
                    status==255->{
                        running=0
                        val type=t.byte();val n=t.vlq();require(n<=t.data.size)
                        val p=t.take(n.toInt())
                        when(type){
                            0x2f->{require(p.isEmpty()&&t.at==t.data.size){"Некорректный конец MIDI-дорожки"};ended=true}
                            0x03->names[track]=String(p,Charsets.UTF_8).filter{!it.isISOControl()}.take(80)
                            0x51->{
                                require(p.size==3){"Некорректный MIDI-темп"}
                                val tempo=p.fold(0){a,b->(a shl 8) or (b.toInt() and 255)}
                                require(tempo in 150000..6000000){"MIDI-темп вне учебного диапазона"}
                                require(explicitTempos.put(tick,tempo).let{it==null||it==tempo}){"Противоречивые MIDI-темпы"}
                                tempos[tick]=tempo
                            }
                        }
                    }
                    status==0xf0||status==0xf7->{running=0;val n=t.vlq();require(n<=t.data.size);t.take(n.toInt())}
                    status in 128..239->{
                        running=status
                        val channel=status and 15;val code=status and 240
                        val a=value();val b=if(code==0xc0||code==0xd0)0 else value()
                        when(code){
                            0x80,0x90->events.add(Event(tick,track,channel,a,code==0x90&&b>0))
                            0xb0,0xe0->controls.add(track to channel)
                        }
                    }
                    else->error("Неподдерживаемое MIDI-событие")
                }
                if(ended)break
            }
            require(ended){"Нет конца MIDI-дорожки"}
        }
        require(r.at==bytes.size){"Лишние данные после MIDI-дорожек"}
        require(events.size<=60000){"Слишком много MIDI-нот"}
        val tempoKeys=tempos.keys.toLongArray()
        val tempoValues=tempos.values.toIntArray()
        val cumulative=DoubleArray(tempoKeys.size)
        for(i in 1 until tempoKeys.size)cumulative[i]=cumulative[i-1]+(tempoKeys[i]-tempoKeys[i-1])*tempoValues[i-1].toDouble()/ppq/1000
        fun ms(t:Long):Long{
            val found=tempoKeys.binarySearch(t)
            val i=if(found>=0)found else -found-2
            return kotlin.math.round(cumulative[i]+(t-tempoKeys[i])*tempoValues[i].toDouble()/ppq/1000).toLong()
        }
        val grouped=events.groupBy{it.track to it.channel}
        require(grouped.size in 1..64){"Нет нот или слишком много MIDI-партий"}
        val choices=grouped.entries.sortedWith(compareBy({it.key.first},{it.key.second})).map{(key,group)->
            val (track,channel)=key
            val id="t"+track+"c"+channel
            val name=(names[track]?.takeIf{it.isNotBlank()}?:("Дорожка "+(track+1)))+" · канал "+(channel+1)
            val result=runCatching{
                require(channel!=9){"Ударная MIDI-партия не поддерживается"}
                val active=mutableMapOf<Int,Long>()
                val notes=mutableListOf<TickNote>()
                for(e in group){
                    if(e.on)require(active.put(e.pitch,e.tick)==null){"Перекрывающиеся нажатия одной MIDI-ноты"}
                    else{
                        val start=active.remove(e.pitch)?:error("MIDI Note Off без Note On")
                        require(e.tick>start){"Нулевая длительность MIDI-ноты"}
                        notes.add(TickNote(e.pitch,start,e.tick))
                    }
                }
                require(active.isEmpty()&&notes.isNotEmpty()){"Незавершённые MIDI-ноты"}
                val shift=listOf(0,-12,12,-24,24,-36,36,-48,48).firstOrNull{s->notes.all{it.pitch+s in 28..103}}
                    ?:error("MIDI-партия шире диапазона WK-240")
                val warnings=mutableListOf("MIDI содержит события, а не оригинальную нотную запись. Ноты на стане приблизительны; используется звук фортепиано, без исходной динамики и тембров.")
                if(key in controls)warnings.add("Контроллеры MIDI, включая педаль, и pitch bend в учебном исполнении не воспроизводятся.")
                if(shift!=0)warnings.add("Партия перенесена целиком на "+(shift/12)+" октав.")
                val steps=listOf(0,0,1,1,2,3,3,4,4,5,5,6)
                val alterations=listOf(0,1,0,1,0,0,1,0,1,0,1,0)
                val mapped=notes.map{n->
                    val p=n.pitch+shift;val start=ms(n.start);val end=ms(n.end)
                    require(end>start){"MIDI-нота короче миллисекунды"}
                    val q=(n.end-n.start).toDouble()/ppq
                    val type=listOf(4.0 to "whole",2.0 to "half",1.0 to "quarter",.5 to "eighth",.25 to "16th",.125 to "32nd").minByOrNull{kotlin.math.abs(it.first-q)}!!.second
                    RepertoireNote(p,start,end,if(p>=60)1 else 2,steps[p%12],p/12-1,alterations[p%12],type)
                }
                RepertoireScore(title,"Импорт MIDI",mapped,source+"#part="+id,warnings,id,name)
            }
            RepertoireXml.PartChoice(id,name,result.getOrNull(),result.exceptionOrNull()?.message)
        }
        return RepertoireXml.Choices(null,choices)
    }
}
