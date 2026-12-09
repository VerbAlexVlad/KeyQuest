# KEY QUEST — состояние проекта

Обновлено: 8 декабря 2026 года.

## Проверенная на устройстве версия 3.8.10
- Пользователь 8 декабря 2026 подтвердил все шесть проверок, включая повторное прохождение после ошибки и сохранение прогресса. CI run 47985257963 успешен. APK: https://github.com/VerbAlexVlad/KeyQuest/actions/runs/47985257963/artifacts/16134790910

## Предыдущая проверенная базовая версия
- 3.8.8-art-fixB (versionCode 34).
- Успешный GitHub Actions run 47982724573, commit 18f047de4777c94265ad9dc9cc38a8c4aca77b30.
- APK: https://github.com/VerbAlexVlad/KeyQuest/actions/runs/47982724573/artifacts/16131994475
- Успешная CI-сборка не заменяет проверку интерфейса и MIDI на реальном Android/Casio WK-240.

## Пакет №7 — 3.8.9-art-batch07
- 10 иллюстраций для уроков 51–60: трезвучия, мажор, минор, изменённые трезвучия, обращения, функции, последовательности, септаккорд, арпеджио, сопровождение.
- В каждой иллюстрации нотный стан и точные клавиши; для последовательных звуков порядок указан нотами.
- SHA-256 архива: 7a8fc9b4272df83fee78a91f1db6a6e364cb2baf6d8302580392f1c525bdd48c
- Подключение: загрузить KeyQuest-art-batch07.zip без распаковки в корень репозитория. CI автоматически применит overlay и hotfix 3.8.10. Без архива CI соберёт 3.8.10 без пакета 07.
- Статус: архив загружен, сборка 3.8.10 с пакетом 07 успешна.
- Действующие учебные материалы, идентификаторы, зачёты и MIDI-логика не изменены.

## Срочное исправление 3.8.10 (versionCode 36)
- Пользователь сообщил о вылете после ошибки в тесте и невозможности повторного запуска.
- Academy.record сохраняет guided ID в Mastery.errors, а AcademyCodec.decode допускает только Academy.bank(s).
- Hotfix добавляет GuidedCourse.bank(s) к разрешённым идентификаторам; схема 1, история, XP, ошибки и практические зачёты не сбрасываются. Неизвестные ID остаются ошибкой валидации.
- Добавлены инструментальные тесты записи ошибочного ответа, повторного открытия Progress, backup/restore, повторного успешного зачёта, round-trip для всех guided уроков и отклонения неизвестного ID.
- Сборка всегда включает hotfix; пакет 07 уже загружен пользователем. Устанавливать поверх прежнего APK с тем же ключом и applicationId; не удалять приложение.
- Статус: исходники, CI и пользовательская проверка на устройстве подтверждены. Инструментальные тесты в текущем CI компилируются, но не исполняются на эмуляторе.

## Пакет №8 — 3.8.11
- CI завершён успешно: run 47987256656; APK https://github.com/VerbAlexVlad/KeyQuest/actions/runs/47987256656/artifacts/16135546558
- Иллюстрации: https://github.com/VerbAlexVlad/KeyQuest/actions/runs/47987256656/artifacts/16135208705 . Проверка на Android не подтверждена.

## Пакет №9 — 3.8.12
- 10 иллюстраций уроков 71–80; новые точные схемы на существующем фоне. См. docs/ART_BATCH09.md.
- Сохранены предыдущие пакеты и исправление профиля. CI успешен: run 47990262312, APK https://github.com/VerbAlexVlad/KeyQuest/actions/runs/47990262312/artifacts/16137195445 ; изображения https://github.com/VerbAlexVlad/KeyQuest/actions/runs/47990262312/artifacts/16135124909 . Проверка устройства не подтверждена.

## Мир 9 — 3.8.13
- 40 блоков, 80 вопросов, 40 оригинальных схем WK-240. См. docs/GUIDED_WORLD_9.md.
- Сохранены прежние требования практики и hotfix. CI успешен: run 47992338518, APK https://github.com/VerbAlexVlad/KeyQuest/actions/runs/47992338518/artifacts/16137242886 ; схемы https://github.com/VerbAlexVlad/KeyQuest/actions/runs/47992338518/artifacts/16137671140 . Проверка устройства не подтверждена.

