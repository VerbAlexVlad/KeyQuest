// Methodology reference, not a runtime engine. Clock origin: start of count-in.
// Input keys are already paired physical Note On/Off in ticks, not acoustic duration.
const require=(ok,msg)=>{if(!ok)throw Error(msg)};
const integer=(x,min=0)=>Number.isInteger(x)&&x>=min;
export function buildForm(form){
 require(Array.isArray(form)&&form.length>0,"empty form");
 let prev=-1, timeline=[];
 const order=["Intro","A","B","Ending"];
 for(const part of form){
  const n=order.indexOf(part.type);
  require(n>=0&&n>prev&&integer(part.bars,1)&&part.bars<=32,"invalid section");
  require(part.fillBar===undefined||(part.type==="A"&&part.fillBar===part.bars&&part.bars>=2),"invalid fill");
  prev=n;
  for(let i=1;i<=part.bars;i++)timeline.push({bar:timeline.length+1,section:part.type,localBar:i,pattern:i===part.fillBar?"Fill":part.type});
 }
 require(timeline.some(b=>b.section==="A"),"A required");
 return timeline;
}
// Planned exercise only: requests are made during the indicated bar; applied at next boundary.
export function simulateForm(form,commands){
 const expected=buildForm(form);
 require(Array.isArray(commands),"invalid commands");
 const desired=[];
 for(const b of expected){
  if(b.pattern==="Fill")desired.push({type:"fill",bar:b.bar-1});
  if(b.section==="B"&&b.localBar===1)desired.push({type:"variation",bar:b.bar-1});
  if(b.section==="Ending"&&b.localBar===1)desired.push({type:"ending",bar:b.bar-1});
 }
 const normalized=commands.map(c=>({type:c.type,bar:c.bar}));
 const valid=normalized.every(c=>["fill","variation","ending"].includes(c.type)&&integer(c.bar,1)&&c.bar<expected.length);
 const missing=desired.filter(d=>!normalized.some(c=>c.type===d.type&&c.bar===d.bar));
 const extra=normalized.filter(c=>!desired.some(d=>c.type===d.type&&c.bar===d.bar));
 const duplicates=new Set(normalized.map(c=>c.type+":"+c.bar)).size!==normalized.length;
 const ordered=normalized.every((c,i)=>!i||c.bar>=normalized[i-1].bar);
 // Fill is already a replacement slot in the reference timeline. No extra bar is inserted.
 return {expected,desired,missing,extra,pass:valid&&!missing.length&&!extra.length&&!duplicates&&ordered,credit:false};
}
export function transport(state,command){
 require(["stopped","armed","playing","ending"].includes(state),"bad state");
 if(command==="stop")return "stopped";
 if(command==="sync"&&state==="stopped")return "armed";
 if(command==="start"&&["stopped","armed"].includes(state))return "playing";
 if(command==="chord"&&state==="armed")return "playing";
 if(command==="ending"&&state==="playing")return "ending";
 if(command==="endingComplete"&&state==="ending")return "stopped";
 throw Error("invalid transition");
}
export function patternCommand(current,button){
 require(["N","V"].includes(current)&&["N","V"].includes(button),"bad pattern");
 return current===button?{pattern:current,fill:true}:{pattern:button,fill:false};
}
export function compilePlan(bank,task,variant="primary"){
 const x=task.payload, refs=x.studentParts?{...x.studentParts}:{RH:x.score};
 require(["primary","reserve"].includes(variant),"variant");
 if(variant==="reserve"){
  require(x.reserveRH||typeof x.reserve==="string","reserve unavailable");
  refs.RH=x.reserveRH||x.reserve;
 }
 const parts=Object.fromEntries(Object.entries(refs).map(([k,id])=>{
  const s=bank.scores.find(a=>a.id===id);require(s,"missing score "+id);return [k,s];
 }));
 const first=Object.values(parts)[0];
 require(Object.values(parts).every(s=>s.totalTicks===first.totalTicks&&s.barTicks===first.barTicks),"incompatible parts");
 const countIn=(x.countInBars??(["part_control","timed_chords","timed_chords_control","timed_rhythm","melody_control","part_practice","boundary_practice"].includes(task.mode)?1:0))*first.barTicks;
 const intro=(x.introBars??0)*first.barTicks, ending=(x.endingBars??0)*first.barTicks;
 const origin=countIn+intro, end=origin+first.totalTicks;
 const groups=Object.entries(parts).flatMap(([part,s])=>s.attacks.map(g=>({...g,part,at:g.at+origin}))).sort((a,b)=>a.at-b.at);
 const expected=groups.flatMap((g,i)=>g.midi.map(midi=>({group:i,part:g.part,midi,at:g.at,duration:g.duration})));
 const occupied=new Set();
 for(const n of expected){let k=n.at+":"+n.midi;require(!occupied.has(k),"ambiguous unison");occupied.add(k)}
 const coincident=parts.RH&&parts.LH?parts.RH.attacks.filter(a=>parts.LH.attacks.some(b=>b.at===a.at)).map(a=>a.at+origin):[];
 return {taskId:task.id,variant,refs,parts,groups,expected,coincident,countIn,intro,ending,origin,end,total:end+ending,minTimedRatio:x.minTimedRatio??1,minCoincident:x.minCoincident??coincident.length,holdRatio:x.holdRatio??[.75,1.2],credit:false};
}
// Ordered matching per pitch, max cardinality then minimum onset error.
// Each key pair is used at most once; later events keep their original clock.
function match(expected,actual,window){
 const n=expected.length,m=actual.length;
 const dp=Array.from({length:n+1},()=>Array(m+1));
 dp[0][0]={count:0,cost:0,pairs:[]};
 function put(i,j,v){const old=dp[i][j];if(!old||v.count>old.count||(v.count===old.count&&v.cost<old.cost))dp[i][j]=v}
 for(let i=0;i<=n;i++)for(let j=0;j<=m;j++){
  const v=dp[i][j];if(!v)continue;
  if(i<n)put(i+1,j,v);if(j<m)put(i,j+1,v);
  if(i<n&&j<m){const d=Math.abs(expected[i].at-actual[j].at);if(d<=window)put(i+1,j+1,{count:v.count+1,cost:v.cost+d,pairs:[...v.pairs,[expected[i],actual[j]]]});}
 }
 return dp[n][m].pairs;
}
export function evaluateEnsemble(plan,take,options={}){
 const tol=options.attackToleranceTicks??60,window=options.matchWindowTicks??180;
 require(integer(tol)&&integer(window)&&tol<=window&&window<240,"invalid timing");
 require(take.sourceVerified===true&&take.mode==="internal_background","unverified source");
 require(Array.isArray(take.keys)&&take.keys.length<=2048&&Number.isFinite(take.endTick),"invalid take");
 require(take.taskId===plan.taskId&&take.variant===plan.variant,"wrong plan");
 const raw=take.keys.map((k,i)=>({...k,i}));
 require(raw.every(k=>k.source==="student"&&integer(k.midi)&&k.midi<=127&&Number.isFinite(k.at)&&Number.isFinite(k.off)&&k.at>=0&&k.off>k.at&&k.off<=take.endTick),"invalid key pair or source");
 const byPitch=new Map();for(const k of raw){if(!byPitch.has(k.midi))byPitch.set(k.midi,[]);byPitch.get(k.midi).push(k)}
 for(const a of byPitch.values()){a.sort((x,y)=>x.at-y.at);require(a.every((k,i)=>!i||k.at>=a[i-1].off),"overlapping physical key pairs")}
 const eligible=raw.filter(k=>k.at>=plan.origin-tol&&k.at<plan.end);
 const pairs=[];
 for(const midi of new Set(plan.expected.map(n=>n.midi)))pairs.push(...match(plan.expected.filter(n=>n.midi===midi),eligible.filter(k=>k.midi===midi).sort((a,b)=>a.at-b.at),window));
 const used=new Set(pairs.map(p=>p[1].i));
 const extra=raw.filter(k=>!used.has(k.i));
 const boundary=raw.every(k=>k.at>=plan.origin-tol&&k.at<plan.end&&k.off<=plan.end+tol);
 const details=plan.groups.map((g,i)=>{
  const found=pairs.filter(([n])=>n.group===i);
  const pitch=found.length===g.midi.length;
  const timed=pitch&&found.every(([n,k])=>Math.abs(k.at-n.at)<=tol);
  const held=pitch&&found.every(([n,k])=>{let ratio=(k.off-k.at)/n.duration;return ratio>=plan.holdRatio[0]&&ratio<=plan.holdRatio[1]});
  return {part:g.part,at:g.at,pitch,timed,held,onsets:found.map(([,k])=>k.at)};
 });
 const parts={};
 for(const [part,s] of Object.entries(plan.parts)){
  const d=details.filter(g=>g.part===part), n=d.length;
  const restViolations=s.rests.filter(r=>{
   // Rest checks on pitches belonging to this score; unmatched foreign notes are extras.
   const pitches=new Set(s.attacks.flatMap(g=>g.midi));
   return raw.some(k=>pitches.has(k.midi)&&k.at<plan.origin+r.at+r.duration-tol&&k.off>plan.origin+r.at+tol);
  }).length;
  const pitch=d.filter(g=>g.pitch).length,timed=d.filter(g=>g.timed).length,held=d.filter(g=>g.held).length;
  parts[part]={groups:n,pitch,timed,held,restViolations,pitchPass:pitch===n,timingPass:timed>=Math.ceil(n*plan.minTimedRatio),holdPass:held===n,restPass:restViolations===0};
 }
 const coincident=plan.coincident.filter(t=>{const d=details.filter(g=>g.at===t);const on=d.flatMap(g=>g.onsets);return d.every(g=>g.timed)&&Math.max(...on)-Math.min(...on)<=tol}).length;
 const uninterrupted=take.interruptions===0&&take.restarts===0&&take.targetHints===false;
 const complete=take.endTick>=plan.total;
 const pitchTimingPass=Object.values(parts).every(p=>p.pitchPass&&p.timingPass&&p.restPass);
 const holdPass=Object.values(parts).every(p=>p.holdPass);
 return {taskId:plan.taskId,variant:plan.variant,parts,details,extra:extra.length,boundary,coincident,coincidentExpected:plan.coincident.length,complete,uninterrupted,pitchTimingPass,holdPass,pass:pitchTimingPass&&holdPass&&!extra.length&&boundary&&coincident>=plan.minCoincident&&complete&&uninterrupted,credit:false};
}
export function guardSummary(a,b,c){
 require(a?.taskId==="030.03-T01"&&b?.taskId==="030.04-T01"&&c?.taskId==="030.05-T01","wrong guard evidence");
 return {melody:a.pass===true,parts:b.pass===true,form:c.pass===true,pass:a.pass===true&&b.pass===true&&c.pass===true,credit:false};
}
