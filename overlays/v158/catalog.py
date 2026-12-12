from pathlib import Path
import json, re, collections, subprocess, runpy, csv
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
control_previews,control_reserves=runpy.run_path("overlays/v158/control_catalog.py")["make_controls"](data,load,tasks)
screens=[s for lesson in route for s in lesson["screens"]]
assert len(screens)==660 and len({s["id"] for s in screens})==660
assert set(by_screen)<=set(s["id"] for s in screens)
# Only explicitly marked learner-facing text; never show author-side criteria/answers.
marker=re.compile(r"\*\*(?:[^*\n]*?\. )?Текст[.:]\*\*")
blocks=collections.OrderedDict()
guardian_candidates=collections.defaultdict(list)
counts=collections.Counter()
audit_rows=[]
coverage=collections.Counter()
bulk_by_adapter=collections.Counter()
bulk_by_block=collections.Counter()
bulk_adapt=runpy.run_path("overlays/v158/bulk_catalog.py")["make_bulk"](data,load)
study_adapt=runpy.run_path("overlays/v158/study_catalog.py")["make_study"]()
study_by_adapter=collections.Counter()
creative_adapt=runpy.run_path("overlays/v158/creative_catalog.py")["make_creative"]()
creative_by_adapter=collections.Counter()
workshop_adapt=runpy.run_path("overlays/v158/workshop_catalog.py")["make_workshop"](data,load)
workshop_counts=collections.Counter()
quiz_reserve_module=runpy.run_path("overlays/v158/theory_reserve_catalog.py")
quiz_reserve_ids=set()
quiz_reserve_cards=0
quality_counts=collections.Counter()
quality_by_adapter=collections.Counter()
def same_timed_material(practice,work):
    if work.get("kind")!="score" or work.get("control") or work.get("demoOnly") or work.get("echo") or work.get("chooseOne"):return False
    a=practice.get("frames",[]);b=work.get("frames",[])
    if not a or len(a)!=len(b):return False
    def signature(f):
        return (f.get("ref"),f.get("totalTicks"),f.get("pulseTicks"),sorted((n["pitch"],n["at"],n["duration"]) for n in f["notes"]))
    return all(y.get("staves") and not y.get("background") and signature(x)==signature(y) for x,y in zip(a,b))

supported={
"002.01-T01","002.01-T02","002.02-T01","002.02-T02","002.03-T01","002.03-T02",
"002.04-T01","002.04-T02","002.05-T01","002.05-T02","002.06-T01","002.06-T02"}
assert supported<=tasks.keys()
# Guided pitch practice is a supplemental adapter, not the original task's full assessment.
# No control, timing, ensemble, score reading or compound payload may be silently substituted.
pitch_keys=set("sequences notes pitchClasses tempo octavePolicy display repetitions scoreRefs assessmentEnabled free noFingeringScore noReadingCredit releaseBetweenRepeated releaseBeforeTransfer noStretch noMastery tasteScored rejectSimultaneous handEvidence partGroupRefs pedal fingers hands spelling physicalToneAssessment".split())
def pitch_drill(t):
    p=t.get("payload") or {}
    # Four explicitly authored free keyboard patterns, including repeated notes.
    if t["id"] in ("063.3-T01","064.3-T01","111.1-T02","114.2-T01") and t["mode"]=="free_practice":
        seq=p.get("notes",p.get("sequence"))
        if p.get("scoreRefs") or not isinstance(seq,list) or not seq or not all(type(n) is int and 36<=n<=96 for n in seq):return None
        return {"patterns":[{"notes":seq}],"policy":"exact","noStretch":False}
    if t["id"].startswith("002.") or t["mode"] not in ("physical_practice","midi_practice","sequence","free_sequence"): return None
    if set(p)-pitch_keys or p.get("tempo") is not None or p.get("free") is False or p.get("scoreRefs") or p.get("partGroupRefs") or p.get("pedal") not in (None,"off"): return None
    seq=p.get("sequences")
    if seq is None: seq=[p["notes"]] if p.get("notes") else [p["pitchClasses"]] if p.get("pitchClasses") else None
    if not isinstance(seq,list) or not seq or not all(isinstance(a,list) and 0<len(a)<=32 and all(type(n) is int and 0<=n<=127 for n in a) for a in seq): return None
    policy=p.get("octavePolicy")
    if policy not in (None,"absolute","any","whole_sequence_shift"): return None
    if p.get("pitchClasses") and (policy!="any" or not all(n<12 for n in p["pitchClasses"])): return None
    if policy=="any" and not p.get("pitchClasses"): return None
    reps=p.get("repetitions",1)
    if type(reps) is not int or not 1<=reps<=4: return None
    policy={"absolute":"exact",None:"exact","any":"pitch_class","whole_sequence_shift":"octave_shift"}[policy]
    frames=[]
    for i,a in enumerate(seq):
        f={"notes":a}
        hands=p.get("hands",[])
        fingers=p.get("fingers",[])
        if isinstance(hands,list) and len(hands)==len(seq) and hands[i] in ("RH","LH"): f["hand"]=hands[i]
        if isinstance(fingers,list) and len(fingers)==len(seq) and isinstance(fingers[i],list) and len(fingers[i])==len(a) and all(type(n) is int and 1<=n<=5 for n in fingers[i]): f["fingers"]=fingers[i]
        frames.append(f)
    return {"patterns":frames*reps,"policy":policy,"noStretch":bool(p.get("noStretch"))}