## Мир 10 — 3.8.14
- 40 блоков, 80 вопросов, 40 новых нотных схем. Сохранены шесть обязательных практических зачётов и четыре урока без них. См. docs/GUIDED_WORLD_10.md.
- Всего 100 guided уроков, 400 блоков, 800 основных вопросов. CI успешен: run 47993949316, APK https://github.com/VerbAlexVlad/KeyQuest/actions/runs/47993949316/artifacts/16136769755 ; схемы https://github.com/VerbAlexVlad/KeyQuest/actions/runs/47993949316/artifacts/16137324222 . Проверка устройства не подтверждена.

## Мир 11 — 3.8.15
- 40 блоков, 80 вопросов, 40 нотных карточек. CI успешен: run 47995182297; APK https://github.com/VerbAlexVlad/KeyQuest/actions/runs/47995182297/artifacts/16137759776 ; карточки https://github.com/VerbAlexVlad/KeyQuest/actions/runs/47995182297/artifacts/16137184927 . Проверка устройства не подтверждена.

## Мир 12 — 3.8.16
- 40 новых блоков, 80 вопросов, 40 нотных карточек; полный guided курс 120 уроков, 480 блоков, 960 основных вопросов. См. docs/GUIDED_WORLD_12.md.
- Сохранены три практических зачёта и исходный финальный экзамен. CI успешен: run 47997943041; APK https://github.com/VerbAlexVlad/KeyQuest/actions/runs/47997943041/artifacts/16140076672 ; карточки https://github.com/VerbAlexVlad/KeyQuest/actions/runs/47997943041/artifacts/16139048866 . Проверка устройства не подтверждена.

## 3.8.17 — комплексный аудит (первый этап)
- Исправлен возврат после неудачного теста: выбирается самый ранний ошибочный шаг по порядку урока независимо от перемешивания вопросов; курсор сохраняется сразу после успешной записи результата. Схема профиля и ID не изменены.
- Добавлены проверки всех 120 уроков: полнота полей, четыре блока и восемь вопросов, уникальность вариантов, один правильный вариант, 16 вариантов перемешивания итогового теста на урок, возврат к каждому ошибочному шагу.
- Инструментальный тест кодека теперь включает все 960 guided ID, вместе с прежними ID. Существующий тест ошибки, переоткрытия и повторного зачёта сохранён.
- CI дополнен исполнением Android instrumentation на эмуляторе API 34 после сборки и lint. Отчёты тестов входят в build-diagnostics. Запуск 47998436211: https://github.com/VerbAlexVlad/KeyQuest/actions/runs/47998436211 . Core checks и APK успешны; APK https://github.com/VerbAlexVlad/KeyQuest/actions/runs/47998436211/artifacts/16139994223 . Lint успешен. На Android API 34 исполнено 17 тестов, 15 прошли, два не прошли: NavigationInstrumentedTest.principalScreensOpenAndReturn (Home button: Карта 12 миров) и NotationInstrumentedTest.denseScoreCanScrollAndDraw. Причины требуют проверки исходников; не считать весь CI успешным.
- CI 3.8.16: https://github.com/VerbAlexVlad/KeyQuest/actions/runs/47997943041 . Последний подтверждённый на устройстве APK — 3.8.10; проверка реального Casio и UI остаётся отдельной задачей.

## 3.8.18 — сохранение позиции и навигация
- В guided_v3 добавлен независимый active_<skill> маркер. Старые ненулевые курсоры автоматически распознаются, ключи сохранения прежние. Активный первый шаг (0) отличим от не начатого урока. Итоги (4) также сохраняются.
- Уже зачтённый урок предлагает продолжить незавершённое повторение либо начать заново; обязательная практика по-прежнему доступна. Успешный итог завершает активную сессию. Возврат на предыдущие шаги не уменьшает пройденную позицию.
- Из объяснения, мини-проверки и итогов можно вернуться к началу урока без сброса; из начала — в его мир.
- Добавлены Android-тесты GuidedResumeTest для всех 120 уроков, первого шага, итогов, независимости курсоров, границ и совместимости старых данных. Тестируется повторное чтение SharedPreferences, а не физическое выключение устройства или весь UI.
- Формат резервной копии и синхронизация курсоров между устройствами не изменены; локальные курсоры остаются в guided_v3. Не обещать перенос позиции через backup без отдельной реализации.
- CI 47998877039: https://github.com/VerbAlexVlad/KeyQuest/actions/runs/47998877039 . APK, core checks и lint успешны: https://github.com/VerbAlexVlad/KeyQuest/actions/runs/47998877039/artifacts/16138859876 ; instrumentation ещё не завершён. Проверка реального устройства необходима.

