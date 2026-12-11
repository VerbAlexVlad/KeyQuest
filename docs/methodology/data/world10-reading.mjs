// World 10 reference; not Android runtime.
function fingerprint(parts){
 const scores=Object.values(parts).map(s=>JSON.stringify([s.meter,s.totalTicks,s.attacks.map(a=>[a.at,a.duration,[...a.midi].sort((a,b)=>a-b)])])).sort();
 return JSON.stringify(scores);
}
function compilePlans(profiles,tasks){
 const sm=new Map(profiles.scoreProfiles.map(s=>[s.id,s])),tm=new Map(tasks.map(t=>[t.id,t]));
 return profiles.controlProfiles.map(c=>{
  const t=tm.get(c.taskId),p=t.payload,parts=Object.fromEntries(Object.entries(c.parts).map(([k,v])=>[k,sm.get(v.ref)])),ss=Object.values(parts),s=ss[0];
  if(ss.some(x=>x.totalTicks!==s.totalTicks||x.meter.join()!==s.meter.join()))throw Error("alignment");
  const groups=[],rests=[],ties=[],critical=[];
  for(const [part,score] of Object.entries(parts)){
   const rule=c.parts[part];
   score.attacks.forEach((a,i)=>{
    const g={id:part+"."+i,part,i,at:a.at,duration:a.duration,midi:[...a.midi].sort((a,b)=>a-b)};
    groups.push(g);
    if(rule.criticalTicks.includes(a.at)){
     const timed=t.screen==="094.4";
     critical.push({id:g.id,kind:timed?"timing":"pitch",hold:timed&&a.at===2160});
    }
    const specific=c.criticalByRef.find(x=>x.at===a.at);
    if(specific){if(!specific.notes.every(n=>g.midi.includes(n)))throw Error("critical_notes");critical.push({id:g.id,kind:"pitch",notes:specific.notes})}
    if(c.criticalHold?.part===part&&c.criticalHold.at===a.at)critical.push({id:g.id,kind:"hold"});
    if(p.finalHoldBoth&&i===score.attacks.length-1)critical.push({id:g.id,kind:"hold"});
    if(p.reattackRequired&&i&&score.attacks[i-1].midi.join()===a.midi.join()){critical.push({id:g.id,kind:"pitch"});critical.push({id:part+"."+(i-1),kind:"pitch"})}
   });
   rests.push(...score.rests.map(r=>({...r,part})));
   ties.push(...score.ties.map(r=>({...r,id:groups.find(g=>g.part===part&&g.at===r.attackAt).id})));
  }
  for(const a of groups)for(const b of groups)if(a.part!==b.part&&a.at<b.at+b.duration&&b.at<a.at+a.duration&&a.midi.some(n=>b.midi.includes(n)))throw Error("overlapping_pitch");
  const pairTicks=[...new Set(groups.map(g=>g.at))].filter(at=>new Set(groups.filter(g=>g.at===at).map(g=>g.part)).size===2);
  return {id:c.id,taskId:c.taskId,fingerprint:fingerprint(parts),meter:s.meter,pulseTicks:s.pulseTicks,barTicks:s.barTicks,totalTicks:s.totalTicks,range:[Math.min(...ss.map(x=>x.range[0])),Math.max(...ss.map(x=>x.range[1]))],groups:groups.sort((a,b)=>a.at-b.at||a.part.localeCompare(b.part)),rests,ties,critical,partRules:c.parts,pairTicks,syncMandatory:c.syncMandatory,holdsMandatory:!!p.holdsMandatory||!!p.finalHoldBoth,firstReadingCandidate:c.firstReadingCandidate,knownMaterial:c.knownMaterial,bpmRange:c.bpmRange,tempoPending:c.tempoPending,assessmentEnabled:false};
 });
}
function newJournal(){return {exposures:[],attempts:[],active:null,assessmentEnabled:false}}
function journalStep(j,event,plan){
 const s=JSON.parse(JSON.stringify(j)),e=event;
 if(!e||!plan||typeof e.token!=="string"||!e.token||!Number.isFinite(e.now)||e.now<0)throw Error("journal_event");
 const a=s.active;
 if(e.type==="expose"){
  if(a)throw Error("active_session");
  if(s.exposures.some(x=>x.token===e.token))throw Error("token_reuse");
  const seen=s.exposures.some(x=>x.id===plan.id||x.fingerprint===plan.fingerprint);
  const eligible=!seen&&plan.firstReadingCandidate&&!plan.knownMaterial&&e.mode==="reading";
  const record={id:plan.id,fingerprint:plan.fingerprint,token:e.token,at:e.now,mode:e.mode,eligible};
  s.exposures.push(record);s.active={...record,status:"preview",lastMs:e.now,eligible,attemptId:null};return s;
 }
 if(!a||a.token!==e.token||a.id!==plan.id||a.fingerprint!==plan.fingerprint||e.now<a.lastMs)throw Error("session_mismatch");
 a.lastMs=e.now;
 if(e.type==="hint"||e.type==="target_audio"||e.type==="reveal"){a.eligible=false;return s}
 if(e.type==="start"){
  if(a.status!=="preview"||typeof e.attemptId!=="string"||!e.attemptId||s.attempts.some(x=>x.attemptId===e.attemptId)||!Number.isFinite(e.bpm)||e.bpm<35||e.bpm>75||plan.bpmRange&&(e.bpm<plan.bpmRange[0]||e.bpm>plan.bpmRange[1]))throw Error("start");
  a.status="playing";a.attemptId=e.attemptId;a.bpm=e.bpm;return s;
 }
 if(e.type==="restart"||e.type==="pause"){a.eligible=false;a.discontinuous=true;return s}
 if(e.type==="abort"||e.type==="finish"){
  if(e.type==="finish"&&(a.status!=="playing"||e.attemptId!==a.attemptId||!e.result||e.result.attemptId!==a.attemptId||e.result.planId!==plan.id||e.result.assessmentEnabled!==false))throw Error("finish");
  const result=e.type==="finish"?e.result:null;
  s.attempts.push({id:a.id,token:a.token,attemptId:a.attemptId,mode:a.mode,status:e.type==="abort"?"exposed_aborted":"finished",firstReading:a.eligible&&!a.discontinuous&&e.type==="finish"&&["passed_candidate","failed"].includes(result.status),result,assessmentEnabled:false});s.active=null;return s;
 }
 throw Error("journal_type");
}
function evaluate(plan,packets,o,capture){
 const ret=(status,reason,d={})=>({status,reason,planId:plan.id,attemptId:o.attemptId,assessmentEnabled:false,physicalHandVerified:false,...d}),eps=1e-6;
 if(!Number.isFinite(o.bpm)||o.bpm<35||o.bpm>75||!Number.isFinite(o.startMs))throw Error("tempo");
 if(plan.bpmRange&&(o.bpm<plan.bpmRange[0]||o.bpm>plan.bpmRange[1]))return ret("not_verified","tempo");
 if(!Array.isArray(o.instrumentRange)||o.instrumentRange.length!==2||o.instrumentRange.some(x=>!Number.isSafeInteger(x)||x<0||x>127)||o.instrumentRange[0]>plan.range[0]||o.instrumentRange[1]<plan.range[1]||o.rangeVerified!==true)return ret("not_verified","instrument_range");
 const c=capture(packets,o);if(c.status!=="captured")return ret(c.status,c.reason);
 if(o.audioClockVerified!==true||o.pedalOffVerified!==true)return ret("not_verified","clock_or_pedal");
 if(c.pedals.length)return ret("aborted","pedal_not_allowed");
 const k=o.timingCalibration;
 if(!k||k.status!=="reference_candidate"||k.approved!==true||k.device!==o.device||k.channel!==o.channel||k.clockId!==o.clockId||k.referenceKind!=="measured_same_clock"||!Number.isFinite(k.offsetMs)||k.offsetMs<0||k.offsetMs>150||!Number.isFinite(k.maxDeviationMs)||k.maxDeviationMs<0||k.maxDeviationMs>30||!Number.isSafeInteger(k.sampleCount)||k.sampleCount<12)return ret("not_verified","timing_calibration");
 if(o.continuousTransport!==true||o.restartCount!==0||o.tempoChanged!==false)return ret("aborted","transport_discontinuity");
 const pulse=60000/o.bpm,ms=t=>t/plan.pulseTicks*pulse,rel=t=>t-o.startMs-k.offsetMs;
 if(rel(o.captureStartMs)>-ms(plan.barTicks)+eps||rel(o.captureEndMs)<ms(plan.totalTicks)-eps)return ret("not_verified","capture_coverage");
 if(c.notes.some(n=>rel(n.onMs)<0))return ret("aborted","count_in_activity");
 const P=c.notes.map((a,i)=>({...a,index:i,on:rel(a.onMs),off:rel(a.offMs)})),G=plan.groups;
 const exp=G.flatMap(g=>g.midi.map(note=>({g,note,id:g.id+"/"+note}))),matched=new Map(),used=new Set();
 const tolerance=g=>{const seq=G.filter(x=>x.part===g.part),i=g.i,near=Math.min(i?ms(g.at-seq[i-1].at):Infinity,i+1<seq.length?ms(seq[i+1].at-g.at):Infinity);return Math.min(.2*pulse,250,.4*near)};
 if(G.some(g=>k.maxDeviationMs>tolerance(g)*.5))return ret("not_verified","jitter");
 for(const note of new Set(exp.map(a=>a.note))){
  const A=exp.filter(a=>a.note===note),B=P.filter(a=>a.note===note),n=A.length,m=B.length;
  if(n*m>1000000||m>4096)return ret("invalid_input","event_limit");
  const dp=Array.from({length:n+1},()=>Array(m+1));dp[0][0]={count:0,cost:0};
  const put=(i,j,d)=>{const a=dp[i][j];if(!a||d.count>a.count||d.count===a.count&&d.cost<a.cost-eps)dp[i][j]=d};
  for(let i=0;i<=n;i++)for(let j=0;j<=m;j++){const d=dp[i][j];if(!d)continue;
   if(i<n)put(i+1,j,{count:d.count,cost:d.cost,prev:[i,j,false]});
   if(j<m)put(i,j+1,{count:d.count,cost:d.cost,prev:[i,j,false]});
   if(i<n&&j<m){const near=Math.min(i?ms(A[i].g.at-A[i-1].g.at):Infinity,i+1<n?ms(A[i+1].g.at-A[i].g.at):Infinity),delta=Math.abs(B[j].on-ms(A[i].g.at));if(delta<=Math.min(.6*pulse,.49*near)+eps)put(i+1,j+1,{count:d.count+1,cost:d.cost+delta,prev:[i,j,true]})}
  }
  let i=n,j=m;while(i||j){const [pi,pj,ok]=dp[i][j].prev;if(ok){matched.set(A[pi].id,B[pj]);used.add(B[pj].index)}i=pi;j=pj}
 }
 const details=G.map(g=>{const notes=g.midi.map(n=>matched.get(g.id+"/"+n)).filter(Boolean),tol=tolerance(g),full=notes.length===g.midi.length,spread=notes.length?Math.max(...notes.map(n=>n.on))-Math.min(...notes.map(n=>n.on)):null;
 const pitchOK=full&&(spread<=Math.min(150,.15*pulse)+eps),timedOK=pitchOK&&notes.every(n=>Math.abs(n.on-ms(g.at))<=tol+eps),holdOK=pitchOK&&notes.every(n=>{const ratio=(n.off-n.on)/ms(g.duration);return ratio>=.65-eps&&ratio<=1.2+eps});
 return {...g,notes,pitchOK,timedOK,holdOK,tol,spread};});
 const byId=new Map(details.map(d=>[d.id,d])),parts=Object.keys(plan.partRules),extra=P.filter(p=>!used.has(p.index)).map(p=>{const owners=parts.filter(part=>G.some(g=>g.part===part&&g.midi.includes(p.note)));return {...p,part:parts.length===1?parts[0]:owners.length===1?owners[0]:null}});
 const partResults=Object.fromEntries(parts.map(part=>{const d=details.filter(g=>g.part===part),r=plan.partRules[part],pitch=d.filter(g=>g.pitchOK).length,timed=d.filter(g=>g.timedOK).length,extras=extra.filter(x=>x.part===part).length;return [part,{pitch,timed,extras,total:d.length,minPitch:r.minPitch,minTimed:r.minTimed,maxExtra:r.maxExtra,ok:pitch>=r.minPitch&&timed>=r.minTimed&&extras<=r.maxExtra}]}));
 const rests=plan.rests.map(r=>{const margin=Math.min(80,.1*pulse,.2*ms(r.duration)),a=ms(r.at)+margin,b=ms(r.at+r.duration)-margin,played=[...details.filter(g=>g.part===r.part).flatMap(g=>g.notes),...extra.filter(n=>n.part===r.part||n.part===null)];return {...r,ok:!played.some(n=>Math.max(n.on,a)<Math.min(n.off,b)||n.on>=a&&n.on<b)}});
 const ties=plan.ties.map(t=>{const g=byId.get(t.id),boundary=ms(t.continuationAt);return {...t,ok:g.pitchOK&&g.notes.every(n=>n.on<boundary&&n.off>boundary&&(n.off-n.on)/ms(g.duration)>=.8-eps&&(n.off-n.on)/ms(g.duration)<=1.2+eps)}});
 const critical=plan.critical.map(r=>{const g=byId.get(r.id),ok=r.kind==="hold"?g.holdOK:r.kind==="timing"?g.timedOK&&(!r.hold||g.holdOK):r.notes?r.notes.every(n=>g.notes.some(x=>x.note===n)):g.pitchOK;return {...r,ok}});
 const pairs=plan.pairTicks.map(at=>{const d=details.filter(g=>g.at===at),notes=d.flatMap(g=>g.notes),spread=notes.length?Math.max(...notes.map(n=>n.on))-Math.min(...notes.map(n=>n.on)):null;return {at,spread,ok:d.every(g=>g.pitchOK)&&spread!==null&&spread<=Math.min(150,.15*pulse)+eps}});
 const recoveries=parts.flatMap(part=>{const d=details.filter(g=>g.part===part);return d.flatMap((g,i)=>g.timedOK?[]:[{part,at:g.at,nextTimelyAt:d.slice(i+1).find(x=>x.timedOK)?.at??null}])});
 // Count only consecutive missed expected groups, not notated rests; stop/restart is a trusted transport fact.
 const continuity=parts.map(part=>{const d=details.filter(g=>g.part===part);let maxMiss=0,run=0;for(const g of d){run=g.timedOK?0:run+1;maxMiss=Math.max(maxMiss,run)}return {part,maxConsecutiveMissed:maxMiss,lastGroupTimely:d.at(-1).timedOK,ok:maxMiss<=1&&d.at(-1).timedOK}});
 const failures=[];if(Object.values(partResults).some(r=>!r.ok)||extra.some(x=>x.part===null))failures.push("accuracy");
 if(rests.some(r=>!r.ok))failures.push("rest");if(ties.some(t=>!t.ok))failures.push("tie");if(critical.some(t=>!t.ok))failures.push("critical");
 if(plan.syncMandatory&&pairs.some(p=>!p.ok))failures.push("synchrony");
 // Holds for matched groups only; a missing noncritical attack is not counted twice.
 if(details.some(g=>g.pitchOK&&!g.holdOK))failures.push("hold");
 if(continuity.some(x=>!x.ok))failures.push("continuity");
 if(P.some(n=>n.on>ms(plan.totalTicks)+eps||n.off>ms(plan.totalTicks)+.2*pulse+eps))failures.push("end_boundary");
 return ret(failures.length?"failed":"passed_candidate",failures[0]??"reference_criteria_met",{failures,partResults,details,extra,rests,ties,critical,pairs,recoveries,continuity});
}
export {fingerprint,compilePlans,newJournal,journalStep,evaluate};
