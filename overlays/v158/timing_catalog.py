"""Supplementary practice, never a replacement for a control or the original full task."""
def make_adapters(data, load):
    scores={}
    parts={}
    for filename,key in [
        ("WORLD2_TIMELINE_PROFILES","profiles"),
        ("WORLD5_COMPILED_NOTATION","profiles"),
        ("WORLD6_CHORD_PART_PROFILES","chordProfiles"),
        ("WORLD7_EXPRESSION_PROFILES","scoreProfiles"),
        ("WORLD8_TECHNIQUE_RHYTHM_PROFILES","scoreProfiles"),
        ("WORLD10_READING_PROFILES","scoreProfiles")]:
        for p in load(data/(filename+".json"))[key]:
            if p.get("assessmentEnabled") is False:
                assert p["id"] not in scores,p["id"]
                scores[p["id"]]=p
    for filename,key in [("WORLD4_PART_PROFILES","profiles"),("WORLD6_CHORD_PART_PROFILES","partProfiles"),("WORLD8_TECHNIQUE_RHYTHM_PROFILES","partProfiles")]:
        for p in load(data/(filename+".json"))[key]:
            if p.get("assessmentEnabled") is False and p.get("mode","practice")=="practice" and set(p.get("studentParts",[]))=={"RH","LH"} and not p.get("backgroundParts"):
                parts[p["id"]]=p
    # Earliest plain monophonic duration examples have no separate timeline profile.
    for p in load(data/"NOTE_BANK.json")["bank"]:
        if (p["id"].startswith(("009.","010.")) or p["id"] in ("112.3-N001","113.2-N003","114.1-N001","114.2-N001","114.2-N004")) and p.get("mode")=="timed" and not p.get("issues"):
            scores.setdefault(p["id"],p)
    def frame(ref,p,attacks=None):
        attacks=p.get("attacks",p.get("groups",[])) if attacks is None else attacks
        total=p.get("totalTicks")
        pulse=p.get("pulseTicks",720 if p.get("meter")==[6,8] else 480)
        if type(total) is not int or not 1<=total<=38400 or pulse not in (480,720) or p.get("ppq",480)!=480: return None
        notes=[]
        for a in attacks:
            midi=a.get("midi")
            if midi is None: midi=[a.get("note")]
            if not isinstance(midi,list) or not midi or not all(type(n) is int for n in midi) or len(set(midi))!=len(midi): return None
            start=a.get("at");duration=a.get("duration")
            if type(start) is not int or type(duration) is not int or start<0 or duration<=0 or start+duration>total: return None
            for n in midi:
                if type(n) is not int or not 36<=n<=96: return None
                notes.append({"pitch":n,"at":start,"duration":duration})
        if not 1<=len(notes)<=192:return None
        ends={}
        for n in sorted(notes,key=lambda x:(x["at"],x["pitch"])):
            if n["at"]<ends.get(n["pitch"],-1): return None
            ends[n["pitch"]]=n["at"]+n["duration"]
        return {"ref":ref,"notes":sorted(notes,key=lambda x:(x["at"],x["pitch"])),"totalTicks":total,"pulseTicks":pulse,"pickup":bool(p.get("pickup"))}
    def group_frame(ref,p):
        aa=[]
        for name in ("RH","LH"):
            a=p.get("parts",{}).get(name,{})
            if not isinstance(a,dict): return None
            aa.extend(a.get("attacks",[]))
        return frame(ref,p,aa)
    def chords(t):
        p=t.get("payload") or {}
        # Explicit ensemble rehearsals: the shown voicing is one training example.
        # Do not claim hardware accompaniment, chord recognition or inversion credit.
        if t["id"] in ("024.02-T02","024.03-T01","024.04-T02","026A.02-T01","026A.04-T03","026B.01-T02","026B.03-T03","027.02-T01") and t["mode"] in ("free_chord","free_chord_sequence"):
            voicings={"C":[48,52,55],"F":[53,57,60],"G":[55,59,62],"Am":[57,60,64]}
            seq=p.get("sets",p.get("examples"))
            if seq is None:
                names=p.get("chords",[])
                if not names or not all(n in voicings for n in names):return None
                seq=[voicings[n] for n in names]
            if not isinstance(seq,list) or not seq or not all(isinstance(a,list) and 1<=len(a)<=8 and len(set(a))==len(a) and all(type(n) is int and 36<=n<=96 for n in a) for a in seq):return None
            return {"sets":seq,"syncMs":180,"ensembleExample":True,"allowSingle":True}
        if t["mode"] not in ("chord","chord_optional","physical_practice","chord_practice","pair_practice"):return None
        if p.get("scoreRefs") or p.get("partGroupRefs") or p.get("backgroundParts") or p.get("internalBackground") or p.get("bpm") or p.get("bpmRange") or p.get("alternatives"):return None
        seq=p.get("sets",p.get("pairs"))
        if not isinstance(seq,list) or not seq or not all(isinstance(a,list) and 2<=len(a)<=8 and all(type(n) is int and 36<=n<=96 for n in a) and len(set(a))==len(a) for a in seq):return None
        sync=p.get("syncMs",p.get("syncMsProposal",180))
        if type(sync) is not int or not 1<=sync<=500:return None
        return {"sets":seq,"syncMs":sync}
    def timed(t):
        p=t.get("payload") or {}
        if t["mode"] not in ("physical_practice","midi_practice","timed_practice","timed_chord","timed_chord_practice","part_practice","two_part","pair_practice","rhythm_practice","scale_practice","free_read"):return None
        if p.get("backgroundParts") or p.get("internalBackground") or p.get("background") or p.get("dynamicPatternFrom") or p.get("fragmentRefsOnly") or p.get("pedal") not in (None,"off") or p.get("holdCommon"):return None
        if p.get("studentParts") and (not isinstance(p["studentParts"],list) or not all(isinstance(n,str) for n in p["studentParts"]) or set(p["studentParts"])!={"RH","LH"}):return None
        refs=p.get("scoreRefs",[])
        if not isinstance(refs,list) or not refs or not all(isinstance(r,str) for r in refs):return None
        group=p.get("partGroupRefs") or ([p["group"]] if isinstance(p.get("group"),str) else [])
        if not group and t["id"] in parts:group=[t["id"]]
        frames=[]
        if group:
            if not isinstance(group,list) or not all(isinstance(g,str) and g in parts for g in group):return None
            for g in group:
                q=group_frame(g,parts[g])
                if not q:return None
                frames.append(q)
        else:
            # Do not silently flatten two simultaneous parts into separate score drills.
            if t["mode"] in ("two_part","pair_practice","part_practice") or any(k in p for k in ("studentParts","phases","partGroupRefs")):return None
            if not all(ref in scores for ref in refs):return None
            for ref in refs:
                q=frame(ref,scores[ref])
                if not q:return None
                frames.append(q)
        bpm=p.get("bpm",p.get("bpmRange",50))
        if isinstance(bpm,list):bpm=bpm[0] if bpm else None
        if type(bpm) is not int or not 30<=bpm<=100:bpm=50
        if any(f["totalTicks"]*60000/f["pulseTicks"]/30>180000 for f in frames):return None
        if any(f["totalTicks"]*60000/f["pulseTicks"]/bpm>120000 for f in frames):return None
        return {"frames":frames,"bpm":bpm}
    return chords,timed