## 3.8.19 — резервная копия профиля и активных уроков
- GuidedResume хранит карту активных позиций в ключе guided_resume основного файла профиля. Однократная миграция из guided_v3 сохраняет прежний курсор и маркер, включая активный шаг 0. Пустая карта предотвращает повторный перенос старой позиции после завершения или восстановления.
- Backup schema 2 экспортирует позиции вместе с прежними данными. Импорт принимает schema 1 и 2. Schema 1 не содержит позиции: при восстановлении позиции очищаются, зачёты и история из файла восстанавливаются штатно. Старое приложение не поддерживает schema 2.
- Все данные валидируются до единственного commit редактора профиля. Отклоняются неизвестные уроки, дробные, строковые и выходящие за диапазон шаги; существующий профиль при ошибке валидации не заменяется. Схемы AcademyCodec/GameCodec и ID не изменены.
- Добавлены instrumentation-проверки полного round-trip 120 позиций, первого шага, старой копии, отсутствия повторной миграции и пяти некорректных вариантов. Реальные тесты ещё не подтверждены.
- CI 47999581731: https://github.com/VerbAlexVlad/KeyQuest/actions/runs/47999581731 . Сборка запущена.
 
## Результаты CI 3.8.18 и 3.8.19
- 3.8.18: 17 из 19 instrumentation тестов прошли; APK, core и lint успешны. Те же две ошибки навигации и партитуры.
- 3.8.19: 19 из 21 instrumentation тестов прошли, включая новые тесты backup; APK, core и lint успешны. Полный CI не зелёный. APK: https://github.com/VerbAlexVlad/KeyQuest/actions/runs/47999581731/artifacts/16141370768
 
## 3.8.20 — навигация и партитура (versionCode 46)
- Исходный NavigationInstrumentedTest проверял кнопки RC1, удалённые при переходе к четырём вкладкам в v3. Новый тест нажимает доступные родительские элементы вкладок по contentDescription, проверяет выбранный раздел, открытие пяти вложенных маршрутов и возврат. UI навигации не переписывался.
- ScoreView больше не присваивает ширину дочернего элемента после layout: ScoreCanvas вычисляет естественную ширину в onMeasure по высоте, пропорциям партитуры и zoom. HorizontalScrollView с fillViewport растягивает короткую партитуру, не сжимая широкую. Данные нот, MIDI и идентификаторы не изменены.
- Усилен тест: первый layout без повторного измерения, границы прокрутки, обе стороны, изменение высоты, широкая область. Причина конкретного падения окончательно подтверждается только повторным Android CI.
- Исходники: overlays/v46/apply.py (8a56df719233d8e981a0b31139cae13e08644ed6), workflow 92921dc2448fd5ba803f70503854f5cbf0b5ca26. CI 48000742356: https://github.com/VerbAlexVlad/KeyQuest/actions/runs/48000742356 CI завершён успешно: APK, core checks, lint и Android instrumentation, включая обе ранее падавшие проверки. APK: https://github.com/VerbAlexVlad/KeyQuest/actions/runs/48000742356/artifacts/16141706476 .
 
## Следующая работа
Подтвердить CI 3.8.20, включая обе ранее падавшие проверки. Затем аудит последовательности открытия уроков, проверка содержимого и RPG/визуальная полировка. Не менять существующие ID и зачёты. Последняя проверенная пользователем на телефоне версия 3.8.10.

## 3.8.21 — аудит прохождения (versionCode 47)
- Добавлен сквозной Android-тест: 120 уроков, 12 миров, реальные сохранения теоретических зачётов через Progress, отсутствие автоматических практических зачётов и побед над боссами, резервная копия, происхождение вопросов боссов.
- Навигационный тест проходит все 12 миров вперёд и назад и проверяет крайние стрелки. Учебные ID, требования, награды и данные профиля не изменены.
- Это расширение тестов, не подтверждение прохождения. Положительные MIDI-зачёты, начисление наград за реальные победы и работа на Casio требуют отдельного теста. CI 3.8.21 ещё не подтверждён.

## Результат 3.8.21
- Run 48002542694: APK, core checks, lint и компиляция instrumentation успешны; 21/22 Android-тестов прошли. Сквозная теория всех 120 уроков и резервное копирование прошли. Единственная ошибка: NavigationInstrumentedTest ожидал отдельный текст «Мир 1 из 12», хотя с v33 это префикс объединённой строки прогресса. Переходы ещё нужно подтвердить повторным CI.

