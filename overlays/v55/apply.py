from pathlib import Path
root=Path("KeyQuest-v2.0")
core=root/"core/src/main/kotlin/ru/keyquest/core"

def patch(path,old,new):
    s=path.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(path),old[:150],s.count(old))
    path.write_text(s.replace(old,new),encoding="utf-8")

# Change the authored bank, preserving stable question IDs and figure data.
p=core/"GuidedNext.kt"
changes=[
  [
    "lines",
    "На пятой линии скрипичного ключа?|Фа|Ми|Ля",
    "Ты прочитал первые три линии как E4, G4, B4. Какие две ноты находятся на оставшихся линиях?|D5 и F5|C5 и E5|D4 и F4"
  ],
  [
    "treble",
    "Где D4?|Под первой линией|На первой линии|На второй линии",
    "Головка между добавочной линией C4 и первой основной E4. Какую клавишу сыграть?|D4|D5|E4"
  ],
  [
    "spaces",
    "Какая из букв FACE стоит второй?|A|C|E",
    "В скрипичном ключе записаны ноты во втором и четвёртом промежутках. Какие это клавиши?|A4 и E5|A5 и E4|F4 и C5"
  ],
  [
    "ledger",
    "Где G5?|Над пятой основной линией|На пятой линии|Под станом",
    "После F5 мелодия поднимается на две соседние белые клавиши. Где будет последняя головка?|На первой добавочной сверху|В четвёртом промежутке|На пятой основной линии"
  ],
  [
    "bass",
    "Где C3?|Между второй и третьей|На третьей|На четвёртой",
    "В басовом ключе головка между третьей и четвёртой линиями. Какую ноту сыграть?|E3|D3|F3"
  ],
  [
    "bassLines",
    "Какая последовательность линий снизу?|G B D F A|E G B D F|A C E G B",
    "На басовом стане головки лежат на первой, третьей и пятой линиях. Какие это звуки?|G2 D3 A3|E4 B4 F5|A2 C3 E3"
  ],
  [
    "bassSpaces",
    "Где C4 в басовом ключе?|Добавочная сверху|Нижняя линия|Добавочная снизу",
    "Из четырёх нот A2 C3 E3 G3 выбери ту, которая находится в самом верхнем внутреннем промежутке.|G3|A2|E3"
  ],
  [
    "grand",
    "Где C4 в басовом ключе?|Добавочная сверху|Добавочная снизу|На второй линии",
    "Верхняя партия записывает C4 на добавочной снизу, нижняя — на добавочной сверху. Сколько разных клавиш обозначают эти две головки?|Одну|Две|Три"
  ],
  [
    "interval",
    "Как называется интервал до–ми?|Терция|Секунда|Кварта",
    "Мелодия идёт от ми до соль, пропуская фа. Как называется такой интервал по ступеням?|Терция|Секунда|Кварта"
  ],
  [
    "firstRead",
    "Сколько долей в минуту при 50 BPM?|50|5|100",
    "При первой попытке ты не успеваешь читать ноты в темпе 50 BPM. Что изменить?|Уменьшить темп до удобного|Увеличить темп|Играть все ноты одновременно"
  ],
  [
    "pulse",
    "При 120 BPM четверть длится?|0,5 секунды|1 секунду|2 секунды",
    "При четвертном пульсе 120 BPM сколько времени занимают четыре четверти?|2 секунды|4 секунды|8 секунд"
  ],
  [
    "lengths",
    "Сколько шестнадцатых в четверти?|4|2|8",
    "Сыграны две шестнадцатые. Сколько ещё таких нот нужно, чтобы заполнить одну четвертную долю?|2|4|1"
  ],
  [
    "halves",
    "При 60 BPM половинная длится?|2 секунды|1 секунду|4 секунды",
    "При четвертном пульсе 60 BPM две половинные ноты подряд займут сколько времени?|4 секунды|2 секунды|8 секунд"
  ],
  [
    "quarters",
    "При 60 BPM восьмая длится?|0,5 секунды|1 секунду|2 секунды",
    "При четвертном пульсе 60 BPM четыре восьмые подряд займут сколько времени?|2 секунды|1 секунду|4 секунды"
  ],
  [
    "sixteenths",
    "Сколько групп по четыре получится?|4|2|16",
    "В такте 4/4 уже записаны восемь шестнадцатых. Сколько ещё шестнадцатых заполнят оставшееся время?|8|4|16"
  ],
  [
    "rests",
    "Целая пауза в 4/4 занимает?|4 доли|2 доли|1 долю",
    "В 4/4 уже прозвучала половинная нота. Какой одной паузой заполнить оставшиеся две четвертные доли?|Половинной|Целой|Четвертной"
  ],
  [
    "meter",
    "Чем можно заполнить оставшиеся 1,5 доли?|Четверть и восьмая|Две половинные|Целая",
    "В 4/4 записали половинную, восьмую и четверть. Какую ещё одну ноту нужно добавить?|Восьмую|Четвертную|Половинную"
  ],
  [
    "accents",
    "Самая сильная доля обычного 4/4?|Первая|Вторая|Четвёртая",
    "При счёте РАЗ-два-ТРИ-четыре какие две доли дают метрические опоры?|Первая и третья|Вторая и четвёртая|Третья и четвёртая"
  ],
  [
    "dots",
    "Четверть с точкой плюс восьмая?|2 доли|1 доля|3 доли",
    "Четверть с точкой началась на счёт 1. Когда начинается следующая восьмая?|На «и» после 2|На 2|На 3"
  ],
  [
    "compound",
    "Какая длительность равна трём восьмым?|Четверть с точкой|Половинная|Целая",
    "В 6/8 первая крупная доля заполнена тремя восьмыми. Какой одной нотой заполнить вторую крупную долю?|Четвертью с точкой|Половинной|Целой"
  ]
]
s=p.read_text(encoding="utf-8")
for fn,old,new in changes:
    start=s.index("    private fun "+fn+"()=listOf(")
    end=s.index("\n    )",start)
    block=s[start:end]
    assert block.count('"'+old+'"')==1,(fn,old)
    s=s[:start]+block.replace('"'+old+'"','"'+new+'"')+s[end:]
