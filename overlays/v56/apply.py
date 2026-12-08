from pathlib import Path
root=Path("KeyQuest-v2.0")
core=root/"core/src/main/kotlin/ru/keyquest/core"

def patch(path,old,new):
    s=path.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(path),old[:150],s.count(old))
    path.write_text(s.replace(old,new),encoding="utf-8")

# Retain the actual score data, lesson rules and persistent question IDs.
changes=[
  [
    "GuidedHands",
    "INDEPENDENCE",
    "Что делает правая на второй доле?|Отпускает и молчит|Нажимает ре|Держит до",
    "На первую долю правая сыграла C4. На вторую вступает левая с C3. Что должна сделать правая?|Отпустить C4 и молчать|Удерживать C4 вместе с C3|Нажать D4"
  ],
  [
    "GuidedHands",
    "POSITION",
    "Номера пальцев на двух до?|Правая 1, левая 5|Обе 1|Обе 5",
    "Обе руки играют до одновременно в позициях C4–G4 и C3–G3. Какую пару пальцев выбрать?|Правая 1, левая 5|Обе 1|Обе 5"
  ],
  [
    "GuidedHands",
    "SHIFT",
    "Что делать перед возвратом с B3 к C3?|Отпустить и перенести кисть|Растянуть пальцы до предела|Удерживать B3 педалью",
    "После B3 левая не достаёт до C3 без напряжения. Как выполнить переход?|Отпустить B3 и перенести кисть к C3|Дотянуться силой|Оставить B3 нажатой"
  ],
  [
    "GuidedHands",
    "MIRROR",
    "Какая нота левой на четвёртой доле?|D3|F3|C3",
    "Правая играет C4 D4 E4 F4, левая G3 F3 E3 … . Какую ноту добавить на четвёртую долю?|D3|F3|C3"
  ],
  [
    "GuidedHands",
    "PARALLEL",
    "Пальцы правой C4–F4?|1–2–3–4|5–4–3–2|4–3–2–1",
    "При восходящем движении обеих рук от до до фа каким пальцем каждой руки играется ми?|Обеими третьими|Правой вторым, левой четвёртым|Обеими первыми"
  ],
  [
    "GuidedHands",
    "CONTRARY",
    "Палец на A4 в выбранной позиции?|4|1|2",
    "Большой палец правой стоит на E4. Каким пальцем сыграть A4, сохраняя учебную позицию E4–A4?|4|1|2"
  ],
  [
    "GuidedHands",
    "BASS_MELODY",
    "Нужно ли повторять C3 на каждой доле?|Нет|Да|Только на третьей",
    "Правая играет четыре четверти, левая держит целую C3. Что делает левая на третью долю?|Продолжает удерживать C3|Повторно нажимает C3|Отпускает C3"
  ],
  [
    "GuidedHands",
    "DIFFERENT_LENGTH",
    "Что делает правая на 4?|Удерживает C4|Повторяет C4|Нажимает D4",
    "На третью долю обе руки нажали свои до. На четвёртую левая повторяет C3. Что делает правая с половинной C4?|Удерживает C4|Повторяет C4|Нажимает D4"
  ],
  [
    "GuidedHands",
    "INDEPENDENT_RHYTHM",
    "Что делает левая на 4?|Удерживает E3|Молчит|Повторяет E3",
    "Правая после паузы играет на четвёртой доле, а левая начала E3 на третьей и держит половинную. Как поступить левой?|Удерживать E3|Отпустить E3 при вступлении правой|Повторить E3"
  ],
  [
    "GuidedHands",
    "DUET",
    "Сколько долей F4 в начале второго такта?|2|1|4",
    "F4 в начале второго такта — половинная. На каком счёте заканчивается её длительность?|На 3|На 2|На 4"
  ],
  [
    "GuidedHarmony",
    "HALFTONE",
    "D4 вниз на тон?|C4|C♯4|E4",
    "Начни с D4 и переместись на две соседние клавиши влево, включая чёрные. Какой звук получится?|C4|C♯4|E4"
  ],
  [
    "GuidedHarmony",
    "ACCIDENTAL",
    "На сколько октав распространяется случайный знак в такте?|На указанную октаву|На все октавы|На соседнюю октаву",
    "В такте перед F4 стоит случайный диез. Затем встречается F5 без знака, при ключе знаков нет. Как сыграть F5?|F5 без диеза|F♯5|F♭5"
  ],
  [
    "GuidedHarmony",
    "INTERVAL",
    "C–E — это?|Большая терция|Малая терция|Чистая кварта",
    "От D4 до F4 три полутона, а по названиям три ступени. Как называется интервал?|Малая терция|Большая терция|Чистая кварта"
  ],
  [
    "GuidedHarmony",
    "DEGREES",
    "Номер ступени зависит от?|Тоники|Громкости|Номера пальца",
    "Нота G была пятой ступенью до мажора. Какой ступенью она станет в соль мажоре?|Первой|Пятой|Седьмой"
  ],
  [
    "GuidedHarmony",
    "MAJOR",
    "От F♯ до G?|Полутон|Тон|Квинта",
    "В гамме соль мажор ученик сыграл F вместо F♯ перед верхним G. Как исправить последний шаг до полутона?|Повысить F до F♯|Понизить G до G♭|Оставить F без изменений"
  ],
  [
    "GuidedHarmony",
    "MINOR",
    "Какие ступени ниже, чем в одноимённом мажоре?|III, VI, VII|I, IV, V|II, IV, V",
    "В до мажоре III, VI и VII — E, A и B. Какие звуки получатся после их понижения на полутон для натурального до минора?|E♭ A♭ B♭|E A B|E♯ A♯ B♯"
  ],
  [
    "GuidedHarmony",
    "SCALE",
    "Первые три пальца правой вверх?|1–2–3|5–4–3|1–1–1",
    "При игре гаммы до мажор правой рукой вверх ты сыграл C D E пальцами 1–2–3. Какой палец должен сыграть F?|1|4|5"
  ],
  [
    "GuidedHarmony",
    "KEY_SIGNATURE",
    "Какой знак у соль мажора?|F♯|B♭|Нет знаков",
    "В соль мажоре при ключе F♯. В мелодии встречается F5 без случайного знака. Какую клавишу сыграть?|F♯5|F5|F♭5"
  ],
  [
    "GuidedHarmony",
    "FIFTHS",
    "Сколько диезов у E-moll?|1|2|0",
    "У соль мажора один диез. Сколько ключевых диезов будет у его параллельного ми минора?|1|2|0"
  ],
  [
    "GuidedHarmony",
    "TRANSPOSE",
    "Сколько полутонов прибавляем каждой ноте?|2|1|3",
    "Мотив C4 D4 E4 переносим вверх на тон. Какие клавиши нужны?|D4 E4 F♯4|D4 E4 F4|C♯4 D♯4 F4"
  ],
  [
    "GuidedHarmony",
    "TRIAD",
    "Между C и G?|7 полутонов|4|3",
    "В трезвучии C E G от C до E четыре полутона, от E до G три. Сколько полутонов между крайними звуками?|7|4|3"
  ],
  [
    "GuidedHarmony",
    "MAJOR_CHORD",
    "Какую фа нажать?|F♯|F|F♭",
    "Ученик сыграл D F A вместо ре мажора. Как изменить среднюю ноту, чтобы получить формулу 0–4–7?|Повысить F до F♯|Оставить F|Понизить F до F♭"
  ],
  [
    "GuidedHarmony",
    "MINOR_CHORD",
    "Какие звуки сохранились?|C и G|C и E|E и G",
    "Есть трезвучие C E G. Как получить одноимённый минор, изменив только одну ноту?|C E♭ G|C E G♭|C♯ E G"
  ],
  [
    "GuidedHarmony",
    "ALTERED_CHORD",
    "Что повышаем из мажора в увеличенное?|Квинту|Корень|Терцию",
    "Мажорное трезвучие C E G нужно превратить в увеличенное. Какой набор получится?|C E G♯|C E♭ G|C E G♭"
  ],
  [
    "GuidedHarmony",
    "INVERSION",
    "Второе обращение D-минора?|A D F|F A D|D A F",
    "В первом обращении Dm снизу F, выше A и D. Перенеси нижний F на октаву вверх. Каков новый порядок снизу вверх?|A D F|F A D|D A F"
  ],
  [
    "GuidedHarmony",
    "FUNCTIONS",
    "Доминанта в G-dur?|D|F|A",
    "В соль мажоре прозвучала тоника G. Какой корень нужен для аккорда V ступени?|D|C|G"
  ],
  [
    "GuidedHarmony",
    "PROGRESSION",
    "Зачем римские цифры?|Переносить схему по тональностям|Задавать громкость|Нумеровать пальцы",
    "В до мажоре цепочка I–IV–V–I звучит C F G C. Как она прозвучит в соль мажоре?|G C D G|G F C G|C F G C"
  ],
  [
    "GuidedHarmony",
    "SEVENTH",
    "Формула maj7?|0–4–7–11|0–4–7–10|0–3–7–10",
    "Есть аккорд C7: C E G B♭. Как превратить его в Cmaj7?|Повысить B♭ до B|Понизить E до E♭|Повысить G до G♯"
  ],
  [
    "GuidedHarmony",
    "ARPEGGIO",
    "Повторяем верхний корень при развороте?|Нет|Да|Три раза",
    "В упражнении вверх-вниз сыграны C E G C. Какие три звука нужно сыграть дальше, не повторяя верхнее C?|G E C|C G E|D E F"
  ],
  [
    "GuidedHarmony",
    "ACCOMP",
    "У мелодической E обязательно один возможный аккорд?|Нет|Да|Только в миноре",
    "Под мелодическую E звучал C-мажор. Какой второй аккорд из изученной пары также содержит E?|Am|F|G"
  ]
]
for file,skill,old,new in changes:
    p=core/(file+".kt")
    s=p.read_text(encoding="utf-8")
    start=s.index("        Skill."+skill+" to listOf(")
    end=s.index("\n        )",start)
    block=s[start:end]
    assert block.count('"'+old+'"')==1,(skill,old)
    p.write_text(s[:start]+block.replace('"'+old+'"','"'+new+'"')+s[end:],encoding="utf-8")