## 3.8.22 — аудит игровой кампании (versionCode 48)
- Исправлено ожидание заголовка в тесте навигации. Все 12 миров и крайние стрелки проверяются по актуальному интерфейсу.
- Новый Android-тест проходит 120 уроков и 36 боссов через Progress, моделируя результаты практики; проверяет порог 84/85, источник MIDI, сохранение лучшего результата, блокировку босса, отсутствие награды за поражение, единовременную выдачу XP, повторные победы и неудачи, финальный ранг, достижения, статус всех миров, backup/restore.
- Физический MIDI, фактическое исполнение упражнений, полноценный UI прохождения боссов не проверены. Учебные ID, профиль, правила наград и производственная логика не менялись. CI 3.8.22 пока не подтверждён.

## Результат 3.8.22
- CI 48004330331 завершён успешно: сборка, core checks, lint и Android instrumentation. APK: https://github.com/VerbAlexVlad/KeyQuest/actions/runs/48004330331/artifacts/16141624820 . Физический WK-240 ещё не проверен.

## 3.8.23 — аудит MIDI (versionCode 49)
- Выделен MidiStreamReceiver из MidiLink без изменения правил подключения, generation, выбора порта или доставки событий на главный поток. Проверяется тот же receiver, который подключается к Android MIDI-порту.
- Core: все разбиения тестового потока на два пакета, побайтная подача, running status, realtime, system common, SysEx, смена канала, reset, границы массива; распознанные NoteOn передаются в Quiz, NoteOff не засчитываются.
- Android: offset/count, timestamp и fallback, flush; синтетические нажатия/отпускания всех 76 клавиш, velocity, CC64, независимость MIDI-каналов при CC123. Добавлены два instrumentation-теста.
- Учебные ID, зачёты, профиль и игровая логика не менялись. Не проверены USB/OTG на физическом устройстве, реальный обмен с Casio, задержка и полный UI практики. CI 3.8.23 ещё не подтверждён.

## 3.8.24 — защита от ложных MIDI-зачётов (versionCode 50)
- Повторные NoteOn удерживаемой высоты, включая дубли с другого канала, больше не продвигают однонотные задания и калибровку. Физическое отпускание позволяет повторить ноту даже с педалью. Сырые события по-прежнему поступают в аккорды, ритм и студию.
- CC120/123 очищают только соответствующий канал в проверке аккорда; потеря части удерживаемых нот делает группу ошибочной. Сброс другого канала не прерывает правильный аккорд.
- Flush Android MIDI инвалидирует активное соединение через обработчик отключения; требуется повторное подключение. При сворачивании очищается экранная индикация удерживаемых клавиш.
- Добавлены core-регрессии повторных нажатий, канального сброса, аккордов и педали, а также проверка flush callback в Android receiver. CI и реальные USB-MIDI на Casio WK-240 пока не подтверждены. Физическую задержку и поведение конкретного телефона проверить отдельно.
- ID, схема профиля, XP и пороги не изменены. 3.8.23 сохранена как предыдущая версия.

## Результаты CI 3.8.23 и 3.8.24
- 3.8.23: run 48006436532 завершён успешно.
- 3.8.24: run 48006904131 завершён успешно: core checks, APK, lint, Android instrumentation на API 34. APK: https://github.com/VerbAlexVlad/KeyQuest/actions/runs/48006904131/artifacts/16144416121 . Реальный USB-MIDI и задержка на WK-240 не проверены.

## 3.8.25 — аудит оценки длительности (versionCode 51)
- TimingReport использует прежний допуск max(120 мс, 25% длительности), ограниченный половиной ожидаемой длительности. Нулевая или отрицательная длительность не засчитывается. Для быстрых шестнадцатых при 200 BPM (75 мс) допуск теперь 37 мс вместо 120 мс. Это осознанное изменение правила оценки, применяемое также к полифонии и выразительности.
- Добавлены core-проверки границ допуска, отсутствия отпускания, калибровки, пропуска и лишней ноты, идеального исполнения всех Patterns.all на шести темпах, прежнего допуска для четвертной при 120 BPM. CI пока не подтверждён.
- Пороги зачёта, XP, ID и формат профиля не изменены. Следом отдельно проверить сопоставление ритма, выразительность, полифонию и фактический UI практики. Последняя проверенная пользователем на телефоне версия 3.8.10.


## Результат 3.8.56
- CI 48191258512 завершён успешно; isolated preview APK: https://github.com/VerbAlexVlad/KeyQuest/actions/runs/48191258512/artifacts/16231029528 . Реальное устройство не проверено.

