from pathlib import Path
import shutil
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
shutil.copyfile("overlays/v156/PilotLessonVisual.kt",app/"PilotLessonVisual.kt")
p=app/"MainActivity.kt"
s=p.read_text(encoding="utf-8")
a=s.index("    private fun pilotStage(")
b=s.index("\n    private ",a+10)
part=s[a:b]
def patch(old,new,count=1):
    global part
    assert part.count(old)==count,(old[:150],part.count(old))
    part=part.replace(old,new)
patch('''        if(index==0&&!rehearsal){
            val closeup=KeyboardView(this,60,71,true)
            closeup.pressed=setOf(60)
            add(c,closeup,8,140)
            add(c,text("До (C): белая клавиша сразу слева от двух черных.",16,gold,true),4)
            add(c,text("Найди такую же клавишу в середине синтезатора. Справа звуки выше, слева ниже.",15),4)
        }else add(c,text(stage.explanation,16),6)''','''        val firstVisual=if(index in pilotStages.indices&&!rehearsal)PilotLessonVisual(this,index,white,gold,green) else null
        if(firstVisual!=null){
            firstVisual.contentDescription=when(index){
                0->"До слева от двух черных клавиш"
                1->"До, ре, ми: пальцы 1, 2, 3"
                2->"Слушай, напой, повтори"
                3->"Четыре равномерные доли"
                4->"Четверть одна доля, половинная две"
                5->"Мелодия вверх и вниз"
                6->"Два коротких звука и длинное окончание"
                else->"Четыре такта первой пьесы"
            }
            add(c,firstVisual,6,150)
            add(c,text(when(index){
                0->"До (C) всегда слева от двух черных клавиш. Правее звуки выше, левее — ниже. Найди три до на своем инструменте."
                1->"Большой палец на до, указательный на ре, средний на ми. Кисть не переставляй."
                2->"Послушай мотив, напой его, затем повтори на клавишах. Первый звук — ми. Остальные найди сам."
                3->"Пульс — равномерные шаги музыки. Нажимай до на каждый удар метронома, отпуская клавишу перед следующим."
                4->"Четверть занимает одну долю, половинная — две. Держи ми на третьей и четвертой долях."
                5->"Первый такт поднимается к ми, второй возвращается к до. Соедини их без остановки."
                6->"Два ре подряд — два отдельных нажатия. Последнее до держи четыре доли."
                else->"Ты знаешь все четыре такта. Сыграй пьесу целиком, не останавливаясь между фразами."
            },16),4)
        }else add(c,text(stage.explanation,16),6)''')
patch('        else add(c,text(stage.instruction,16),8)','''        else{
            val action=if(firstVisual!=null)when(index){
                0->"Нажми «Играть». Найди и отпусти до в середине, затем до правее и до левее. Подсветка подскажет."
                1->"Играй подсвеченные клавиши по одной, не меняя пальцы. Темп свободный."
                2->"Послушай образец, затем нажми «Играть» и повтори пять звуков в своем темпе."
                3->"После четырех сигналов сыграй четыре до: раз, два, три, четыре."
                4->"После отсчета сыграй до, ре, затем держи ми две доли."
                5->"Послушай, затем сыграй два такта по нотам."
                6->"Сыграй два последних такта. Не спеши в конце."
                else->"После четырех сигналов сыграй всю пьесу по нотам."
            }else stage.instruction
            add(c,text("ТВОЕ ЗАДАНИЕ",13,gold,true),8)
            add(c,text(action,16),3)
        }''')
patch('        var active=false\n        var attempt=0','''        var active=false
        var attempt=0
        val expectedCount=stage.tones.count{!it.rest}
        fun guide(done:Int):String{
            if(index==0)return when(done){
                0->"1/3 · Найди до в средней части клавиатуры."
                1->"2/3 · Теперь до на одну октаву правее."
                2->"3/3 · Теперь до на одну октаву левее первой."
                else->"Все три до найдены!"
            }
            if(index==1){
                val pitch=stage.tones.getOrNull(done)?.pitch
                val finger=when(pitch){60->"До · большой палец (1)";62->"Ре · указательный (2)";64->"Ми · средний (3)";else->"Готово!"}
                return done.toString()+"/"+expectedCount+" · "+finger
            }
            return done.toString()+"/"+expectedCount+" звуков сыграно"
        }''')
patch('                feedback.text=if(stage.timed)"Отпускай клавиши перед новой нотой. Слушай отсчет." else "Играй!"','''                firstVisual?.update(0,expectedCount)
                feedback.text=if(stage.timed)"Слушай отсчет. Начинай после четырех сигналов." else if(index in 0..2)guide(0) else "Играй!"''')
patch('                                val stream=audio.note(if(i%stage.beatsPerBar==0)84 else 76)','''                                firstVisual?.update(hits.size,expectedCount,if(i>=0)i%stage.beatsPerBar else -1)
                                val stream=audio.note(if(i%stage.beatsPerBar==0)84 else 76)''')
patch('            active=false\n            val result=ru.keyquest.core.PilotMusic.evaluate(stage,hits,tempo)','''            active=false
            firstVisual?.update(hits.size,expectedCount)
            val result=ru.keyquest.core.PilotMusic.evaluate(stage,hits,tempo)''')
patch('                        heldPitch=null;heldChannel=null\n                        if(stage.mode=="guided"&&hits.size<stage.tones.size){','''                        heldPitch=null;heldChannel=null
                        if(firstVisual!=null&&!stage.timed){
                            firstVisual.update(hits.size,expectedCount)
                            feedback.text=guide(hits.size)
                        }
                        if(stage.mode=="guided"&&hits.size<stage.tones.size){''')
patch('                            feedback.text="Нужна клавиша "+name(stage.tones[hits.size].pitch)+". Найди подсветку и попробуй снова."','''                            feedback.text=if(index in 0..1)"Пока не та клавиша. "+guide(hits.size)+" Посмотри на подсветку." else "Нужна клавиша "+name(stage.tones[hits.size].pitch)+". Найди подсветку и попробуй снова."''')
s=s[:a]+part+s[b:]
p.write_text(s,encoding="utf-8")
test=root/"app/src/androidTest/java/ru/keyquest/app/GlossaryNavigationTest.kt"
t=test.read_text(encoding="utf-8")
old='                assertTrue(walk(current).any{it is KeyboardView})'
assert t.count(old)==1
t=t.replace(old,old+'''
                assertTrue(walk(current).any{it is PilotLessonVisual})''')
test.write_text(t,encoding="utf-8")
g=root/"app/build.gradle.kts"
v=g.read_text(encoding="utf-8")
assert 'versionName = "4.0.13-guided-ui"' in v and "versionCode = 157" in v
g.write_text(v.replace('versionName = "4.0.13-guided-ui"','versionName = "4.0.14-lesson-one"').replace("versionCode = 157","versionCode = 158"),encoding="utf-8")
print("4.0.14: eight lesson-one teaching diagrams and live MIDI guidance.")