chord_drill,timed_drill=runpy.run_path("overlays/v158/timing_catalog.py")["make_adapters"](data,load)
ear_adapt=runpy.run_path("overlays/v158/ear_catalog.py")["make_ear"](data,load)
# Velocity exercises use the authored pitches; rhythm is deliberately a separate criterion.
expression_scores={s["id"]:s for s in load(data/"WORLD7_EXPRESSION_PROFILES.json")["scoreProfiles"] if s.get("assessmentEnabled") is False}
def pedal_adapter(t):
    # First pedal experience and clear-before-change exercise. Delayed pedal change
    # requires a separate stricter held-chord/reset evaluator and remains pending.
    if t["id"] not in ("067.4-T01","068A.3-T01") or t["mode"]!="pedal_practice":return None
    p=t["payload"];refs=p.get("scoreRefs",[])
    if len(refs)!=1 or refs[0] not in expression_scores:return None
    score=expression_scores[refs[0]]
    notes=[{"pitch":n,"at":a["at"],"duration":a["duration"]} for a in score["attacks"] for n in a["midi"]]
    base={"ref":refs[0],"notes":notes,"totalTicks":score["totalTicks"],"pulseTicks":480}
    def changes(down,up):
        assert len(down)==len(up)
        return [{"tick":round(beat*480),"down":flag} for a,b in zip(down,up) for beat,flag in ((a,True),(b,False))]
    if t["id"]=="067.4-T01":
        frames=[dict(base,pedal=[],label="Без педали"),dict(base,pedal=changes([.5],[3.5]),label="С педалью")]
        return {"frames":frames,"bpm":p["bpm"],"kind":"single"}
    return {"frames":[dict(base,pedal=changes(p["down"],p["up"]),label="Отпусти педаль перед сменой аккорда")],"bpm":p["bpmRange"][0],"kind":"before"}
def articulation_adapter(t):
    if t["id"] not in ("063.3-T02","064.3-T02") or t["mode"]!="articulation_practice":return None
    p=t["payload"];refs=p.get("scoreRefs",[])
    if len(refs)!=1 or refs[0] not in expression_scores:return None
    score=expression_scores[refs[0]]
    attacks=score["attacks"]
    if not all(len(a["midi"])==1 for a in attacks):return None
    notes=[{"pitch":a["midi"][0],"at":a["at"],"duration":a["duration"]} for a in attacks]
    kind="legato" if t["id"]=="063.3-T02" else "staccato"
    indices=[i for a,b in p["slurs"] for i in range(a,b)] if kind=="legato" else p["staccatoIndices"]
    required=p["minGood"] if kind=="legato" else len(indices)
    assert len(indices)==len(set(indices)) and all(0<=i<len(notes)-(1 if kind=="legato" else 0) for i in indices)
    return {"frames":[{"ref":refs[0],"notes":notes,"totalTicks":score["totalTicks"],"pulseTicks":480}],"bpm":p["bpm"],"kind":kind,"indices":indices,"required":required}
