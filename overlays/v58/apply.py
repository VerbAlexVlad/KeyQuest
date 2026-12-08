from pathlib import Path
root=Path("KeyQuest-v2.0")
core=root/"core/src/main/kotlin/ru/keyquest/core"

def patch(path,old,new):
    s=path.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(path),old[:150],s.count(old))
    path.write_text(s.replace(old,new),encoding="utf-8")

# Include the one remaining first-world lesson in the applied-question pass.
patch(core/"GuidedCourse.kt",
      '            Skill.SETUP to 2 -> updated(',
      '''            Skill.POSTURE to 1 -> updated("Во время игры запястье сильно заломлено, пальцы напряжены. Как изменить положение?",
                listOf("Освободить запястье и слегка округлить пальцы","Сильнее согнуть запястье","Выпрямить пальцы с усилием"),"Освободить запястье и слегка округлить пальцы")
            Skill.SETUP to 2 -> updated(''')

# Retain score cards, stable identifiers and existing assessment logic.
changes=[
  [
    "GuidedReading",
    "READ_FAST",
    1,
    "Что чередуется?~Линия и промежуток~Только линии~Только чёрные клавиши",
    "E4 лежит на первой линии скрипичного ключа. Где будет следующая белая нота F4?~В первом промежутке~На второй линии~На добавочной снизу"
  ],
  [
    "GuidedReading",
    "READ_GROUP",
    1,
    "Как называется одинаковый рисунок снова?~Повтор~Пауза~Транспозиция",
    "Два такта содержат E4 D4 C4 D4 четвертями. Как использовать это при чтении?~Узнать повтор уже прочитанного рисунка~Считать второй такт совершенно новой мелодией~Перенести второй такт на октаву"
  ],
  [
    "GuidedReading",
    "READ_AHEAD",
    1,
    "Когда нажать следующую ноту?~На её долю~Сразу после взгляда~После двух тактов",
    "Ты увидел следующую ноту, пока текущая четверть ещё звучит. Когда нажать новую?~На её долю~Сразу, как только прочитал~На долю позже"
  ],
  [
    "GuidedReading",
    "READ_CHORDS",
    1,
    "E G C — какое обращение C?~Первое~Второе~Основной вид",
    "На стане аккорд C-мажор с E4 внизу, G4 и C5 выше. Какой вид записан?~Первое обращение~Второе обращение~Основной вид"
  ],
  [
    "GuidedReading",
    "READ_RHYTHM",
    1,
    "Что сохраняем в паузе?~Пульс~Звук клавиши~Педаль",
    "В 4/4 после первой четверти стоит четвертная пауза. На какой доле сыграть следующую ноту?~На третьей~На второй~На четвёртой"
  ],
  [
    "GuidedReading",
    "READ_ANALYZE",
    1,
    "Крайние ноты примера?~C4 и G4~D4 и F4~C5 и G5",
    "Перед игрой видишь C4 E4 G4 D4. Между какими крайними клавишами подготовить руку?~C4 и G4~D4 и E4~C5 и G5"
  ],
  [
    "GuidedReading",
    "READ_CLASSIC",
    1,
    "Сколько держать последнюю половинную?~Две доли~Одну~Четыре",
    "Последняя половинная в 4/4 начинается на третьей доле. Когда заканчивается её длительность?~На следующей первой доле~На четвёртой доле~Сразу после третьей"
  ],
  [
    "GuidedReading",
    "READ_STYLE",
    0,
    "Какая доля опорная?~Первая~Третья всегда~Вторая всегда",
    "В учебном вальсе два такта 3/4. На какие доли каждого такта приходится основная метрическая опора?~На первые~На вторые~На третьи"
  ],
  [
    "GuidedReading",
    "READ_LOOP",
    1,
    "Зачем подход?~Подготовить трудный переход~Ускориться~Сменить тембр",
    "Ошибка возникает при переходе из первого такта во второй. Какой фрагмент повторять?~Конец первого и начало второго~Только первый звук пьесы~Только последний такт пьесы"
  ],
  [
    "GuidedReading",
    "READ_SOLO",
    1,
    "Что делать при полной попытке?~Сохранять пульс~Останавливаться на каждой ошибке~Менять размер",
    "В незнакомой записи пропущена одна нота, но ты ещё знаешь своё место. Как продолжить первую полную попытку?~Перейти к следующей ноте по пульсу~Начать пьесу сначала~Остановиться для долгого разбора"
  ],
  [
    "GuidedCreativity",
    "CREATE_MOTIF",
    1,
    "Что сохранить в варианте?~Ритм~Номер клавиши~Тембр",
    "Исходный мотив: две восьмые и три четверти. Ты меняешь высоты, но хочешь сохранить ритмический рисунок. Что оставить?~Две восьмые и три четверти в том же порядке~Пять одинаковых четвертей~Одну целую ноту"
  ],
  [
    "GuidedCreativity",
    "CREATE_MELODY",
    1,
    "Какой звук здесь завершает фразу?~C4~D4~G4",
    "Ты сочинил фразу в до мажоре и хочешь спокойного завершения на тонике. Какой звук подходит?~C4~D4~G4"
  ],
  [
    "GuidedCreativity",
    "CREATE_QA",
    1,
    "Где завершается ответ здесь?~C4~G4~F4",
    "Вопрос в до мажоре заканчивается G4. Как завершить изученный ответ, чтобы создать ощущение возвращения к тонике?~C4~G4~F4"
  ],
  [
    "GuidedCreativity",
    "CREATE_VARIATION",
    0,
    "Какая высота изменилась?~Последняя~Первая~Вторая",
    "Исходник C4 E4 G4 E4, вариант C4 E4 G4 C4. Что изменилось при сохранении четвертей?~Последняя высота~Первая высота~Все длительности"
  ],
  [
    "GuidedCreativity",
    "CREATE_PENTA",
    1,
    "Какая ступень исключена?~Четвёртая~Первая~Вторая",
    "Из гаммы C D E F G A B нужно получить до-мажорную пентатонику. Какие две ноты убрать?~F и B~C и G~D и A"
  ],
  [
    "GuidedCreativity",
    "CREATE_BLUES",
    1,
    "Между какими клавишами Gb?~F и G~C и D~A и B",
    "Ты играешь F4, затем блюзовую пониженную пятую ступень до минора, затем G4. Какую клавишу сыграть посередине?~G♭4~E♭4~B♭4"
  ],
  [
    "GuidedCreativity",
    "CREATE_IMPROV",
    1,
    "Что продолжается во время паузы?~Пульс~Звук ноты~Давление на клавишу",
    "В импровизации 4/4 ты сыграл две четверти и решил оставить четвертную паузу. Когда может начаться следующая нота?~На четвёртой доле~На третьей доле~Только после остановки метронома"
  ],
  [
    "GuidedCreativity",
    "CREATE_FORM",
    1,
    "Что может создать контраст?~Другой ритм~Только название~Цвет экрана",
    "Раздел A состоит из четырёх четвертей. Как получить контрастный B, сохранив размер 4/4?~Сыграть половинную и две четверти~Скопировать A без изменений~Переименовать A в B без изменений"
  ],
  [
    "GuidedCreativity",
    "CREATE_ARR",
    1,
    "Какой голос обычно ниже?~Бас~Мелодия всегда~Метроном",
    "Правая играет аккорды C и G по тактам. Какие басовые опоры из примера подойдут левой?~C3 и G3~D4 и F4~Обе ноты E5"
  ],
  [
    "GuidedCreativity",
    "CREATE_SONG",
    1,
    "Что такое черновик?~Первая версия~Готовый концерт~Тембр",
    "Для черновика A–A–B–A уже готовы два разных мотива A и B. Как расположить их в четырёх тактах?~A A B A~A B B B~B A B B"
  ],
  [
    "GuidedConcert",
    "CON_SELECT",
    0,
    "Главный критерий выбора?~Посильная сложность~Известность автора~Максимальная скорость",
    "Для первого мини-концерта одна короткая пьеса получается уверенно, другая требует недоступной скорости. Какую выбрать?~Ту, которую можешь уверенно исполнить~Самую быструю~Только более известную"
  ],
  [
    "GuidedConcert",
    "CON_ANALYZE",
    0,
    "Что обозначает нижняя цифра?~Единицу длительности~Число рук~Громкость",
    "В концертной пьесе указан размер 3/4. В одном такте уже есть половинная нота. Сколько четвертных долей осталось?~Одна~Две~Три"
  ],
  [
    "GuidedConcert",
    "CON_PLAN",
    1,
    "Что сделать после отработки?~Вернуть в целое~Забыть переход~Сменить тональность",
    "По отдельности оба такта получаются, но переход между ними сбивается. Как построить следующую тренировку?~Повторить конец первого и начало второго, затем соединить~Играть только первый такт~Пропускать переход"
  ],
  [
    "GuidedConcert",
    "CON_TECH",
    0,
    "Какими должны быть кисти?~Свободными~Постоянно напряжёнными~Неподвижно зажатыми",
    "В этюде подряд стоят две G4. Как получить две отдельные MIDI-атаки без зажатой кисти?~Отпустить G4 и нажать снова~Держать G4 всё время~Давить сильнее на удерживаемую клавишу"
  ],
  [
    "GuidedConcert",
    "CON_EXPRESS",
    0,
    "Что сохранить при выделении цели?~Длительности и пульс~Только громкость~Номер тембра",
    "Ты хочешь выделить вершину фразы G4, не меняя записанный ритм. Как сыграть?~Мягко выделить G4 и сохранить длительности~Ускорить все предыдущие ноты~Заменить G4 другой высотой"
  ],
  [
    "GuidedConcert",
    "CON_MEMORY",
    1,
    "Что назвать перед новым началом?~Первую ноту~Номер телефона~Цвет клавиши",
    "Ты можешь сыграть пьесу только с самого начала. Как укрепить память?~Тренировать независимое начало с опорных точек~Всегда начинать с первого такта~Увеличить скорость"
  ],
  [
    "GuidedConcert",
    "CON_FLOW",
    1,
    "Нужно ли втискивать все пропущенные ноты?~Нет~Да~Только с педалью",
    "На концертной попытке потерял место, но узнаёшь начало следующего такта. Как восстановиться?~Продолжить с ближайшей знакомой опоры по пульсу~Быстро сыграть все пропущенные ноты~Остановиться и начать всю пьесу сначала"
  ],
  [
    "GuidedConcert",
    "CON_RECORD",
    0,
    "Запись телефона и WK-240 одинаковы?~Нет~Всегда~Только с педалью",
    "На Casio нет заведомо свободной ячейки, но нужно записать пробное исполнение. Как не потерять старые записи?~Записать звучание телефоном~Начать запись поверх старой~Удалить все песни"
  ],
  [
    "GuidedConcert",
    "CON_REHEARSE",
    0,
    "Что проверить для MIDI?~Соединение~Цвет стойки~Номер пьесы",
    "Перед MIDI-репетицией кабель подключён, но клавиша и педаль удерживаются. Что сделать до старта?~Проверить соединение и отпустить клавишу и педаль~Начать с удерживаемой педалью~Изменить тембр на случайный"
  ],
  [
    "GuidedConcert",
    "CON_FINAL",
    1,
    "Компенсирует ли хорошая игра слабый слуховой результат?~Нет~Да~Только в мажоре",
    "В финале чтение с листа пройдено уверенно, а слуховая фаза не пройдена. Что нужно сделать?~Отдельно доработать и пройти слуховую фазу~Заменить её высоким баллом чтения~Игнорировать результат слуха"
  ]
]
for file,skill,i,old,new in changes:
    p=core/(file+".kt")
    s=p.read_text(encoding="utf-8")
    marker='unit(Skill.'+skill+',"""'
    start=s.index(marker)+len(marker)
    end=s.index('"""',start)
    lines=s[start:end].splitlines(keepends=True)
    rows=[j for j,line in enumerate(lines) if len(line.rstrip("\r\n").split("|"))==7]
    assert len(rows)==4,(skill,rows)
    j=rows[i]
    line=lines[j]
    parts=line.rstrip("\r\n").split("|")
    assert parts[4]==old,(skill,i,parts[4])
    assert len(new.split("~"))==4
    parts[4]=new
    lines[j]="|".join(parts)+line[len(line.rstrip("\r\n")):]
    p.write_text(s[:start]+"".join(lines)+s[end:],encoding="utf-8")

