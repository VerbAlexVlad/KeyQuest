"""New sound-stimulus candidates. Exact absolute-pitch set novelty is checked
against every current task payload and the note bank, not against an individual's
historical exposure. Class/tempo/voicing complexity is preserved; not formal credit."""
from copy import deepcopy

RESERVES={
  "084A.4-T01": [
    [
      [
        58,
        59
      ],
      [
        56,
        57
      ],
      [
        72,
        73
      ],
      [
        75,
        74
      ],
      [
        55,
        56
      ],
      [
        61,
        63
      ],
      [
        56,
        58
      ],
      [
        73,
        75
      ],
      [
        56,
        54
      ],
      [
        75,
        77
      ]
    ]
  ],
  "084B.4-T01": [
    [
      [
        72,
        75
      ],
      [
        51,
        54
      ],
      [
        76,
        73
      ],
      [
        69,
        73
      ],
      [
        59,
        63
      ],
      [
        75,
        71
      ],
      [
        63,
        68
      ],
      [
        73,
        68
      ],
      [
        71,
        76
      ]
    ],
    [
      [
        74,
        77
      ],
      [
        49,
        52
      ],
      [
        78,
        75
      ],
      [
        73,
        77
      ],
      [
        54,
        58
      ],
      [
        79,
        75
      ],
      [
        56,
        61
      ],
      [
        77,
        72
      ],
      [
        75,
        80
      ]
    ]
  ],
  "086A.4-T01": [
    [
      [
        59,
        63,
        66
      ],
      [
        51,
        55,
        58
      ],
      [
        56,
        60,
        63
      ],
      [
        49,
        53,
        56
      ],
      [
        68,
        72,
        75
      ],
      [
        56,
        61,
        65
      ],
      [
        59,
        62,
        66
      ],
      [
        51,
        54,
        58
      ],
      [
        56,
        59,
        63
      ],
      [
        49,
        52,
        56
      ],
      [
        66,
        69,
        73
      ],
      [
        56,
        61,
        64
      ]
    ],
    [
      [
        61,
        65,
        68
      ],
      [
        54,
        58,
        61
      ],
      [
        47,
        51,
        54
      ],
      [
        45,
        49,
        52
      ],
      [
        69,
        73,
        76
      ],
      [
        58,
        63,
        67
      ],
      [
        61,
        64,
        68
      ],
      [
        54,
        57,
        61
      ],
      [
        63,
        66,
        70
      ],
      [
        47,
        50,
        54
      ],
      [
        68,
        71,
        75
      ],
      [
        58,
        63,
        66
      ]
    ]
  ],
  "086A.4-T02": [
    [
      [
        54,
        58,
        63
      ],
      [
        55,
        58,
        63
      ]
    ],
    [
      [
        56,
        60,
        65
      ],
      [
        54,
        57,
        62
      ]
    ]
  ],
  "081.4-T01": [
    [
      [
        63,
        64,
        66
      ],
      [
        54,
        53,
        52
      ],
      [
        68,
        68,
        68
      ],
      [
        63,
        67,
        66
      ],
      [
        65,
        61,
        63
      ],
      [
        62,
        62,
        66
      ],
      [
        68,
        66,
        66
      ],
      [
        56,
        60,
        59
      ],
      [
        63,
        63,
        61
      ],
      [
        64,
        66,
        66
      ]
    ],
    [
      [
        65,
        66,
        68
      ],
      [
        55,
        54,
        52
      ],
      [
        70,
        70,
        70
      ],
      [
        63,
        68,
        66
      ],
      [
        66,
        62,
        63
      ],
      [
        61,
        61,
        65
      ],
      [
        64,
        63,
        63
      ],
      [
        57,
        61,
        59
      ],
      [
        62,
        62,
        61
      ],
      [
        66,
        68,
        68
      ]
    ]
  ]
}

def stimulus_key(ns):
    return tuple(sorted(ns))

def inventory(tasks,bank):
    known=set()
    def scan(value):
        if isinstance(value,list):
            if len(value)>=2 and all(type(n) is int and 36<=n<=96 for n in value):
                for size in (2,3,4):
                    for i in range(len(value)-size+1):
                        known.add(stimulus_key(value[i:i+size]))
            else:
                for v in value:scan(v)
        elif isinstance(value,dict):
            for v in value.values():scan(v)
    for t in tasks.values():scan(t.get("payload"))
    for b in bank:
        scan(b.get("attacks"))
        scan([n for a in b.get("attacks",[]) for n in a.get("midi",[])])
        scan(b.get("sequences"))
    return known

def contour_shape(ns):
    return [((b>a)-(b<a),0 if b==a else 1 if abs(b-a)<=2 else 2) for a,b in zip(ns,ns[1:])]

def append_reserves(data,load,tasks,plans):
    bank=load(data/"NOTE_BANK.json")["bank"]
    assert len(tasks)==1238 and len(bank)==646
    known=inventory(tasks,bank)
    nsets=ncards=0
    for tid,sets in RESERVES.items():
        plan=plans[tid]
        assert plan["kind"]=="ear_choice" and len(plan["variants"])==1
        original=plan["variants"][0]
        created=[]
        for i,notes_list in enumerate(sets,1):
            assert len(notes_list)==len(original["cards"])
            variant=deepcopy(original)
            variant["id"]=tid+"-new-stimulus-v202-"+str(i)
            variant["newStimulusCandidate"]=True
            for card,notes in zip(variant["cards"],notes_list):
                before=[e["midi"] for e in card["events"]]
                assert len(notes)==len(before) and len(notes) in (2,3)
                assert all(type(n) is int and 45<=n<=84 and abs(n-o)<=12 for n,o in zip(notes,before))
                if tid=="081.4-T01":
                    assert contour_shape(notes)==contour_shape(before)
                else:
                    # Same directed interval or chord voicing, different absolute pitches.
                    assert len({n-o for n,o in zip(notes,before)})==1
                k=stimulus_key(notes)
                assert k not in known,(tid,i,notes)
                known.add(k)
                for event,n in zip(card["events"],notes):event["midi"]=n
                ncards+=1
            created.append(variant);nsets+=1
        # The new candidates are tried before the old fixed material. No credit flags change.
        plan["variants"]=created+[original]
    assert nsets==9 and ncards==76,(nsets,ncards)
    print("EAR RESERVE CANDIDATES:",nsets,"sets",ncards,"cards; exact absolute-pitch sets excluded from source corpus")
    import runpy
    runpy.run_path("overlays/v158/ear_extra_reserves.py")["append_extra"](tasks,bank,plans,RESERVES)