def velocity_adapter(t):
    tid=t["id"];p=t.get("payload") or {}
    if tid=="061A.3-T02" and t["mode"]=="velocity_calibration":
        return {"kind":"calibration","patterns":[]}
    if tid not in ("061A.4-T01","061B.2-T01","062.3-T01","062.4-T01","065.3-T01") or t["mode"]!="expressive_practice":return None
    refs=p.get("scoreRefs",[])
    if tid=="065.3-T01":
        if len(refs)!=2 or not all(r in expression_scores for r in refs):return None
        patterns=[];indices=[]
        for ref,accents in zip(refs,p["accentsByRef"]):
            notes=[a["midi"][0] for a in expression_scores[ref]["attacks"] if len(a["midi"])==1]
            if len(notes)!=8 or len(accents)!=2 or not (0<=accents[0]<4<=accents[1]<8):return None
            patterns.extend([notes[:4],notes[4:]])
            indices.extend([accents[0],accents[1]-4])
        return {"kind":"accent","patterns":patterns,"labels":["Выдели "+str(i+1)+"-ю ноту" for i in indices],"directions":indices}
    if len(refs)!=1 or refs[0] not in expression_scores:return None
    attacks=expression_scores[refs[0]]["attacks"]
    if not all(len(a["midi"])==1 and 36<=a["midi"][0]<=96 for a in attacks):return None
    notes=[a["midi"][0] for a in attacks]
    if tid=="061A.4-T01" and len(notes)==6:
        return {"kind":"contrast","patterns":[notes[:3],notes[3:]],"labels":["Тихо (p)","Громче (f)"],"directions":[1],"factor":0.3,"minimum":5}
    if tid=="061B.2-T01" and len(notes)==4:
        return {"kind":"contrast","patterns":[notes]*6,"labels":["Тихо (p)","Средне (mf)","Громче (f)","Громче (f)","Средне (mf)","Тихо (p)"],"directions":[1,1,0,-1,-1],"factor":0.15,"minimum":3}
    if tid in ("062.3-T01","062.4-T01") and len(notes)==8:
        return {"kind":"trend","patterns":[notes[:4],notes[4:]],"labels":["Постепенно громче","Постепенно тише"],"directions":[1,-1]}
    return None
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
            else:
                drill=pitch_drill(t)
                if drill:
                    entry["adapter"]="pitch_drill"
                    entry["payload"]=drill
                    counts["pitchDrills"]+=1
                else:
                    chord=chord_drill(t)
                    timed=timed_drill(t) if not chord else None
                    if chord:
                        entry["adapter"]="chord_drill"
                        entry["payload"]=chord
                        counts["chordDrills"]+=1
                    elif timed:
                        entry["adapter"]="timed_drill"
                        entry["payload"]=timed
                        counts["timedDrills"]+=1
                    else:
                        articulation=articulation_adapter(t)
                        velocity=velocity_adapter(t)
                        pedal=pedal_adapter(t)
                        if pedal:
                            entry["adapter"]="pedal_drill"
                            entry["payload"]=pedal
                            counts["pedal_drill"]+=1
                        elif articulation:
                            entry["adapter"]="articulation_drill"
                            entry["payload"]=articulation
                            counts["articulation_drill"]+=1
                        elif velocity:
                            entry["adapter"]="velocity_calibration" if velocity["kind"]=="calibration" else "velocity_drill"
                            entry["payload"]=velocity
                            counts[entry["adapter"]]+=1
                        else:
                            ear=ear_adapt(t)
                            if ear:
                                entry["adapter"],entry["payload"]=ear
                                counts[ear[0]]+=1
            if not ready and not entry.get("adapter"):
                bulk=bulk_adapt(t)
                if bulk:
                    entry["adapter"],entry["payload"],entry["bulkScope"]=bulk
                    adapter=entry["adapter"]
                    count_key={"pitch_drill":"pitchDrills","timed_drill":"timedDrills","chord_drill":"chordDrills"}.get(adapter,adapter)
                    counts[count_key]+=1
                    bulk_by_adapter[adapter]+=1
                    bulk_by_block[lesson["block"]]+=1
            if not ready and not entry.get("adapter"):
                study=study_adapt(t)
                if study:
                    entry["adapter"],entry["payload"],entry["bulkScope"]=study
                    counts[entry["adapter"]]+=1
                    study_by_adapter[entry["adapter"]]+=1
            if not ready and not entry.get("adapter"):
                creative=creative_adapt(t)
                if creative:
                    entry["adapter"],entry["payload"],entry["bulkScope"]=creative
                    counts[entry["adapter"]]+=1
                    creative_by_adapter[entry["adapter"]]+=1
            if t["id"] in control_previews:
                assert not ready and not entry.get("adapter"),t["id"]
                entry["controlPreview"]=control_previews[t["id"]]
            if not ready and not entry.get("adapter") and not entry.get("controlPreview") and lid!="001":
                work=workshop_adapt(t)
                if work:
                    if quiz_reserve_module["attach"](t,work):
                        quiz_reserve_ids.add(t["id"])
                        quiz_reserve_cards+=len(work["quizReserves"][0]["items"])
                    entry["workshop"]=work
                    workshop_counts[work["kind"]]+=1
            adapter=entry.get("adapter","")
            if lid=="001":
                state="dedicated_first_lesson"
                reason="Отдельный интерфейс урока 001; статус зависит от режима задания."
            elif ready:
                state="native"
                reason="Специальный интерфейс урока 002."
            elif adapter:
                state="creative_support" if adapter.startswith("creative_") else "manual_support" if adapter=="manual_review" else "exposure" if adapter=="audio_example" else "diagnostic" if adapter=="velocity_calibration" else "partial_training"
                reason=entry.get("bulkScope","Специализированная учебная тренировка; не самостоятельный зачёт.")
            elif entry.get("controlPreview"):
                state="control_preview"
                reason="Локальный пробный контроль без подсказок в попытке; без подтверждения независимости и зачёта."
            elif entry.get("workshop"):
                state="workshop_control" if entry["workshop"].get("control") else "workshop_practice"
                reason=entry["workshop"]["scope"]
            elif re.search(r"control|reserve|candidate|assessment",t["mode"]):
                state="independent_control_pending"
                reason="Нужен отдельный проверенный критерий и независимый банк заданий."
            elif re.search(r"self_check|manual|setup|hardware|fallback|checklist|plan|report|summary",t["mode"]):
                state="manual_or_support_pending"
                reason="Нужен экран самостоятельной проверки, объяснения или работы с инструментом."
            elif re.search(r"creative|project|record|edit|improv|concert|portfolio|quantize",t["mode"]):
                state="editor_or_project_pending"
                reason="Нужен редактор, запись исполнения или проектный интерфейс."
            else:
                state="specialized_interaction_pending"
                reason="Нужен специализированный механизм либо однозначные входные данные."
            if state=="partial_training":
                quality_counts["partialReviewed"]+=1
                quality_by_adapter[adapter]+=1
                criterion=t.get("criterion","")
                feedback=t.get("feedback","")
                criterion=criterion if isinstance(criterion,str) else ""
                feedback=feedback if isinstance(feedback,str) else ""
                entry["sourceReview"]={"criterion":criterion,"feedback":feedback}
                quality_counts["withSourceCriterion"]+=bool(criterion.strip())
                if adapter=="pitch_drill":
                    entry["recallPractice"]=True
                    quality_counts["pitchRecall"]+=1
                if adapter=="timed_drill":
                    try:
                        supplement=workshop_adapt(t)
                        if supplement and same_timed_material(entry["payload"],supplement):
                            entry["supplement"]=supplement
                            quality_counts["notationSupplement"]+=1
                    except (KeyError,TypeError,ValueError,IndexError) as e:
                        print("NOTATION_SUPPLEMENT_UNAVAILABLE",t["id"],repr(e))
            coverage[state]+=1
            audit_rows.append({"block":lesson["block"],"lesson":lid,"screen":sid,"task":t["id"],"mode":t["mode"],"status":state,"adapter":adapter,"new_bulk":int("bulkScope" in entry),"scope":reason})
            ts.append(entry)
        cards.append({"id":sid,"title":title,"text":text,"tasks":ts})
        counts["screens"]+=1
        counts["tasks"]+=len(ts)
    write(out/(lid+".json"),{"id":lid,"title":lesson["title"],"screens":cards})
    # Select existing executable tasks from this block, not unimplemented control candidates.
    # These are rehearsals of taught material, not independent final assessment.
    for si,screen in enumerate(cards):
        for ti,entry in enumerate(screen["tasks"]):
            adapter=entry.get("adapter")
            kind=None
            if adapter in ("pitch_drill","timed_drill","chord_drill","echo_drill","velocity_drill","articulation_drill","pedal_drill"): kind="midi"
            elif adapter=="staff_drill": kind="midi" if entry["payload"]["kind"]=="midi" else "theory"
            elif adapter=="rhythm_builder": kind="theory"
            elif adapter in ("ear_drill","dictation_drill"): kind="ear"
            elif adapter=="theory_drill": kind="theory"
            elif entry["ready"]:
                if entry["id"] in ("002.01-T02","002.02-T02","002.03-T02","002.04-T02","002.05-T02","002.06-T01"): kind="midi"
                elif entry["id"]=="002.05-T01": kind="ear"
                elif entry["id"] in ("002.03-T01","002.04-T01","002.06-T02"): kind="theory"
            if lid!="001" and kind:
                guardian_candidates[lesson["block"]].append({"lesson":lid,"screen":si,"task":ti,"id":entry["id"],"kind":kind,"title":screen["title"]})
    blocks.setdefault(lesson["block"],[]).append({"id":lid,"title":lesson["title"],"screens":len(cards),"taskIds":[t["id"] for s in cards for t in s["tasks"]],"scoredTrainingIds":[t["id"] for s in cards for t in s["tasks"] if (t["ready"] and t["id"] not in ("002.01-T01","002.02-T01")) or t.get("adapter") in ("pitch_drill","timed_drill","chord_drill","theory_drill","ear_drill","echo_drill","dictation_drill","velocity_drill","articulation_drill","pedal_drill","staff_drill","rhythm_builder")],"pitchDrills":sum(t.get("adapter")=="pitch_drill" for s in cards for t in s["tasks"]),"timedDrills":sum(t.get("adapter")=="timed_drill" for s in cards for t in s["tasks"]),"chordDrills":sum(t.get("adapter")=="chord_drill" for s in cards for t in s["tasks"]),**{k:sum(t.get("adapter")==k for s in cards for t in s["tasks"]) for k in ("theory_drill","ear_drill","echo_drill","dictation_drill","audio_example","velocity_drill","velocity_calibration","articulation_drill","pedal_drill","staff_drill","rhythm_builder","manual_review","creative_editor","creative_play","creative_record","creative_compare","creative_quantize","creative_portfolio")}})
