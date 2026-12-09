from pathlib import Path
import shutil
root=Path("KeyQuest-v2.0")
core=root/"core/src/main/kotlin/ru/keyquest/core"
app=root/"app/src/main/java/ru/keyquest/app"

def patch(p,old,new):
    s=p.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(p),old[:150],s.count(old))
    p.write_text(s.replace(old,new),encoding="utf-8")

for filename in ("CasioEditorial.kt","CasioMissions.kt"):
    shutil.copyfile("overlays/v110/"+filename,core/filename)
patch(core/"GuidedCasio.kt",
      'blocks.mapValues{(_,b)->b.map{it.step}}',
      'blocks.mapValues{(s,b)->b.mapIndexed{i,block->CasioEditorial.revise(s,i,block.step)}}')
p=app/"MainActivity.kt"
patch(p,'            button(c,"Справочник WK-240"){casioPanel()}',
      '''            CasioEditorial.rows[s to index]?.let{r->
                add(c,text("Руководство Casio WK-240: "+r.pages+" (печатные номера английских страниц).",12,muted),4)
            }
            button(c,"Справочник WK-240"){casioPanel()}''')
patch(p,'    private fun addIndependentPractice(s:Skill){','''    private fun addCasioMission(s:Skill){
        if(s !in CasioMissions.skills)return
        val block=card()
        block.tag="casio-mission"
        add(block,text("Выполни на своём WK-240",19,gold,true),0)
        add(block,text("Проверь реальный дисплей и звук. KeyQuest не считывает состояние панели и не подтверждает сохранность памяти. Эти задания — самопроверка без XP.",14,muted),6)
        if(s==Skill.CAS_RECORD||s==Skill.CAS_ARRANGE)add(block,text("Важно: не начинай запись и не сохраняй настройки в неизвестную или занятую ячейку. Сначала убедись, что место свободно. Не выключай питание во время записи.",14,gold,true),7)
        val content=col()
        add(block,content,8)
        fun show(index:Int){
            val mission=CasioMissions.bank(s)[index]
            content.removeAllViews()
            add(content,text("Задание "+(index+1)+" из "+CasioMissions.bank(s).size+" · "+mission.title,16,gold,true),0)
            add(content,text(mission.task,16),6)
            add(content,text("Сначала попробуй выполнить или объяснить порядок действий самостоятельно.",13,muted),4)
            val solution=col().apply{
                tag="casio-mission-solution"
                visibility=View.GONE
            }
            add(solution,text("Порядок действий",15,gold,true),0)
            add(solution,text(mission.procedure,15),4)
            add(solution,text("Что должно получиться",15,gold,true),8)
            add(solution,text(mission.observation,15),4)
            add(solution,text("Возврат к обычной игре",15,gold,true),8)
            add(solution,text(mission.cleanup,15),4)
            add(solution,text("Руководство WK-240: "+mission.pages,12,muted),6)
            button(content,"Проверить порядок действий"){solution.visibility=View.VISIBLE}
            add(content,solution,8)
            button(content,"Следующее задание"){show((index+1)%CasioMissions.bank(s).size)}
        }
        var opened=false
        button(block,"Открыть упражнение"){if(!opened){opened=true;show(0)}}
    }
    private fun addIndependentPractice(s:Skill){''')
patch(p,'        addExpressionCompare(s)\n    }','        addExpressionCompare(s)\n        addCasioMission(s)\n    }')

test=root/"tests/CoreTest.kt"
patch(test,'    auditExpressionEditorial { condition,message -> ok(condition,message) }',
      '    auditExpressionEditorial { condition,message -> ok(condition,message) }\n    auditCasioEditorial { condition,message -> ok(condition,message) }')
with test.open("a",encoding="utf-8") as f:
    f.write(Path("overlays/v110/CasioEditorialAudit.inc").read_text(encoding="utf-8"))
p=root/"app/build.gradle.kts"
patch(p,'versionName = "3.8.85-expression-editorial"','versionName = "3.8.86-casio-editorial"')
patch(p,"versionCode = 111","versionCode = 112")
print("3.8.86: reviewed 40 WK-240 blocks with manual page references; added 20 hardware scenarios.")
