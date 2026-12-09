package ru.keyquest.core

/** Unscored rehearsal checklists and exact excerpts of existing concert duets. */
object ConcertWorkshop {
    data class Plan(val skill:Skill,val title:String,val steps:List<String>,val evidence:String)
    val plans:Map<Skill,Plan> = """
CON_SELECT|Выбери программу|Сравни две знакомые пьесы по диапазону, ритму и координации рук|Проверь самый трудный такт каждой в удобном темпе|Запиши названия, порядок и комфортный темп|Две посильные пьесы и по одному конкретному трудному месту.
CON_ANALYZE|Карта произведения|Отметь ключи, ключевые и случайные знаки, размер|Найди крайние высоты, границы фраз и повторы|Выдели два трудных участка и продумай пальцы|Размеченная партитура с понятным планом начала.
CON_PLAN|Три занятия|Сегодня выдели один сложный такт, выбери темп и добейся трёх свободных точных повторов|На следующем занятии проверь его после перерыва, разучи подход и выход|Затем сыграй целую фразу и запиши новую задачу|Номер такта, темп, число точных повторов и следующая цель.
CON_TECH|Мосты: координация|Выбери трудный такт и сыграй отстающей рукой отдельно|Разучи другой голос, затем соедини в более медленном темпе|Захвати соседний такт и верни в целое|Обе партии сохраняют пульс, повторные ноты имеют отдельные атаки.
CON_EXPRESS|Два варианта фразы|Запиши исходную фразу при удобном темпе|Повтори, изменив только динамику или баланс|Прослушай обе версии и объясни выбор|Конкретное слышимое различие при сохранении нот и пульса.
CON_MEMORY|Независимые начала|Выбери две опорные точки, назови их первые ноты|Начни с каждой точки без предыдущего такта|После другого упражнения сыграй по памяти и сверяй с нотами|Два независимых начала и один вывод о сохранении памяти.
CON_FLOW|Ровная дорога: возвращение в пульс|В тренировочной пробе намеренно пропусти одну ноту и вернись к следующему ориентиру|Повтори без пропуска, не догоняя звуки ускорением|После полного исполнения отработай один сбой отдельно|Ориентир найден вовремя; намеренный пропуск не используется в зачёте.
CON_RECORD|Два прослушивания|Запиши исполнение телефоном; Casio используй только при известном свободном месте|Первый раз сверяй высоты и ритм, второй — динамику, баланс и педаль|Запиши одну задачу и сравни повторную запись после перерыва|Две сопоставимые записи и конкретная задача следующей практики.
CON_REHEARSE|Перед занавесом|Проверь стойку, питание, громкость, ноты и MIDI; отпусти педаль|Разучи слабый фрагмент каждой рукой, затем вместе|Сыграй весь этюд и личную программу по порядку, без перезапуска при единичной ошибке|Полная репетиция и одна приоритетная правка; при боли остановись.
CON_FINAL|После подготовки к экзамену|Проверь допуск к боссу, повтори теорию и MIDI-задания|Отдельно проверь чтение, слух и двухручное исполнение; каждая практическая фаза требует 85%|После экзамена сравни записи, выбери следующую цель и сохрани резервную копию|Штатный результат KeyQuest и личная цель; мини-концерт не заменяет экзамен.
""".trim().lines().associate{line->
        val p=line.split("|");require(p.size==6&&p.all{it.isNotBlank()})
        val s=Skill.valueOf(p[0]);s to Plan(s,p[1],p.subList(2,5),p[5])
    }.also{require(it.size==10)}
    val duetSkills=setOf(Skill.CON_TECH,Skill.CON_FLOW,Skill.CON_REHEARSE)
    private fun duo(s:Skill)=ConcertCourse.duos.first{it.practice==Academy.lesson(s).practice}
    fun ranges(s:Skill):List<HandsFragments.Range>{
        if(s !in duetSkills)return emptyList()
        val n=duo(s).right.bars.size
        return (0 until n).map{HandsFragments.Range(it,it)}+(0 until n-1).map{HandsFragments.Range(it,it+1)}
    }
    fun fragment(s:Skill,range:HandsFragments.Range,part:Part):HandsFragments.Fragment{
        require(range in ranges(s))
        val d=duo(s)
        val active=if(part==Part.BOTH)listOf(Part.RIGHT,Part.LEFT)else listOf(part)
        val bars=(range.first..range.last).map{i->active.map{p->
            if(p==Part.RIGHT)ScoreBar.from(d.meter,d.right.bars[i])else ScoreBar.from(d.meter,d.left.bars[i],true)
        }}
        val events=mutableListOf<HandsFragments.Event>()
        var offset=0
        for(group in bars){
            require(group.all{it.totalUnits==group.first().totalUnits})
            for((i,bar) in group.withIndex())for(n in Notation.sounding(bar)){
                events+=HandsFragments.Event(active[i],n.midi,offset+n.onset,n.units,n.velocity)
            }
            offset+=group.first().totalUnits
        }
        return HandsFragments.Fragment(range,bars,events.sortedWith(compareBy<HandsFragments.Event>{it.onset}.thenBy{it.part.ordinal}.thenBy{it.midi}),offset)
    }
}