assert counts["velocity_drill"]==5 and counts["velocity_calibration"]==1 and counts["articulation_drill"]==2 and counts["pedal_drill"]==2,counts
assert counts["screens"]==660 and counts["tasks"]==1238
assert counts["learnerText"]==531 and counts["pitchDrills"]>=88 and counts["timedDrills"]>0 and counts["chordDrills"]>0,counts
index={"schema":1,"lessons":153,"screens":660,"tasks":1238,"learnerText":counts["learnerText"],"interactiveTasks":len(supported),"pitchDrills":counts["pitchDrills"],"timedDrills":counts["timedDrills"],"chordDrills":counts["chordDrills"],"blocks":[{"title":k,"lessons":v} for k,v in blocks.items()]}
for k in ("theory_drill","ear_drill","echo_drill","dictation_drill","audio_example","velocity_drill","velocity_calibration","articulation_drill","pedal_drill","staff_drill","rhythm_builder","manual_review","creative_editor","creative_play","creative_record","creative_compare","creative_quantize","creative_portfolio"):
    if k=="creative_portfolio":
        assert counts[k]==0,(k,counts) # migrated to the linked project studio below
    else:
        assert counts[k]>0,(k,counts)
    index[k]=counts[k]
guardians=[]
for b in index["blocks"]:
    candidates=guardian_candidates[b["title"]]
    selected=[]
    for kind in ("midi","ear","theory"):
        pool=[c for c in candidates if c["kind"]==kind]
        if pool: selected.append(pool[-1])
    terminal=b["lessons"][-1]
    guardian={"id":terminal["id"],"block":b["title"],"title":terminal["title"],"tasks":selected}
    terminal["guardian"]=True
    guardians.append(guardian)
