from pathlib import Path
import shutil,json,re
root=Path("KeyQuest-v2.0")
core=root/"core/src/main/kotlin/ru/keyquest/core"
app=root/"app/src/main/java/ru/keyquest/app"

def patch(p,old,new):
    s=p.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(p),old[:150],s.count(old))
    p.write_text(s.replace(old,new),encoding="utf-8")

for filename in ("CreativeEditorial.kt","CreativeProjects.kt"):
    shutil.copyfile("overlays/v112/"+filename,core/filename)
patch(core/"GuidedCreativity.kt",
      'blocks.mapValues{(_,b)->b.map{it.step}}',
      'blocks.mapValues{(s,b)->b.mapIndexed{i,block->CreativeEditorial.revise(s,i,block.step)}}')

# Reuse the validated creative score renderer, retaining original art.
renderer=Path("overlays/art12/render.py").read_text(encoding="utf-8").split("\nmanifest={}")[0]
assert 'name="create12_"' in renderer
renderer=renderer.replace('name="create12_"','name="creative112_"').replace('Path("batch12-preview")','Path("creative112-preview")')
renderer=re.sub(r'    forms=\{[^\n]*\}', '    forms={}', renderer)
ns={}
exec(compile(renderer,"creative112-render","exec"),ns)
source=Path("overlays/v112/CreativeProjects.kt").read_text(encoding="utf-8")
counts={};manifest={}
for line in source.split('"""')[1].strip().splitlines():
    skill,title,task,criteria,spec,kind,reflection=line.split("|")
    i=counts.get(skill,0);counts[skill]=i+1
    name,entry=ns["render"](skill,i,["Один из возможных вариантов","","","","",spec,title])
    manifest[name]=entry
assert len(manifest)==20 and len(counts)==10 and all(n==2 for n in counts.values())
Path("creative112-preview/manifest.json").write_text(json.dumps({"files":manifest},ensure_ascii=False,indent=2),encoding="utf-8")

p=app/"MainActivity.kt"
patch(p,'    private fun addIndependentPractice(s:Skill){','''    private fun addCreativeProjects(s:Skill){
        if(s !in CreativeProjects.skills)return
        val block=card()
        block.tag="creative-project"
        add(block,text("Творческая мастерская",19,gold,true),0)
        add(block,text("Сочини свой вариант, затем сравни с критериями. Образец — лишь одна возможность, не единственно верный ответ. Самопроверка без XP.",14,muted),6)
        val content=col()
        add(block,content,8)
        fun show(index:Int){
            val project=CreativeProjects.bank(s)[index]
            content.removeAllViews()
            add(content,text("Проект "+(index+1)+" из "+CreativeProjects.bank(s).size+" · "+project.title,16,gold,true),0)
            add(content,text(project.task,16),6)
            add(content,text("Условия твоей работы",15,gold,true),8)
            add(content,text(project.criteria,15),4)
            if(s==Skill.CREATE_BLUES||project.kind=="octave"){
                add(content,text("Выполняй на физическом Casio. Не заменяй высоты ради ограничений конструктора.",13,muted),6)
            }
            val solution=col().apply{
                tag="creative-project-example"
                visibility=View.GONE
            }
            add(solution,text("Один из возможных вариантов",16,gold,true),0)
            lessonPictures(solution,listOf(VisualScene(project.asset,"Учебный пример, не обязательный ответ")))
            add(solution,text(project.example,14),6)
            add(solution,text(project.reflection,15),8)
            button(content,"Сравнить после своей попытки"){solution.visibility=View.VISIBLE}
            add(content,solution,8)
            add(content,text("Проверь соблюдение условий сам, затем послушай свою работу. Приложение не оценивает художественную ценность и не сохраняет результат этой карточки автоматически.",13,muted),7)
            button(content,"Следующий проект"){show((index+1)%CreativeProjects.bank(s).size)}
        }
        var opened=false
        button(block,"Открыть упражнение"){if(!opened){opened=true;show(0)}}
    }
    private fun addIndependentPractice(s:Skill){''')
patch(p,'        addSightCards(s)\n    }','        addSightCards(s)\n        addCreativeProjects(s)\n    }')

test=root/"tests/CoreTest.kt"
patch(test,'    auditSightEditorial { condition,message -> ok(condition,message) }',
      '    auditSightEditorial { condition,message -> ok(condition,message) }\n    auditCreativeEditorial { condition,message -> ok(condition,message) }')
with test.open("a",encoding="utf-8") as f:
    f.write(Path("overlays/v112/CreativeEditorialAudit.inc").read_text(encoding="utf-8"))
p=root/"app/build.gradle.kts"
patch(p,'versionName = "3.8.87-sight-editorial"','versionName = "3.8.88-creative-editorial"')
patch(p,"versionCode = 113","versionCode = 114")
print("3.8.88: reviewed 40 creative blocks, added 20 independent composition projects.")
