// World 8 research reference: time-local score matching; no runtime award.
function makePlan(id,parts,policy={}){
 const int=Number.isSafeInteger,E=Object.entries(parts??{});if(typeof id!=="string"||!E.length||E.length>2)throw Error("parts");
 const first=E[0][1],meter=first.meter,pulseTicks=meter?.join()==="6,8"?720:480,barTicks=meter?.[0]*1920/meter?.[1],totalTicks=first.totalTicks;
 if(!["4,4","3,4","6,8"].includes(meter?.join())||!int(totalTicks)||totalTicks<=0||totalTicks%barTicks)throw Error("meter");
 const expected=[],rests=[],ties=[],critical=[],byPart={};
 for(const [part,s] of E){
  if(s.meter.join()!==meter.join()||s.pulseTicks!==pulseTicks||s.totalTicks!==totalTicks||!Array.isArray(s.attacks)||!s.attacks.length||!Array.isArray(s.rests))throw Error("score");
  const segments=[...s.attacks.map(a=>({...a,sound:true})),...s.rests].sort((a,b)=>a.at-b.at);let end=0;
  for(const a of segments){if(!int(a.at)||a.at!==end||!int(a.duration)||a.duration<=0)throw Error("coverage");end+=a.duration;if(a.sound&&(!Array.isArray(a.midi)||a.midi.length!==1||!int(a.midi[0])||a.midi[0]<0||a.midi[0]>127))throw Error("monody")}
  if(end!==totalTicks)throw Error("length");
  const items=s.attacks.map((a,i)=>({id:part+"."+i,part,i,at:a.at,duration:a.duration,note:a.midi[0]}));expected.push(...items);byPart[part]=items;rests.push(...s.rests.map(r=>({...r,part})));
  const at=t=>{const a=items.find(a=>a.at===t);if(!a)throw Error("critical_tick");return a.id};
  const add=(kind,ticks)=>critical.push({part,kind,ids:ticks.map(at)});
  if(policy.sixteenth)for(const g of s.sixteenths??[])add("sixteenth",g.ticks);
  if(policy.dotted)for(const g of s.dottedPairs??[])add("dotted",g.ticks);
  if(policy.triplet)for(const g of s.triplets??[])add("triplet",g.ticks);
  if(policy.following)for(const g of s.triplets??[])if(g.followingAttackRequired)add("following_beat",[g.followingTick]);
  if(policy.bigBeat&&pulseTicks===720)for(const t of s.bigBeatAttackTicks??items.filter(a=>a.at%720===0).map(a=>a.at))add("big_beat",[t]);
  for(const t of policy.criticalTicks??[])add("explicit",[t]);
  for(const t of s.ties??[]){const a=items.find(a=>a.at===t.attackAt&&a.note===t.midi);if(!a||t.continuationAt<=a.at||t.continuationAt>=a.at+a.duration)throw Error("tie");ties.push({...t,id:a.id,part});add("tie_attack",[a.at])}
 }
 if(expected.length>1000)throw Error("plan_limit");
 for(let i=0;i<expected.length;i++)for(let j=i+1;j<expected.length;j++){const a=expected[i],b=expected[j];if(a.part!==b.part&&a.note===b.note&&a.at<b.at+b.duration&&b.at<a.at+a.duration)throw Error("concurrent_shared_pitch")}
 const pairs=[...new Set(expected.map(a=>a.at))].map(at=>({at,ids:expected.filter(a=>a.at===at).map(a=>a.id)})).filter(a=>a.ids.length===2);
 const ratios=Object.fromEntries(E.map(([p])=>[p,policy.minTimedByPart?.[p]??policy.minTimed??Math.ceil((policy.ratio??.8)*byPart[p].length)]));
 if(policy.mandatoryBass&&byPart.LH)ratios.LH=byPart.LH.length;
 if(Object.entries(ratios).some(([p,n])=>!int(n)||n<1||n>byPart[p].length))throw Error("ratio");
 const minSync=policy.minSyncPairs??pairs.length,minPairTimed=policy.minTimedPairs??(policy.mandatoryBass?pairs.length:0);
 if(!int(minSync)||!int(minPairTimed)||minSync<0||minPairTimed<0||minSync>pairs.length||minPairTimed>pairs.length)throw Error("pair_threshold");
 return {id,meter,pulseTicks,barTicks,totalTicks,expected:expected.sort((a,b)=>a.at-b.at||a.note-b.note),rests,ties,critical,byPart,ratios,pairs,minSync,minPairTimed,policy,assessmentEnabled:false};
}
function evaluate(plan,packets,o,capture){
 const ret=(status,reason,d={})=>({status,reason,assessmentEnabled:false,physicalHandVerified:false,...d}),eps=1e-6;
 if(!plan||!o||!Number.isFinite(o.bpm)||o.bpm<36||o.bpm>75||!Number.isFinite(o.startMs))throw Error("tempo");
 if(plan.policy.bpmRange&&(o.bpm<plan.policy.bpmRange[0]||o.bpm>plan.policy.bpmRange[1]))return ret("not_verified","tempo_outside_profile");
 const c=capture(packets,o);if(c.status!=="captured")return c;
 if(o.pedalOffVerified!==true||o.audioClockVerified!==true)return ret("not_verified","pedal_or_audio_clock");
 if(c.pedals.length)return ret("aborted","pedal_not_allowed");
 const k=o.timingCalibration;
 if(!k||k.status!=="reference_candidate"||k.approved!==true||k.device!==o.device||k.channel!==o.channel||k.clockId!==o.clockId||k.referenceKind!=="measured_same_clock"||!Number.isFinite(k.offsetMs)||k.offsetMs<0||k.offsetMs>150||!Number.isFinite(k.maxDeviationMs)||k.maxDeviationMs<0||k.maxDeviationMs>30||!Number.isSafeInteger(k.sampleCount)||k.sampleCount<12)return ret("not_verified","timing_calibration");
 const pulse=60000/o.bpm,ms=t=>t/plan.pulseTicks*pulse,rel=t=>t-o.startMs-k.offsetMs;
 if(rel(o.captureStartMs)>-ms(plan.barTicks)+eps||rel(o.captureEndMs)<ms(plan.totalTicks)-eps)return ret("not_verified","capture_coverage");
 if(c.notes.some(n=>rel(n.onMs)<0))return ret("aborted","count_in_activity");
 const played=c.notes.map((a,i)=>({...a,index:i,on:rel(a.onMs),off:rel(a.offMs)})),matched=new Map(),used=new Set();
 // Per-pitch monotonic alignment. Association and correctness windows are separate.
 for(const note of new Set(plan.expected.map(a=>a.note))){
  const A=plan.expected.filter(a=>a.note===note),P=played.filter(a=>a.note===note),n=A.length,m=P.length;
  if(n*m>1000000||m>4096)return ret("invalid_input","event_limit");
  const dp=Array.from({length:n+1},()=>Array(m+1));dp[0][0]={count:0,cost:0};
  const put=(i,j,d)=>{const a=dp[i][j];if(!a||d.count>a.count||d.count===a.count&&d.cost<a.cost-eps)dp[i][j]=d};
  for(let i=0;i<=n;i++)for(let j=0;j<=m;j++){const d=dp[i][j];if(!d)continue;if(i<n)put(i+1,j,{count:d.count,cost:d.cost,prev:[i,j,false]});if(j<m)put(i,j+1,{count:d.count,cost:d.cost,prev:[i,j,false]});
   if(i<n&&j<m){const near=Math.min(i?ms(A[i].at-A[i-1].at):Infinity,i+1<n?ms(A[i+1].at-A[i].at):Infinity),delta=Math.abs(P[j].on-ms(A[i].at));if(delta<=Math.min(.6*pulse,.49*near)+eps)put(i+1,j+1,{count:d.count+1,cost:d.cost+delta,prev:[i,j,true]})}
  }
  let i=n,j=m;while(i||j){const [pi,pj,ok]=dp[i][j].prev;if(ok){matched.set(A[pi].id,P[pj]);used.add(P[pj].index)}i=pi;j=pj}
 }
 const details=plan.expected.map(a=>{const p=matched.get(a.id),seq=plan.byPart[a.part],i=a.i,near=Math.min(i?ms(a.at-seq[i-1].at):Infinity,i+1<seq.length?ms(seq[i+1].at-a.at):Infinity),tol=Math.min(.2*pulse,250,.4*near);
  if(k.maxDeviationMs>tol*.5)return {...a,uncertain:true,tol};
  if(!p)return {...a,missing:true,tol,attackOK:false,holdOK:false};
  const error=p.on-ms(a.at),ratio=(p.off-p.on)/ms(a.duration);return {...a,...p,tol,error,ratio,attackOK:Math.abs(error)<=tol+eps,holdOK:ratio>=.65-eps&&ratio<=1.2+eps}
 });
 if(details.some(a=>a.uncertain))return ret("not_verified","jitter_exceeds_short_interval_budget");
 const byId=new Map(details.map(a=>[a.id,a])),extra=played.filter(a=>!used.has(a.index)),missing=details.filter(a=>a.missing),pitchOK=!missing.length&&!extra.length;
 const partResults=Object.fromEntries(Object.entries(plan.byPart).map(([part,seq])=>{const d=seq.map(a=>byId.get(a.id)),timed=d.filter(a=>a.attackOK).length,orderOK=d.every((a,i)=>!i||a.missing||d[i-1].missing||a.on>d[i-1].on);return [part,{timed,total:d.length,minTimed:plan.ratios[part],orderOK,ok:timed>=plan.ratios[part]&&orderOK}]}));
 const pairs=plan.pairs.map(g=>{const d=g.ids.map(id=>byId.get(id)),spread=d.some(a=>a.missing)?null:Math.abs(d[0].on-d[1].on),limit=Math.min(150,.15*pulse);return {...g,spread,limit,syncOK:spread!==null&&spread<=limit+eps,timedOK:d.every(a=>a.attackOK)}});
 const restChecks=plan.rests.map(r=>{const margin=Math.min(80,.1*pulse,.2*ms(r.duration)),coreStart=ms(r.at)+margin,coreEnd=ms(r.at+r.duration)-margin;
  const offenders=details.filter(a=>a.part===r.part&&!a.missing&&((a.on>=coreStart&&a.on<coreEnd)||Math.max(a.on,coreStart)<Math.min(a.off,coreEnd))).map(a=>a.id);
  return {...r,margin,offenders,ok:!offenders.length}
 });
 const tieChecks=plan.ties.map(t=>{const a=byId.get(t.id),boundary=ms(t.continuationAt);return {...t,ok:!a.missing&&a.attackOK&&a.on<boundary&&a.off>boundary&&a.ratio>=.8-eps&&a.ratio<=1.2+eps}});
 const criticalChecks=plan.critical.map(g=>({...g,ok:g.ids.every(id=>byId.get(id).attackOK)})),failures=[];
 if(!pitchOK)failures.push("pitch_or_count");
 if(Object.values(partResults).some(a=>!a.ok)||pairs.filter(a=>a.timedOK).length<plan.minPairTimed)failures.push("attack_timing");
 if(pairs.filter(a=>a.syncOK).length<plan.minSync)failures.push("synchrony");
 if(details.some(a=>!a.holdOK))failures.push("hold_duration");
 if(restChecks.some(a=>!a.ok))failures.push("rest_violation");
 if(tieChecks.some(a=>!a.ok))failures.push("tie");
 if(criticalChecks.some(a=>!a.ok))failures.push("critical_rhythm");
 return ret(failures.length?"failed":"passed_candidate",failures[0]??"reference_criteria_met",{failures,pitchOK,missing,extra,details,partResults,pairs,restChecks,tieChecks,criticalChecks,knownMaterial:!!plan.policy.knownMaterial});
}
function transposeParts(parts,delta,range){
 if(![0,12].includes(delta)||!Array.isArray(range)||range.length!==2||range.some(n=>!Number.isSafeInteger(n)||n<0||n>127)||range[0]>range[1])throw Error("range");
 const out={};for(const [part,s] of Object.entries(parts)){if((s.ties??[]).length&&delta!==0)throw Error("transpose_ties_outside_scope");const attacks=s.attacks.map(a=>({...a,midi:a.midi.map(n=>n+delta)}));if(attacks.some(a=>a.midi.some(n=>n<range[0]||n>range[1])))throw Error("instrument_range");out[part]={...s,attacks}}
 return out;
}
function compilePlans(profiles,tasks){
 const sm=new Map([...profiles.scoreProfiles,...profiles.scaleProfiles].map(s=>[s.id,s])),pm=new Map(profiles.partProfiles.map(s=>[s.id,s])),out=[];
 const push=(id,parts,p,bpm,meta={})=>out.push({id,bpm,plan:makePlan(id,parts,p),...meta,assessmentEnabled:false});
 for(const t of tasks){const p=t.payload,refs=[...p.scoreRefs,...(p.externalRefs??[])];
  if(/^(timed|scale|part)_/.test(t.mode)){
   for(const [i,ref] of refs.entries()){
    const s=sm.get(ref);if(!s)throw Error("missing_ref");const range=p.bpmRanges?.[i]??p.bpmRange??(p.bpm?[p.bpm,p.bpm]:null),bpm=range?.[0]??45;
    const rule={minTimed:p.minTimedByRef?.[i]??p.minTimed,ratio:p.minAttackRatio??.8,sixteenth:!!p.criticalSixteenthGroups||t.id==="080.3-T02",dotted:!!p.criticalDottedPair,triplet:!!p.criticalTriplets,following:!!p.criticalFollowingBeat,bigBeat:!!p.criticalBigBeatAttacks,criticalTicks:p.criticalTicks,knownMaterial:!!p.knownMaterial,bpmRange:range};
    const meta={taskId:t.id,ref,tempoPending:!range,policyPending:true,optional:false,reserve:t.mode==="timed_reserve_candidate",comfortSelfCheck:t.lesson<"077A"};
    push(t.id+"/"+ref,{solo:s},rule,bpm,meta);
    if(p.reverseRefs){const rev=sm.get(ref+"-reverse");if(!rev)throw Error("reverse");push(t.id+"/"+rev.id,{solo:rev},rule,bpm,{...meta,ref:rev.id,derived:true})}
   }
  }else if(/^pair_(practice|control|optional)$/.test(t.mode)){
   const gs=p.groups??(p.group?[p.group]:t.id==="080.4-T02"?["080.4-optional-bass"]:[]);if(!gs.length)throw Error("group_missing");
   for(const g of gs){const s=pm.get(g),range=p.bpmRange??(p.bpm?[p.bpm,p.bpm]:null),bpm=range?.[0]??45,rule={ratio:.8,minTimedPairs:p.minTimedPairs,minSyncPairs:p.minSyncPairs,mandatoryBass:!!p.mandatoryBass,knownMaterial:!!p.knownMaterial,bpmRange:range};
    push(t.id+"/"+g,s.parts,rule,bpm,{taskId:t.id,ref:g,tempoPending:!range,policyPending:true,optional:t.mode==="pair_optional"||!!p.rangeOptional})}
  }
 }
 return out;
}
export {makePlan,evaluate,transposeParts,compilePlans};
