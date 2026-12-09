from pathlib import Path
import shutil,re,json
root=Path("KeyQuest-v2.0")
core=root/"core/src/main/kotlin/ru/keyquest/core"
app=root/"app/src/main/java/ru/keyquest/app"

def patch(p,old,new):
    s=p.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(p),old[:150],s.count(old))
    p.write_text(s.replace(old,new),encoding="utf-8")

for filename in ("SightEditorial.kt","SightCards.kt"):
    shutil.copyfile("overlays/v111/"+filename,core/filename)
patch(core/"GuidedReading.kt",
      'blocks.mapValues{(_,b)->b.map{it.step}}',
      'blocks.mapValues{(s,b)->b.mapIndexed{i,block->SightEditorial.revise(s,i,block.step)}}')

# Reuse the already audited staff renderer, but do not modify any existing asset.
renderer=Path("overlays/art11/render.py").read_text(encoding="utf-8").split("\nmanifest={}")[0]
assert 'name="read11_"' in renderer
renderer=renderer.replace('name="read11_"','name="sight111_"').replace('Path("batch11-preview")','Path("sight111-preview")')
ns={}
exec(compile(renderer,"sight111-render","exec"),ns)
source=Path("overlays/v111/SightCards.kt").read_text(encoding="utf-8")
data=source.split('"""')[1].strip().splitlines()
counts={};manifest={}
for line in data:
    skill,spec,bpm,prompt,observation=line.split("|")
    i=counts.get(skill,0);counts[skill]=i+1
    name,entry=ns["render"](skill,i,["Самостоятельное чтение","","","","",spec,"Нотная запись без подсказок"])
    manifest[name]=entry
assert len(manifest)==30 and len(counts)==10 and all(n==3 for n in counts.values())
Path("sight111-preview/manifest.json").write_text(json.dumps({"files":manifest},ensure_ascii=False,indent=2),encoding="utf-8")

p=app/"MainActivity.kt"
patch(p,'    private fun addIndependentPractice(s:Skill){','''    private fun addSightCards(s:Skill){
        if(s !in SightCards.skills)return
        val block=card()
        block.tag="sight-cards"
        add(block,text("Самостоятельное чтение",19,gold,true),0)
        add(block,text("Новые учебные записи без подписей клавиш и предварительного аудио. Для первой попытки кратко просмотри запись и сыграй без остановок. При разучивании можно исправлять фрагменты. Это дополнительная самопроверка без XP.",14,muted),6)
        val content=col()
        add(block,content,8)
        var previous:String?=null
        fun show(){
            val sample=SightCards.next(s,previous)
            previous=sample.asset
            content.removeAllViews()
            add(content,text("Ориентир темпа: "+sample.bpm+" BPM. При необходимости медленнее.",14,gold,true),0)
            add(content,text(sample.prompt,16),6)
            lessonPictures(content,listOf(VisualScene(sample.asset,"Нотная запись без подсказок")))
            val solution=col().apply{
                tag="sight-card-solution"
                visibility=View.GONE
            }
            add(solution,text("Ноты и длительности",16,gold,true),0)
            add(solution,text(sample.answer,15),6)
            add(solution,text(sample.observation,15),8)
            add(solution,text("Оцени высоты, ритм и непрерывность отдельно. Если запись стала знакомой, это уже повторение, а не первое чтение.",13,muted),6)
            button(content,"Проверить после попытки"){solution.visibility=View.VISIBLE}
            add(content,solution,8)
            button(content,"Следующая запись"){show()}
        }
        button(block,"Открыть упражнение"){if(previous==null)show()}
    }
    private fun addIndependentPractice(s:Skill){''')
patch(p,'        addCasioMission(s)\n    }','        addCasioMission(s)\n        addSightCards(s)\n    }')

test=root/"tests/CoreTest.kt"
patch(test,'    auditCasioEditorial { condition,message -> ok(condition,message) }',
      '    auditCasioEditorial { condition,message -> ok(condition,message) }\n    auditSightEditorial { condition,message -> ok(condition,message) }')
with test.open("a",encoding="utf-8") as f:
    f.write(Path("overlays/v111/SightEditorialAudit.inc").read_text(encoding="utf-8"))
p=root/"app/build.gradle.kts"
patch(p,'versionName = "3.8.86-casio-editorial"','versionName = "3.8.87-sight-editorial"')
patch(p,"versionCode = 112","versionCode = 113")
print("3.8.87: reviewed 40 reading blocks, added 30 independent notation cards.")
