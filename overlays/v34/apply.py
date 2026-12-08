from pathlib import Path
import shutil,re,json
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
shutil.copyfile("overlays/v34/WkPanelView.kt",app/"WkPanelView.kt")
guide=root/"core/src/main/kotlin/ru/keyquest/core/GuidedCourse.kt"
g=guide.read_text(encoding="utf-8")
# Preserve stable step and question IDs; replace only the explanation, recap and practical action.
# All forty existing guided steps get explicit, concrete actions.
actions={
"SETUP":[
"1. Поставь инструмент на стойку и слегка проверь устойчивость. 2. Сядь по центру. 3. Поставь обе стопы на пол или устойчивую подставку. 4. Подними плечи и спокойно опусти. Проверь, что ничего не качается и тебе удобно.",
"Выполни действия на панели по картинкам выше. Нажми одну белую клавишу и отпусти. Должен звучать обычный рояль, без автоматического ритма и второго тембра.",
"Повтори действия по рисункам. Убедись, что на дисплее в настройке Trans. стоит 00. Вернись к выбору тембра и сыграй одну клавишу.",
"1. Нажми одну белую клавишу без усилия. 2. Отпусти. 3. Повтори ещё два раза. Проверь, что рука не зажата. Если больно, остановись."
],
"POSTURE":[
"1. Сядь на стул. 2. Положи пальцы на клавиши. 3. Посмотри сбоку на предплечье (часть руки от локтя до кисти). 4. Измени высоту стула, если кисть сильно наклонена вверх или вниз.",
"1. Найди пять соседних белых клавиш. 2. Положи на них пальцы правой руки без нажатия. 3. Представь маленький мяч в ладони. 4. Проверь, что пальцы слегка согнуты, запястье не заломлено.",
"1. Положи руку на клавиши. 2. Подними и опусти плечи. 3. Перенеси всю руку немного вправо. 4. Повтори влево. Движение должно быть свободным.",
"1. Сыграй пять соседних белых клавиш по одной, не торопясь. 2. Остановись. 3. Проверь плечи, локти и запястье. 4. Если есть напряжение, расслабь руку и повтори."
],
"SOUND":[
"1. Нажми белую клавишу примерно в середине инструмента. 2. Отпусти. 3. Нажми белую клавишу правее первой. 4. Сравни: второй звук должен быть выше.",
"1. Выбери обычный фортепианный звук. 2. Нажми одну клавишу мягко. 3. Отпусти и нажми ту же клавишу чуть быстрее, не дави силой. При включённой чувствительности второй звук обычно громче; высота та же.",
"Сравни рояль 001 и флейту 303 по инструкции выше. Каждый раз нажимай одну и ту же клавишу и отпускай её перед сменой тембра. Затем верни 001.",
"1. Найди группу из двух чёрных клавиш. 2. Нажми белую слева от неё (до). 3. Найди следующую такую группу справа. 4. Нажми белую слева от неё. Второе до звучит выше."
],
"BLACK":[
"1. Посмотри на чёрные клавиши. 2. Найди две чёрные рядом. 3. Найди следующие три. 4. Повтори в другом месте клавиатуры. Пока играть не нужно.",
"1. Найди две чёрные клавиши рядом. 2. Коснись белой прямо слева от них. 3. Сыграй её и скажи «до». 4. Повтори в трёх местах клавиатуры.",
"1. Найди три чёрные клавиши рядом. 2. Коснись белой сразу слева. 3. Сыграй её и скажи «фа». 4. Повтори в трёх местах.",
"1. Найди фа слева от трёх чёрных. 2. Белая прямо слева от фа — ми. 3. Найди до слева от двух чёрных: белая прямо слева — си. 4. Проверь отсутствие чёрной между каждой парой."
],
"LETTER":[
"1. Найди до слева от двух чёрных. 2. Нажми его и скажи C. 3. Нажми следующие белые: ре — D, ми — E. 4. Повтори без подсказки.",
"1. Найди фа слева от трёх чёрных. 2. Сыграй и скажи F. 3. Белая сразу справа — соль, G. 4. Повтори обе.",
"1. Найди соль. 2. Следующая белая справа — ля, A. 3. Следующая — си, B. 4. Сыграй обе и произнеси буквы.",
"1. Найди до. 2. Сыграй семь белых подряд до си. 3. Назови каждую букву. 4. Сыграй обратно. Проверь себя по рисунку."
],
"KEY":[
"1. Найди группу из двух чёрных, сыграй белую слева (до). 2. Найди группу из трёх чёрных, сыграй белую слева (фа). 3. Повтори в другой части клавиатуры.",
"1. Найди до. 2. Играй по одной белой клавише вправо: до, ре, ми, фа, соль, ля, си. 3. Произнеси названия. 4. Сравни с рисунком.",
"1. Посмотри на схему всех 76 клавиш. 2. Отсчитай 33 клавиши слева, включая и белые, и чёрные. 3. Это C4. 4. При подключённом MIDI проверь номер 60 в диагностике.",
"1. Найди C4 (33-я клавиша слева). 2. Найди следующее до справа, C5. 3. Сыграй обе. 4. Вернись к C4 и сыграй семь белых от до до си."
],
"OCTAVE":[
"1. Найди до. 2. Найди следующее до справа. 3. По очереди нажимай все клавиши между ними, включая чёрные. 4. От первого до до второго получится 12 переходов.",
"1. Найди C4. 2. Сыграй следующее до справа (C5). 3. Сыграй до слева от C4 (C3). 4. Сверь номера: 60, 72 и 48.",
"1. Найди C4 по рисунку. 2. Найди соседнее до слева и справа. 3. Сыграй в порядке C5, C4, C3. 4. Произнеси «вторая, первая, малая».",
"1. Нажми «Послушать пример», если доступно, или сыграй C4. 2. Сыграй C5. 3. Сравни высоту. Не пытайся на слух измерить число герц."
],
"FINGERS":[
"1. Раскрой обе ладони. 2. Покажи большие пальцы: это 1. 3. Покажи указательные: 2. 4. Средние 3, безымянные 4, мизинцы 5. Повтори без рисунка.",
"1. Найди пять белых от до до соль. 2. Положи большой палец правой руки на до, остальные по порядку. 3. Сыграй 1–2–3–4–5 медленно. 4. Отпусти каждую клавишу перед следующей.",
"1. Найди до малой октавы, слева от C4. 2. Положи мизинец левой руки на до, большой на соль. 3. Сыграй 5–4–3–2–1. 4. Повтори обратно.",
"1. Сыграй до–соль правой рукой пальцами 1–2–3–4–5. 2. Сыграй обратно 5–4–3–2–1. 3. Повтори левой рукой зеркально. Не переноси эту схему автоматически на любую мелодию."
],
"EAR":[
"1. Нажми «Послушать пример». 2. Послушай первый и второй звук. 3. Скажи, выше или ниже второй. 4. Повтори, не глядя на клавиши.",
"1. Сыграй низкую белую клавишу чуть громче. 2. Сыграй белую правее тихо. 3. Ответь: какой звук выше? 4. Не ориентируйся на громкость.",
"1. Послушай соль и до из примера. 2. Скажи, куда движется звук. 3. Повтори на инструменте. 4. Не пытайся угадать название неизвестной ноты без опоры.",
"1. Послушай пару звуков. 2. Попробуй тихо напеть направление в удобном регистре. 3. Повтори на клавишах. 4. Если голосу неудобно, просто сравни высоты на слух."
],
"FIRST":[
"1. Найди C4. 2. Сыграй до, ре, ми, фа правой рукой. 3. Затем соль, фа, до. 4. Послушай пример и сравни порядок. Пока не торопись.",
"1. Сыграй до–ре–ми–фа три раза медленно. 2. Сыграй соль–фа–до три раза. 3. Соедини части. 4. Если ошибаешься, повтори только трудное место.",
"1. Настрой метроном на 50 BPM по рисункам выше. 2. Послушай четыре равномерных щелчка. 3. Считай вслух 1–2–3–4. 4. Сыграй по одной ноте на щелчок, последнюю до удержи два щелчка.",
"1. Открой практику этого урока. 2. Прослушай образец. 3. Повтори по нотам в учебном режиме. 4. Для обязательного зачёта подключи Casio и выбери концертный режим. Пальцы проверяй самостоятельно."
]}
# Kotlin string arguments have no embedded unescaped quotes in these four fields.
pat=re.compile(r'(step\(Skill\.([A-Z_]+),(\d+),("(?:\\.|[^"\\])*"),)("(?:\\.|[^"\\])*"),("(?:\\.|[^"\\])*"),("(?:\\.|[^"\\])*")')
def quote(t):return json.dumps(t,ensure_ascii=False)
updated=set()
def repl(m):
    key=m.group(2);n=int(m.group(3))
    if key not in actions:return m.group(0)
    updated.add((key,n))
    explain,remember=m.group(5),m.group(6)
    if (key,n)==("SETUP",2):
        explain=quote("Тембр — это то, какой инструмент ты слышишь. Одна клавиша может звучать как рояль, флейта или гитара. У каждого звука есть свой номер. 001 — номер звука стереорояля. Сейчас настроим именно его.")
        remember=quote("TONE — выбор звука. 001 — стереорояль; вводим 0, 0, 1. SPLIT и LAYER оставляем выключенными, ритм остановлен.")
    if (key,n)==("SETUP",3):
        explain=quote("Транспонирование меняет высоту всех клавиш. Представь, что нажимаешь до, а звучит другая нота. Для наших уроков это не нужно. Настройка Trans. должна показывать 00, то есть нулевой сдвиг.")
        remember=quote("Trans. 00 — обычная высота клавиш. FUNCTION открывает меню, кнопки 4 и 6 выбирают настройку, − и + меняют значение.")
    if (key,n)==("SOUND",3):
        explain=quote("Тембр — окраска звука. Если нажать одну и ту же клавишу, но выбрать другой тембр, услышишь другой инструмент. Сравним рояль 001 и флейту 303.")
        remember=quote("Тембр — окраска звука. TONE выбирает инструмент: 001 — рояль, 303 — флейта.")
    if (key,n)==("FIRST",3):
        explain=quote("Пульс — равномерные удары, как шаги. Метроном — устройство, которое щёлкает через равные промежутки. 50 BPM означает 50 ударов в минуту. Учимся играть вместе со щелчками.")
        remember=quote("50 BPM — 50 долей в минуту. TEMPO меняет скорость, METRONOME включает и выключает щелчки. При ошибке на зачёте сохраняй пульс.")
    return m.group(1)+explain+","+remember+","+quote(actions[key][n-1])