# Test each revised question in the final bank and shuffled exam.
test=root/"tests/CoreTest.kt"
s=test.read_text(encoding="utf-8")
idx=s.rfind("    println(")
assert idx>0
s=s[:idx]+'''    val revisedHandsHarmonyChecks=listOf(
        Triple(Skill.INDEPENDENCE,1,"Отпустить C4 и молчать"),
        Triple(Skill.POSITION,2,"Правая 1, левая 5"),
        Triple(Skill.SHIFT,2,"Отпустить B3 и перенести кисть к C3"),
        Triple(Skill.MIRROR,1,"D3"),
        Triple(Skill.PARALLEL,1,"Обеими третьими"),
        Triple(Skill.CONTRARY,1,"4"),
        Triple(Skill.BASS_MELODY,0,"Продолжает удерживать C3"),
        Triple(Skill.DIFFERENT_LENGTH,2,"Удерживает C4"),
        Triple(Skill.INDEPENDENT_RHYTHM,1,"Удерживать E3"),
        Triple(Skill.DUET,0,"На 3"),
        Triple(Skill.HALFTONE,3,"C4"),
        Triple(Skill.ACCIDENTAL,2,"F5 без диеза"),
        Triple(Skill.INTERVAL,1,"Малая терция"),
        Triple(Skill.DEGREES,2,"Первой"),
        Triple(Skill.MAJOR,2,"Повысить F до F♯"),
        Triple(Skill.MINOR,1,"E♭ A♭ B♭"),
        Triple(Skill.SCALE,0,"1"),
        Triple(Skill.KEY_SIGNATURE,0,"F♯5"),
        Triple(Skill.FIFTHS,2,"1"),
        Triple(Skill.TRANSPOSE,0,"D4 E4 F♯4"),
        Triple(Skill.TRIAD,2,"7"),
        Triple(Skill.MAJOR_CHORD,1,"Повысить F до F♯"),
        Triple(Skill.MINOR_CHORD,1,"C E♭ G"),
        Triple(Skill.ALTERED_CHORD,2,"C E G♯"),
        Triple(Skill.INVERSION,3,"A D F"),
        Triple(Skill.FUNCTIONS,2,"D"),
        Triple(Skill.PROGRESSION,1,"G C D G"),
        Triple(Skill.SEVENTH,2,"Повысить B♭ до B"),
        Triple(Skill.ARPEGGIO,1,"G E C"),
        Triple(Skill.ACCOMP,0,"Am")
    )
    for((skill,i,answer) in revisedHandsHarmonyChecks){
        val step=GuidedCourse.lessons.getValue(skill)[i]
        ok(step.check.answer==answer,"applied hands/harmony check "+skill.name)
        ok(step.check.explanation==step.remember&&step.check.id=="guided_"+skill.name+"_"+(i+1)+"_check","hands/harmony provenance "+skill.name)
        ok(GuidedCourse.exam(skill,Random(56)).any{it.id==step.check.id&&it.answer==answer},"updated hands/harmony exam "+skill.name)
    }
'''+s[idx:]
test.write_text(s,encoding="utf-8")
gradle=root/"app/build.gradle.kts"
patch(gradle,'versionName = "3.8.29-notation-audit"','versionName = "3.8.30-harmony-audit"')
patch(gradle,"versionCode = 55","versionCode = 56")
print("3.8.30: 30 applied two-hand, tonal and harmony checks; scores and practice unchanged.")