p.write_text(s,encoding="utf-8")

for old,new in [["Одна из четырёх групп в 4/4.","Две группы по четыре шестнадцатых: две четвертные доли в 2/4."],["Отпусти перед 3.","Отпусти на счёт 3."],["При одном ключе нота выше на стане обычно звучит как?","При одном ключе и без изменения знаков альтерации нота выше на стане обычно звучит как?"]]:
    patch(p,old,new)

# Concrete expected answers and provenance from the actual bank.
test=root/"tests/CoreTest.kt"
s=test.read_text(encoding="utf-8")
idx=s.rfind("    println(")
assert idx>0
s=s[:idx]+'''    val revisedNotationChecks=listOf(
        Triple(Skill.STAFF_LINES,3,"D5 и F5"),
        Triple(Skill.STAFF,2,"D4"),
        Triple(Skill.STAFF_SPACES,3,"A4 и E5"),
        Triple(Skill.LEDGER,3,"На первой добавочной сверху"),
        Triple(Skill.BASS,2,"E3"),
        Triple(Skill.BASS_LINES,3,"G2 D3 A3"),
        Triple(Skill.BASS_SPACES,3,"G3"),
        Triple(Skill.GRAND,1,"Одну"),
        Triple(Skill.READ_INTERVAL,2,"Терция"),
        Triple(Skill.READ_FIRST,1,"Уменьшить темп до удобного"),
        Triple(Skill.PULSE,1,"2 секунды"),
        Triple(Skill.LENGTH,2,"2"),
        Triple(Skill.HALVES,2,"4 секунды"),
        Triple(Skill.QUARTERS,2,"2 секунды"),
        Triple(Skill.SIXTEENTHS,2,"8"),
        Triple(Skill.RESTS,2,"Половинной"),
        Triple(Skill.METER,2,"Восьмую"),
        Triple(Skill.ACCENTS,2,"Первая и третья"),
        Triple(Skill.DOTS,1,"На «и» после 2"),
        Triple(Skill.COMPOUND,1,"Четвертью с точкой")
    )
    for((skill,i,answer) in revisedNotationChecks){
        val step=GuidedCourse.lessons.getValue(skill)[i]
        ok(step.check.answer==answer,"applied notation/rhythm check "+skill.name)
        ok(step.check.explanation==step.remember&&step.check.id=="guided_"+skill.name+"_"+(i+1)+"_check","notation question provenance "+skill.name)
        ok(GuidedCourse.exam(skill,Random(55)).any{it.id==step.check.id&&it.answer==answer},"updated question in exam "+skill.name)
    }
'''+s[idx:]
test.write_text(s,encoding="utf-8")
gradle=root/"app/build.gradle.kts"
patch(gradle,'versionName = "3.8.28-learning-audit"','versionName = "3.8.29-notation-audit"')
patch(gradle,"versionCode = 54","versionCode = 55")
print("3.8.29: 20 applied notation and rhythm checks; improved sixteenth-note example and release timing.")
