package ru.keyquest.core

import kotlin.random.Random

/** Build first, reveal written spelling and physical keys afterwards. */
object TonalityTransfer {
    data class Card(val skill:Skill,val key:String,val kind:String,val source:List<WrittenPitch>,val parameter:String,val notes:List<WrittenPitch>,val prompt:String,val answer:String)
    val all:List<Card> = """
HALFTONE|step|C4|1|C♯4|Найди клавишу на полутон выше C4.|C♯4, один переход вправо.
HALFTONE|step|E4|1|F4|Найди клавишу на полутон выше E4.|F4, соседняя белая.
HALFTONE|step|G4|-2|F4|Найди клавишу на тон ниже G4.|F4: два перехода влево через F♯4.
HALFTONE|step|C4|-1|B3|Найди клавишу на полутон ниже C4.|B3, меняется октава.
ACCIDENTAL|step|E4|1|E♯4|На E4 стоит диез. Какую клавишу сыграть?|E♯4 звучит на белой F4.
ACCIDENTAL|step|F4|-1|F♭4|На F4 стоит бемоль. Какую клавишу сыграть?|F♭4 звучит на белой E4.
ACCIDENTAL|step|D4|-1|D♭4|Построй ре-бемоль первой октавы. Назови другое написание этой клавиши.|D♭4 = C♯4 по звучанию.
ACCIDENTAL|step|B4|1|B♯4|На B4 стоит диез. Найди физическую клавишу.|B♯4 звучит на C5.
INTERVAL|step|D4|3|F4|Построй малую терцию вверх от D4.|D4–F4: три названия и три полутона.
INTERVAL|step|G4|4|B4|Построй большую терцию вверх от G4.|G4–B4: три названия и четыре полутона.
INTERVAL|step|D4|7|A4|Построй чистую квинту вверх от D4.|D4–A4: пять названий и семь полутонов.
INTERVAL|step|G4|-5|D4|Построй чистую кварту вниз от G4.|G4–D4: четыре названия и пять полутонов.
DEGREES|degree|C4|1,4,5|C4 F4 G4|В до мажоре сыграй I–IV–V.|C4 F4 G4. Считаем от C.
DEGREES|degree|G4|1,3,5|G4 B4 D5|В соль мажоре сыграй I–III–V последовательно.|G4 B4 D5. Тоника G.
DEGREES|degree|F4|2,4,7|G4 B♭4 E5|В фа мажоре сыграй II–IV–VII.|G4 B♭4 E5. IV — B♭.
DEGREES|degree|D4|1,2,7,8|D4 E4 C♯5 D5|В ре мажоре сыграй I–II–VII–I следующей октавы.|D4 E4 C♯5 D5. VII на полутон ниже верхней I.
MAJOR|major|D4|up|D4 E4 F♯4 G4 A4 B4 C♯5 D5|Построй ре мажор от D4, не подглядывая в таблицу.|Два диеза: F♯ и C♯. Проверь 2–2–1–2–2–2–1.
MAJOR|major|F4|up|F4 G4 A4 B♭4 C5 D5 E5 F5|Построй фа мажор от F4.|Один бемоль B♭. Полутоны A–B♭ и E–F.
MAJOR|major|G4|up|G4 A4 B4 C5 D5 E5 F♯5 G5|Построй соль мажор от G4.|Один диез F♯. Проверь VII–I.
MAJOR|major|B♭3|up|B♭3 C4 D4 E♭4 F4 G4 A4 B♭4|Построй си-бемоль мажор.|Два бемоля: B♭ E♭. Каждую букву используем один раз.
MINOR|minor|D4|up|D4 E4 F4 G4 A4 B♭4 C5 D5|Построй натуральный ре минор.|B♭. Формула 2–1–2–2–1–2–2.
MINOR|minor|E4|up|E4 F♯4 G4 A4 B4 C5 D5 E5|Построй натуральный ми минор.|F♯. Полутоны II–III и V–VI.
MINOR|harmonic|A3|up|A3 B3 C4 D4 E4 F4 G♯4 A4|Построй гармонический ля минор.|Повышена только VII: G♯.
MINOR|melodic|A3|up|A3 B3 C4 D4 E4 F♯4 G♯4 A4|Построй классический мелодический ля минор вверх.|Повышены VI и VII: F♯ и G♯.
SCALE|fingers|C4|1,2,3,1,2,3,4,5|C4 D4 E4 F4 G4 A4 B4 C5|Сыграй правой до мажор вверх, называя номера пальцев.|1–2–3–1–2–3–4–5. Отдельно проверь E–F.
SCALE|fingers|C4|5,4,3,2,1,3,2,1|C4 D4 E4 F4 G4 A4 B4 C5|Сыграй левой до мажор вверх.|5–4–3–2–1–3–2–1. Проверь G–A.
SCALE|fingers|C5|5,4,3,2,1,3,2,1|C5 B4 A4 G4 F4 E4 D4 C4|Сыграй правой до мажор вниз.|5–4–3–2–1–3–2–1. Проверь F–E.
SCALE|fingers|C5|1,2,3,1,2,3,4,5|C5 B4 A4 G4 F4 E4 D4 C4|Сыграй левой до мажор вниз.|1–2–3–1–2–3–4–5. Проверь A–G.
KEY_SIGNATURE|signature|G4|1|F♯4 F♯5|Соль мажор: при ключе один диез. Сыграй записанные F4 и F5 без случайных знаков.|Обе фа повышены: F♯4 F♯5.
KEY_SIGNATURE|signature|D4|2|F♯4 C♯5|Ре мажор: назови ключевые знаки и сыграй их в указанных октавах (фа первой, до второй).|F♯4 и C♯5.
KEY_SIGNATURE|signature|F4|-1|B♭4 B♭3|Фа мажор: сыграй записанные B4 и B3 без случайных знаков.|Обе си понижены: B♭4 и B♭3.
KEY_SIGNATURE|signature|B♭3|-2|B♭3 E♭4|Си-бемоль мажор: назови два ключевых знака и сыграй си малой и ми первой октавы.|B♭3 E♭4.
FIFTHS|circle|C4|3|A4|От до мажора три шага по диезной стороне круга. Назови тональность, знаки и сыграй тонику первой октавы.|A-dur: три диеза F♯ C♯ G♯; тоника A4.
FIFTHS|circle|C4|-3|E♭4|От до мажора три шага по бемольной стороне. Назови тональность, знаки и сыграй тонику первой октавы.|E♭-dur: три бемоля B♭ E♭ A♭; тоника E♭4.
FIFTHS|relative|G4|-3|E4|Найди параллельный минор соль мажора. Сыграй его тонику ниже G4.|E-moll: E4, один F♯.
FIFTHS|relative|F4|-3|D4|Найди параллельный минор фа мажора. Сыграй его тонику ниже F4.|D-moll: D4, один B♭.
TRANSPOSE|transpose|C4 D4 E4 D4|2|D4 E4 F♯4 E4|Перенеси C4 D4 E4 D4 вверх на тон. Сыграй только результат.|D4 E4 F♯4 E4. Каждая высота +2.
TRANSPOSE|transpose|C4 D4 E4|-1|B3 C♯4 D♯4|Перенеси мотив из до мажора в си мажор, на полутон вниз.|B3 C♯4 D♯4. Каждая высота −1.
TRANSPOSE|transpose|G4 B4 D5|-2|F4 A4 C5|Перенеси G4 B4 D5 вниз на тон, сохрани порядок.|F4 A4 C5. Каждая высота −2.
TRANSPOSE|transpose|D4 E4 F♯4 A4|3|F4 G4 A4 C5|Перенеси мотив D4 E4 F♯4 A4 вверх на малую терцию в фа мажор.|F4 G4 A4 C5. Каждая высота +3.
""".trim().lines().mapIndexed{index,line->
        val p=line.split("|")
        require(p.size==7)
        val skill=Skill.valueOf(p[0])
        Card(skill,skill.name+":"+index,p[1],p[2].split(" ").map(WrittenPitch::parse),p[3],p[4].split(" ").map(WrittenPitch::parse),p[5],p[6])
    }.also{require(it.size==40)}
    val skills:Set<Skill> = all.map{it.skill}.toSet()
    fun bank(s:Skill)=all.filter{it.skill==s}
    fun next(s:Skill,previous:String?=null,random:Random=Random.Default)=
        bank(s).filterNot{it.key==previous}.random(random)
}
