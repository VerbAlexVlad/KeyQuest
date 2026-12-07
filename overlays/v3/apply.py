from pathlib import Path
import shutil

root = Path("KeyQuest-v2.0")
core = root / "core/src/main/kotlin/ru/keyquest/core"
app = root / "app/src/main/java/ru/keyquest/app"
shutil.copyfile("overlays/v3/GuidedCourse.kt", core / "GuidedCourse.kt")

def replace(path, old, new):
    s = path.read_text(encoding="utf-8")
    assert s.count(old) == 1, (path, old[:100], s.count(old))
    path.write_text(s.replace(old, new), encoding="utf-8")

def function(path, name, next_name, new):
    s = path.read_text(encoding="utf-8")
    start = s.index("    private fun " + name + "(")
    end = s.index("    private fun " + next_name + "(", start)
    path.write_text(s[:start] + new + "\n" + s[end:], encoding="utf-8")

p=app/"MainActivity.kt"
function(p,"home","theory",'''    private fun home() {
        quiz=null
        val a=progress.academy; val g=progress.game
        val next=QuestAppearance.next(a)
        val deferred=next!=null && Academy.theoryPassed(a,next) && Academy.lesson(next).midiRequired && !midi.ready
        val skill=if(deferred) Game.worlds.flatMap{it.skills}.firstOrNull{Academy.open(a,it)&&!Academy.theoryPassed(a,it)}?:next else next
        val world=Game.worlds.firstOrNull{skill in it.skills}?:Game.worlds.last()
        page("home","Учиться","Твой следующий шаг")
        val c=card()
        add(c,QuestArtView(this,QuestAppearance.world(world.number)),0,116)
        add(c,text("МИР "+world.number+"  ·  "+world.title,13,gold,true))
        add(c,text(skill?.title?:"Свободная практика",24,white,true))
        add(c,text(if(skill==null)"Все учебные темы зачтены" else "Урок "+Beginner.level(skill)+" из 120",14,muted))
        button(c,if(skill==null)"Выбрать практику" else if(deferred&&skill==next)"Подключить Casio" else "Продолжить обучение",true){
            when {skill==null->practiceTab();deferred&&skill==next->diagnostics();else->studyLesson(skill)}
        }
        if(deferred){add(c,text("Практика на Casio ожидает подключения. Теорию доступных тем можно изучать дальше.",13,muted));button(c,"Проверить подключение"){diagnostics()}}
        val p=card();add(p,text("Мой прогресс",16,gold,true),0);add(p,text("Освоено "+Game.completed(a)+" / 120 тем   ·   "+Game.xp(a,g)+" XP",15));bar(p,Game.completed(a),120)
    }
    private fun practiceTab(){
        page("practiceTab","Практика","Выбери одно направление")
        val c=card();button(c,"Ноты и клавиши",true){notePracticeTab()};button(c,"Слух, ритм и техника"){labHome()};button(c,"Репертуар и студия"){studioHome()};button(c,"Личный план повторения"){dailyPlan()}
    }
    private fun notePracticeTab(){
        page("notePracticeTab","Ноты и клавиши","Тренировки без обязательного зачёта нового урока")
        val c=card();button(c,"Буквенные обозначения"){start(Kind.LETTER,Input.TOUCH)};button(c,"Чтение нот"){start(Kind.STAFF,Input.TOUCH)};button(c,"Клавиатура на экране"){start(Kind.KEY,Input.TOUCH)};button(c,"Клавиатура Casio",enabled=midi.ready){start(Kind.KEY,Input.MIDI)};if(!midi.ready)button(c,"Подключить Casio"){diagnostics()}
        button(body,"Назад к практике"){practiceTab()}
    }
    private fun profileTab(){
        page("profileTab","Профиль","Прогресс и настройки")
        val a=progress.academy;val g=progress.game;val c=card();add(c,text(Game.rank(a,g),21,gold,true),0);add(c,text("Уровень "+Game.level(a,g)+" · "+Game.xp(a,g)+" XP"));bar(c,Game.completed(a),120)
        button(c,"Достижения и награды"){gameProfile()};button(c,"История тренировок"){history()};button(c,"Мои шпаргалки"){guidedNotes()}
        val d=card();button(d,"Мой Casio · справочник"){casioPanel()};button(d,"Подключение и диагностика MIDI"){diagnostics()};button(d,"Оформление и доступность"){appearanceMenu()};button(d,"Резервная копия"){backupMenu()}
        button(body,"Дополнительные материалы"){extraTab()}
    }
    private fun extraTab(){
        page("extraTab","Дополнительные материалы");val c=card();button(c,"Все учебные темы"){academyHome()};button(c,"Музыкальный словарь"){glossary()};button(c,"Концертный зал"){concertHome()};button(c,"Входная диагностика"){diagnosticMenu()};button(c,"Статистика академии"){academyStats()};button(c,"Назад"){profileTab()}
    }
    private fun bottomNavigation(name:String){
        val items=listOf("home" to "Учиться","world" to "Миры","practiceTab" to "Практика","profileTab" to "Профиль")
        val bar=row();bar.setPadding(0,dp(6),0,0)
        val generation=pageGeneration
        for((id,title) in items){
            val active=name==id
            val v=text(title,13,if(active)palette.primaryInk else muted,true).apply{
                gravity=Gravity.CENTER;minHeight=dp(50);setPadding(dp(2),dp(8),dp(2),dp(8));background=rounded(if(active)gold else panel,10);isFocusable=true
                contentDescription=title+if(active)", выбранный раздел" else ""
                setOnClickListener{if(generation==pageGeneration&&!active)when(id){"home"->home();"world"->gameHome();"practiceTab"->practiceTab();else->profileTab()}}
            }
            bar.addView(v,LinearLayout.LayoutParams(0,-2,1f).apply{marginEnd=dp(3)})
        }
        add(root,bar,4)
    }
''')
replace(p,'if(name!="home") { val home=', 'if(name !in setOf("home","world","practiceTab","profileTab")) { val home=')
replace(p,'        setContentView(root)\n    }','        if(name in setOf("home","world","practiceTab","profileTab"))bottomNavigation(name)\n        setContentView(root)\n    }')
function(p,"gameHome","gameProfile",'''    private fun gameHome(){
        quiz=null;val next=QuestAppearance.next(progress.academy);worldDetail(Game.worlds.firstOrNull{next in it.skills}?:Game.worlds.last())
    }
    private fun worldDetail(w:World){
        val a=progress.academy;val g=progress.game
        page("world","Миры","Мир "+w.number+" из 12")
        val head=row();val prev=Button(this).apply{text="‹";isEnabled=w.number>1;contentDescription="Предыдущий мир";setOnClickListener{worldDetail(Game.worlds[w.number-2])}}
        val next=Button(this).apply{text="›";isEnabled=w.number<12;contentDescription="Следующий мир";setOnClickListener{worldDetail(Game.worlds[w.number])}}
        head.addView(prev,LinearLayout.LayoutParams(dp(48),dp(48)));head.addView(text(w.title,18,gold,true).apply{gravity=Gravity.CENTER},LinearLayout.LayoutParams(0,-2,1f));head.addView(next,LinearLayout.LayoutParams(dp(48),dp(48)));add(body,head,0)
        val state=QuestAppearance.status(w,a,g);add(body,text(state.mastered.toString()+"/"+state.total+" уроков · "+state.victories+"/"+state.challenges+" побед",13,muted).apply{gravity=Gravity.CENTER},3);bar(body,state.mastered,state.total)
        val map=card();val generation=pageGeneration
        add(map,text("Маршрут обучения",15,gold,true),0)
        for((index,pair) in w.skills.chunked(2).withIndex()){
            val r=row()
            for((j,s) in (if(index%2==0)pair else pair.reversed()).withIndex()){
                if(j==1)r.addView(text(if(index%2==0)"→" else "←",18,muted,true).apply{gravity=Gravity.CENTER},LinearLayout.LayoutParams(dp(24),-2))
                val open=Academy.open(a,s);val done=Academy.completed(a,s)
                val v=text((if(done)"✓ " else if(!open)"🔒 " else "")+Beginner.level(s)+"\\n"+s.title,13,if(done)green else if(open)white else muted,true).apply{
                    gravity=Gravity.CENTER;minHeight=dp(66);setPadding(dp(5),dp(7),dp(5),dp(7));background=rounded(if(open)palette.button else panel,14);isFocusable=true
                    contentDescription=s.title+if(done)", освоено" else if(open)", доступно" else ", закрыто"
                    setOnClickListener{if(generation==pageGeneration){if(open)studyLesson(s)else AlertDialog.Builder(this@MainActivity).setTitle(s.title).setMessage("Сначала изучи: "+Academy.lesson(s).requires.filterNot{Academy.theoryPassed(a,it)}.joinToString{it.title}).setPositiveButton("Понятно",null).show()}}
                }
                r.addView(v,LinearLayout.LayoutParams(0,-2,1f))
            }
            add(map,r,4)
            if(index<4)add(map,text("↓",14,muted,true).apply{gravity=if(index%2==0)Gravity.END else Gravity.START;setPadding(dp(54),0,dp(54),0)},0)
        }
        val bosses=card();add(bosses,text("Стражи мира",15,gold,true),0)
        for(b in Challenge.values().filter{it.world==w.number}){
            val ready=Game.eligible(a,g,b)
            button(bosses,(if(Game.won(g,b))"✓ " else if(!ready)"🔒 " else "")+b.title,enabled=ready){battleIntro(b)}
        }
    }
''')
replace(p,'private fun studyLesson(s:Skill){val state=progress.academy;', 'private fun studyLesson(s:Skill){if(GuidedCourse.contains(s)){guidedStart(s);return};val state=progress.academy;')
replace(p,'val items=if(diagnostic)Academy.questions(s,count=6) else Academy.controlQuestions(s,state.mastery[s]);','val items=if(!diagnostic&&GuidedCourse.contains(s))GuidedCourse.exam(s) else if(diagnostic)Academy.questions(s,count=6) else Academy.controlQuestions(s,state.mastery[s]);')
replace(p,'private fun studyResult(s:Skill,diagnostic:Boolean,items:List<Item>,answers:List<String>,elapsed:Long){val saved=', 'private fun studyResult(s:Skill,diagnostic:Boolean,items:List<Item>,answers:List<String>,elapsed:Long){if(!diagnostic&&GuidedCourse.contains(s)){guidedResult(s,items,answers,elapsed);return};val saved=')
replace(p,'Academy.bank(s).firstOrNull{it.id==id}', '(Academy.bank(s)+GuidedCourse.bank(s)).firstOrNull{it.id==id}')
replace(p,'private fun diagnostics() {\n        page("midi","Мой Casio","USB-MIDI · диагностика оборудования")','''private fun diagnostics() {
        page("midi","Мой Casio","USB-MIDI · диагностика оборудования")
        val usb=card();add(usb,text("Видит ли телефон USB?",18,gold,true),0)
        val info=text("",14);add(usb,info)
        fun inspect(){
            val manager=getSystemService(android.content.Context.USB_SERVICE) as? android.hardware.usb.UsbManager
            val devices=manager?.deviceList?.values.orEmpty()
            info.text=buildString{
                append("USB Host: "+if(packageManager.hasSystemFeature("android.hardware.usb.host"))"да" else "нет")
                append("\\nФизические USB-устройства: "+devices.size)
                for(d in devices){
                    append("\\n"+(d.productName?:d.deviceName)+" · VID/PID "+String.format("%04X:%04X",d.vendorId,d.productId))
                    for(i in 0 until d.interfaceCount){val f=d.getInterface(i);append("\\n  Интерфейс "+i+": класс "+f.interfaceClass+", подкласс "+f.interfaceSubclass)}
                }
                append("\\nСлужба MIDI: "+if(midi.supported)"доступна" else "нет")
                append("\\nMIDI с выходными портами: "+midi.devices.size)
                append("\\n"+when{devices.isEmpty()->"Телефон не показывает USB-устройство. Проверь питание, кабель и OTG.";midi.devices.isEmpty()->"USB обнаружен, но Android не предоставил MIDI-порт.";else->"Выбери MIDI-устройство ниже."})
            }
        }
        inspect();button(usb,"Обновить USB и MIDI",true){inspect();renderDevices()}
        button(usb,"Скопировать отчёт"){(getSystemService(android.content.Context.CLIPBOARD_SERVICE) as android.content.ClipboardManager).setPrimaryClip(android.content.ClipData.newPlainText("USB MIDI",info.text));Toast.makeText(this,"Отчёт скопирован",Toast.LENGTH_SHORT).show()}
''')
# Insert new methods inside the activity, before the existing self-check.
replace(p,'    private fun textbookPractice(s:Skill,items:List<Item>,index:Int,correct:Int){','''    private fun guidedPrefs()=getSharedPreferences("guided_v3",MODE_PRIVATE)
    private fun guidedCursor(s:Skill)=guidedPrefs().getInt(s.name,0).coerceIn(0,GuidedCourse.lessons.getValue(s).size)
    private fun guidedSave(s:Skill,n:Int){guidedPrefs().edit().putInt(s.name,n).apply()}
    private fun guidedStart(s:Skill){
        if(!Academy.open(progress.academy,s)){gameHome();return}
        val steps=GuidedCourse.lessons.getValue(s)
        val passed=Academy.theoryPassed(progress.academy,s)
        page("guidedIntro",s.title,"Урок "+Beginner.level(s)+" · "+steps.size+" коротких шага")
        val c=card();add(c,text(if(passed)"Теория зачтена" else "Что ты сегодня узнаешь",20,gold,true),0)
        for((i,step) in steps.withIndex())add(c,text((i+1).toString()+". "+step.title,16))
        bar(c,if(passed)steps.size else guidedCursor(s),steps.size)
        if(passed){
            button(c,if(Academy.practicalPassed(progress.academy,s))"Повторить урок" else "Перейти к практике",true){if(Academy.practicalPassed(progress.academy,s)){guidedSave(s,0);guidedExplain(s,0)}else guidedPractical(s)}
            button(c,"Шпаргалка"){guidedSummary(s,true)}
            if(!Academy.practicalPassed(progress.academy,s))button(c,"Повторить теорию"){guidedSave(s,0);guidedExplain(s,0)}
        }else button(c,if(guidedCursor(s)>0)"Продолжить с сохранённого шага" else "Начать",true){val i=guidedCursor(s);if(i==steps.size)guidedSummary(s)else guidedExplain(s,i)}
    }
    private fun guidedExplain(s:Skill,index:Int){
        val steps=GuidedCourse.lessons.getValue(s);val step=steps[index]
        page("guidedExplain",step.title,"Урок "+Beginner.level(s)+" · шаг "+(index+1)+" из "+steps.size)
        bar(body,index+1,steps.size)
        val c=card();add(c,text(step.explanation),0)
        if(step.notes.isNotEmpty()){
            val low=minOf(60,step.notes.minOrNull()!!);val high=maxOf(72,step.notes.maxOrNull()!!)
            val k=KeyboardView(this,low,high,true);k.pressed=step.notes.toSet();add(c,k,10,112)
            button(c,"Послушать пример"){ensureAudio(c){stopLab();playSequence(step.notes){}}}
        }
        val remember=card();add(remember,text("ЗАПОМНИ",14,gold,true),0);add(remember,text(step.remember,19,white,true))
        val action=card();add(action,text("ПОПРОБУЙ САМ",14,gold,true),0);add(action,text(step.action));add(action,text("Практикуй на инструменте. Этот шаг не выдаёт MIDI-зачёт.",12,muted))
        button(body,"Проверить себя",true){guidedQuestion(s,index,step.practice.options.shuffled())}
        if(index>0)button(body,"Предыдущий шаг"){guidedExplain(s,index-1)}
    }
    private fun guidedQuestion(s:Skill,index:Int,options:List<String>){
        val steps=GuidedCourse.lessons.getValue(s);val step=steps[index];val q=step.practice
        page("guidedQuestion","Закрепим","Шаг "+(index+1)+" из "+steps.size+" · можно ошибаться")
        bar(body,index+1,steps.size)
        val c=card();add(c,text(q.prompt,22,white,true),0)
        val feedback=text("",16);val choices=mutableListOf<Button>()
        var correct=false
        val advance=Button(this).apply{text=if(index+1==steps.size)"Итоги урока" else "Следующий шаг";isAllCaps=false;isEnabled=false;setTextColor(palette.primaryInk);background=rounded(gold);minHeight=dp(50);alpha=.45f;setOnClickListener{if(correct){guidedSave(s,maxOf(guidedCursor(s),index+1));if(index+1==steps.size)guidedSummary(s)else guidedExplain(s,index+1)}}}
        for(option in options)choices+=button(c,option){if(!correct){
            correct=option==q.answer
            feedback.text=if(correct)"Верно!\\n"+step.remember else "Пока нет.\\n"+step.remember+"\\nПопробуй ещё раз."
            feedback.setTextColor(if(correct)green else red)
            if(correct){choices.forEach{it.isEnabled=false};advance.isEnabled=true;advance.alpha=1f}
        }}
        add(c,feedback);add(body,advance)
        button(body,"Вернуться к объяснению"){guidedExplain(s,index)}
    }
    private fun guidedSummary(s:Skill,review:Boolean=false){
        val steps=GuidedCourse.lessons.getValue(s)
        page("guidedSummary","Главное из урока",s.title)
        val c=card();for((i,step) in steps.withIndex()){add(c,text((i+1).toString()+". "+step.title,15,gold,true));add(c,text(step.remember,17))}
        if(review)button(body,"К уроку",true){guidedStart(s)}else{
            add(body,text("Четыре вопроса только по этим правилам. Без подсказок.",14,muted))
            button(body,"Начать зачёт",true){beginStudy(s,false)}
            button(body,"Повторить объяснения"){guidedSave(s,0);guidedExplain(s,0)}
        }
    }
    private fun guidedResult(s:Skill,items:List<Item>,answers:List<String>,elapsed:Long){
        val saved=progress.recordStudy(s,items,answers,elapsed,false);val wrong=items.zip(answers).filter{it.first.answer!=it.second}
        page("guidedResult",if(saved&&wrong.isEmpty())"Теория освоена!" else "Закрепим ещё раз",s.title)
        val c=card();add(c,text((items.size-wrong.size).toString()+" / "+items.size,30,if(wrong.isEmpty())green else gold,true),0)
        if(!saved){add(c,text("Не удалось сохранить результат.",16,red));button(c,"Вернуться к уроку"){guidedStart(s)};return}
        if(wrong.isEmpty()){
            guidedSave(s,0)
            if(Academy.practicalPassed(progress.academy,s)){button(c,"Продолжить обучение",true){home()};button(c,"Моя шпаргалка"){guidedSummary(s,true)}}
            else {add(c,text("Остался практический зачёт. Теория уже сохранена."));button(c,"К практике",true){guidedPractical(s)};button(c,"На главную"){home()}}
        }else{
            for((q,a) in wrong){add(c,text(q.prompt,16,gold,true));add(c,text("Твой ответ: "+a+"\\nПравильный: "+q.answer+"\\n"+q.explanation))}
            button(c,"Повторить первый ошибочный шаг",true){val i=GuidedCourse.lessons.getValue(s).indexOfFirst{it.check.id==wrong.first().first.id}.coerceAtLeast(0);guidedSave(s,i);guidedExplain(s,i)}
            button(c,"Снова к итогам"){guidedSummary(s)}
        }
    }
    private fun guidedPractical(s:Skill){
        page("guidedPractical","Практика",s.title)
        val c=card()
        when(s){
            Skill.KEY->{add(c,text("Сыграй указанные белые клавиши первой октавы. Для зачёта нужно не менее 85% на Casio."),0);button(c,"Потренироваться на экране"){start(Kind.KEY,Input.TOUCH)};button(c,"Зачёт на Casio",true,midi.ready){start(Kind.KEY,Input.MIDI)}}
            Skill.EAR->{add(c,text("Послушай две ноты и выбери, какая выше. Для зачёта нужны не менее 9 правильных ответов из 10."),0);button(c,"Начать слуховое упражнение",true){ear(0,0)}}
            Skill.FIRST->{val p=Patterns.forPractice(Practice.FIRST)!!;add(c,text("Темп 50 BPM. Первые шесть нот по одной доле, последняя до — две доли. Сначала послушай пример, затем сыграй."),0);bpm=50;button(c,"Послушать и разучить",true){patternDetail(p)};button(c,"Зачёт на Casio",enabled=midi.ready){rhythmRun(p,Input.MIDI)}}
            else->add(c,text("Отдельный практический зачёт для этой темы не нужен."),0)
        }
        if(Academy.lesson(s).midiRequired&&!midi.ready)button(c,"Подключить Casio"){diagnostics()}
        button(body,"Продолжить позже"){home()}
    }
    private fun guidedNotes(){
        page("guidedNotes","Мои шпаргалки","Только темы с теоретическим зачётом")
        val known=GuidedCourse.lessons.keys.filter{Academy.theoryPassed(progress.academy,it)}
        if(known.isEmpty())add(body,text("Здесь появятся правила после первого зачёта.",16,muted))
        for(s in known)button(body,s.title){guidedSummary(s,true)}
    }
    private fun textbookPractice(s:Skill,items:List<Item>,index:Int,correct:Int){''')