## 3.8.57 — персональные рекомендации (versionCode 83)
- PracticeCoach предлагает до двух конкретных упражнений по самым низким реально измеренным компонентам (<85%), без изменения алгоритмов оценки, наград и ID. Общий блок применяется к отчётам ритма, чтения, двух рук, выразительности и соответствующих фаз боссов.
- В истории выразительных упражнений отмечается текущая слабость, встречавшаяся минимум дважды в последних трёх попытках того же упражнения. История не расширяется, новые ключи не добавлены; недостаток данных не интерпретируется как слабость.
- Добавлены instrumentation-тесты ранжирования, границы 85, отсутствующих метрик, окна истории и уже исправленных слабостей. CI и проверка устройства ещё не подтверждены. Сохраняется режим isolated preview; новый APK не является обновлением основной установки.
- Далее: маршрут повторения по реальным ошибкам и доступным урокам с учётом уже открытых навыков.


## 3.8.58 — маршрут по сохранённым ошибкам (versionCode 84)
- Вкладка «Практика» дополнена кнопкой «Маршрут по моим ошибкам». Старый личный план сохранён.
- Из доступных уроков отбираются реальные известные ID из Mastery.errors; ошибки двух guided-вопросов одного шага объединяются. Старые вопросы показываются отдельно, неизвестные игнорируются. До шести карточек по числу ошибок. Это счётчики сохранённых ошибок, не обещание, что все ошибки ещё актуальны.
- Карточка показывает объяснение, правило, действие и скрытый ответ. Просмотр не записывает зачёт, XP или курсор. Обычный урок открывается штатным маршрутом.
- До трёх практических рекомендаций по самым слабым компонентам последней сохранённой попытки выразительных упражнений с доступным и теоретически зачтённым уроком. История ритма/чтения/двух рук пока не хранится в PracticeHistory.
- Добавлены instrumentation-тесты группировки, сортировки, доступности, известных ID и пустого профиля. CI не подтверждён; isolated preview сохраняется. Схема хранения, пороги и ID не изменены.
- Следом: расширение истории практики на ритм, чтение и исполнение двумя руками с раздельными режимами и источниками ввода.


## Результат 3.8.58
- Run 48194621350: APK compilation, core checks, lint and instrumentation compilation successful. 42/43 instrumentation tests passed; ReviewRouteInstrumentedTest used invalid Mastery error count 999 (range 1..100). Preview not uploaded. Fix fixture in v85 without changing profile validation.

## 3.8.59 — история ритма, чтения и этюдов (versionCode 85)
- Отдельное хранилище TimingHistory: до 80 серий, по 20 попыток; серия определяется упражнением, типом, темпом, источником и режимом. Для чтения сравнивается вид упражнения, а не идентичность случайных партитур. Хранятся только пять оценок, без MIDI-событий. Старые баллы выразительности сохранены.
- Регулярные rhythmResult и duoResult записывают отчёт после успешного сохранения основного результата. Боссы и финальные экзамены не записываются в обычную историю. Учитывается фактический темп попытки; отдельно правая, левая, обе партии и режимы метронома. Не меняются награды и расчёт зачётов.
- Новые результаты включаются в существующий маршрут по ошибкам только для связанных доступных уроков с зачтённой теорией. Данные хранятся в schema 2 с отдельным валидируемым ключом, старые копии читаются; более старые сборки могут не принимать копии с новым ключом.
- Добавлены instrumentation-тесты хранения, разделения условий, ограничений и backup/restore. CI и физическое устройство не проверены. Изолированная preview-установка сохраняется.
- Следом: отдельный экран истории занятий с фильтрами и детализацией динамики.


## Результат 3.8.59
- Run 48196806453 failed at compileDebugKotlin, MainActivity.kt:501; suspected duplicate statement separator from v85 overlay. Corrected insertion in v85; CI verification pending. No APK published.

## 3.8.60 — дневник развития (versionCode 86)
- Read-only journal from Practice tab, filters by family and source, series totals and per-attempt score/delta details. Previous stored scores lack timestamps, so no calendar or false daily statistics. Expression history does not preserve tempo. MIDI/onscreen and tempo remain separated in TimingHistory. Existing keys, backup, credit, identifiers unchanged.
- Added read-only history snapshot test; UI and device not yet verified. Isolated preview publishing policy unchanged.


## Результат 3.8.60
- CI 48198245976: core, compilation, lint, Android instrumentation and isolated preview successful. APK: https://github.com/VerbAlexVlad/KeyQuest/actions/runs/48198245976/artifacts/16235546226 . Physical Android/Casio not verified.

## 3.8.61 — календарь практики (versionCode 87)
- ActivityDays stores four counts of saved diagnostic attempts per local calendar date, up to 366 recorded days; history and daily count share one preferences commit. Old attempts not backdated. No duration estimates or lesson/XP credit. Current streak includes yesterday if today empty; best streak limited to retained dates. Week/month are rolling 7/30 days including today.
- Read-only calendar, distribution and per-series score charts; first/last component comparison. New validated schema-2 backup key; old backups import without activity days. Older versions may reject new key. Permanent signing still not configured. Tests for calendar boundaries, streaks, history counting, bounds and backup; CI pending. Physical device not verified.
- Next: actual active practice timing and optional goals, with lifecycle handling; no duration data yet.


