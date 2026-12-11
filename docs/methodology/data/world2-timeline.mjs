// World 2 reference only. Integer ticks, PPQ=480, natural notes and monophonic segments.
// No runtime authorization; compiler never infers an unstated meter.
const PPQ=480, DUR={e:240,q:480,h:960,w:1920,dq:720,dh:1440};
const validNote=n=>Number.isInteger(n)&&n>=0&&n<=127;
const integer=n=>Number.isSafeInteger(n);
function parseBars(bars){
 if(!Array.isArray(bars)||!bars.length)throw Error("bars");
 let at=0;
 return bars.map(bar=>{const tokens=bar.trim().split(/\s+/),out=[];for(let i=0;i<tokens.length;){
  let pitch=tokens[i++],kind,note=null,tieToNext=false;
  if(/^R(?:e|q|h|w)$/.test(pitch))kind=pitch.slice(1);
  else {let m=pitch.match(/^([CDEFGAB])([0-8])$/);if(!m||i>=tokens.length)throw Error("pitch");note=12*(+m[2]+1)+{C:0,D:2,E:4,F:5,G:7,A:9,B:11}[m[1]];kind=tokens[i++];if(kind.endsWith("~")){tieToNext=true;kind=kind.slice(0,-1)}}
  if(!Object.hasOwn(DUR,kind)||note!==null&&!validNote(note))throw Error("duration");
  out.push({at,duration:DUR[kind],notation:kind,midi:note===null?[]:[note],tieToNext,tieFromPrevious:false});at+=DUR[kind];
 }return out;}).map((bar,i,all)=>bar.map((s,j)=>({...s,tieFromPrevious:!!(j?bar[j-1]:all[i-1]?.at(-1))?.tieToNext})));
}
function compile(measures,opt={}){
 if(!Array.isArray(measures)||!measures.length||measures.some(x=>!Array.isArray(x)||!x.length))throw Error("empty measures");
 const meter=opt.meter??null,full=meter===null?null:meter[0]*PPQ;
 if(meter!==null&&(!Array.isArray(meter)||meter.length!==2||![2,3,4].includes(meter[0])||meter[1]!==4))throw Error("meter");
 if(opt.countInTicks!==undefined&&(!integer(opt.countInTicks)||opt.countInTicks<0))throw Error("count-in");
 let original=0;
 const lengths=measures.map(bar=>{let start=original;for(const s of bar){if(!integer(s.at)||s.at!==original||!Object.hasOwn(DUR,s.notation)||s.duration!==DUR[s.notation]||!Array.isArray(s.midi)||s.midi.length>1||s.midi.some(n=>!validNote(n))||!s.midi.length&&(s.tieFromPrevious||s.tieToNext))throw Error("invalid segment");original+=s.duration}return original-start});
 const pickup=opt.pickup===true,cell=opt.repeatCell??1,route=opt.playOrder??measures.map((_,i)=>i+1);
 if(!integer(cell)||cell<1||cell>16||!Array.isArray(route)||!route.length||route.length>64||route.some(i=>!integer(i)||i<1||i>measures.length))throw Error("expansion");
 if(opt.playOrder&&cell!==1||pickup&&(cell!==1||opt.playOrder))throw Error("incompatible structures");
 if(pickup){if(full===null||lengths.length<3||lengths[0]>=full||lengths.at(-1)>=full||lengths[0]+lengths.at(-1)!==full||lengths.slice(1,-1).some(n=>n!==full)||opt.countInTicks!==full-lengths[0])throw Error("invalid pickup")}
 else if(cell!==1){if(measures.length!==1||full!==null&&lengths[0]*cell!==full)throw Error("cell length")}
 else if(full!==null&&lengths.some(n=>n!==full))throw Error("bar length");
 if(opt.playOrder&&measures.flat().some(s=>s.tieToNext||s.tieFromPrevious))throw Error("ties across repeated structure unsupported");
 const segments=[],bars=[],attacks=[],rests=[];let tick=0,previous=null;
 for(let repeat=0;repeat<cell;repeat++)for(const ix of route){
  let start=tick;
  for(const s of measures[ix-1]){
   const note=s.midi[0]??null,from=!!s.tieFromPrevious,to=!!s.tieToNext;
   if(from!==!!previous?.tieToNext||from&&(note===null||note!==previous.note))throw Error("invalid tie");
   const seg={at:tick,duration:s.duration,note,notation:s.notation,tieFromPrevious:from,tieToNext:to};segments.push(seg);
   if(note===null){let r=rests.at(-1);if(r&&r.end===tick)r.end+=s.duration;else rests.push({start:tick,end:tick+s.duration})}
   else if(from){let a=attacks.at(-1);a.duration+=s.duration;a.tied=true}
   else attacks.push({at:tick,duration:s.duration,note,tied:false});
   tick+=s.duration;previous=seg;
  }
  bars.push({sourceMeasure:ix,start,end:tick});
 }
 if(previous?.tieToNext)throw Error("dangling tie");
 // Cells are timeline segments, not extra notated bars.
 const result={ppq:PPQ,meter,pickup,countInTicks:opt.countInTicks??0,repeatCell:cell,playOrder:route,sourceMeasureTicks:lengths,playedSegments:bars,segments,attacks,rests,totalTicks:tick,assessmentEnabled:false};
 return result;
}
function evaluate(timeline,events,o){
 // Timeline must be from trusted compiler. The adapter owns source labels and capture lifecycle.
 if(!timeline||timeline.ppq!==PPQ||!integer(timeline.totalTicks)||timeline.totalTicks<=0||!Array.isArray(timeline.attacks)||!Array.isArray(timeline.rests)||!Array.isArray(events))throw Error("timeline");
 if(!o||!Number.isFinite(o.bpm)||o.bpm<40||o.bpm>65||!Number.isFinite(o.startMs)||!Number.isFinite(o.captureEndMs)||typeof o.device!=="string"||!o.device||!integer(o.channel)||o.channel<0||o.channel>15||typeof o.clockId!=="string"||!o.clockId)throw Error("configuration");
 const A=timeline.attacks,required=o.requiredHoldIndices??[],requiredAttacks=o.requiredAttackIndices??[];
 if(!integer(o.minTimed)||o.minTimed<0||o.minTimed>A.length||![required,requiredAttacks].every(a=>Array.isArray(a)&&new Set(a).size===a.length&&a.every(i=>integer(i)&&i>=0&&i<A.length)))throw Error("criteria");
 const result=(status,reason,detail={})=>({status,reason,assessmentEnabled:false,...detail});
 if(o.connected!==true||o.pedalOff!==true||o.keysReleased!==true||o.captureContinuous!==true)return result("not_verified","preflight_or_capture");
 const p=o.calibration;
 if(!p||p.status!=="reference_candidate"||p.approved!==true||p.device!==o.device||p.channel!==o.channel||p.clockId!==o.clockId||p.referenceKind!=="measured_same_clock"||!Number.isFinite(p.offsetMs)||p.offsetMs<0||p.offsetMs>150||!Number.isFinite(p.maxDeviationMs)||p.maxDeviationMs<0||p.maxDeviationMs>30||!integer(p.sampleCount)||p.sampleCount<12)return result("not_verified","calibration_required");
 if(!A.length&&o.explicitSilentTask!==true)return result("not_verified","silent_task_not_explicit");
 const beatMs=60000/o.bpm,toMs=t=>t/PPQ*beatMs,end=toMs(timeline.totalTicks),captureEnd=o.captureEndMs-p.offsetMs-o.startMs;
 const played=[];let held=null,preHeld=null,last=-Infinity;
 for(const e of events){
  if(e.device!==o.device||e.source!=="external_midi")continue;
  if(e.type==="disconnect"||e.type==="reset")return result("aborted","device_lost");
  if(e.channel!==o.channel)continue;
  if(e.clockId!==o.clockId||!Number.isFinite(e.tMs)||e.tMs<last||e.tMs>o.captureEndMs)return result("invalid_input","timestamp");
  last=e.tMs;
  if(e.type==="cc"){if([120,123].includes(e.cc))return result("aborted","midi_reset");if(e.cc===64){if(!integer(e.value)||e.value<0||e.value>127)return result("invalid_input","pedal_value");if(e.value>=64)return result("aborted","pedal_on")}continue}
  if(!["on","off"].includes(e.type))continue;
  if(!validNote(e.note)||e.type==="on"&&(!integer(e.velocity)||e.velocity<0||e.velocity>127))return result("invalid_input","note_event");
  const t=e.tMs-p.offsetMs-o.startMs,on=e.type==="on"&&e.velocity!==0;
  if(t<0){if(on){if(preHeld!==null)return result("invalid_input","count_in_overlap");preHeld=e.note}else{if(preHeld!==e.note)return result("invalid_input","count_in_unmatched_release");preHeld=null}continue}
  if(preHeld!==null)return result("aborted","held_at_start");
  if(on){if(held!==null)return result("failed","overlapping_or_repeated_without_release");held={note:e.note,onMs:t};played.push(held)}
  else{if(!held||held.note!==e.note)return result("invalid_input","unmatched_release");held.offMs=t;held=null}
 }
 if(preHeld!==null&&captureEnd>=0)return result("aborted","held_at_start");
 if(captureEnd<end)return result("incomplete","capture_ended_before_score");
 if(held!==null)return result("incomplete","missing_release");
 // Proposed rest boundary tolerance: preserve a central silent interval, never erase short rests.
 const restDetails=timeline.rests.map(r=>{
  const start=toMs(r.start),end=toMs(r.end),margin=A.length===0?0:Math.min(80,.1*beatMs,.2*(end-start));
  const coreStart=start+margin,coreEnd=end-margin;
  const violations=played.flatMap((p,i)=>((p.onMs>=coreStart&&p.onMs<coreEnd)||Math.max(p.onMs,coreStart)<Math.min(p.offMs,coreEnd))?[i]:[]);
  return {startMs:start,endMs:end,marginMs:margin,coreStart,coreEnd,violations,ok:!violations.length}
 });
 const restOK=restDetails.every(r=>r.ok);
 if(!restOK)return result("failed","rest_violation",{restDetails});
 if(played.length!==A.length||played.some((p,i)=>p.note!==A[i].note))return result("failed","pitch_or_count",{expectedNotes:A.map(a=>a.note),playedNotes:played.map(p=>p.note),restDetails});
 const details=A.map((a,i)=>{
  const p=played[i],near=[i?a.at-A[i-1].at:Infinity,i+1<A.length?A[i+1].at-a.at:Infinity].filter(Number.isFinite);
  const maxErrorMs=Math.min(.2*beatMs,250,...near.map(n=>.4*toMs(n))),errorMs=p.onMs-toMs(a.at),holdRatio=(p.offMs-p.onMs)/toMs(a.duration);
  return {index:i,note:a.note,errorMs,maxErrorMs,attackOK:Math.abs(errorMs)<=maxErrorMs+1e-8,holdRatio,holdOK:holdRatio>=.65-1e-8&&holdRatio<=1.2+1e-8};
 });
 const timed=details.filter(x=>x.attackOK).length,attackOK=timed>=o.minTimed&&requiredAttacks.every(i=>details[i].attackOK),holds=[...new Set([...required,...A.flatMap((a,i)=>a.tied?[i]:[])])],holdOK=holds.every(i=>details[i].holdOK);
 return result(attackOK&&holdOK?"passed_candidate":"failed",!attackOK?"attack_timing":!holdOK?"hold_duration":"reference_criteria_met",{timed,total:A.length,details,restDetails,requiredHolds:holds,explicitSilentTask:!A.length});
}
function runTests(){
 const f=(bars,o={})=>compile(parseBars(bars),o),id={device:"k",channel:0,clockId:"mono",referenceKind:"measured_same_clock"};
 const opts={...id,bpm:60,startMs:1000,captureEndMs:20000,connected:true,pedalOff:true,keysReleased:true,captureContinuous:true,calibration:{...id,status:"reference_candidate",approved:true,offsetMs:20,maxDeviationMs:1,sampleCount:12}};
 const e=(type,n,t,extra={})=>({type,note:n,velocity:80,tMs:1020+t,source:"external_midi",device:"k",channel:0,clockId:"mono",...extra});
 const play=(t,ratio=.95)=>t.attacks.flatMap(a=>[e("on",a.note,a.at/480*1000),e("off",a.note,(a.at+a.duration*ratio)/480*1000)]);
 const run=(t,events=play(t),o={})=>evaluate(t,events,{...opts,minTimed:t.attacks.length,requiredHoldIndices:[],...o});
 const throws=fn=>{try{fn();return false}catch{return true}};
 const r=f(["C4 q Rq E4 h","Rh D4 q C4 q"],{meter:[4,4]}),z=f(["Rw"],{meter:[4,4]}),tie=f(["E4 q D4 q C4 q C4 q~","C4 h D4 q E4 q"],{meter:[4,4]}),rep=f(["E4 q D4 q","C4 h","G4 h"],{meter:[2,4],playOrder:[1,2,1,2,3]}),pickup=f(["D4 q","E4 q F4 q G4 q","C4 h"],{meter:[3,4],pickup:true,countInTicks:960}),cell=f(["Re C4 e"],{repeatCell:4}),dot=f(["G4 dq E4 e D4 q C4 q"],{meter:[4,4]});
 const cases=[
 ["rest_windows",()=>JSON.stringify(r.rests)===JSON.stringify([{start:480,end:960},{start:1920,end:2880}])],
 ["all_rest_compiles",()=>z.attacks.length===0&&z.totalTicks===1920],
 ["tie_merged",()=>tie.attacks.length===6&&tie.attacks[3].duration===1440&&tie.attacks[3].tied],
 ["repeat_order",()=>rep.totalTicks===4800&&rep.attacks.map(a=>a.note).join()==="64,62,60,64,62,60,67"],
 ["pickup_count_in_separate",()=>pickup.totalTicks===2880&&pickup.countInTicks===960&&pickup.attacks[0].at===0&&pickup.attacks[1].at===480],
 ["cell_repeat",()=>cell.attacks.map(a=>a.at).join()==="240,720,1200,1680"&&cell.totalTicks===1920],
 ["dotted_attack",()=>dot.attacks[1].at===720&&dot.attacks[0].duration===720],
 ["reject_overfull",()=>throws(()=>f(["C4 w C4 q"],{meter:[4,4]}))],
 ["reject_underfull",()=>throws(()=>f(["C4 q"],{meter:[4,4]}))],
 ["reject_bad_tie",()=>throws(()=>f(["C4 q~ D4 q"]))],
 ["reject_dangling",()=>throws(()=>f(["C4 q~"]))],
 ["reject_bad_route",()=>throws(()=>f(["C4 h"],{meter:[2,4],playOrder:[2]}))],
 ["reject_wrong_pickup",()=>throws(()=>f(["D4 q","E4 dh","C4 h"],{meter:[3,4],pickup:true,countInTicks:480}))],
 ["reject_unknown_notation",()=>throws(()=>f(["C4 s"]))],
 ["correct_rest",()=>run(r).status==="passed_candidate"],
 ["held_into_rest",()=>{let p=play(r);p[1]=e("off",60,1300);return run(r,p).reason==="rest_violation"}],
 ["extra_in_rest",()=>{let p=play(r);p.splice(2,0,e("on",60,1400),e("off",60,1500));return run(r,p).reason==="rest_violation"}],
 ["rest_boundary_margin",()=>{let p=play(r);p[1]=e("off",60,1050);return run(r,p).status==="passed_candidate"}],
 ["trailing_rest_capture",()=>{const t=f(["C4 h Rh"],{meter:[4,4]});return run(t,play(t),{captureEndMs:3500}).reason==="capture_ended_before_score"}],
 ["silent_explicit",()=>run(z,[],{explicitSilentTask:true}).status==="passed_candidate"],
 ["silent_not_explicit",()=>run(z,[]).status==="not_verified"],
 ["silent_too_early",()=>run(z,[],{explicitSilentTask:true,captureEndMs:3000}).status==="incomplete"],
 ["silent_attack",()=>run(z,[e("on",60,0),e("off",60,1)],{explicitSilentTask:true}).reason==="rest_violation"],
 ["silent_no_continuity",()=>run(z,[],{explicitSilentTask:true,captureContinuous:false}).status==="not_verified"],
 ["silent_disconnect",()=>run(z,[e("disconnect",0,2000)],{explicitSilentTask:true}).status==="aborted"],
 ["tie_correct",()=>run(tie).status==="passed_candidate"],
 ["tie_short",()=>{let p=play(tie);p[7]=e("off",60,4000);return run(tie,p).reason==="hold_duration"}],
 ["tie_retrigger",()=>{let p=play(tie);p.splice(7,1,e("off",60,3990),e("on",60,4000),e("off",60,5800));return run(tie,p).reason==="pitch_or_count"}],
 ["repeat_correct",()=>run(rep).status==="passed_candidate"],
 ["repeat_missing",()=>run(rep,play(rep).slice(0,6)).reason==="pitch_or_count"],
 ["pickup_correct",()=>run(pickup).status==="passed_candidate"],
 ["pickup_held_from_count_in",()=>run(pickup,[e("on",60,-500),...play(pickup)]).reason==="held_at_start"],
 ["dotted_correct",()=>run(dot).status==="passed_candidate"],
 ["dotted_mistimed_required",()=>{let p=play(dot);p[2]=e("on",64,1750);p[3]=e("off",64,1950);return run(dot,p,{minTimed:3,requiredAttackIndices:[1]}).reason==="attack_timing"}],
 ["half_beat_tolerance",()=>run(dot).details[1].maxErrorMs===200],
 ["wrong_pitch",()=>run(dot,play(dot).map(x=>x.note===67?{...x,note:66}:x)).reason==="pitch_or_count"],
 ["zero_velocity_off",()=>run(dot,play(dot).map(x=>x.type==="off"?{...x,type:"on",velocity:0}:x)).status==="passed_candidate"],
 ["pedal",()=>run(r,[e("cc",0,0,{cc:64,value:127}),...play(r)]).reason==="pedal_on"],
 ["no_midi",()=>run(r,[],{connected:false}).status==="not_verified"],
 ["internal_audio",()=>run(r,[e("on",1,100,{source:"internal_audio"}),...play(r)]).status==="passed_candidate"],
 ["wrong_device",()=>run(r,[e("on",1,100,{device:"other"}),...play(r)]).status==="passed_candidate"],
 ["capture_timestamp",()=>run(r,play(r),{captureEndMs:1021}).reason==="timestamp"],
 ["no_calibration",()=>run(r,play(r),{calibration:null}).reason==="calibration_required"],
 ["never_runtime_award",()=>run(r).assessmentEnabled===false],
 ["65_bpm",()=>{const t=f(["C4 h"],{meter:[2,4]}),p=[e("on",60,0),e("off",60,1800)];return run(t,p,{bpm:65}).status==="passed_candidate"}]
 ];
 return cases.map(([name,fn])=>{if(!fn())throw Error(name);return {name,passed:true}});
}
export {parseBars,compile,evaluate,runTests};
