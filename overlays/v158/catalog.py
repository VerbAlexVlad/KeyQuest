from pathlib import Path
import json, re, collections
root=Path("KeyQuest-v2.0")
data=Path("docs/methodology/data")
gen=Path("docs/methodology/generated")
out=root/"app/src/main/assets/methodcourse"
out.mkdir(parents=True,exist_ok=True)
def load(p): return json.loads(p.read_text(encoding="utf-8"))
def write(p,v): p.write_text(json.dumps(v,ensure_ascii=False,separators=(",",":")),encoding="utf-8")
route=load(data.parent/"ROUTE.json")["lessons"]
lines=(gen/"CURRICULUM_0290.md").read_text(encoding="utf-8").splitlines()
maps=sorted(data.glob("LESSON_*_TASK_MAP.json"))+[data/"APPLIED_ENSEMBLE_TASK_MAP.json"]
tasks={}
by_screen=collections.defaultdict(list)
for path in maps:
    revised=gen/(path.stem+"_0290.json")
    for t in load(revised if revised.exists() else path)["tasks"]:
        tid=t["id"]
        assert tid not in tasks and t["assessmentEnabled"] is False,tid
        tasks[tid]=t
        by_screen[t["screen"]].append(t)
assert len(tasks)==1238 and len(route)==153
screens=[s for lesson in route for s in lesson["screens"]]
assert len(screens)==660 and len({s["id"] for s in screens})==660
assert set(by_screen)<=set(s["id"] for s in screens)
# Only explicitly marked learner-facing text; never show author-side criteria/answers.
marker=re.compile(r"\*\*(?:[^*\n]*?\. )?Текст[.:]\*\*")
blocks=collections.OrderedDict()
counts=collections.Counter()
supported={
"002.01-T01","002.01-T02","002.02-T01","002.02-T02","002.03-T01","002.03-T02",
"002.04-T01","002.04-T02","002.05-T01","002.05-T02","002.06-T01","002.06-T02"}
assert supported<=tasks.keys()
for lesson in route:
    lid=lesson["id"]
    cards=[]
    for s in lesson["screens"]:
        sid=s["id"]; i=s["line"]-1
        heading=lines[i]
        assert heading.startswith("#### ") and sid in heading,(sid,heading)
        body=[]
        for line in lines[i+1:]:
            if re.match(r"^#{1,4} ",line): break
            body.append(line)
        text=""
        for line in body:
            m=marker.search(line)
            if m:
                text=line[m.end():].strip()
                # Stop before a subsequent labelled author block on the same line.
                text=re.split(r"\*\*[^*\n]+[.:]\*\*",text,maxsplit=1)[0].strip()
                break
        if text: counts["learnerText"]+=1
        title=re.sub(r"^####\s+"+re.escape(sid)+r"\.?\s*","",heading).strip()
        assert title and title!=heading,(sid,heading)
        ts=[]
        for t in by_screen[sid]:
            ready=t["id"] in supported
            entry={"id":t["id"],"mode":t["mode"],"ready":ready}
            if ready: entry["payload"]=t["payload"]
            ts.append(entry)
        cards.append({"id":sid,"title":title,"text":text,"tasks":ts})
        counts["screens"]+=1
        counts["tasks"]+=len(ts)
    write(out/(lid+".json"),{"id":lid,"title":lesson["title"],"screens":cards})
    blocks.setdefault(lesson["block"],[]).append({"id":lid,"title":lesson["title"],"screens":len(cards)})
assert counts["screens"]==660 and counts["tasks"]==1238
assert counts["learnerText"]>=500
index={"schema":1,"lessons":153,"screens":660,"tasks":1238,"learnerText":counts["learnerText"],"interactiveTasks":len(supported),"blocks":[{"title":k,"lessons":v} for k,v in blocks.items()]}
write(out/"index.json",index)
print("Method course assets:",counts,"lesson 002 interactive:",len(supported))