## Результат 3.8.61
- CI 48201274894 successful. Temporary Preview APK: https://github.com/VerbAlexVlad/KeyQuest/actions/runs/48201274894/artifacts/16237381715 . User reports Android package conflict installing Preview. Likely different temporary debug certificate; exact installed certificate not yet verified.

## 3.8.62 — постоянная подпись Preview (versionCode 88)
- Separate private PKCS12 key generated on trusted user's PC by tools/setup-preview-signing.ps1, stored in GitHub Secrets with pinned certificate digest. Main signing unchanged. Preview APK is re-signed and verified with apksigner; package ID and fingerprint checked. No temporary-key APK published going forward. CI may complete tests without a distributable APK until Preview key configured. First migration from a previously installed temporary-key Preview requires export/restore or original key; never uninstall main app. No app logic changes except version bump. User must run setup script; connector cannot set secrets. CI and device verification pending. Duration/goals deferred until install issue addressed.


## 3.8.63 — дизайн-система и архитектура карты
- ТЗ пользователя KeyQuest_Design_TZ.zip, вариант 7 второй подборки. Аудит и правила в docs/DESIGN_REWORK.md. QuestDesign: 11 цветов, тёмные фигурные таблички, состояния по существующим зачётам/GuidedResume, нижняя навигация с золотым градиентом для тёмной темы. AcademySceneLayout: черновой контракт относительных координат на холсте 1800×5400; пока не применяется в карте. Инструментальные тесты состояний и масштаба. Текущая карта временно сохранена; новых художественных ресурсов и непрерывной лестницы пока нет. Не изменены учебная логика, MIDI, сохранения. APK зависит от постоянной подписи, настройка отложена пользователем. CI не подтверждён.


## Результат 3.8.63
- CI 48204094321 failed at Kotlin compile: AcademySceneLayout.kt generic declaration `List<Anchor>=` parsed incorrectly. Fixed by calibrated replacement in v90 before compilation.

## 3.8.64 — оригинальная карта музыкальной академии (versionCode 90)
- Generated new continuous art from user-approved design brief (no cropping of reference). Native 724×2172, Lanczos upscale to 1800×5400 WebP; native detail resolution remains 724×2172. User must upload KeyQuest-world01-academy-art.zip (SHA-256 c82230624046107ad65823d287b45a7032c4e055b7d6cb29ab52648df4ccb979) to repository root, not extract. ZIP validated by expected image hash, dimensions and exact members. Absent archive means legacy map stays. New AcademySceneView draws one image with native lesson plaques, measured placement and automatic scroll. Coordinate calibration approximate; UI not yet tested on device. Existing lesson IDs/eligibility, guided resume, star semantics, 12 world arrows and bosses remain. Separate interactive door sprites, in-route bosses, animation and final layout still pending. Signing setup deferred by user; no APK expected until configured. CI pending.


## Результат 3.8.64
- CI 48205561664 completed successfully; map archive had not been uploaded in that commit, so the legacy fallback was tested, not the actual illustrated scene. APK signing deferred.

## 3.8.65 — игровые объекты первого мира (versionCode 91)
- Original generated six transparent WebP assets (three doors, plaque, medallion, star). Static golden illumination is part of the available door art; no animation implemented. Atlas divided into six authored cells, low-alpha background noise cleaned, tightly cropped. Complete pack KeyQuest-world01-academy-pack-v2.zip includes previous background and all six sprites (SHA-256 0f552eb2d7f4ccbb5c1e1d4cfbc70e98524527a7494f93fd2767105a259bfbc3). Upload one pack to repo root; v1 archive no longer required. v91 verifies all exact hashes, dimensions, transparency and manifest. Without pack, existing world-art/legacy fallback remains.
- AcademySpriteArt shares six sampled bitmaps for each scene. AcademyPortalBadge draws actual state-specific doors and numbered medallions; AcademyStarStrip shows real recorded 0–3 stars; ornate plaque with native dynamic title/status. Original click targets and eligibility remain; no changes to learning, MIDI, backups or profile data. Actual map art and layout need UI testing after pack upload. No separate animation, boss integration or other-world redesign yet. APK signing still deferred. CI pending.


## Результат 3.8.65
- CI 48207715314 successful. Complete v2 art archive was not present at this commit; actual illustrated branch not verified. No APK published without signing.

