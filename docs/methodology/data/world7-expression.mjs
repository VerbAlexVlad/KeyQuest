// World 7 research reference; no runtime award or acoustic measurement.
function capture(packets,o){
 const result=(status,reason,detail={})=>({status,reason,assessmentEnabled:false,...detail}),int=Number.isSafeInteger,finite=Number.isFinite;
 if(!o||!Array.isArray(packets)||!finite(o.captureStartMs)||!finite(o.captureEndMs)||o.captureStartMs>=o.captureEndMs||!int(o.channel)||o.channel<0||o.channel>15||["device","clockId","attemptId","generation"].some(k=>typeof o[k]!=="string"||!o[k]))throw Error("capture_config");
 if(o.cancelled)return result("aborted","cancelled");
 if(["connected","keysReleased","pedalInitiallyOff","captureContinuous","hardwareRhythmOff","loopbackExcluded"].some(k=>o[k]!==true))return result("not_verified","preflight");
 if(packets.length>20000)return result("invalid_input","event_limit");
 let last=-Infinity,pedal=false;const held=new Map(),notes=[],pedals=[],events=[];
 for(const p of packets){
  if(p.attemptId!==o.attemptId||p.generation!==o.generation||p.ingress!=="physical_usb")continue;
  const e=p.event;if(!e||e.device!==o.device)continue;
  if(["disconnect","reset"].includes(e.type))return result("aborted","device_lost");
  if(e.channel!==o.channel)continue;
  if(e.clockId!==o.clockId||!finite(e.tMs)||e.tMs<last||e.tMs<o.captureStartMs||e.tMs>o.captureEndMs)return result("invalid_input","timestamp");
  last=e.tMs;const order=events.length;
  if(e.type==="cc"){
   if(!int(e.cc)||e.cc<0||e.cc>127||!int(e.value)||e.value<0||e.value>127)return result("invalid_input","cc");
   if([120,121,123,124,125,126,127].includes(e.cc))return result("aborted","midi_reset");
   if(e.cc===64){const down=e.value>=64;if(down!==pedal){pedal=down;const a={down,tMs:e.tMs,order};pedals.push(a);events.push({type:"pedal",...a})}}
   continue;
  }
  if(!["on","off"].includes(e.type))continue;
  if(!int(e.note)||e.note<0||e.note>127||e.type==="on"&&(!int(e.velocity)||e.velocity<0||e.velocity>127))return result("invalid_input","note_event");
  const on=e.type==="on"&&e.velocity!==0,n=e.note;
  if(on){if(held.has(n))return result("invalid_input","repeat_without_release");const a={note:n,velocity:e.velocity,onMs:e.tMs,onOrder:order};held.set(n,a);notes.push(a);events.push({type:"on",note:n,tMs:e.tMs,order})}
  else {if(!held.has(n))return result("invalid_input","unmatched_release");const a=held.get(n);a.offMs=e.tMs;a.offOrder=order;held.delete(n);events.push({type:"off",note:n,tMs:e.tMs,order})}
 }
 if(held.size)return result("incomplete","missing_release");
 if(pedal)return result("incomplete","pedal_not_released");
 return result("captured","complete",{notes,pedals,events});
}
function median(a){if(!Array.isArray(a)||!a.length||a.some(x=>!Number.isFinite(x)))throw Error("median");const b=[...a].sort((x,y)=>x-y),i=Math.floor(b.length/2);return b.length%2?b[i]:(b[i-1]+b[i])/2}
function calibrateVelocity(series,o){
 const fail=reason=>({status:"not_verified",reason,assessmentEnabled:false});
 if(!Array.isArray(series)||series.length!==2||!o||["device","tone","touch"].some(k=>typeof o[k]!=="string"||!o[k])||!Number.isSafeInteger(o.channel)||o.channel<0||o.channel>15||!Number.isFinite(o.nowMs)||o.touch.toLowerCase()==="off")return fail("settings");
 const stats=[];
 for(const s of series){
  if(!Array.isArray(s.soft)||!Array.isArray(s.firm)||s.soft.length!==4||s.firm.length!==4||[...s.soft,...s.firm].some(n=>!Number.isSafeInteger(n)||n<1||n>127))return fail("samples");
  const S=median(s.soft),F=median(s.firm);
  if(F-S<8||Math.max(...s.soft)>=Math.min(...s.firm))return fail("contrast_or_overlap");
  stats.push({S,F});
 }
 const S=median(stats.map(x=>x.S)),F=median(stats.map(x=>x.F));
 return {status:"reference_candidate",device:o.device,channel:o.channel,touch:o.touch,tone:o.tone,createdMs:o.nowMs,S,F,span:F-S,stats,assessmentEnabled:false};
}
function velocityCalibrationFromCapture(packets,o){
 const c=capture(packets,o);
 if(c.status!=="captured")return c;
 if(c.pedals.length||c.notes.length!==16||c.notes.some((n,i)=>n.note!==60||i&&n.onMs<c.notes[i-1].offMs))return {status:"not_verified",reason:"velocity_calibration_sequence",assessmentEnabled:false};
 const v=c.notes.map(n=>n.velocity);
 return calibrateVelocity([{soft:v.slice(0,4),firm:v.slice(4,8)},{soft:v.slice(8,12),firm:v.slice(12,16)}],o);
}
function validVelocity(c,o){
 return !!c&&c.status==="reference_candidate"&&["device","channel","touch","tone"].every(k=>c[k]===o[k])&&Number.isFinite(c.span)&&c.span>=8&&Number.isFinite(c.createdMs)&&Number.isFinite(o.nowMs)&&o.nowMs>=c.createdMs&&o.nowMs-c.createdMs<=86400000&&o.velocityCalibrationConfirmed===true;
}
function calibratePedal(packets,o){
 const c=capture(packets,o);
 if(c.status!=="captured")return c;
 const fail=reason=>({status:"not_verified",reason,assessmentEnabled:false});
 if(o.physicalPedalConfirmed!==true||o.jack!=="SUS"||!Number.isFinite(o.nowMs)||c.notes.length!==1||c.notes[0].note!==60||c.pedals.length!==8)return fail("pedal_diagnostic");
 const n=c.notes[0],p=c.pedals;
 if(p.slice(0,6).some(x=>x.order>=n.onOrder)||!(n.onOrder<p[6].order&&p[6].order<n.offOrder&&n.offOrder<p[7].order))return fail("independent_note_off");
 return {status:"reference_candidate",device:o.device,channel:o.channel,jack:o.jack,createdMs:o.nowMs,independentNoteOff:true,assessmentEnabled:false};
}
function validPedal(c,o){
 return !!c&&c.status==="reference_candidate"&&c.device===o.device&&c.channel===o.channel&&c.jack===o.jack&&o.jack==="SUS"&&c.independentNoteOff===true&&o.physicalPedalConfirmed===true&&Number.isFinite(c.createdMs)&&Number.isFinite(o.nowMs)&&o.nowMs>=c.createdMs&&o.nowMs-c.createdMs<=86400000;
}
function evaluateExpression(score,rule,packets,o){
 const ret=(status,reason,detail={})=>({status,reason,assessmentEnabled:false,physicalHandVerified:false,acousticLoudnessMeasured:false,...detail});
 if(!score||!Array.isArray(score.attacks)||!score.attacks.length||!Array.isArray(score.rests)||!Number.isSafeInteger(score.totalTicks)||score.totalTicks<=0||!rule||!o||!Number.isFinite(o.bpm)||o.bpm<40||o.bpm>75||!Number.isFinite(o.startMs))throw Error("score_or_tempo");
 const c=capture(packets,o);if(c.status!=="captured")return c;
 const timing=o.timingCalibration;
 if(o.audioClockVerified!==true||!timing||timing.status!=="reference_candidate"||timing.approved!==true||timing.device!==o.device||timing.channel!==o.channel||timing.clockId!==o.clockId||timing.referenceKind!=="measured_same_clock"||!Number.isFinite(timing.offsetMs)||timing.offsetMs<0||timing.offsetMs>150||!Number.isFinite(timing.maxDeviationMs)||timing.maxDeviationMs<0||timing.maxDeviationMs>30||!Number.isSafeInteger(timing.sampleCount)||timing.sampleCount<12)return ret("not_verified","timing_calibration");
 const beat=60000/o.bpm,rel=t=>t-o.startMs-timing.offsetMs,ms=t=>t/480*beat,eps=1e-6;
 if(rel(o.captureStartMs)>-4*beat+eps||rel(o.captureEndMs)<ms(score.totalTicks)-eps)return ret("not_verified","capture_coverage");
 if(c.notes.some(n=>rel(n.onMs)<0)||c.pedals.some(p=>rel(p.tMs)<0))return ret("aborted","count_in_activity");
 if(!rule.pedal&&c.pedals.length)return ret("aborted","pedal_not_allowed");
 if(!rule.pedal&&o.pedalOffVerified!==true)return ret("not_verified","pedal_off_unverified");
 if(rule.pedal&&!validPedal(o.pedalCalibration,o))return ret("not_verified","pedal_calibration");
 const expected=score.attacks.flatMap((a,i)=>a.midi.map(note=>({i,note,at:a.at,duration:a.duration,part:a.part??"melody"})));
 const details=[],extra=[];
 for(const n of new Set([...expected.map(a=>a.note),...c.notes.map(a=>a.note)])){
  const a=expected.filter(x=>x.note===n),b=c.notes.filter(x=>x.note===n);
  // Ordinal matching only when counts agree; no falsely shifted attribution after a missed repeated pitch.
  if(a.length!==b.length){extra.push({note:n,expected:a.length,actual:b.length});continue}
  for(let i=0;i<a.length;i++){const x=a[i],y=b[i];details.push({...x,...y,on:rel(y.onMs),off:rel(y.offMs),ratio:(y.offMs-y.onMs)/ms(x.duration)})}
 }
 const pitchOK=!extra.length&&details.length===expected.length;
 if(!pitchOK)return ret("failed","pitch_or_count",{pitch:{ok:false,counts:extra},rhythm:{status:"repeat_pitch_first"},articulation:{status:"not_evaluated"},dynamics:{status:"not_evaluated"},pedal:{status:"not_evaluated"}});
 details.sort((a,b)=>a.i-b.i||a.note-b.note);
 const groups=score.attacks.map((a,i)=>details.filter(d=>d.i===i)),times=[...new Set(score.attacks.map(a=>a.at))].sort((a,b)=>a-b);
 const timingChecks=groups.map((g,i)=>{const a=score.attacks[i],j=times.indexOf(a.at),tol=Math.min(.2*beat,250,.4*ms(j?times[j]-times[j-1]:Infinity),.4*ms(j+1<times.length?times[j+1]-times[j]:Infinity));return g.every(d=>Math.abs(d.on-ms(a.at))<=tol+eps)});
 const orderOK=groups.every((g,i)=>i===0||score.attacks[i].at===score.attacks[i-1].at||Math.min(...g.map(x=>x.on))>Math.max(...groups[i-1].map(x=>x.on)));
 const syncOK=times.every(at=>{const g=details.filter(d=>d.at===at);return Math.max(...g.map(d=>d.on))-Math.min(...g.map(d=>d.on))<=150+eps});
 const minTimed=rule.minTimed??Math.ceil(.8*groups.length),timed=timingChecks.filter(Boolean).length;
 const rhythmOK=orderOK&&syncOK&&timed>=minTimed;
 const slurs=rule.slurs??[],staccato=rule.staccatoIndices??[],internal=slurs.flatMap(([a,b])=>Array.from({length:b-a},(_,j)=>a+j));
 if([...internal,...staccato,...(rule.accentIndices??[])].some(i=>!Number.isSafeInteger(i)||i<0||i>=groups.length)||internal.some(i=>i+1>=groups.length||staccato.includes(i)||staccato.includes(i+1)))throw Error("marking_conflict");
 const single=i=>{if(groups[i]?.length!==1)throw Error("monody_required");return groups[i][0]};
 const gaps=internal.map(i=>{const a=single(i),b=single(i+1),gap=b.on-a.off,tol=Math.min(.12*beat,150);return {i,gapMs:gap,ok:a.note!==b.note&&Math.abs(gap)<=tol+eps,excessOverlap:gap<-.25*beat-eps}});
 const short=staccato.map(i=>{const a=single(i),gap=i+1<groups.length?Math.min(...groups[i+1].map(d=>d.on))-a.off:ms(score.totalTicks)-a.off;return {i,ratio:a.ratio,gapMs:gap,ok:a.ratio>=.25-eps&&a.ratio<=.65+eps&&gap>eps}});
 const normal=details.filter(d=>!internal.includes(d.i)&&!staccato.includes(d.i)).map(d=>({i:d.i,note:d.note,ratio:d.ratio,ok:d.ratio>=.65-eps&&d.ratio<=1.2+eps}));
 const restOK=rule.pedal?.method==="single"?true:score.rests.every(r=>{const margin=Math.min(80,.1*beat,.2*ms(r.duration));return details.every(d=>Math.max(d.on,ms(r.at)+margin)>=Math.min(d.off,ms(r.at+r.duration)-margin))});
 const excessiveOverlap=!rule.allowPolyphony&&groups.every(g=>g.length===1)&&groups.some((g,i)=>i+1<groups.length&&g[0].off-groups[i+1][0].on>.25*beat+eps);
 const holdOK=normal.every(x=>x.ok)&&restOK&&!excessiveOverlap;
 const articulationOK=gaps.filter(x=>x.ok).length>=(rule.minLegato??gaps.length)&&!gaps.some(x=>x.excessOverlap)&&short.filter(x=>x.ok).length>=(rule.minStaccato??short.length);
 const threshold=(min,factor)=>Math.ceil(Math.max(min,factor*o.velocityCalibration.span)),dyn=[];
 const dynamicRequested=!!(rule.contrast||rule.trends?.length||rule.accentIndices?.length||rule.balance);
 let dynamicsStatus=dynamicRequested?"not_verified":"not_requested";
 if(dynamicRequested&&validVelocity(o.velocityCalibration,o)&&rhythmOK){
  const values=indices=>indices.map(i=>single(i).velocity),acc=rule.accentIndices??[];
  if(rule.contrast){const {a,b,direction,min,factor}=rule.contrast,A=values(a.filter(i=>!acc.includes(i))),B=values(b.filter(i=>!acc.includes(i))),difference=direction*(median(B)-median(A)),limit=threshold(min,factor);dyn.push({kind:"contrast",difference,limit,ok:difference>=limit})}
  for(const t of rule.trends??[]){const v=values(t.indices),d=v.slice(1).map((x,i)=>t.direction*(x-v[i])),net=t.direction*(v.at(-1)-v[0]),limit=threshold(6,.35),reverse=threshold(4,.2);dyn.push({kind:"trend",net,limit,good:d.filter(x=>x>0).length,ok:d.filter(x=>x>0).length>=2&&d.every(x=>x>=-reverse)&&net>=limit})}
  for(const i of acc){const bar=Math.floor(score.attacks[i].at/1920),others=score.attacks.map((a,j)=>[a,j]).filter(([a,j])=>Math.floor(a.at/1920)===bar&&j!==i&&!acc.includes(j)).map(x=>x[1]),difference=single(i).velocity-median(values(others)),limit=threshold(5,.25);dyn.push({kind:"accent",i,difference,limit,ok:difference>=limit})}
  if(rule.balance){const difference=median(details.filter(d=>d.part==="RH").map(d=>d.velocity))-median(details.filter(d=>d.part==="LH").map(d=>d.velocity)),limit=threshold(5,.25);dyn.push({kind:"balance",difference,limit,ok:difference>=limit})}
  dynamicsStatus=dyn.every(x=>x.ok)?"passed_candidate":"failed";
 }
 const pedalChecks=[];
 if(rule.pedal){
  const p=rule.pedal,events=c.pedals.map(e=>({...e,b:rel(e.tMs)/beat})),atOrder=order=>events.filter(e=>e.order<order).at(-1)?.down??false,near=(x,y,t=.2)=>Math.abs(x-y)<=t+eps,add=(name,ok)=>pedalChecks.push({name,ok:!!ok});
  add("exact_pedal_cycles",events.length===(p.method==="single"?2:groups.length*2));
  if(p.method==="single"){
   const n=single(0);add("single_pedal_on_before_release",events.length===2&&events[0].order>n.onOrder&&events[0].order<n.offOrder&&atOrder(n.offOrder));add("single_down_target",events.length===2&&near(events[0].b,p.down??.5));add("single_up_target",events.length===2&&near(events[1].b,p.up));add("single_physical_release",near(n.off/beat,1));
  }else if(p.method==="before"){
   for(let i=0;i<groups.length;i++){const g=groups[i],on=events[2*i],off=events[2*i+1],lastOn=Math.max(...g.map(n=>n.onOrder));add("before_"+i,!!on&&!!off&&near(on.b,p.down[i])&&near(off.b,p.up[i])&&on.order>lastOn&&g.every(n=>!atOrder(n.onOrder)));if(i)add("old_keys_released_"+i,Math.max(...groups[i-1].map(n=>n.offOrder))<Math.min(...g.map(n=>n.onOrder)))}
  }else if(p.method==="after"){
   const first=events[0],last=events.at(-1);add("initial_down",!!first&&near(first.b,.3)&&first.order>Math.max(...groups[0].map(n=>n.onOrder))&&first.order<Math.min(...groups[0].map(n=>n.offOrder)));add("final_up",!!last&&near(last.b,score.totalTicks/480-.25)&&last.b<score.totalTicks/480);
   for(let i=1;i<groups.length;i++){const g=groups[i],old=groups[i-1],up=events[2*i-1],down=events[2*i],lastOn=g.reduce((a,b)=>a.onOrder>b.onOrder?a:b),firstOn=Math.min(...g.map(n=>n.onOrder));const ok=!!up&&!!down&&g.every(n=>atOrder(n.onOrder))&&old.every(n=>n.offOrder<firstOn)&&up.order>lastOn.onOrder&&old.every(n=>n.offOrder<up.order)&&down.order>up.order&&g.every(n=>n.offOrder>down.order)&&(up.b-lastOn.on/beat)>=.02-eps&&(up.b-lastOn.on/beat)<=.25+eps&&(down.b-up.b)>=.05-eps&&(down.b-up.b)<=.30+eps;add("after_"+i,ok)}
  }else throw Error("pedal_method");
 }
 const pedalOK=pedalChecks.every(x=>x.ok),failures=[];
 if(!rhythmOK)failures.push("rhythm");if(!holdOK)failures.push("hold_or_rest");if(!articulationOK)failures.push("articulation");if(dynamicsStatus==="failed")failures.push("dynamics");if(!pedalOK)failures.push("pedal");
 return ret(failures.length?"failed":dynamicsStatus==="not_verified"?"partially_verified":"passed_candidate",failures[0]??(dynamicsStatus==="not_verified"?"dynamic_calibration_or_rhythm":"reference_criteria_met"),{failures,pitch:{ok:true},rhythm:{ok:rhythmOK,timed,minTimed,orderOK,syncOK},hold:{ok:holdOK,normal,restOK,excessiveOverlap},articulation:{ok:articulationOK,gaps,short},dynamics:{status:dynamicsStatus,checks:dyn},pedal:{ok:pedalOK,checks:pedalChecks},details});
}
function compileRules(profiles,tasks){
 const sm=new Map(profiles.scoreProfiles.map(s=>[s.id,s])),out=[];
 const push=(id,score,rule,bpm,extra={})=>out.push({id,score,rule,bpm,assessmentEnabled:false,...extra});
 const idx=(s,bar)=>s.attacks.map((a,i)=>[a,i]).filter(([a])=>Math.floor(a.at/1920)===bar).map(x=>x[1]);
 for(const m of profiles.markings){
  const t=tasks.find(t=>t.id===m.taskId),s=sm.get(m.ref);if(!["expressive_practice","expressive_control","articulation_practice","articulation_control"].includes(t.mode))continue;
  const p=t.payload,rule={slurs:m.slurs,staccatoIndices:m.staccatoIndices,accentIndices:m.accentIndices,minLegato:p.minLegato??p.minGood,minStaccato:p.minStaccato,minTimed:p.minTimed,trends:m.hairpins.map(h=>({indices:Array.from({length:h.end-h.start+1},(_,i)=>h.start+i),direction:h.direction}))};
  if(m.dynamics?.length>=2&&typeof m.dynamics[0]==="string"){rule.contrast={a:idx(s,0),b:idx(s,1),direction:m.dynamics[0]==="f"?-1:1,min:5,factor:.3}}
  push(m.taskId+"/"+m.ref,s,rule,p.bpm??p.bpmRange?.[0]??55,{tempoPending:!!p.bpmPending});
 }
 for(const t of tasks.filter(t=>["062.3-T01","062.4-T01","062.4-T02"].includes(t.id)))for(const [i,ref] of t.payload.scoreRefs.entries()){const s=sm.get(ref),dirs=t.payload.trendByRef?.[i]??[1,-1];push(t.id+"/"+ref,s,{trends:dirs.map((direction,b)=>({indices:idx(s,b),direction}))},t.payload.bpm??t.payload.bpmRange?.[0]??55)}
 for(const ref of ["066.3-N001","066.4-N001","066.4-N002"])push(ref,sm.get(ref),{},60);
 for(const p of profiles.partProfiles){const a=p.parts.RH,b=p.parts.LH,s={id:p.id,totalTicks:a.totalTicks,attacks:[...a.attacks.map(x=>({...x,part:"RH"})),...b.attacks.map(x=>({...x,part:"LH"}))].sort((a,b)=>a.at-b.at),rests:[]};push(p.id,s,{balance:true,allowPolyphony:true},50,{demoOrigin:p.id.startsWith("061B.3"),tempoPending:p.id.startsWith("061B.4")})}
 for(const p of profiles.pedalProfiles){const s=sm.get(p.ref),pedal={method:p.method,down:p.down,up:p.up};if(p.method==="single"&&!Number.isFinite(p.up)){pedal.down=.5;pedal.up=3.5;push(p.taskId+"/"+p.ref+"/no_pedal",s,{},50)}push(p.taskId+"/"+p.ref,s,{pedal,allowPolyphony:true,minTimed:s.attacks.length},50,{policyPending:true})}
 return out;
}
export {capture,median,calibrateVelocity,velocityCalibrationFromCapture,validVelocity,calibratePedal,validPedal,evaluateExpression,compileRules};