assert len(guardians)==13 and len({g["id"] for g in guardians})==13
index["guardians"]=guardians
assert len(audit_rows)==1238 and len({r["task"] for r in audit_rows})==1238
assert sum(coverage.values())==1238
assert sum(bulk_by_adapter.values())>=40,bulk_by_adapter
connected=sum(coverage[k] for k in ("dedicated_first_lesson","native","partial_training","exposure","diagnostic","manual_support","creative_support"))
assert sum(bulk_by_adapter.values())==133,bulk_by_adapter
assert study_by_adapter["staff_drill"]>=5 and study_by_adapter["rhythm_builder"]==1 and study_by_adapter["manual_review"]>=30,study_by_adapter
assert sum(study_by_adapter.values())==54,study_by_adapter
assert creative_by_adapter["creative_editor"]==16 and creative_by_adapter["creative_record"]==4 and creative_by_adapter["creative_play"]==10,creative_by_adapter
assert connected==554+sum(creative_by_adapter.values()),(connected,creative_by_adapter)
assert coverage["control_preview"]==len(control_previews)==36
connected+=coverage["control_preview"]
assert sum(workshop_counts.values())==coverage["workshop_control"]+coverage["workshop_practice"]
assert sum(workshop_counts.values())>=50,workshop_counts
connected+=sum(workshop_counts.values())
assert connected==1238,(connected,workshop_counts)
assert workshop_counts["studio"]==14,workshop_counts
index["coverage"]={"total":1238,"connected":connected,"controlPreview":coverage["control_preview"],"workshopAdded":sum(workshop_counts.values()),"workshopByKind":dict(workshop_counts),"workshopControl":coverage["workshop_control"],"pending":1238-connected,"bulkAdded":sum(bulk_by_adapter.values())+sum(study_by_adapter.values())+sum(creative_by_adapter.values()),"creativeAdded":sum(creative_by_adapter.values()),"creativeByAdapter":dict(creative_by_adapter),"previousBulkAdded":sum(bulk_by_adapter.values()),"studyAdded":sum(study_by_adapter.values()),"studyByAdapter":dict(study_by_adapter),"manualSupport":coverage["manual_support"],"byStatus":dict(coverage),"bulkByAdapter":dict(bulk_by_adapter),"bulkByBlock":dict(bulk_by_block)}
assert quality_counts["partialReviewed"]==coverage["partial_training"]==439
assert quality_counts["pitchRecall"]==counts["pitchDrills"]==110
index["qualityPass"]={"partialRoutes":quality_counts["partialReviewed"],"sourceCriteria":quality_counts["withSourceCriterion"],"pitchRecall":quality_counts["pitchRecall"],"notationSupplement":quality_counts["notationSupplement"],"workshopFirstAttempt":coverage["workshop_control"],"previewAttemptIntegrity":coverage["control_preview"],"partialByAdapter":dict(quality_by_adapter),"formalCredit":0}
new_ear_reserves=[v for plan in control_previews.values() for v in plan.get("variants",[]) if v.get("newStimulusCandidate")]
index["qualityPass"]["newEarReserveSets"]=len(new_ear_reserves)
index["qualityPass"]["newEarReserveCards"]=sum(len(v["cards"]) for v in new_ear_reserves)
assert index["qualityPass"]["newEarReserveSets"]==18 and index["qualityPass"]["newEarReserveCards"]==110
assert quiz_reserve_ids==set(quiz_reserve_module["BANK"]),(quiz_reserve_ids,set(quiz_reserve_module["BANK"]))
assert len(quiz_reserve_ids)==22 and quiz_reserve_cards==88
index["qualityPass"]["theoryReserveSets"]=len(quiz_reserve_ids)
index["qualityPass"]["theoryReserveCards"]=quiz_reserve_cards
print("QUALITY PASS:",json.dumps(index["qualityPass"],ensure_ascii=False))
audit=Path("course-audit")
audit.mkdir(parents=True,exist_ok=True)
with (audit/"methodcourse-task-coverage.tsv").open("w",encoding="utf-8-sig",newline="") as f:
    writer=csv.DictWriter(f,fieldnames=list(audit_rows[0]),delimiter="\t")
    writer.writeheader()
    writer.writerows(audit_rows)
write(audit/"methodcourse-coverage-summary.json",index["coverage"])
control_rows=[dict(r,reserveCandidates=len(control_reserves.get(r["task"],[]))) for r in audit_rows if re.search(r"control|reserve|candidate|assessment",r["mode"])]
write(audit/"methodcourse-control-inventory.json",{"total":len(control_rows),"preview":len(control_previews),"tasks":control_rows})
print("FULL COURSE COVERAGE:",json.dumps(index["coverage"],ensure_ascii=False))
print("WORKSHOP TASKS:",json.dumps([r["task"] for r in audit_rows if r["status"].startswith("workshop_")]))
print("PENDING BY MODE:",json.dumps(collections.Counter(r["mode"] for r in audit_rows if r["status"].endswith("_pending")),ensure_ascii=False))
print("PENDING TASKS:",json.dumps([(r["task"],r["mode"]) for r in audit_rows if r["status"].endswith("_pending")],ensure_ascii=False))
write(out/"index.json",index)
print("Guardian rehearsal inventory:", [(g["id"],len(g["tasks"])) for g in guardians])
subprocess.run(["node","overlays/v158/glossary.mjs",str(out)],check=True)
print("Method course assets:",counts,"lesson 002 interactive:",len(supported))
