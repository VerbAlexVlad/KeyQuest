package ru.keyquest.core

import kotlin.random.Random

/**
 * Optional independent reading: no labels, highlighted keyboard or audio
 * before the learner reveals the solution. A different card follows each card.
 */
object ReadingTransfer {
    data class Card(val bars:List<ScoreBar>,val showMeter:Boolean,val instruction:String,val answer:String,val key:String)
    private val treble=listOf("C4","D4","E4","F4","G4")
    private val bass=listOf("C3","D3","E3","F3","G3")
    private val pools=linkedMapOf(
        Skill.STAFF_LINES to listOf("E4","G4","B4","D5","F5"),
        Skill.STAFF to treble,
        Skill.STAFF_SPACES to listOf("F4","A4","C5","E5"),
        Skill.LEDGER to listOf("C4","D4","E4","F5","G5","A5"),
        Skill.BASS to bass,
        Skill.BASS_LINES to listOf("G2","B2","D3","F3","A3"),
        Skill.BASS_SPACES to listOf("A2","C3","E3","G3")
    )
    val skills:Set<Skill> = pools.keys + setOf(Skill.GRAND,Skill.READ_INTERVAL,Skill.READ_FIRST)
    private fun bar(clef:ScoreClef,notes:List<String>)=
        ScoreBar(Meter(notes.size,4),clef,notes=notes.map{ScoreNote(ScoreLength.QUARTER,WrittenPitch.parse(it))})
    private fun name(p:String):String {
        val n=when(p.first()){'C'->"до";'D'->"ре";'E'->"ми";'F'->"фа";'G'->"соль";'A'->"ля";else->"си"}
        val octave=when(p.last()){'2'->"большой";'3'->"малой";'4'->"первой";'5'->"второй";else->""}
        return "$p ($n $octave октавы)"
    }
    private fun single(s:Skill,p:String):Card{
        val clef=if(s==Skill.BASS||s==Skill.BASS_LINES||s==Skill.BASS_SPACES)ScoreClef.BASS else ScoreClef.TREBLE
        return Card(listOf(bar(clef,listOf(p))),false,
            "Назови ноту и октаву, затем найди её на клавиатуре. Не раскрывай ответ заранее.",
            name(p),s.name+":"+p)
    }
    private val cache by lazy { skills.associateWith{buildBank(it)} }
    fun bank(s:Skill):List<Card> = cache[s].orEmpty()
    private fun buildBank(s:Skill):List<Card> {
        pools[s]?.let{return it.map{p->single(s,p)}}
        return when(s){
            Skill.GRAND->treble.flatMap{r->bass.map{l->
                Card(listOf(bar(ScoreClef.TREBLE,listOf(r)),bar(ScoreClef.BASS,listOf(l))),false,
                    "Прочитай обе ноты: сначала верхнюю, затем нижнюю. Сыграй их одновременно.",
                    "Верхний стан: "+name(r)+"; нижний: "+name(l)+". Начни оба звука вместе.",
                    s.name+":"+r+":"+l)
            }}+Card(listOf(bar(ScoreClef.TREBLE,listOf("C4")),bar(ScoreClef.BASS,listOf("C4"))),false,
                "Назови обе записанные высоты. Сколько разных клавиш они обозначают?",
                "Обе записи — C4 (до первой октавы). Это одна клавиша; сыграй её любой рукой.",s.name+":same")
            Skill.READ_INTERVAL->treble.indices.flatMap{i->treble.indices.filter{j->kotlin.math.abs(j-i)<=2}.map{j->
                val a=treble[i];val b=treble[j]
                val direction=when{j>i->"вверх";j<i->"вниз";else->"повтор"}
                val interval=when(kotlin.math.abs(j-i)){0->"одна высота (прима)";1->"секунда";else->"терция"}
                Card(listOf(bar(ScoreClef.TREBLE,listOf(a,b))),false,
                    "Назови первую ноту, направление и расстояние по ступеням: повтор, секунда или терция. Затем сыграй пару.",
                    name(a)+" → "+name(b)+"; "+direction+", "+interval+".",s.name+":"+a+":"+b)
            }}
            Skill.READ_FIRST->treble.flatMap{a->treble.flatMap{b->treble.flatMap{c->treble.filter{d->listOf(a,b,c,d).distinct().size>=3}.map{d->
                val p=listOf(a,b,c,d)
                Card(listOf(bar(ScoreClef.TREBLE,p)),true,
                    "Незнакомый такт 4/4: четыре четверти. Подготовь правую руку C4–G4, выбери удобный темп и сыграй один раз без подсказки.",
                    p.joinToString(" · "){name(it)}+". Каждая нота начинается на очередной четвертной доле.",
                    s.name+":"+p.joinToString(","))
            }}}}.filterNot{it.key in setOf("READ_FIRST:C4,D4,E4,F4","READ_FIRST:E4,D4,C4,D4","READ_FIRST:G4,E4,F4,D4","READ_FIRST:C4,E4,D4,F4")}
            else->emptyList()
        }
    }
    fun next(s:Skill,previous:String?=null,random:Random=Random.Default):Card{
        val cards=bank(s)
        require(cards.size>1)
        return cards.filterNot{it.key==previous}.random(random)
    }
}
