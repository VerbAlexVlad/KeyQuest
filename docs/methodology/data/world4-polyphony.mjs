// World 4 research reference; no Android integration or automatic award.
function makePlan(p,phase="student"){
 const int=Number.isSafeInteger;
 if(!p||typeof p.id!=="string"||!int(p.totalTicks)||p.totalTicks<=0||!Array.isArray(p.meter)||![2,4].includes(p.meter[0])||p.meter[1]!==4||p.totalTicks%(p.meter[0]*480)||Object.keys(p.parts??{}).sort().join()!=="LH,RH")throw Error("profile");
 const owners={};
 for(const [part,v] of Object.entries(p.parts)){
  if(!Array.isArray(v.attacks)||!Array.isArray(v.rests))throw Error("segments");
  const segments=[...v.attacks.map(a=>({...a,sound:true})),...v.rests].sort((a,b)=>a.at-b.at);let at=0;
  for(const a of segments){
   if(!int(a.at)||a.at!==at||!int(a.duration)||a.duration<=0)throw Error("coverage");
   if(a.sound){if(!Array.isArray(a.midi)||!a.midi.length||new Set(a.midi).size!==a.midi.length||a.midi.some(n=>!int(n)||n<0||n>127))throw Error("pitch");for(const n of a.midi){if(owners[n]&&owners[n]!==part)throw Error("ambiguous_part_pitch");owners[n]=part}}
   at+=a.duration;
  }
  if(at!==p.totalTicks)throw Error("length");
 }
 let student=p.studentParts,bg=p.backgroundParts??[],knownMaterial=false;
 if(!Array.isArray(student)||!Array.isArray(bg)||[...student,...bg].some(x=>!["LH","RH"].includes(x))||new Set([...student,...bg]).size!==student.length+bg.length)throw Error("routing");
 if(phase==="performance"){if(!["040.01-T01","040.01-variant-B"].includes(p.id)||p.mode!=="demo"||student.length)throw Error("performance_not_allowed");student=["LH","RH"];bg=[];knownMaterial=true}
 else if(phase==="RH_only"&&p.id==="039.03-T01"){student=["RH"];bg=[]}
 else if(phase!=="student"||p.mode==="demo"||!student.length)throw Error("phase_or_demo");
 const expected=[],rests=[];
 for(const part of student){p.parts[part].attacks.forEach((a,i)=>a.midi.forEach(note=>expected.push({id:`${part}.${i}.${note}`,group:`${part}.${i}`,part,at:a.at,duration:a.duration,note})));p.parts[part].rests.forEach(r=>rests.push({...r,part}))}
 if(!expected.length)throw Error("empty");
 expected.sort((a,b)=>a.at-b.at||a.note-b.note);
 const ratios=Object.fromEntries(student.map(x=>[x,1]));
 if(knownMaterial||["036.04-T01","037.04-T01","039.04-T02","040.04-T01","040.04-T02"].includes(p.id))for(const x of student)ratios[x]=.8;
 if(["035.04-T02","035.04-T03"].includes(p.id))ratios.RH=.8;
 const required=knownMaterial||["039.04-T02","040.04-T01","040.04-T02"].includes(p.id)?expected.filter(a=>a.part==="LH").map(a=>a.id):[];
 const sync=[...new Set(expected.map(a=>a.at))].map(at=>({at,ids:expected.filter(a=>a.at===at).map(a=>a.id)})).filter(a=>a.ids.length>1);
 return {profileId:p.id,phase,knownMaterial,ppq:480,totalTicks:p.totalTicks,meter:p.meter,studentParts:student,backgroundParts:bg,expected,rests,sync,owners,ratios,required,assessmentEnabled:false};
}
function evaluate(plan,packets,o){
 const finite=Number.isFinite,int=Number.isSafeInteger,eps=1e-7;
 const result=(status,reason,detail={})=>({status,reason,assessmentEnabled:false,...detail});
 if(!plan||plan.ppq!==480||!plan.expected?.length||!Array.isArray(packets)||!o||!finite(o.bpm)||o.bpm<40||o.bpm>60||!finite(o.startMs)||!finite(o.captureStartMs)||!finite(o.captureEndMs)||o.captureStartMs>=o.captureEndMs||!int(o.channel)||o.channel<0||o.channel>15||["device","clockId","attemptId","generation"].some(k=>typeof o[k]!=="string"||!o[k]))throw Error("configuration");
 if(o.cancelled)return result("aborted","cancelled");
 if(["connected","pedalOff","keysReleased","captureContinuous","hardwareRhythmOff","loopbackExcluded","audioClockVerified"].some(k=>o[k]!==true))return result("not_verified","preflight_or_capture");
 const c=o.calibration;
 if(!c||c.status!=="reference_candidate"||c.approved!==true||c.device!==o.device||c.channel!==o.channel||c.clockId!==o.clockId||c.referenceKind!=="measured_same_clock"||!finite(c.offsetMs)||c.offsetMs<0||c.offsetMs>150||!finite(c.maxDeviationMs)||c.maxDeviationMs<0||c.maxDeviationMs>30||!int(c.sampleCount)||c.sampleCount<12)return result("not_verified","calibration_required");
 const beat=60000/o.bpm,ms=t=>t/480*beat,rel=t=>t-c.offsetMs-o.startMs;
 if(rel(o.captureStartMs)>-plan.meter[0]*beat+eps)return result("not_verified","count_in_not_observed");
 const held=new Map(),pre=new Set(),played=[];let last=-Infinity;
 if(packets.length>20000)return result("invalid_input","event_limit");
 for(const p of packets){
  if(p.attemptId!==o.attemptId||p.generation!==o.generation||p.ingress!=="physical_usb")continue;
  const e=p.event;if(!e||e.device!==o.device)continue;
  if(["disconnect","reset"].includes(e.type))return result("aborted","device_lost");
  if(e.channel!==o.channel)continue;
  if(e.clockId!==o.clockId||!finite(e.tMs)||e.tMs<last||e.tMs<o.captureStartMs||e.tMs>o.captureEndMs)return result("invalid_input","timestamp");
  last=e.tMs;const t=rel(e.tMs);
  if(e.type==="cc"){if(!int(e.cc)||e.cc<0||e.cc>127||!int(e.value)||e.value<0||e.value>127)return result("invalid_input","cc");if([120,121,123,124,125,126,127].includes(e.cc))return result("aborted","midi_reset");if(e.cc===64&&e.value>=64)return result("aborted","pedal_on");continue}
  if(!["on","off"].includes(e.type))continue;
  if(!int(e.note)||e.note<0||e.note>127||e.type==="on"&&(!int(e.velocity)||e.velocity<0||e.velocity>127))return result("invalid_input","note_event");
  const n=e.note,on=e.type==="on"&&e.velocity!==0;
  if(t<0){if(on){if(pre.has(n))return result("invalid_input","count_in_duplicate");pre.add(n)}else if(!pre.delete(n))return result("invalid_input","count_in_unmatched_release");continue}
  if(pre.size)return result("aborted","held_at_start");
  if(on){if(held.has(n))return result("invalid_input","repeat_without_release");const a={index:played.length,note:n,part:plan.owners[n]??null,onMs:t};held.set(n,a);played.push(a)}
  else{if(!held.has(n))return result("invalid_input","unmatched_release");held.get(n).offMs=t;held.delete(n)}
 }
 if(pre.size&&rel(o.captureEndMs)>=0)return result("aborted","held_at_start");
 if(rel(o.captureEndMs)<ms(plan.totalTicks)-eps)return result("incomplete","capture_ended_before_score");
 if(held.size)return result("incomplete","missing_release",{notes:[...held.keys()]});
 // Per-pitch monotonic alignment: maximize nearby matches, then minimize timing error.
 const matched=new Map(),used=new Set();
 for(const note of new Set(plan.expected.map(a=>a.note))){
  const A=plan.expected.filter(a=>a.note===note),P=played.filter(a=>a.note===note),n=A.length,m=P.length;
  if(n*m>1000000||m>4096)return result("invalid_input","event_limit");
  const dp=Array.from({length:n+1},()=>Array(m+1));dp[0][0]={count:0,cost:0};
  const put=(i,j,c)=>{const x=dp[i][j];if(!x||c.count>x.count||c.count===x.count&&c.cost<x.cost-eps)dp[i][j]=c};
  for(let i=0;i<=n;i++)for(let j=0;j<=m;j++){
   const d=dp[i][j];if(!d)continue;
   if(i<n)put(i+1,j,{count:d.count,cost:d.cost,prev:[i,j,false]});
   if(j<m)put(i,j+1,{count:d.count,cost:d.cost,prev:[i,j,false]});
   if(i<n&&j<m){
    const dist=Math.abs(P[j].onMs-ms(A[i].at)),near=Math.min(i?ms(A[i].at-A[i-1].at):Infinity,i+1<n?ms(A[i+1].at-A[i].at):Infinity);
    if(dist<=Math.min(.5*beat,.49*near)+eps)put(i+1,j+1,{count:d.count+1,cost:d.cost+dist,prev:[i,j,true]});
   }
  }
  let i=n,j=m;while(i||j){const [pi,pj,ok]=dp[i][j].prev;if(ok){matched.set(A[pi].id,P[pj]);used.add(P[pj].index)}i=pi;j=pj}
 }
 const extra=played.filter(p=>!used.has(p.index));
 const details=plan.expected.map(a=>{
  const p=matched.get(a.id),times=[...new Set(plan.expected.filter(x=>x.part===a.part).map(x=>x.at))].sort((x,y)=>x-y),i=times.indexOf(a.at);
  const maxErrorMs=Math.min(.2*beat,250,.4*ms(i?times[i]-times[i-1]:Infinity),.4*ms(i+1<times.length?times[i+1]-times[i]:Infinity));
  if(!p)return {...a,missing:true,attackOK:false,holdOK:false,maxErrorMs};
  const errorMs=p.onMs-ms(a.at),holdRatio=(p.offMs-p.onMs)/ms(a.duration);
  return {...a,missing:false,onMs:p.onMs,offMs:p.offMs,errorMs,maxErrorMs,attackOK:Math.abs(errorMs)<=maxErrorMs+eps,holdRatio,holdOK:holdRatio>=.65-eps&&holdRatio<=1.2+eps};
 });
 const byId=new Map(details.map(a=>[a.id,a]));
 const restDetails=plan.rests.map(r=>{const start=ms(r.at),end=ms(r.at+r.duration),marginMs=Math.min(80,.1*beat,.2*(end-start)),coreStart=start+marginMs,coreEnd=end-marginMs,violations=played.filter(p=>p.part===r.part&&((p.onMs>=coreStart&&p.onMs<coreEnd)||Math.max(p.onMs,coreStart)<Math.min(p.offMs,coreEnd))).map(p=>p.index);return {...r,marginMs,coreStart,coreEnd,violations,ok:!violations.length}});
 const syncDetails=plan.sync.map(g=>{const d=g.ids.map(id=>byId.get(id)),spreadMs=d.some(x=>x.missing)?null:Math.max(...d.map(x=>x.onMs))-Math.min(...d.map(x=>x.onMs));return {...g,spreadMs,limitMs:150,ok:spreadMs!==null&&spreadMs<=150+eps}});
 const parts=Object.fromEntries(plan.studentParts.map(part=>{const ds=details.filter(d=>d.part===part),groups=[...new Set(ds.map(d=>d.group))],timedGroups=groups.filter(g=>ds.filter(d=>d.group===g).every(d=>d.attackOK)).length,ratio=timedGroups/groups.length;return [part,{expectedKeys:ds.length,missingKeys:ds.filter(d=>d.missing).length,extraKeys:extra.filter(x=>x.part===part).length,expectedGroups:groups.length,timedGroups,ratio,ratioOK:ratio+eps>=plan.ratios[part],holdOK:ds.every(d=>d.holdOK),restOK:restDetails.filter(d=>d.part===part).every(d=>d.ok)}]}));
 const failures=[];
 if(details.some(d=>d.missing)||extra.length)failures.push("pitch_or_count");
 if(restDetails.some(r=>!r.ok))failures.push("rest_violation");
 if(syncDetails.some(r=>!r.ok))failures.push("synchrony");
 if(Object.values(parts).some(p=>!p.holdOK))failures.push("hold_duration");
 if(Object.values(parts).some(p=>!p.ratioOK)||plan.required.some(id=>!byId.get(id).attackOK))failures.push("attack_timing");
 return result(failures.length?"failed":"passed_candidate",failures[0]??"reference_criteria_met",{failures,details,extra,restDetails,syncDetails,parts,knownMaterial:plan.knownMaterial,physicalHandVerified:false});
}
export {makePlan,evaluate};