## 3.8.66 — стражи академии на маршруте (versionCode 92)
- Three original transparent portraits in complete KeyQuest-world01-academy-pack-v3.zip (SHA-256 33e5bc2e6e5c6f6737b0e296f4550019e5fbe4aec1f96a71ca0b36b5df18bb8e). Contains all 10 previous/new assets, v3 replaces need for both old archives; strict validation. Existing fallback remains when v3 absent.
- Three native guardian nodes in World 1 scene when v3 portrait art available, no duplicate boss list. Existing BossGallery aliases and challenge IDs preserved. Visual anchor locations are provisional, not verified against actual unlock requirements; Game.eligible is checked again on click, won status from Game.won, existing illustratedBattleIntro and rewards unchanged. Locked nodes explain unavailability. Static glow and green victory ring, not an animated victory sequence. New tests for state, node identity and geometry bounds; no phone/visual verification or APK yet. Actual background/door/boss branches require upload of v3 pack. Other worlds untouched. Next: test actual art branch, refine geometry, then animation and victory feedback.


## Результат 3.8.66
- CI 48209670108 successful (52 instrumentation tests). Logs confirm all three academy art archives absent; only legacy map exercised. Preview APK skipped by signing policy.

## 3.8.67 — магические эффекты академии (versionCode 93)
- Single cosmetic scene paint pass behind native controls: gentle golden focus pulse, six drifting sparks at current lesson, blue/purple crystal glows, golden available-guardian pulse and static green victory halo. No effects for locked guardian nodes. Visual coordinates remain provisional. 20 fps maximum requested cadence; animation gated by attachment, visibility, window focus, visible rectangle, system animator settings (API 26+) and battery saver. Local switch above academy map persists outside progress backup; disabled mode retains static lighting and jumps rather than smoothly auto-scrolls. No new art archive needed; v3 still required for full map. Portal opening and one-shot victory sequence are not implemented in this version. Tests for policy, pulse bounds and expected illustrated branch when art is packaged; no real visual/performance measurements yet. No learning/progress/MIDI changes. CI pending, APK signing deferred.


## Результат 3.8.67
- CI 48211297340 successful; 53 instrumentation tests. Logs confirm no academy artwork archive, so real scene not exercised. APK withheld pending signing.

## 3.8.68 — однократные эффекты изменения прогресса (versionCode 94)
- Session-only AcademyRevealTracker compares actual map snapshots. First scene visit is baseline, identical/reduced progress produces no event; reset when entering Profile (including backup entry). Detect unlock, start/open, new stars and first guardian victory, prioritize victory then earned stars for scroll target. No new storage or awards. Only changes between observed scene visits in same Activity can animate; no offline/restart animation. Portrait/door assets unchanged; v3 pack still required.
- 1050 ms finite ring and sparks, crossfade between real door sprites (not articulated door leaves), staggered earned-star appearance. Motion policy from v93, finish on disable/background after start. Native click targets unchanged. Added snapshot and priority tests. Actual visual layout, timing and performance unverified; signing deferred; CI pending.


## Результат 3.8.68
- CI 48216233361 completed successfully. No claim of visual approval; art archive/signing remain separate blockers.

## 3.8.69 — компактные игровые панели (versionCode 95)
- Shared world HUD across all 12 worlds: framed world title, native previous/next arrows, accurate lesson and victory counts, level and XP from Game, progress to next level from RewardPresentation, existing star milestones via QuestHud. Two compact painted meters; route panel no longer auto-attached as a separate card. Dark navigation now uses small decorative medallions around existing CastleNavIcon symbols, not newly generated raster icons. Light theme retained. Original labels, accessibility, routes and eligibility remain. Header remains in the scrollable body; bottom bar retains existing root placement. Tests added for HUD metrics, bounded star rules and navigation. Actual space savings and appearance need device review. No new art archive, no progress/MIDI changes; full scene still requires v3 archive, APK signing deferred. CI pending.


## Результат 3.8.69
- CI 48218457257 completed successfully. No v3 art archive in repository; no distributable APK in run artifacts.

## 3.8.70 — проверка компоновки и отдельный APK (versionCode 96)
- Measured collision resolver for all 13 native nodes; preserves 1:3 canvas, bounded vertical correction, fallback list under original art if controls cannot fit. Suppresses ambient/reveal effects in fallback; immediate reveal scroll. Synthetic view layout tests at 320/360/480 px, not physical-device visual approval. No new art or progression changes.
- One-off design-check APK path uses unique package suffix per GitHub run/attempt, separate app label and debug certificate, not a Preview/main update. Only publishes after normal checks and verification of all ten actual v3 assets inside APK. Missing pack skips this artifact with warning; user must upload exact v3 zip to root (connector cannot transfer local binary). Permanent signing remains unchanged. Current CI pending. No APK claimed ready.


