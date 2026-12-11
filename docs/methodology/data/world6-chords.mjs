// World 6 research reference only. Trusted capture and policy approval required.
function readPhysical(packets,o){
 const int=Number.isSafeInteger,finite=Number.isFinite,ret=(status,reason,detail={})=>({status,reason,assessmentEnabled:false,...detail});
 if(!o||!Array.isArray(packets)||!finite(o.captureStartMs)||!finite(o.captureEndMs)||o.captureStartMs>=o.captureEndMs||!int(o.channel)||o.channel<0||o.channel>15||["device","clockId","attemptId","generation"].some(k=>typeof o[k]!=="string"||!o[k]))throw Error("configuration");
 if(o.cancelled)return ret("aborted","cancelled");
 if(["connected","pedalOff","keysReleased","captureContinuous","hardwareRhythmOff","loopbackExcluded"].some(k=>o[k]!==true))return ret("not_verified","preflight_or_capture");
 if(packets.length>20000)return ret("invalid_input","event_limit");
 const held=new Map(),notes=[];let last=-Infinity;
 for(const p of packets){
  if(p.attemptId!==o.attemptId||p.generation!==o.generation||p.ingress!=="physical_usb")continue;
  const e=p.event;if(!e||e.device!==o.device)continue;
  if(["disconnect","reset"].includes(e.type))return ret("aborted","device_lost");
  if(e.channel!==o.channel)continue;
  if(e.clockId!==o.clockId||!finite(e.tMs)||e.tMs<last||e.tMs<o.captureStartMs||e.tMs>o.captureEndMs)return ret("invalid_input","timestamp");
  last=e.tMs;
  if(e.type==="cc"){if(!int(e.cc)||e.cc<0||e.cc>127||!int(e.value)||e.value<0||e.value>127)return ret("invalid_input","cc");if([120,121,123,124,125,126,127].includes(e.cc))return ret("aborted","midi_reset");if(e.cc===64&&e.value>=64)return ret("aborted","pedal_on");continue}
  if(!["on","off"].includes(e.type))continue;
  if(!int(e.note)||e.note<0||e.note>127||e.type==="on"&&(!int(e.velocity)||e.velocity<0||e.velocity>127))return ret("invalid_input","note_event");
  const n=e.note,on=e.type==="on"&&e.velocity!==0;
  if(on){if(held.has(n))return ret("invalid_input","repeat_without_release");const a={note:n,onMs:e.tMs};held.set(n,a);notes.push(a)}
  else{if(!held.has(n))return ret("invalid_input","unmatched_release");held.get(n).offMs=e.tMs;held.delete(n)}
 }
 if(held.size)return ret("incomplete","missing_release",{notes:[...held.keys()]});
 return ret("captured","complete",{played:notes});
}
function checkVoicing(notes,rule){
 const int=Number.isSafeInteger,valid=a=>Array.isArray(a)&&a.length>0&&a.every(n=>int(n)&&n>=0&&n<=127)&&new Set(a).size===a.length,sort=a=>[...a].sort((a,b)=>a-b),same=(a,b)=>sort(a).join()===sort(b).join(),classes=a=>[...new Set(a.map(n=>n%12))];
 if(!rule||!["exact","classes"].includes(rule.kind))throw Error("voicing_rule");
 if(rule.kind==="exact"&&(!Array.isArray(rule.alternatives)||!rule.alternatives.length||!rule.alternatives.every(valid)))throw Error("alternatives");
 if(rule.kind==="classes"&&(!valid(rule.pitchClasses)||rule.pitchClasses.some(n=>n>11)||!int(rule.minKeys)||!int(rule.maxKeys)||rule.minKeys<rule.pitchClasses.length||rule.maxKeys<rule.minKeys||rule.maxKeys>8||!Array.isArray(rule.range)||rule.range.length!==2||!rule.range.every(n=>int(n)&&n>=0&&n<=127)||rule.range[0]>rule.range[1]||typeof rule.allowDoubling!=="boolean"))throw Error("class_rule");
 if(rule.bass!==undefined&&(!int(rule.bass)||rule.bass<0||rule.bass>127)||rule.bassClass!==undefined&&(!int(rule.bassClass)||rule.bassClass<0||rule.bassClass>11))throw Error("bass_rule");
 if(!valid(notes))return {ok:false,reason:"missing_or_repeated_pitch"};
 const n=sort(notes),bass=n[0];
 if(rule.bass!==undefined&&bass!==rule.bass||rule.bassClass!==undefined&&bass%12!==rule.bassClass)return {ok:false,reason:"wrong_bass",bass};
 if(rule.kind==="exact")return {ok:rule.alternatives.some(a=>same(a,n)),reason:rule.alternatives.some(a=>same(a,n))?"correct":"wrong_exact_set",bass};
 const ok=same(classes(n),rule.pitchClasses)&&n.length>=rule.minKeys&&n.length<=rule.maxKeys&&(rule.allowDoubling||n.length===classes(n).length)&&n.every(x=>x>=rule.range[0]&&x<=rule.range[1]);
 return {ok,reason:ok?"correct":"wrong_classes_count_or_range",bass};
}
function evaluateFree(rule,packets,o){
 const captured=readPhysical(packets,o),ret=(status,reason,detail={})=>({status,reason,assessmentEnabled:false,physicalHandVerified:false,...detail});
 if(captured.status!=="captured")return captured;
 const p=captured.played;if(!p.length)return ret("failed","no_notes");
 if(rule?.kind==="sequence"){
  if(!Array.isArray(rule.notes)||!rule.notes.length||rule.notes.some(n=>!Number.isSafeInteger(n)||n<0||n>127))throw Error("sequence_rule");
  const correct=p.length===rule.notes.length&&p.every((a,i)=>a.note===rule.notes[i]),overlap=p.some((a,i)=>i>0&&a.onMs<p[i-1].offMs);
  return ret(correct&&!overlap?"passed_candidate":"failed",!correct?"wrong_sequence":overlap?"not_sequential":"reference_criteria_met",{played:p});
 }
 if(!Number.isFinite(rule.syncMs)||rule.syncMs<0||rule.syncMs>250||!Number.isFinite(rule.minOverlapMs)||rule.minOverlapMs<=0||rule.minOverlapMs>1000)throw Error("free_thresholds");
 const v=checkVoicing(p.map(x=>x.note),rule),spread=Math.max(...p.map(a=>a.onMs))-Math.min(...p.map(a=>a.onMs)),overlap=Math.min(...p.map(a=>a.offMs))-Math.max(...p.map(a=>a.onMs)),ok=v.ok&&spread<=rule.syncMs&&overlap>=rule.minOverlapMs;
 return ret(ok?"passed_candidate":"failed",!v.ok?v.reason:spread>rule.syncMs?"synchrony":overlap<rule.minOverlapMs?"no_common_hold":"reference_criteria_met",{voicing:v,spreadMs:spread,overlapMs:overlap,played:p});
}
function compileFreeTasks(tasks){
 const out=[];
 for(const t of tasks.filter(t=>t.mode.startsWith("chord")||t.mode.startsWith("sequence"))){
  const p=t.payload,sequence=t.mode.startsWith("sequence"),cards=sequence?p.sequences?.map(notes=>({kind:"sequence",notes})):p.alternatives?.map((alternatives,i)=>({kind:"exact",alternatives,bass:p.bass?.[i]}))??p.sets?.map((notes,i)=>({kind:"exact",alternatives:[notes],bass:p.bass?.[i]}));
  if(!cards?.length)continue;
  const unresolved=!!(p.acceptancePending||p.holdCommonOptional||p.bassPolicy);
  out.push({taskId:t.id,mode:t.mode,attemptPolicy:"one_card_one_closed_capture",cards:cards.map(c=>sequence?c:{...c,syncMs:p.syncMs??180,minOverlapMs:50}),optional:!!p.noMastery||t.mode.includes("optional"),policyPending:unresolved||(!sequence&&p.syncMs===undefined),scope:unresolved?"exact_released_rehearsal_only":"reference_candidate",assessmentEnabled:false});
 }
 return out;
}
function makeTimedPlan(id,voices,totalTicks,ratios={},required=[],options={}){
 const int=Number.isSafeInteger,expected=[],owners={};
 if(typeof id!=="string"||!int(totalTicks)||totalTicks<=0||totalTicks%1920||!voices||!Object.keys(voices).length)throw Error("timeline");
 for(const [part,groups] of Object.entries(voices)){
  if(!Array.isArray(groups)||!groups.length)throw Error("voice_empty");
  let end=0;
  for(const [i,a] of groups.entries()){
   if(!int(a.at)||a.at!==end||!int(a.duration)||a.duration<=0||!Array.isArray(a.midi)||!a.midi.length||new Set(a.midi).size!==a.midi.length||a.midi.some(n=>!int(n)||n<0||n>127))throw Error("voice_segments");
   end=a.at+a.duration;
   for(const note of a.midi){if(owners[note]&&owners[note]!==part)throw Error("ambiguous_student_pitch");owners[note]=part;expected.push({id:`${part}.${i}.${note}`,group:`${part}.${i}`,part,at:a.at,duration:a.duration,note})}
  }
  if(end!==totalTicks)throw Error("voice_length");
 }
 const studentParts=Object.keys(voices),r=Object.fromEntries(studentParts.map(p=>[p,ratios[p]??1]));
 if(Object.values(r).some(x=>!Number.isFinite(x)||x<=0||x>1))throw Error("ratio");
 expected.sort((a,b)=>a.at-b.at||a.note-b.note);
 if(required.some(id=>!expected.some(a=>a.id===id)))throw Error("required");
 const sync=[...new Set(expected.map(a=>a.at))].map(at=>({at,ids:expected.filter(a=>a.at===at).map(a=>a.id)})).filter(a=>a.ids.length>1);
 return {profileId:id,ppq:480,meter:[4,4],totalTicks,studentParts,backgroundParts:[],expected,rests:[],sync,owners,ratios:r,required,knownMaterial:false,releaseAll:!!options.releaseAll,continuousVoice:options.continuousVoice??null,background:options.background??[],policyPending:!!options.policyPending,assessmentEnabled:false};
}
function evaluateTimed(plan,packets,o,evaluatePoly){
 const r=evaluatePoly(plan,packets,o);
 if(!["passed_candidate","failed"].includes(r.status)||!Array.isArray(r.details))return r;
 const failures=[...r.failures],groups=[...new Set(plan.expected.map(a=>a.at))].map(at=>r.details.filter(a=>a.at===at)),extraChecks=[];
 for(const g of groups){
  if(g.length>1&&!g.some(a=>a.missing)){
   const overlapMs=Math.min(...g.map(a=>a.offMs))-Math.max(...g.map(a=>a.onMs)),ok=overlapMs>=50;
   extraChecks.push({type:"common_overlap",at:g[0].at,overlapMs,ok});if(!ok&&!failures.includes("no_common_hold"))failures.push("no_common_hold");
  }
 }
 if(plan.releaseAll)for(let i=1;i<groups.length;i++){
  const prev=groups[i-1],next=groups[i];if([...prev,...next].some(a=>a.missing))continue;
  const gapMs=Math.min(...next.map(a=>a.onMs))-Math.max(...prev.map(a=>a.offMs)),ok=gapMs>=-1e-7;
  extraChecks.push({type:"release_all_before_next",at:next[0].at,gapMs,ok});if(!ok&&!failures.includes("release_all"))failures.push("release_all");
 }
 if(plan.continuousVoice){
  const a=r.details.filter(x=>x.part===plan.continuousVoice);
  // One uninterrupted attack must reach the end of the score within 80 ms.
  const due=plan.totalTicks/480*60000/o.bpm,ok=a.length===1&&!a[0].missing&&a[0].offMs>=due-80-1e-7;
  extraChecks.push({type:"continuous_voice_to_end",dueMs:due,actualOffMs:a[0]?.offMs,ok});if(!ok&&!failures.includes("continuous_voice"))failures.push("continuous_voice");
 }
 return {...r,status:failures.length?"failed":"passed_candidate",reason:failures[0]??"reference_criteria_met",failures,extraChecks,policyPending:plan.policyPending,assessmentEnabled:false};
}
function compileEnsemble(profile,voicings){
 if(!profile||!Array.isArray(profile.background)||!Number.isSafeInteger(profile.totalTicks))throw Error("ensemble");
 let end=0;
 for(const a of profile.background){if(a.at!==end||!Number.isSafeInteger(a.duration)||a.duration<=0||!Array.isArray(a.midi)||!a.midi.length||new Set(a.midi).size!==a.midi.length||a.midi.some(n=>!Number.isSafeInteger(n)||n<0||n>127))throw Error("background");end+=a.duration}
 if(end!==profile.totalTicks)throw Error("background_length");
 const chords={C:[0,4,7],F:[0,5,9],G:[2,7,11]},kind="classes";
 let student=profile.student,policyPending=false;
 if(profile.studentVoicingsPending){
  if(!Array.isArray(voicings)||!Array.isArray(profile.studentSymbols)||voicings.length!==profile.studentSymbols.length)throw Error("voicing_policy_pending");
  for(const [i,set] of voicings.entries())if(!checkVoicing(set,{kind,pitchClasses:chords[profile.studentSymbols[i]],minKeys:3,maxKeys:3,range:[48,84],allowDoubling:false}).ok)throw Error("candidate_voicing");
  student=voicings.map((midi,i)=>({at:i*1920,duration:1920,midi}));policyPending=true;
 }else if(voicings!==undefined){
  if(!Array.isArray(voicings)||voicings.length!==student.length)throw Error("voicing_count");
  for(const [i,set] of voicings.entries())if(!checkVoicing(set,{kind,pitchClasses:[...new Set(student[i].midi.map(n=>n%12))],minKeys:3,maxKeys:3,range:[48,84],allowDoubling:false}).ok)throw Error("candidate_voicing");
  student=student.map((a,i)=>({...a,midi:voicings[i]}));policyPending=true;
 }
 // Background deliberately excluded from expected student pitches, even at unison.
 return makeTimedPlan(profile.id,{student},profile.totalTicks,{student:.8},[],{background:profile.background,policyPending});
}
export {readPhysical,checkVoicing,evaluateFree,compileFreeTasks,makeTimedPlan,evaluateTimed,compileEnsemble};