# Core: boss questions are from guided recap, not unseen old bank.
replace(core/"Game.kt",'c.theorySkills.flatMap{Academy.questions(it,count=4,random=random)}','c.theorySkills.flatMap{if(GuidedCourse.contains(it))GuidedCourse.exam(it,random)else Academy.questions(it,count=4,random=random)}')
# First melody introduces pulse locally, so the first world no longer depends on world 3.
replace(core/"Beginner.kt",'setOf(Skill.FINGERS,Skill.KEY,Skill.PULSE)','setOf(Skill.FINGERS,Skill.KEY)')
# Fix Lint API26 navigation bar; apply dark text at runtime on API27+ only, keep dark bar on 26.
styles=root/"app/src/main/res/values/styles.xml"
replace(styles,'        <item name="android:windowLightNavigationBar">true</item>\n','')
replace(styles,'        <item name="android:navigationBarColor">#F5F2EB</item>','        <item name="android:navigationBarColor">#202C3C</item>')
replace(root/"app/build.gradle.kts",'versionCode = 17\n        versionName = "2.0.0-rc1"','versionCode = 18\n        versionName = "3.0.0-preview1"')
# Add assertions directly to the existing test main, preserving prior checks.
test=root/"tests/CoreTest.kt"
s=test.read_text(encoding="utf-8")
idx=s.rfind("    println(")
assert idx>0
s=s[:idx]+'''    ok(GuidedCourse.lessons.keys.toList()==Beginner.worlds.first(),"guided course covers first world in order")
    ok(GuidedCourse.lessons.values.all{it.size==4},"four guided concepts per beginner lesson")
    ok(GuidedCourse.lessons.values.flatten().all{it.remember.isNotBlank()&&it.action.isNotBlank()&&it.practice.explanation==it.remember&&it.check.explanation==it.remember},"every practice and exam item linked to recap")
    ok(GuidedCourse.lessons.keys.flatMap{GuidedCourse.bank(it)}.let{it.size==80&&it.map{q->q.id}.distinct().size==80},"80 unique guided questions")
    ok(GuidedCourse.lessons.keys.all{s->GuidedCourse.exam(s,Random(9)).map{it.id}.toSet()==GuidedCourse.lessons.getValue(s).map{it.check.id}.toSet()},"guided exams only use taught concepts")
    ok(Game.questions(Challenge.GUARDIAN,Random(9)).all{it.id.startsWith("guided_")},"beginner guardian uses taught guided questions")
    ok(Skill.PULSE !in Academy.lesson(Skill.FIRST).requires,"first world melody no longer requires world 3")
'''+s[idx:]
test.write_text(s,encoding="utf-8")
print("Guided preview overlay applied")
