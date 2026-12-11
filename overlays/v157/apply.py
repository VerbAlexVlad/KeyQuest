from pathlib import Path
import json, shutil
root=Path("KeyQuest-v2.0")
src=Path("overlays/v157")
app=root/"app/src/main/java/ru/keyquest/app"
core=root/"core/src/main/kotlin/ru/keyquest/core"
data=Path("docs/methodology/data")
out=root/"app/src/main/assets/method001"
out.mkdir(parents=True,exist_ok=True)
content=json.loads((data/"lesson001/CONTENT.json").read_text(encoding="utf-8"))
tasks=json.loads(Path("docs/methodology/generated/LESSON_001_TASK_MAP_0290.json").read_text(encoding="utf-8"))["tasks"]
reserves=json.loads((data/"WORLD1_CONTROL_RESERVES_0293.json").read_text(encoding="utf-8"))["entries"]
glossary=json.loads((data/"MUSIC_GLOSSARY_0292.json").read_text(encoding="utf-8"))["terms"]
assert len(content["screens"])==12 and len(tasks)==22 and all(t["assessmentEnabled"] is False for t in tasks)
content["tasks"]=tasks
content["reserves"]=[r for r in reserves if r["task"] in ("001.11-T01","001.11-T03")]
# Only unambiguous exact terms; later terms, bare note names and answer links excluded.
allow={"Синтезатор":1,"Мелодия":1,"Клавиша":3,"Звук":3,"Нота":3,"MIDI":4,"Высота звука":5,"Громкость":5,"Аппликатура":9}
content["terms"]=[{"title":t["title"],"definition":t.get("introDefinition",t["definition"]),"from":allow[t["title"]]} for t in glossary if t["title"] in allow]
for s in content["screens"]:
    if s["id"]=="001.10":
        s["proposedCopy"]="Послушай знакомую мелодию. Нажми подсвеченную клавишу и отпусти её, тогда появится следующий шаг. Потом сыграй только по именам, затем послушай и повтори без карточек. Последнюю До подержи дольше. Не спеши."
    svg=(data/"lesson001"/s["visual"]).read_text(encoding="utf-8")
    if s["id"]=="001.01": svg=svg.replace("Клавиши подсвечиваются во время звука","Послушай пять звуков")
    if s["id"]=="001.10": svg=svg.replace("до конца полоски","немного дольше")
    assert "<script" not in svg.lower() and "foreignObject" not in svg
    (out/s["visual"]).write_text(svg,encoding="utf-8")
(out/"content.json").write_text(json.dumps(content,ensure_ascii=False),encoding="utf-8")
shutil.copyfile(src/"Method001Logic.kt",core/"Method001Logic.kt")
shutil.copyfile(src/"Method001Keys.kt",app/"Method001Keys.kt")
shutil.copyfile(src/"Method001PreviewTest.kt",root/"app/src/androidTest/java/ru/keyquest/app/Method001PreviewTest.kt")
p=app/"MainActivity.kt"
s=p.read_text(encoding="utf-8")
def patch(old,new):
    global s
    assert s.count(old)==1,(old[:120],s.count(old))
    s=s.replace(old,new)
patch('    private fun pilotIntro(){','    private fun pilotIntro(){')
anchor='        routedPage({pilotIntro()},true,"pilotIntro","Твоя первая музыка","KEY QUEST 4.0 · урок 1")\n        val c=card()'
patch(anchor,anchor+'\n        button(c,"Новый курс · урок 001 (тест)",true){method001Intro()}')
patch('        if(screen=="pilotStage"||screen=="pilotCompose"){','        if(screen=="pilotStage"||screen=="pilotCompose"||screen=="method001Task"){')
patch('    private fun pilotIntro(){',(src/"MainActivityMethods.inc").read_text(encoding="utf-8")+'\n    private fun pilotIntro(){')
p.write_text(s,encoding="utf-8")
g=root/"app/build.gradle.kts"
v=g.read_text(encoding="utf-8")
assert 'versionName = "4.0.14-lesson-one"' in v and "versionCode = 158" in v
g.write_text(v.replace('versionName = "4.0.14-lesson-one"','versionName = "4.0.15-method001-preview"').replace("versionCode = 158","versionCode = 159"),encoding="utf-8")
test=root/"tests/CoreTest.kt"
t=test.read_text(encoding="utf-8")
anchor='    auditPilotMusic { condition,message -> ok(condition,message) }'
assert t.count(anchor)==1
t=t.replace(anchor,anchor+'\n    auditMethod001 { condition,message -> ok(condition,message) }')
t+="\n"+(src/"Method001Checks.inc").read_text(encoding="utf-8")
test.write_text(t,encoding="utf-8")
print("4.0.15 preview: method001 12 screens, 22 tasks; no course credit.")