g=pat.sub(repl,g)
assert len(updated)==40,updated
# Two additional immediate formative questions: original exam IDs are unchanged.
guide.write_text(g,encoding="utf-8")

p=app/"MainActivity.kt"
s=p.read_text(encoding="utf-8")
def change(old,new):
    global s
    assert s.count(old)==1,(old[:90],s.count(old))
    s=s.replace(old,new)

# Card padding after assigning a Drawable; Android backgrounds may replace default padding.
change('setPadding(dp(5),dp(5),dp(5),dp(8))','setPadding(dp(14),dp(12),dp(14),dp(14))')
change('add(item,text(if(scenes.size>1)(i+1).toString()+". "+scene.caption else scene.caption,16,white,true),7)',
'''add(item,text(if(scenes.size>1)(i+1).toString()+". "+scene.caption else scene.caption,15,white,true).apply{setPadding(dp(2),dp(3),dp(2),dp(2));setLineSpacing(dp(2).toFloat(),1f)},9)''')
change('guideRow.addView(feedback,LinearLayout.LayoutParams(0,-2,1f))',
'''guideRow.gravity=Gravity.TOP
        guideRow.addView(feedback.apply{setPadding(0,dp(2),dp(3),0);setLineSpacing(dp(2).toFloat(),1f)},LinearLayout.LayoutParams(0,-2,1f).apply{marginStart=dp(12)})''')