test=root/"tests/CoreTest.kt"
s=test.read_text(encoding="utf-8")
idx=s.rfind("    println(")
assert idx>0
s=s[:idx]+'''    val revisedReadingCreativeConcertChecks=listOf(
        Triple(Skill.READ_FAST,1,"В первом промежутке"),
        Triple(Skill.READ_GROUP,1,"Узнать повтор уже прочитанного рисунка"),
        Triple(Skill.READ_AHEAD,1,"На её долю"),
        Triple(Skill.READ_CHORDS,1,"Первое обращение"),
        Triple(Skill.READ_RHYTHM,1,"На третьей"),
        Triple(Skill.READ_ANALYZE,1,"C4 и G4"),
        Triple(Skill.READ_CLASSIC,1,"На следующей первой доле"),
        Triple(Skill.READ_STYLE,0,"На первые"),
        Triple(Skill.READ_LOOP,1,"Конец первого и начало второго"),
        Triple(Skill.READ_SOLO,1,"Перейти к следующей ноте по пульсу"),
        Triple(Skill.CREATE_MOTIF,1,"Две восьмые и три четверти в том же порядке"),
        Triple(Skill.CREATE_MELODY,1,"C4"),
        Triple(Skill.CREATE_QA,1,"C4"),
        Triple(Skill.CREATE_VARIATION,0,"Последняя высота"),
        Triple(Skill.CREATE_PENTA,1,"F и B"),
        Triple(Skill.CREATE_BLUES,1,"G♭4"),
        Triple(Skill.CREATE_IMPROV,1,"На четвёртой доле"),
        Triple(Skill.CREATE_FORM,1,"Сыграть половинную и две четверти"),
        Triple(Skill.CREATE_ARR,1,"C3 и G3"),
        Triple(Skill.CREATE_SONG,1,"A A B A"),
        Triple(Skill.CON_SELECT,0,"Ту, которую можешь уверенно исполнить"),
        Triple(Skill.CON_ANALYZE,0,"Одна"),
        Triple(Skill.CON_PLAN,1,"Повторить конец первого и начало второго, затем соединить"),
        Triple(Skill.CON_TECH,0,"Отпустить G4 и нажать снова"),
        Triple(Skill.CON_EXPRESS,0,"Мягко выделить G4 и сохранить длительности"),
        Triple(Skill.CON_MEMORY,1,"Тренировать независимое начало с опорных точек"),
        Triple(Skill.CON_FLOW,1,"Продолжить с ближайшей знакомой опоры по пульсу"),
        Triple(Skill.CON_RECORD,0,"Записать звучание телефоном"),
        Triple(Skill.CON_REHEARSE,0,"Проверить соединение и отпустить клавишу и педаль"),
        Triple(Skill.CON_FINAL,1,"Отдельно доработать и пройти слуховую фазу")
    )
    for((skill,i,answer) in revisedReadingCreativeConcertChecks){
        val step=GuidedCourse.lessons.getValue(skill)[i]
        ok(step.check.answer==answer,"applied reading/creative/concert check "+skill.name)
        ok(step.check.explanation==step.remember&&step.check.id=="guided_"+skill.name+"_"+(i+1)+"_check","reading/creative/concert provenance "+skill.name)
        ok(GuidedCourse.exam(skill,Random(58)).any{it.id==step.check.id&&it.answer==answer},"updated reading/creative/concert exam "+skill.name)
    }
    val auditedSkills=(revisedChecks.keys + revisedNotationChecks.map{it.first} +
        revisedHandsHarmonyChecks.map{it.first} + revisedExpressionCasioChecks.map{it.first} +
        revisedReadingCreativeConcertChecks.map{it.first}).toSet()
    ok(GuidedCourse.lessons.getValue(Skill.POSTURE)[1].check.answer=="Освободить запястье и слегка округлить пальцы","applied posture check")
    ok((auditedSkills+Skill.POSTURE)==GuidedCourse.lessons.keys,"all 120 lessons with revised applied questions")
'''+s[idx:]
# The JVM limits bytecode per method to 64 KiB. Move the complete
# applied-question audit out of the oversized legacy main function.
start=s.index("    val revisedChecks=mapOf(")
end=s.rfind("    println(")
assert 0<start<end
audit=s[start:end]
s=s[:start]+"    auditAppliedCourse { condition,message -> ok(condition,message) }\n"+s[end:]
s+="\nprivate fun auditAppliedCourse(ok:(Boolean,String)->Unit){\n"+audit+"}\n"
test.write_text(s,encoding="utf-8")
gradle=root/"app/build.gradle.kts"
patch(gradle,'versionName = "3.8.31-expression-audit"','versionName = "3.8.32-course-review"')
patch(gradle,"versionCode = 57","versionCode = 58")
print("3.8.32: 30 applied reading, creative and concert checks, plus posture; all 120 lessons covered.")
