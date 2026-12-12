"""Expressive score practice with explicitly scoped MIDI evidence."""
def make_expression(data,load,source,group_frame):
    p7=load(data/"WORLD7_EXPRESSION_PROFILES.json")
    marks={(x["taskId"],x["ref"]):x for x in p7["markings"]}
    pedal={(x["taskId"],x["ref"]):x for x in p7["pedalProfiles"]}
    ids={"061A.4-T02","061B.3-T03","061B.4-T01","062.4-T02","063.4-T01","064.4-T01","065.4-T01","066.4-T02","067.4-T02","068A.4-T01","068B.3-T01","068B.4-T01","070.2-T01","070.3-T01","070.4-T01"}
    def adapt(t):
        tid=t["id"];p=t.get("payload") or {}
        if tid not in ids:return None
        control="control" in t["mode"]
        bpm=p.get("bpm",p.get("bpmRange",50))
        if isinstance(bpm,list):bpm=bpm[0]
        if type(bpm) is not int:bpm=50
        fs=[]
        refs=p.get("scoreRefs",[])
        if tid in ("061B.3-T03","061B.4-T01"):
            parts={"RH":refs[0],"LH":refs[1]}
            phases=[["RH"],["LH"],["RH","LH"]] if tid=="061B.3-T03" else [["RH","LH"]]
            for i,phase in enumerate(phases):
                g=group_frame({"id":tid+"-"+str(i),"parts":parts,"studentParts":phase},p,True)
                if not g:return None
                if tid=="061B.4-T01":g["expression"]={"balance":True,"calibrate":True,"minContrast":5,"factor":.25}
                fs.append(g)
        else:
            for i,r in enumerate(refs):
                g=source(r,p,True)
                if not g:return None
                mark=marks.get((tid,r),{})
                e={}
                if mark:
                    e.update({"legato":mark.get("internalTransitions",[]),"staccato":mark.get("staccatoIndices",[]),"accents":mark.get("accentIndices",[]),"trends":mark.get("hairpins",[]),"dynamics":mark.get("dynamics") or []})
                    e["calibrate"]=bool(e["accents"] or e["trends"] or e["dynamics"])
                    e["minLegato"]=p.get("minLegato",p.get("minGood",len(e["legato"])))
                    e["minStaccato"]=p.get("minStaccato",len(e["staccato"]))
                if tid=="062.4-T02":
                    e={"trends":[{"start":0,"end":3,"direction":p["trendByRef"][i][0]},{"start":4,"end":7,"direction":p["trendByRef"][i][1]}],"calibrate":True}
                if tid=="066.4-T02":e={"phraseBars":p["phraseBars"]}
                pp=pedal.get((tid,r))
                if pp:
                    e={"pedal":pp["method"],"calibratePedal":True,"changes":pp["changes"],"serviceGrid":pp.get("serviceGridNotSilence",False)}
                    if pp["method"] in ("before","single"):
                        ds=pp["down"];us=pp["up"]
                        if not isinstance(ds,list):ds=[ds];us=[us]
                        e["pedalPlan"]=[{"tick":round(480*b),"down":d} for a,z in zip(ds,us) for b,d in [(a,True),(z,False)]]
                if e:g["expression"]=e
                fs.append(g)
        return {"kind":"score","frames":fs,"control":control,"bpm":bpm,"scope":"Отдельная MIDI-диагностика высоты, атаки, физического отпускания, штрихов, относительной velocity и CC64 по условиям задания. Акустическое звучание и физические пальцы не оцениваются; независимый зачёт не выдаётся."}
    return adapt
