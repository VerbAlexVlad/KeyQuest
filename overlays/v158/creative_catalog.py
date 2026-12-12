"""Creative exercises. Preserve original versions; no independent credit."""
def make_creative():
    white=[60,62,64,65,67]
    ds=[240,480,960,1440,1920]
    def editor(rule,bars,notes,durations,minA=1,maxA=64,**extra):
        return dict(rule=rule,bars=bars,notes=notes,durations=durations,minA=minA,maxA=maxA,**extra)
    editors={
        "060.05-T01":editor("harmony",4,[60,62,64,65,67,69,71,72,74,76,77,79],[480,960,1920],chords=["C","F","G","C"]),
        "101.3-T01":editor("motif",1,white,[240,480,960],3,4),
        "102.3-T03":editor("period",4,white,ds,4,32),
        "103A.3-T01":editor("variation",1,white,ds,3,4,source="101.3-T01",fallback=[[60,480],[64,480],[67,960]]),
        "104.3-T02":editor("black",1,[66,68,70,73,75,78],ds,3,5),
        "107.3-T01":editor("aba",6,[60,62,64,65,67,69],ds,3,32,fallback=[[64,480],[67,480],[60,960],[62,480],[64,480],[60,960]]),
        "108A.3-T01":editor("harmony",4,[60,62,64,65,67,69],ds,4,32,chords=["C","G","C","C"],source="102.3-T03"),
        "110.2-T01":editor("project",4,[60,62,64,65,67,69,71,72],ds,4,32,chords=["C","F","G","C"])
    }
    # Each control remains a local composition exercise, never formal mastery.
    editors.update({
        "101.4-T02":editor("repeat",2,white,[240,480,960],6,8,source="101.3-T01"),
        "102.4-T01":editor("answer",2,white,ds,2,16,chords=["C","C"],final=[60,72]),
        "103A.4-T01":editor("two_variations",1,white,ds,3,3,fallback=[[67,480],[64,480],[60,960]]),
        "104.4-T01":editor("pentatonic",2,[57,60,62,64,67,69,72],ds,2,16,scales=[{"name":"До мажор","notes":[60,62,64,67,69,72],"final":[60,72]},{"name":"Ля минор","notes":[57,60,62,64,67,69],"final":[57,69]}]),
        "105B.4-T02":editor("blues",4,[60,63,65,66,67,70,72],ds,3,32,chords=["C","C","F","C"],distinct=3,restTicks=240),
        "107.4-T02":editor("aba",6,[60,62,64,65,67,69],ds,3,48,source="107.3-T01"),
        "108A.4-T02":editor("two_maps",4,[60,62,64,65,67,69,71,72],ds,4,32,chords=["C","G","C","C"],source="108A.3-T01"),
        "108B.3-T01":editor("arrangement",4,[60,62,64,65,67,69,71,72],ds,4,32,chords=["C","F","G","C"],source="108A.3-T01"),
        "108B.4-T01":editor("arrangement",4,[60,62,64,65,67,69,71,72],ds,4,32,chords=["C","F","G","C"],source="108B.3-T01"),
        "110.3-T01":editor("expression",4,[60,62,64,65,67,69,71,72],ds,4,32,chords=["C","F","G","C"],source="110.2-T01"),
    })
    editors["108A.3-T01"]["rule"]="two_maps"
    own={"101.4-T03":("101.3-T01",2),"102.4-T02":("102.4-T01",1),"103A.3-T02":("103A.3-T01",1),"103A.4-T02":("103A.4-T01",1),"104.4-T03":("104.4-T01",1),"107.3-T02":("107.3-T01",1),"107.4-T03":("107.4-T02",1),"108A.4-T03":("108A.4-T02",1),"108B.4-T02":("108B.4-T01",1),"110.3-T02":("110.3-T01",1),"060.05-T02":("060.05-T01",1)}
    records={"109.1-T02","109.2-T01","110.4-T01","119.2-T01","119.3-T02"}
    def adapt(t):
        mode=t["mode"];tid=t["id"];p=t.get("payload") or {}
        if t.get("assessmentEnabled") is not False:return None
        # The selected A/B/C project uses the dedicated linked studio.
        if tid in ("110.2-T01","110.3-T01","110.3-T02","110.4-T01","110.5-T02"):return None
        if mode in ("creative_editor","creative_control") and tid in editors:
            return "creative_editor",editors[tid],"Учебный редактор мелодии: заполнение тактов, допустимые звуки и сохранение версий. Не оценка художественного результата."
        if mode in ("own_score_play","creative_midi") and tid in own:
            source,repeat=own[tid]
            return "creative_play",{"source":source,"repeat":repeat,"background":tid in ("060.05-T02","108A.4-T03","108B.4-T02","110.3-T02")},"Репетиция по собственной мелодии с MIDI-проверкой высот и времени. Не независимый контроль."
        if mode in ("record_practice","record_take") and tid in records:
            return "creative_record",{"group":"concert" if tid.startswith("119.") else "workshop","bpm":p.get("bpm",55)},"Локальная запись завершённых нажатий и отпусканий без педали либо числовых показателей. Не запись звука и не полный концертный отчёт."
        if mode=="compare_takes" and tid=="119.3-T01":
            return "creative_compare",{"group":"concert"},"Сравнение сохранённых дублей одной версии. Темп является меткой, не измерением."
        if mode=="quantize_preview" and tid=="109.3-T01" and p.get("raw")==[[60,0,960],[62,1040,1940],[64,1990,3990]]:
            return "creative_quantize",{"raw":p["raw"],"gridMs":1000},"Учебное сравнение исходных времён и предложенной сетки. Не автоматическая правка записи ученика."
        if mode=="portfolio" and tid=="110.5-T02":
            return "creative_portfolio",{},"Локальный список сохранённых мелодий. Исполнение и итоговый зачёт отдельно."
        return None
    return adapt
