from pathlib import Path
root=Path("KeyQuest-v2.0")
core=root/"core/src/main/kotlin/ru/keyquest/core"

def patch(path,old,new):
    s=path.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(path),old[:150],s.count(old))
    path.write_text(s.replace(old,new),encoding="utf-8")

p=core/"GuidedCourse.kt"
patch(p,"    val lessons:Map<Skill,List<GuidedStep>> =","    private val authoredLessons:Map<Skill,List<GuidedStep>> =")
patch(p,"    fun firstReviewStep(s:Skill,missedIds:Set<String>):Int? =",'''    // Keep the existing question IDs and learning objectives. Make selected
    // first-world checks require applying a rule to a concrete situation.
    private fun revise(s:Skill,i:Int,step:GuidedStep):GuidedStep {
        fun updated(prompt:String,choices:List<String>,answer:String,rule:String=step.remember,explanation:String=step.explanation):GuidedStep =
            step.copy(explanation=explanation,remember=rule,
                practice=step.practice.copy(explanation=rule),
                check=step.check.copy(prompt=prompt,options=choices,answer=answer,explanation=rule))
        return when(s to i){
            Skill.SETUP to 2 -> updated("После настройки Trans. +12 клавиши звучат на октаву выше. Что установить перед уроком?",
                listOf("0","+12","−12"),"0",
                "Trans. 0 сохраняет исходную высоту; +12 поднимает звук на октаву.",
                step.explanation+" Значение +12 поднимает звук на октаву; −12 опускает.")
            Skill.SOUND to 1 -> updated("Ты дважды сыграл C4: сначала тихо, затем громко. Что осталось одинаковым?",
                listOf("Высота звука","Громкость звука","Сила нажатия"),"Высота звука")
            Skill.BLACK to 3 -> updated("Нужно сыграть ми, затем ближайшую клавишу справа. Какой звук получится?",
                listOf("Фа","Фа-диез","Ре"),"Фа",
                "Ми–фа и си–до — соседние белые клавиши; между ними один полутон. После ми вправо сразу фа.")
            Skill.LETTER to 3 -> updated("В записи C D ? F G A B пропущена третья буква. Какую ноту нужно восстановить?",
                listOf("Ми","Фа","Ре"),"Ми")
            Skill.KEY to 3 -> updated("Тренажёр просит C4, но ты нажал соседнее до на октаву выше. Как исправить ошибку?",
                listOf("Сыграть до на октаву ниже","Повторить ту же клавишу","Сыграть соседнюю белую слева"),"Сыграть до на октаву ниже",
                "C4 и C5 — разные клавиши. C5 на октаву выше C4. В зачёте нужны клавиши C4–B4 в точной октаве.")
            Skill.OCTAVE to 1 -> updated("Нота имеет MIDI-номер 72. Какой номер у той же ноты на октаву ниже?",
                listOf("60","84","71"),"60")
            Skill.FINGERS to 1 -> updated("Правая рука стоит на до–соль. Каким пальцем сыграть ми, не меняя позицию?",
                listOf("3","2","4"),"3",
                "Правая рука до–соль вверх: 1–2–3–4–5; ми — средний палец (3).")
            Skill.FINGERS to 2 -> updated("Левая рука стоит на до–соль. Каким пальцем сыграть фа, не меняя позицию?",
                listOf("2","4","5"),"2",
                "Левая рука до–соль вверх: 5–4–3–2–1; фа — указательный палец (2).")
            Skill.EAR to 1 -> updated("Первый звук громкий и низкий, второй тихий и высокий. Как изменились высота и громкость?",
                listOf("Высота выросла, громкость уменьшилась","Высота уменьшилась, громкость выросла","Оба свойства не изменились"),"Высота выросла, громкость уменьшилась")
            Skill.FIRST to 0 -> updated("Ты уже сыграл до–ре–ми–фа. Какие три звука завершают наш мотив?",
                listOf("Соль–фа–до","Соль–ля–до","Фа–ми–ре"),"Соль–фа–до",
                "Мотив — короткая музыкальная мысль. Наш мотив: до–ре–ми–фа, соль–фа–до.")
            else->step
        }
    }
    val lessons:Map<Skill,List<GuidedStep>> = authoredLessons.mapValues{(skill,steps)->
        steps.mapIndexed{i,step->revise(skill,i,step)}
    }
    fun firstReviewStep(s:Skill,missedIds:Set<String>):Int? =''')
# Verify the actual final bank of each lesson, not just its quantity.
test=root/"tests/CoreTest.kt"
s=test.read_text(encoding="utf-8")
idx=s.rfind("    println(")
assert idx>0
s=s[:idx]+'''    val revisedChecks=mapOf(
        Skill.SETUP to (2 to "0"),Skill.SOUND to (1 to "Высота звука"),
        Skill.BLACK to (3 to "Фа"),Skill.LETTER to (3 to "Ми"),
        Skill.KEY to (3 to "Сыграть до на октаву ниже"),Skill.OCTAVE to (1 to "60"),
        Skill.FINGERS to (1 to "3"),Skill.EAR to (1 to "Высота выросла, громкость уменьшилась"),
        Skill.FIRST to (0 to "Соль–фа–до")
    )
    for((skill,example) in revisedChecks){
        val (i,answer)=example
        ok(GuidedCourse.lessons.getValue(skill)[i].check.answer==answer,"applied first-world check "+skill.name)
    }
    ok(GuidedCourse.lessons.getValue(Skill.FINGERS)[2].check.answer=="2","left-hand finger check")
    val allSteps=GuidedCourse.lessons.values.flatten()
    ok(allSteps.size==480,"methodical inventory: 480 steps")
    for((skill,steps) in GuidedCourse.lessons){
        for((i,step) in steps.withIndex()){
            ok(step.practice.id=="guided_"+skill.name+"_"+(i+1)+"_learn"&&step.check.id=="guided_"+skill.name+"_"+(i+1)+"_check","stable step IDs "+skill.name)
            ok(step.practice.explanation==step.remember&&step.check.explanation==step.remember,"same teaching rule for both questions "+skill.name)
            ok(step.notes.all{it in Notes.LOW..Notes.HIGH},"keyboard example within range "+skill.name)
        }
    }
'''+s[idx:]
test.write_text(s,encoding="utf-8")
gradle=root/"app/build.gradle.kts"
patch(gradle,'versionName = "3.8.27-diagnostics"','versionName = "3.8.28-learning-audit"')
patch(gradle,"versionCode = 53","versionCode = 54")
print("3.8.28: ten applied checks in world 1; whole-course step linkage audit.")
