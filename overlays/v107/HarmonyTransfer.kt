package ru.keyquest.core

import kotlin.random.Random

/** Independent harmony tasks. A plus joins simultaneously sounded keys. */
object HarmonyTransfer {
    data class Card(val skill:Skill,val key:String,val kind:String,val root:WrittenPitch,val parameter:String,val groups:List<List<WrittenPitch>>,val prompt:String,val answer:String)
    val all:List<Card> = """
TRIAD|chord|C4|0,4,7|C4+E4+G4|Построй трезвучие C в основном виде. Назови корень, терцию и квинту.|C — корень, E — терция, G — квинта.
TRIAD|chord|F4|0,4,7|F4+A4+C5|Построй мажорное трезвучие от F4 из двух терций.|F–A = 4, A–C = 3 полутона.
TRIAD|chord|D4|0,3,7|D4+F4+A4|Построй трезвучие от D4: малая терция, затем большая.|D F A: 3 + 4 = 7 полутонов.
TRIAD|contrast|C4|0,4,7|C4 E4 G4 C4+E4+G4|Сыграй C-мажор сначала по одному звуку, затем все три вместе.|Те же три высоты: арпеджио и одновременный аккорд.
MAJOR_CHORD|chord|E4|0,4,7|E4+G♯4+B4|Построй E-мажор от E4.|E G♯ B; 0–4–7.
MAJOR_CHORD|chord|A3|0,4,7|A3+C♯4+E4|Построй A-мажор от A3.|A C♯ E; большая терция C♯.
MAJOR_CHORD|chord|B♭3|0,4,7|B♭3+D4+F4|Построй си-бемоль мажор от B♭3.|B♭ D F; 0–4–7.
MAJOR_CHORD|chord|D4|0,4,7|D4+F♯4+A4|Исправь D F A, чтобы получился мажор.|Повышаем терцию F до F♯.
MINOR_CHORD|chord|E4|0,3,7|E4+G4+B4|Построй Em от E4.|E G B; 0–3–7.
MINOR_CHORD|chord|G3|0,3,7|G3+B♭3+D4|Построй Gm от G3.|G B♭ D; малая терция B♭.
MINOR_CHORD|chord|A3|0,3,7|A3+C4+E4|Исправь A C♯ E, чтобы получился Am.|Понижаем C♯ до C.
MINOR_CHORD|chord|F4|0,3,7|F4+A♭4+C5|Построй Fm от F4.|F A♭ C; 0–3–7.
ALTERED_CHORD|chord|D4|0,3,6|D4+F4+A♭4|Из Dm построй уменьшённое трезвучие.|D F A♭: понижаем квинту.
ALTERED_CHORD|chord|F4|0,4,8|F4+A4+C♯5|Из F-мажора построй увеличенное трезвучие.|F A C♯: повышаем квинту.
ALTERED_CHORD|chord|C4|0,3,6|C4+E♭4+G♭4|Построй уменьшённое трезвучие от C4.|C E♭ G♭: две малые терции.
ALTERED_CHORD|chord|G3|0,4,8|G3+B3+D♯4|Построй увеличенное трезвучие от G3.|G B D♯: две большие терции.
INVERSION|inversion|C4|0,4,7;1|E4+G4+C5|Построй первое обращение C-мажора из C4 E4 G4.|E в басу, корень остаётся C.
INVERSION|inversion|G3|0,4,7;2|D4+G4+B4|Построй второе обращение G-мажора из G3 B3 D4.|D в басу, корень G.
INVERSION|inversion|D4|0,3,7;1|F4+A4+D5|Построй первое обращение Dm из D4 F4 A4.|F в басу, корень D.
INVERSION|inversion|A3|0,3,7;2|E4+A4+C5|Построй второе обращение Am из A3 C4 E4.|E в басу, корень A.
FUNCTIONS|progression|D4|0:0,4,7;5:0,4,7;7:0,4,7|D4+F♯4+A4 G4+B4+D5 A4+C♯5+E5|Найди I, IV, V в ре мажоре и сыграй основные виды с корнями от D4 вверх.|D G A: тоника, субдоминанта, доминанта.
FUNCTIONS|progression|F4|0:0,4,7;5:0,4,7;7:0,4,7|F4+A4+C5 B♭4+D5+F5 C5+E5+G5|Построй I, IV, V фа мажора с корнями от F4 вверх.|F B♭ C. IV — B♭-мажор.
FUNCTIONS|progression|C4|7:0,4,7;0:0,4,7|G4+B4+D5 C4+E4+G4|Сыграй разрешение V→I в до мажоре.|G→C. Сравни ощущение завершения.
FUNCTIONS|progression|A3|7:0,4,7;0:0,3,7|E4+G♯4+B4 A3+C4+E4|Сыграй V→i гармонического ля минора.|E→Am; в доминанте G♯.
PROGRESSION|progression|D4|0:0,4,7;5:0,4,7;7:0,4,7;0:0,4,7|D4+F♯4+A4 G4+B4+D5 A4+C♯5+E5 D4+F♯4+A4|Перенеси I–IV–V–I в ре мажор. Корни от D4 вверх.|D G A D, основной вид каждой группы.
PROGRESSION|progression|F4|0:0,4,7;5:0,4,7;7:0,4,7;0:0,4,7|F4+A4+C5 B♭4+D5+F5 C5+E5+G5 F4+A4+C5|Построй I–IV–V–I фа мажора. Корни от F4 вверх.|F B♭ C F.
PROGRESSION|progression|G3|0:0,4,7;7:0,4,7;9:0,3,7;5:0,4,7|G3+B3+D4 D4+F♯4+A4 E4+G4+B4 C4+E4+G4|Построй I–V–vi–IV в соль мажоре. Корни от G3 вверх.|G D Em C; vi — минор.
PROGRESSION|progression|C4|0:0,4,7;7:0,4,7;9:0,3,7;5:0,4,7|C4+E4+G4 G4+B4+D5 A4+C5+E5 F4+A4+C5|Сыграй I–V–vi–IV в до мажоре с полным отпусканием между группами.|C G Am F; не заменяй Am мажором A.
SEVENTH|chord|D4|0,4,7,10|D4+F♯4+A4+C5|Построй D7 от D4.|D F♯ A C; 0–4–7–10.
SEVENTH|chord|F4|0,4,7,11|F4+A4+C5+E5|Построй Fmaj7 от F4.|F A C E; большая септима.
SEVENTH|chord|D4|0,3,7,10|D4+F4+A4+C5|Построй Dm7 от D4.|D F A C; малая терция и малая септима.
SEVENTH|contrast7|C4|0,4,7,10;0,4,7,11|C4+E4+G4+B♭4 C4+E4+G4+B4|Сыграй C7, затем Cmaj7. Назови единственный изменённый звук.|B♭ повышается до B; трезвучие не меняется.
ARPEGGIO|arp|D4|0,4,7|D4 F♯4 A4 D5 A4 F♯4 D4|Сыграй D-мажорное арпеджио вверх-вниз, не повторяя верхнюю ноту.|Семь атак, D F♯ A D A F♯ D.
ARPEGGIO|arp|E4|0,3,7|E4 G4 B4 E5 B4 G4 E4|Сыграй Em арпеджио вверх-вниз.|E G B E B G E.
ARPEGGIO|arp|F4|0,4,7|F4 A4 C5 F5 C5 A4 F4|Сыграй F-мажорное арпеджио вверх-вниз.|F A C F C A F. Не растягивай руку.
ARPEGGIO|arp|G3|0,3,7|G3 B♭3 D4 G4 D4 B♭3 G3|Построй Gm арпеджио вверх-вниз.|G B♭ D G D B♭ G.
ACCOMP|accomp|E4|C4:0,4,7;A3:0,3,7|C4+E4+G4 A3+C4+E4|Нота E4 в до мажоре: найди два трезвучия из C, F, G, Am, содержащие E.|C и Am; это два варианта, не обязательная цепочка.
ACCOMP|accomp|G4|C4:0,4,7;G3:0,4,7|C4+E4+G4 G3+B3+D4|Нота G4 в до мажоре: найди два из главных трезвучий, содержащих G по названию.|C и G; сравни тонику и доминанту. В G корень показан октавой ниже.
ACCOMP|accomp|A4|F4:0,4,7|F4+A4+C5|Мелодия A4, тональность C-dur, условие IV. Сыграй требуемое трезвучие от F4.|F A C. Здесь функция задана, ответ определён.
ACCOMP|accomp|F♯4|D4:0,4,7;B3:0,3,7|D4+F♯4+A4 B3+D4+F♯4|Нота F♯4 в ре мажоре: найди два аккорда из D, G, A, Bm, содержащие F♯.|D и Bm; оба содержат F♯, выбор зависит от фразы.
""".trim().lines().mapIndexed{index,line->
        val p=line.split("|")
        require(p.size==7)
        val skill=Skill.valueOf(p[0])
        Card(skill,skill.name+":"+index,p[1],WrittenPitch.parse(p[2]),p[3],
            p[4].split(" ").map{it.split("+").map(WrittenPitch::parse)},p[5],p[6])
    }.also{require(it.size==40)}
    val skills:Set<Skill> = all.map{it.skill}.toSet()
    fun bank(s:Skill)=all.filter{it.skill==s}
    fun next(s:Skill,previous:String?=null,random:Random=Random.Default)=
        bank(s).filterNot{it.key==previous}.random(random)
}