## Результат 3.8.70
- User tested the illustrated design and rejected visual clutter, blended labels and the mountain scene. v3 uploaded in commit 0f054a0353469f4cecb9d7c2da357173697fed9c; CI 48222323061 success.

## 3.8.71 — карта по новому эталону пользователя
- User explicitly requests exact castle reference style, but sequential order 1 left, 2 lower right, 3 lower left etc. Replace first-world mountain scene with ReferenceCastleRoute when reference pack available. Original screenshot-derived decorative artwork (not screenshot as UI); 17 WebP assets in KeyQuest-castle-reference-pack.zip, SHA-256 184ee5d919f7026b90882ee6637e9adda83c0319a863c48e414aee77e3e88ffc. Lesson number, title, earned stars and locked state runtime. Original header crop, progress scroll/chest, dark background and illustrated side walls, light plaques, nine drawn stair links. Bosses moved below route to avoid clutter. World switching and XP preserved (XP below route); dark nav plain icons on rounded tiles. New map first world only; other worlds retain prior map. No claim of pixel-perfect result; asset cutouts and placement need phone check. No new progress/MIDI rules. Upload new archive to repo root; workflow publishes isolated design-check APK only if all 17 assets verified. Permanent signing still deferred. CI pending.

## 3.8.72 — исправление проверки карты замка (versionCode 98)
- CI 48227792004 for 3.8.71: 56/57 Android tests passed; NavigationInstrumentedTest failed at the stale world number assertion. All 17 reference assets validated against the original SHA-256. No new archive needed.
- Native accessibility description and stable view tags for the compact reference map; branch-aware exact world-title assertions in both directions. Check real lesson counts and meter, earned stars, level/XP, navigation and nonoverlapping staggered nodes. Legacy renderer checks retained. No visual asset, course, MIDI, persistence or signing-key changes.
- Distinct main and isolated reference-castle APK artifact names. Design-check remains a separate installation; not a main APK update. CI and physical device verification pending.

## 3.8.73 — исправление компиляции Android-теста (versionCode 99)
- CI 48232078724: APK and core checks compiled successfully, Android test compilation failed at NavigationInstrumentedTest.kt:82 (unresolved QuestAppearance).
- Verified package declaration in the original source archive: ru.keyquest.core.QuestAppearance. Fully qualified the reference in v98. No test removed or skipped, no artwork, profile, MIDI or signing changes. CI pending.


## 3.8.74 — непрерывная лента миров (versionCode 100)
- По уточнённому ТЗ стартовый экран — непосредственно общая вертикальная лента 12 миров. Все 120 уроков и 36 испытаний в одном ScrollView, без стрелок перелистывания. Учебная домашняя панель больше не используется; существующие вызовы home() ведут к карте.
- Единая верхняя навигация для карты, практики и профиля: Практика, текстовый логотип KEY QUEST (возврат к карте), MIDI, Профиль. Нижнего меню нет. MIDI реагирует на реальное состояние midi.ready при обновлениях MIDI-статуса; нажатие открывает диагностику. Вложенные экраны сохраняют прежнюю защиту записи и возврат домой.
- Общий фон страницы с практикой, 12 полупрозрачных оттенков миров. Сохранены дверные изображения первого мира; остальные — масштабируемые нативные эмблемы. Мини-боссы после требуемых тем, финальные стражи после последней темы. Все 156 этапов, включая стражей, чередуются слева/справа; лестница связывает соседние элементы. Отдельный список стражей убран. Фокус — первый доступный незавершённый этап в порядке ленты (урок или испытание); если таких нет, конец маршрута. Номера уроков 1–120, испытания имеют собственные названия.
- Учебные идентификаторы, правила открытия и зачёта, звёзды, MIDI и сохранения не изменены. Тест навигации обновлён: количество 120/36/12, реальные звёзды, порядок и чередование этапов, единая верхняя навигация и отсутствие старых кнопок.
- Сборка включает overlays/v99/apply.py и RibbonRoute.kt. CI 3.8.74: run 48241460587 запущен, результат и физический внешний вид пока не подтверждены. При успехе изолированный APK для проверки: keyquest-v3874-worlds-home-apk; отдельная установка со свежим прогрессом, не обновление основного приложения. Постоянная подпись основного приложения по прежней политике. Не удалять существующее приложение.
