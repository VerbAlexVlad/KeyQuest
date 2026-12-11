// World 9 research reference. No runtime mastery award.
function newSession(config){
 if(!config||typeof config.id!=="string"||!Array.isArray(config.stages)||!config.stages.length||config.stages.length>10||new Set(config.stages.map(s=>s.id)).size!==config.stages.length||config.stages.some(s=>typeof s.id!=="string"||!Number.isSafeInteger(s.limit)||s.limit<1||s.limit>10||!Number.isFinite(s.silenceMs??0)||(s.silenceMs??0)<0))throw Error("session_config");
 return {config:JSON.parse(JSON.stringify(config)),stage:0,status:"ready",counts:config.stages.map(()=>({started:0,completed:0,partial:0})),locked:[],practiceOnly:!!config.practiceOnly,lastMs:null,playToken:0,readyAt:null,openedAt:null,assessmentEnabled:false};
}
function transition(state,event){
 const s=JSON.parse(JSON.stringify(state)),e=event,stage=s.config.stages[s.stage],count=s.counts[s.stage];
 if(!e||!Number.isFinite(e.now)||e.now<0||s.lastMs!==null&&e.now<s.lastMs)throw Error("session_clock");
 if(["aborted","finished"].includes(s.status))throw Error("terminal");
 s.lastMs=e.now;
 if(e.type==="interrupt"){s.status="aborted";s.abortReason=e.reason??"interrupted";return s}
 if(e.type==="hint"){s.practiceOnly=true;return s}
 if(e.type==="play"){
  if(!["ready","waiting","responding"].includes(s.status))throw Error("play_state");
  count.started++;if(count.started>stage.limit)s.practiceOnly=true;
  s.playToken++;s.status="playing";s.readyAt=null;s.openedAt=null;return s;
 }
 if(e.type==="complete"||e.type==="stop"){
  if(s.status!=="playing"||e.token!==s.playToken)throw Error("stale_playback");
  if(e.type==="stop"){count.partial++;s.status="ready";return s}
  count.completed++;s.readyAt=e.now+(stage.silenceMs??0);s.status="waiting";return s;
 }
 if(e.type==="respond"){
  if(s.status!=="waiting"||e.now<s.readyAt||count.completed<1)throw Error("response_before_ready");
  s.status="responding";s.openedAt=e.now;return s;
 }
 if(e.type==="submit"){
  if(s.status!=="responding"||e.answer===undefined)throw Error("submit_state");
  s.locked.push({id:stage.id,answer:JSON.parse(JSON.stringify(e.answer)),completed:count.completed,partial:count.partial,started:count.started,submittedAt:e.now,practiceOnly:s.practiceOnly});
  if(s.stage===s.config.stages.length-1)s.status="finished";else{s.stage++;s.status="ready";s.readyAt=null;s.openedAt=null}
  return s;
 }
 throw Error("event");
}
function publicView(s){
 const stage=s.config.stages[s.stage],c=s.counts[s.stage];
 return {status:s.status,stage:s.stage+1,total:s.config.stages.length,playLimit:stage.limit,completed:c.completed,practiceOnly:s.practiceOnly,readyAt:s.status==="waiting"?s.readyAt:null,canReveal:s.status==="finished",assessmentEnabled:false};
}
function responseWindow(s){return s.status==="responding"?{playToken:s.playToken,openedAt:s.openedAt,stage:s.config.stages[s.stage].id}:null}
function exactSequence(expected,actual){
 const valid=x=>Array.isArray(x)&&x.every(n=>Number.isSafeInteger(n)&&n>=0&&n<=127);
 if(!valid(expected)||!expected.length)throw Error("expected_sequence");
 if(!valid(actual))return {ok:false,reason:"invalid_answer",firstMismatch:0};
 const i=Array.from({length:Math.max(expected.length,actual.length)},(_,i)=>i).find(i=>expected[i]!==actual[i]);
 return {ok:i===undefined,firstMismatch:i??null,reason:i===undefined?"correct":"pitch_or_order"};
}
function freeResponse(expected,packets,o,capture){
 const c=capture(packets,o);if(c.status!=="captured")return c;
 if(o.pedalOffVerified!==true||c.pedals.length)return {status:"not_verified",reason:"pedal",assessmentEnabled:false};
 const result=exactSequence(expected,c.notes.map(n=>n.note)),overlap=c.notes.some((n,i)=>i>0&&n.onMs<c.notes[i-1].offMs);
 return {status:result.ok&&!overlap?"passed_candidate":"failed",...result,ok:result.ok&&!overlap,reason:overlap?"overlapping_keys":result.reason,assessmentEnabled:false};
}
function gradeBatch(cards,answers,policy={}){
 if(!Array.isArray(cards)||!cards.length||new Set(cards.map(c=>c.id)).size!==cards.length||!Array.isArray(answers)||new Set(answers.map(a=>a.id)).size!==answers.length||answers.some(a=>!cards.some(c=>c.id===a.id)))throw Error("batch");
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),byClass=Object.create(null),items=cards.map(c=>{const a=answers.find(x=>x.id===c.id),ok=!!a&&a.eligible===true&&eq(c.answer,a.answer);if(c.class){const x=byClass[c.class]??={correct:0,total:0};x.total++;if(ok)x.correct++}return {id:c.id,ok,eligible:a?.eligible===true}});
 const correct=items.filter(x=>x.ok).length,min=policy.minCorrect??cards.length;
 if(!Number.isSafeInteger(min)||min<1||min>cards.length)throw Error("threshold");
 const classOK=Object.values(byClass).every(x=>x.correct>=(policy.minByClass??0)),weak=policy.weakClassRetest?Object.entries(byClass).filter(([_,x])=>x.correct<x.total).map(([k])=>k):[];
 const complete=items.every(x=>x.eligible);
 return {status:!complete?"not_verified":correct<min||!classOK?"failed":weak.length?"retest_required":"passed_candidate",correct,total:cards.length,min,byClass,weak,items,assessmentEnabled:false};
}
function parseNotation(input,mode="full"){
 const D={w:1920,h:960,dh:1440,q:480,dq:720,e:240,de:360,s:120,t:160},K={C:[],G:["F#"],F:["Bb"]},pc={C:0,D:2,E:4,F:5,G:7,A:9,B:11};
 if(!input||!["4,4","3,4","6,8"].includes(input.meter?.join())||!Array.isArray(input.bars)||!input.bars.length||input.bars.length>32||!["full","rhythm"].includes(mode))throw Error("notation_input");
 const barTicks=input.meter[0]*1920/input.meter[1],key=input.key??"C",keySigns=K[key];if(!Object.hasOwn(K,key))throw Error("key");
 let at=0,open=null;const attacks=[],restSegments=[],names=[],warnings=[];
 for(const [bi,bar] of input.bars.entries()){
  if(!Array.isArray(bar)||bar.length>64)throw Error("bar");
  const state=new Map(),start=at;let tripletsLeft=0;
  for(let j=0;j<bar.length;j++){
   const n=bar[j],d=D[n.duration];if(!Object.hasOwn(D,n.duration)||at+d>start+barTicks)throw Error("duration_or_bar");
   if(n.duration==="t"){if(input.meter.join()==="6,8")throw Error("tuplet_scope");if(!tripletsLeft){if((at-start)%480||bar.slice(j,j+3).length!==3||!bar.slice(j,j+3).every(x=>x.duration==="t"))throw Error("triplet_group");tripletsLeft=3}tripletsLeft--}
   else if(tripletsLeft)throw Error("triplet_group");
   if(n.rest===true){if(open||n.tieFrom||n.tieTo)throw Error("tie_to_rest");restSegments.push([at,d]);at+=d;continue}
   let midi=60,name="C4";
   if(mode==="full"){
    if(!Object.hasOwn(pc,n.letter)||!Number.isSafeInteger(n.octave)||!["#", "b","n",null,undefined].includes(n.sign))throw Error("pitch_notation");
    const id=n.letter+n.octave,ks=keySigns.find(x=>x[0]===n.letter)?.slice(1)??"n";
    if(n.tieFrom){if(!open||open.letter!==n.letter||open.octave!==n.octave||n.sign!=null)throw Error("tie_spelling");midi=open.midi;name=open.name}
    else{if(n.sign!=null){state.set(id,n.sign);if(n.sign===(state.get(id)??ks)&&n.sign===ks)warnings.push("redundant_accidental")}const sign=state.get(id)??ks;midi=(n.octave+1)*12+pc[n.letter]+(sign==="#"?1:sign==="b"?-1:0);name=n.letter+(sign==="n"?"":sign)+n.octave}
    if(midi<0||midi>127)throw Error("midi_range");
   }
   if(n.tieFrom){if(!open||open.midi!==midi)throw Error("tie_continuation");open.attack.duration+=d}
   else{if(open)throw Error("tie_missing");const a={at,duration:d,midi:[midi]};attacks.push(a);names.push(name);open={attack:a,midi,name,letter:n.letter,octave:n.octave}}
   if(!n.tieTo)open=null;at+=d;
  }
  if(tripletsLeft||at!==start+barTicks)throw Error("bar_sum");
 }
 if(open)throw Error("open_tie");
 return {meter:input.meter,totalTicks:at,attacks,names,warnings,key,clef:input.clef??null};
}
function checkDictation(expected,input,policy={}){
 const mode=policy.mode??"full";let actual;
 try{actual=parseNotation(input,mode)}catch(e){return {status:"failed",reason:String(e.message),structureOK:false,pitchOK:null,notationOK:null,assessmentEnabled:false}}
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),structureOK=eq(actual.meter,expected.meter)&&actual.totalTicks===expected.totalTicks;
 const rhythmOK=structureOK&&eq(actual.attacks.map(a=>[a.at,a.duration]),expected.attacks.map(a=>[a.at,a.duration]));
 const pitchOK=mode==="rhythm"?null:eq(actual.attacks.map(a=>a.midi),expected.attacks.map(a=>a.midi));
 const expectedNames=expected.notation.filter(n=>n.midi.length&&!n.tieFromPrevious).map(n=>n.names[0]);
 const spellingOK=mode==="rhythm"?null:eq(actual.names,expectedNames);
 const keyOK=policy.key===undefined?null:actual.key===policy.key,clefOK=policy.clef===undefined?null:actual.clef===policy.clef;
 const notationOK=mode==="rhythm"?null:spellingOK&&keyOK!==false&&clefOK!==false;
 const soundOK=rhythmOK&&pitchOK!==false;
 return {status:soundOK&&notationOK!==false?"passed_candidate":soundOK?"partially_verified":"failed",structureOK,rhythmOK,pitchOK,soundOK,spellingOK,keyOK,clefOK,notationOK,warnings:actual.warnings,assessmentEnabled:false};
}
function referenceInput(score,key="C",clef="treble",mode="full"){
 const barCount=score.totalTicks/score.barTicks,bars=Array.from({length:barCount},()=>[]),keys={C:{},G:{F:"#"},F:{B:"b"}},state=new Map();let prev=-1;
 for(const n of score.notation){if(n.bar!==prev){state.clear();prev=n.bar}const a={duration:n.notation};if(!n.midi.length)a.rest=true;else{
  if(n.midi.length!==1)throw Error("monody");const m=/^([A-G])([#b]?)(-?\d+)$/.exec(n.names[0]);if(mode==="full"){a.letter=m[1];a.octave=Number(m[3]);const id=a.letter+a.octave,sign=m[2]||"n",old=state.get(id)??keys[key][a.letter]??"n";if(!n.tieFromPrevious&&sign!==old){a.sign=sign;state.set(id,sign)}}
  if(n.tieToNext)a.tieTo=true;if(n.tieFromPrevious)a.tieFrom=true;
 }bars[n.bar].push(a)}
 return {meter:score.meter,key,clef,bars};
}
function compileControls(profiles,tasks,rhythm){
 const sm=new Map(profiles.scoreProfiles.map(s=>[s.id,s])),out=[];
 const push=(t,kind,cards,extra={})=>{out.push({taskId:t.id,kind,cards:cards.map((a,i)=>({id:t.id+"-C"+(i+1),...a})),minCorrect:t.payload.minCorrect??cards.length,minByClass:t.payload.minByClass??0,weakClassRetest:t.payload.weakClassRetest??0,...extra,assessmentEnabled:false})};
 for(const t of tasks.filter(t=>t.mode.includes("control"))){const p=t.payload,ss=p.scoreRefs.map(r=>sm.get(r)),mode=t.mode;
  if(mode==="echo_timed_control"){push(t,"timed",ss.map((s,i)=>{const ties=s.ties.map(x=>({...x,midi:s.attacks.find(a=>a.at===x.attackAt).midi[0]})),score={...s,ties},bpm=p.bpm??50;return {ref:s.id,bpm,plan:rhythm.makePlan(t.id+"/"+s.id,{solo:score},{minTimed:p.allAttacksRequired?s.attacks.length:p.minTimed,ratio:p.minAttackRatio??.8,knownMaterial:false}),tempoPending:!p.bpm,answer:"timed_performance"};}));continue}
  if(mode==="rhythm_dictation_control"||mode==="full_dictation_control"||mode==="pitch_dictation_control"){push(t,mode,ss.map((s,i)=>({ref:s.id,key:p.keys?.[i]??p.key??"C",clef:p.clefs?.[i]??p.clef??"treble",answer:mode==="pitch_dictation_control"?s.answerViews.pitchSequence:"written_score"})));continue}
  if(mode==="echo_control"){push(t,"free_sequence",(p.sequences??ss.map(s=>s.answerViews.pitchSequence)).map(answer=>({answer})));continue}
  if(mode==="chord_echo_control"){push(t,"chord_pending",p.releaseAll?[{answer:p.sets}]:p.sets.map(answer=>({answer})),{policyPending:true});continue}
  if(mode==="bass_control"){push(t,"free_sequence",p.responseRef?[{answer:sm.get(p.responseRef).answerViews.pitchSequence}]:p.bassAnswers.map(n=>({answer:[n]})));continue}
  if(p.intervals)push(t,"classification",p.intervals.map(x=>({answer:x.label,class:x.label})));
  else if(p.chords)push(t,"classification",p.chords.map(x=>({answer:x.quality,class:x.quality})));
  else if(p.labels)push(t,"classification",p.labels.map((answer,i)=>({answer,class:answer,ref:p.scoreRefs[i]})));
  else if(p.contours)push(t,"classification",p.contours.map(x=>({answer:x.answer})));
  else if(p.changes)push(t,"classification",p.changes.map(x=>({answer:x.answer})));
  else if(p.functionCards)push(t,"classification",p.functionCards.map(x=>({answer:x.answer,class:x.answer})));
  else if(p.answers)push(t,"classification",p.answers.map(answer=>({answer})),{policyPending:!!p.voicingPending});
  else throw Error("uncompiled "+t.id);
 }
 return out;
}
export {newSession,transition,publicView,responseWindow,exactSequence,freeResponse,gradeBatch,parseNotation,checkDictation,referenceInput,compileControls};