change('val words=col().apply{setPadding(dp(7),0,0,0)}','val words=col().apply{setPadding(dp(12),dp(2),dp(3),0)}')
change('val scenes=LessonScenes.scenes(s,index)\n        if(scenes.isNotEmpty())lessonPictures(c,scenes)\n        add(c,text(step.explanation),6)',
'''val scenes=LessonScenes.scenes(s,index)
        val hardware=hardwareSteps(s,index)
        add(c,text(step.explanation,16).apply{setLineSpacing(dp(3).toFloat(),1f)},0)
        if(scenes.isNotEmpty()&&!(s==Skill.SETUP&&index in 1..2))lessonPictures(c,scenes)
        if(hardware.isNotEmpty())hardwarePictures(c,hardware)''')
# Paragraphs and numbered practice steps are rendered as individual lines.
change('add(action,text(step.action));add(action,text("Практикуй на инструменте. Этот шаг не выдаёт MIDI-зачёт.",12,muted))',
'''for(line in step.action.split(Regex(" (?=[2-9]\\\\. )")))add(action,text(line,15).apply{setLineSpacing(dp(2).toFloat(),1f)},4)
        add(action,text("Выполни на инструменте. Приложение не считывает настройки панели.",12,muted),6)''')
# Panel views use actual control arrangement (schematic, not a photograph).
change('    private fun lessonPictures(parent:LinearLayout,scenes:List<VisualScene>){',
'''    private data class PanelAction(val target:String,val title:String,val detail:String,val value:String="001",val display:String="St.GrPno")
    private fun hardwareSteps(s:Skill,index:Int):List<PanelAction>{
        fun a(target:String,title:String,detail:String,value:String="001",display:String="St.GrPno")=PanelAction(target,title,detail,value,display)
        return when {
            s==Skill.SETUP&&index==1->listOf(
                a("TONE","Нажми TONE","Справа от синего дисплея есть столбик из четырёх небольших кнопок. TONE — самая верхняя. Нажми её один раз. Это режим выбора звука."),
                a("0|1","Набери 0, 0, 1","Ещё правее расположен блок с цифрами. Ноль — в левом нижнем углу, единица — прямо над ним. Нажми 0 два раза, затем 1 один раз. ENTER не требуется."),
                a("DISPLAY","Проверь экран","На синем дисплее появятся номер 001 и сокращение St.GrPno. Это стереорояль. Если номер другой, снова нажми TONE и набери 001."),
                a("SPLIT","Убери разделение","SPLIT — первая кнопка нижнего ряда справа от центральной части панели. Если на экране включён индикатор SPLIT, нажми её один раз, чтобы индикатор погас. Если он уже погас, не нажимай."),
                a("LAYER","Убери второй звук","LAYER — соседняя кнопка справа от SPLIT. Если индикатор LAYER включён, нажми её один раз. Если уже выключен, оставь как есть."),
                a("START/STOP|ACCOMP","Останови сопровождение","Слева от дисплея в нижнем ряду найди START/STOP и ACCOMP. Если играет ритм, останови его START/STOP. Если горит ACCOMP, выключи его коротким нажатием ACCOMP. Если всё выключено, ничего не нажимай.")
            )
            s==Skill.SETUP&&index==2->listOf(
                a("FUNCTION","Открой настройку","FUNCTION — крайняя справа кнопка нижнего ряда. Нажми один раз. На дисплее найди Trans. Если открылась другая настройка, кнопками 4 и 6 пролистай до Trans.","00","Trans."),
                a("4|6","Найди Trans.","Цифры 4 и 6 расположены во втором ряду цифрового блока. В меню они работают как стрелки влево и вправо.","00","Trans."),
                a("−|+","Установи 00","Минус и плюс находятся в нижнем ряду рядом с нулём. Если значение больше нуля, нажимай минус; если меньше нуля — плюс. При 00 ничего не меняй.","00","Trans."),
                a("FUNCTION","Выйди из меню","Нажми FUNCTION ещё раз. Затем при необходимости нажми TONE и набери 001.")
            )
            s==Skill.SOUND&&index==2->listOf(
                a("TONE","Выбери рояль","Нажми TONE, затем набери 0, 0, 1. Сыграй одну белую клавишу."),
                a("3|0","Выбери флейту","Нажми TONE. Набери 3, 0, 3 в цифровом блоке. На дисплее ожидается 303 и Flute1. Сыграй ту же клавишу.","303","Flute1"),
                a("0|1","Верни рояль","Нажми TONE и набери 0, 0, 1. Проверь 001 на дисплее.")
            )
            s==Skill.FIRST&&index==2->listOf(
                a("TEMPO","Выбери скорость","Найди пару кнопок TEMPO слева от дисплея. Нажми одну: число темпа начнёт мигать.","050","Tempo"),
                a("0|5","Набери 0, 5, 0","Пока число темпа мигает, нажми цифры 0, 5, 0. Если мигание прекратилось, повтори предыдущий шаг.","050","Tempo"),
                a("METRONOME","Включи щелчки","METRONOME находится в группе кнопок возле ручки громкости. Нажми один раз, послушай равномерные удары. Повторное нажатие остановит метроном.","050","Tempo")
            )
            else->emptyList()
        }
    }
    private fun hardwarePictures(parent:LinearLayout,steps:List<PanelAction>){
        add(parent,text("КУДА НАЖИМАТЬ НА WK-240",13,gold,true),12)
        for((i,step) in steps.withIndex()){
            val item=col().apply{background=CastleSkin.panel(panel,palette.outline,radius=dp(12).toFloat());setPadding(dp(14),dp(12),dp(14),dp(14))}
            add(item,WkPanelView(this,step.target,step.value,step.display),0,194)
            add(item,text((i+1).toString()+". "+step.title,17,gold,true),9)
            add(item,text(step.detail,15).apply{setLineSpacing(dp(2).toFloat(),1f)},5)
            add(parent,item,10)
        }
        add(parent,text("Рисунки показывают расположение органов управления и пример экрана; это не фотография и не данные с подключённого инструмента.",12,muted),8)
    }
    private fun lessonPictures(parent:LinearLayout,scenes:List<VisualScene>){''')
