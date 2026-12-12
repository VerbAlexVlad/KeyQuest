"""Extra reserves for echo, bass and harmonic function.
Keep intervals, source timing and scoring unchanged; no formal mastery."""
from copy import deepcopy
EXTRA={
  "083.4-T01": {
    "type": "echo",
    "variants": [
      [
        [
          55,
          59,
          57,
          59,
          55
        ],
        [
          62,
          60,
          59,
          57,
          55
        ],
        [
          69,
          72,
          69,
          67,
          65
        ],
        [
          57,
          60,
          59,
          57,
          60
        ],
        [
          55,
          57,
          59,
          55,
          57,
          59
        ]
      ],
      [
        [
          65,
          69,
          67,
          69,
          65
        ],
        [
          79,
          77,
          76,
          74,
          72
        ],
        [
          57,
          60,
          57,
          55,
          53
        ],
        [
          69,
          72,
          71,
          69,
          72
        ],
        [
          65,
          67,
          69,
          65,
          67,
          69
        ]
      ]
    ]
  },
  "084B.4-T02": {
    "type": "echo",
    "variants": [
      [
        [
          52,
          57,
          55
        ],
        [
          59,
          63,
          61
        ]
      ],
      [
        [
          76,
          81,
          79
        ],
        [
          56,
          60,
          58
        ]
      ]
    ]
  },
  "085.4-T02": {
    "type": "echo",
    "variants": [
      [
        [
          61,
          68
        ],
        [
          59,
          71
        ],
        [
          50,
          59
        ]
      ],
      [
        [
          56,
          63
        ],
        [
          65,
          77
        ],
        [
          72,
          81
        ]
      ]
    ]
  },
  "087B.4-T03": {
    "type": "bass",
    "variants": [
      [
        [
          52,
          64,
          68,
          71
        ],
        [
          56,
          64,
          68,
          71
        ],
        [
          49,
          61,
          65,
          68
        ],
        [
          53,
          61,
          65,
          68
        ]
      ],
      [
        [
          54,
          66,
          70,
          73
        ],
        [
          58,
          66,
          70,
          73
        ],
        [
          51,
          63,
          67,
          70
        ],
        [
          55,
          63,
          67,
          70
        ]
      ]
    ]
  },
  "087A.4-T01": {
    "type": "function",
    "variants": [
      [
        [
          48,
          52,
          55,
          53,
          57,
          60
        ],
        [
          72,
          76,
          79,
          67,
          71,
          74
        ],
        [
          48,
          52,
          55,
          52,
          55,
          60
        ],
        [
          43,
          47,
          50,
          50,
          54,
          57
        ],
        [
          67,
          71,
          74,
          72,
          76,
          79
        ],
        [
          43,
          47,
          50,
          47,
          50,
          55
        ]
      ]
    ]
  }
}

def append_extra(tasks,bank,plans,previous):
    known=set()
    ordered=set()
    def scan(value):
        if isinstance(value,list):
            if len(value)>=2 and all(type(n) is int and 36<=n<=96 for n in value):
                for size in range(2,min(len(value),16)+1):
                    for i in range(len(value)-size+1):
                        ns=tuple(value[i:i+size])
                        ordered.add(ns)
                        if size<=4:known.add(tuple(sorted(ns)))
            else:
                for v in value:scan(v)
        elif isinstance(value,dict):
            for a,b in (("intro","target"),("A","B")):
                if isinstance(value.get(a),list) and isinstance(value.get(b),list):scan(value[a]+value[b])
            for v in value.values():scan(v)
    for t in tasks.values():scan(t.get("payload"))
    for b in bank:
        scan(b.get("attacks"))
        scan([n for a in b.get("attacks",[]) for n in a.get("midi",[])])
        scan(b.get("sequences"))
    for sets in previous.values():
        for cards in sets:
            for ns in cards:scan(ns)
    white={0,2,4,5,7,9,11}
    sets=cards=0
    for tid,config in EXTRA.items():
        plan=plans[tid]
        kind=config["type"]
        assert plan["kind"]==("ear_choice" if kind=="function" else "ear_midi")
        assert len(plan["variants"])==1
        original=plan["variants"][0]
        created=[]
        for i,nslist in enumerate(config["variants"],1):
            v=deepcopy(original)
            v["id"]=tid+"-reserve-v204-"+str(i)
            v["newStimulusCandidate"]=True
            assert len(nslist)==len(v["cards"])
            for c,ns in zip(v["cards"],nslist):
                before=[e["midi"] for e in c["events"]]
                assert len(ns)==len(before) and len({n-o for n,o in zip(ns,before)})==1
                shift=ns[0]-before[0]
                assert 0<abs(shift)<=12 and all(36<=n<=96 for n in ns)
                assert tuple(ns) not in ordered,(tid,ns)
                ordered.add(tuple(ns))
                if len(ns)<=4:
                    k=tuple(sorted(ns))
                    assert k not in known,(tid,ns)
                    known.add(k)
                if kind=="echo":
                    assert c["firstNoteGiven"] and c["notes"]==before and all(43<=n<=84 for n in ns)
                    assert not all(n%12 in white for n in before) or all(n%12 in white for n in ns)
                    c["notes"]=ns
                elif kind=="bass":
                    assert not c["firstNoteGiven"] and c["notes"]==[min(before)] and len(ns)==4
                    c["notes"]=[min(ns)]
                else:
                    assert kind=="function" and abs(shift)==12 and len(ns)==6 and all(43<=n<=84 for n in ns)
                for e,n in zip(c["events"],ns):e["midi"]=n
                cards+=1
            created.append(v);sets+=1
        plan["variants"]=created+[original]
    assert (sets,cards)==(9,34),(sets,cards)
    print("EXTRA EAR RESERVE CANDIDATES:",sets,"sets",cards,"cards")
