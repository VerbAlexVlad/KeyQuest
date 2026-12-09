package ru.keyquest.core

/** A/B comparisons isolate a technical parameter, not an artistic grade. */
object ExpressionCompare {
    data class Pairing(val skill:Skill,val title:String,val task:String,val observation:String,
        val a:GuidedExpression.Figure,val b:GuidedExpression.Figure,val kind:String)
    private fun figure(notes:List<Int>,slots:List<Long>,holds:List<Long>,velocities:List<Int>,caption:String,pedal:List<PedalMark> = emptyList()):GuidedExpression.Figure{
        require(notes.size==slots.size&&notes.size==holds.size&&notes.size==velocities.size)
        return GuidedExpression.Figure(notes.indices.map{i->GuidedExpression.Tone(listOf(notes[i]),slots[i],holds[i],velocities[i])},caption,pedal)
    }
    private fun dynamic(s:Skill,title:String,notes:List<Int>,a:List<Int>,b:List<Int>,task:String,observation:String):Pairing{
        val n=notes.size;val slots=List(n){1000L};val holds=List(n){900L}
        return Pairing(s,title,task,observation,figure(notes,slots,holds,a,"A"),figure(notes,slots,holds,b,"B"),"velocity")
    }
    private fun hold(s:Skill,title:String,notes:List<Int>,a:List<Long>,b:List<Long>,task:String,observation:String):Pairing{
        val n=notes.size;val slots=List(n){1000L};val v=List(n){70}
        return Pairing(s,title,task,observation,figure(notes,slots,a,v,"A"),figure(notes,slots,b,v,"B"),"hold")
    }
    private fun timing(title:String,notes:List<Int>,a:List<Long>,b:List<Long>,task:String,observation:String):Pairing{
        val n=notes.size;val holds=List(n){450L};val v=List(n){70}
        return Pairing(Skill.RUBATO,title,task,observation,figure(notes,a,holds,v,"A"),figure(notes,b,holds,v,"B"),"time")
    }
    private fun pedal(s:Skill,title:String,a:List<PedalMark>,b:List<PedalMark>,task:String,observation:String):Pairing{
        val notes=listOf(60,67);val slots=listOf(2000L,2000L);val holds=listOf(1000L,1000L);val v=listOf(70,70)
        return Pairing(s,title,task,observation,figure(notes,slots,holds,v,"A",a),figure(notes,slots,holds,v,"B",b),"pedal")
    }
    private val motif=listOf(60,62,64,65)
    private val phrase=listOf(60,62,64,62,60)
    private val continuous=listOf(PedalMark(0,true),PedalMark(3500,false))
    private val changed=listOf(PedalMark(0,true),PedalMark(1900,false),PedalMark(2200,true),PedalMark(3500,false))
    val all=listOf(
        dynamic(Skill.DYN,"Одна высота, разная атака",List(4){60},listOf(62,62,62,62),listOf(42,48,85,90),"Сравни A и B. Повтори оба на одной клавише.","В B последние две атаки заметнее; время и высота одинаковы."),
        dynamic(Skill.DYN,"Тихо и громко без ускорения",motif,List(4){50},List(4){85},"Сыграй весь мотив мягко, затем заметнее.","Пульс и удержания остаются прежними. Не дави после атаки."),
        dynamic(Skill.CRESC,"Ровно или crescendo",motif,List(4){65},listOf(40,55,70,85),"Сыграй B, сохраняя скорость A.","В B атаки постепенно усиливаются, шаг 15 Velocity в образце."),
        dynamic(Skill.CRESC,"Ровно или diminuendo",motif.reversed(),List(4){65},listOf(85,70,55,40),"Сыграй B без замедления.","В B атаки постепенно ослабевают, пульс прежний."),
        hold(Skill.LEGATO,"Раздельно или связно",motif,List(4){350L},List(4){900L},"Сравни промежутки, затем сыграй B без педали.","В B пауза до следующей атаки около 100 мс, в A около 650 мс."),
        hold(Skill.LEGATO,"Один трудный переход",motif,listOf(900L,350L,900L,900L),List(4){900L},"Найди разрыв, повтори переход D–E.","В A после D слишком длинный промежуток; B сохраняет близкие смены."),
        hold(Skill.STACCATO,"Связный и короткий штрих",motif,List(4){900L},List(4){350L},"Сыграй оба при одном пульсе.","В B удержания короче, моменты атак не изменились."),
        hold(Skill.STACCATO,"Non legato и staccato",motif,List(4){650L},List(4){350L},"Сравни три условные длительности с прошлым примером.","B оставляет больше тишины; 350 мс — учебный ориентир."),
        dynamic(Skill.DYN_ACCENT,"Выдели первую и третью",motif,List(4){65},listOf(90,55,90,55),"Сохрани пульс, выдели C и E.","В B акцентные пары отличаются на 35 Velocity."),
        dynamic(Skill.DYN_ACCENT,"Другое расположение акцентов",motif,listOf(90,55,90,55),listOf(55,90,55,90),"Сыграй обе версии, назови выделенные доли.","В B выделены 2 и 4. Это дополнительная проба, не рисунок зачёта."),
        dynamic(Skill.PHRASE,"Вершина музыкальной мысли",phrase,List(5){65},listOf(45,58,80,58,45),"Сравни ровную фразу с развитием к E.","B — один вариант выразительного центра, не единственно верный."),
        hold(Skill.PHRASE,"Дыхание между фразами",listOf(60,62,64,64,62,60),List(6){900L},listOf(900L,900L,450L,900L,900L,450L),"Сыграй две мысли без остановки счёта.","B отделяет конец каждой мысли сокращением удержания."),
        pedal(Skill.PEDAL,"Без педали и с сустейном",emptyList(),continuous,"Повтори оба на реальном WK-240.","Педаль B удерживается после отпускания клавиш. Телефон лишь приближённо имитирует сустейн."),
        pedal(Skill.PEDAL,"Держим звук после отпускания",emptyList(),listOf(PedalMark(0,true),PedalMark(1700,false)),"Сыграй C, отпусти на 2, затем отдельно подними педаль.","В B первая нота продлена до отпускания педали; G играется без неё."),
        pedal(Skill.PEDAL_CHANGE,"Непрерывная и сменяемая педаль",continuous,changed,"Сравни смешение звуков на инструменте.","B: отпускание перед 3, повторное нажатие после 3. Слушай очистку гармонии."),
        pedal(Skill.PEDAL_CHANGE,"Слишком позднее отпускание",listOf(PedalMark(0,true),PedalMark(2600,false),PedalMark(2800,true),PedalMark(3500,false)),changed,"Послушай и сравни, как долго остаётся C после G.","В A C сохраняется после атаки G; B соответствует учебной смене. Это не универсальный художественный запрет."),
        timing("Ровный пульс и свобода фразы",phrase,List(5){700L},listOf(650L,550L,850L,650L,800L),"Сначала сыграй A, затем B, не меняя громкость.","В B время между атаками меняется осмысленно; удержания и высоты те же."),
        timing("Возвращение к ровному счёту",motif,List(4){750L},listOf(650L,850L,650L,850L),"Сравни свободную версию и ровную, верни метроном для зачёта.","Обе имеют одинаковую общую длительность; это учебный контраст, не обязательная формула rubato."),
        dynamic(Skill.INTERPRET,"Добавь динамику к связному мотиву",motif,List(4){65},listOf(45,60,75,90),"Сыграй A связно, затем добавь crescendo B.","Удержания 900 мс в обоих вариантах, B добавляет постепенное усиление."),
        Pairing(Skill.INTERPRET,"Соедини два требования","Сыграй A, отдельно разучи связность и динамику, затем B.","B сочетает удержание 900 мс и рост Velocity; это технический образец, не оценка искусства.",
            figure(motif,List(4){1000L},List(4){350L},List(4){65},"A"),
            figure(motif,List(4){1000L},List(4){900L},listOf(45,60,75,90),"B"),"combined")
    )
    val skills=all.map{it.skill}.toSet()
    fun bank(s:Skill)=all.filter{it.skill==s}
}