# Highlight questions and require an immediate check of the newly taught 001 meaning.
change('private fun guidedQuestion(s:Skill,index:Int,options:List<String>){\n        val steps=GuidedCourse.lessons.getValue(s);val step=steps[index];val q=step.practice',
'''private fun guidedQuestion(s:Skill,index:Int,options:List<String>,extra:Int=0){
        val steps=GuidedCourse.lessons.getValue(s);val step=steps[index]
        val follow=if(s==Skill.SETUP&&index==1)listOf(
            Item("guided_SETUP_2_number",s,"Что означает номер 001?",listOf("Тембр стереорояля","Темп 1 BPM","Номер клавиши"),"Тембр стереорояля","001 — это номер звука стереорояля."),
            Item("guided_SETUP_2_digits",s,"Какие цифры нужно нажать, чтобы выбрать 001?",listOf("0, 0, 1","1, 0, 0","1, 1, 1"),"0, 0, 1","Набираем три цифры на цифровом блоке: 0, 0, 1.")
        ) else emptyList()
        val q=if(extra==0)step.practice else follow[extra-1]''')
change('text=if(index+1==steps.size)"Итоги урока" else "Следующий шаг";isAllCaps=false;',
'''text=if(extra<follow.size)"Ещё один вопрос" else if(index+1==steps.size)"Итоги урока" else "Следующий шаг";isAllCaps=false;''')
change('if(correct){guidedSave(s,maxOf(guidedCursor(s),index+1));if(index+1==steps.size)guidedSummary(s)else guidedExplain(s,index+1)}',
'''if(correct){if(extra<follow.size){guidedQuestion(s,index,follow[extra].options.shuffled(),extra+1)}else{guidedSave(s,maxOf(guidedCursor(s),index+1));if(index+1==steps.size)guidedSummary(s)else guidedExplain(s,index+1)}}''')
change('feedback.text=if(correct)"Верно!\\n"+step.remember else "Пока нет.\\n"+step.remember+"\\nПопробуй ещё раз."',
'''feedback.text=if(correct)"Верно!\\n"+q.explanation else "Пока нет.\\n"+q.explanation+"\\nПопробуй ещё раз."''')
p.write_text(s,encoding="utf-8")
gradle=root/"app/build.gradle.kts"
t=gradle.read_text(encoding="utf-8")
assert 'versionName = "3.3.0-art-preview1"' in t
gradle.write_text(t.replace('versionName = "3.3.0-art-preview1"','versionName = "3.4.0-guide-preview1"').replace("versionCode = 21","versionCode = 22"),encoding="utf-8")
print("40 beginner actions expanded; 16 model-specific panel scenes; improved card and mentor spacing")
