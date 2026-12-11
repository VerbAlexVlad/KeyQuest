// World 1 reference, monophonic straight-quarter exercises, no Android integration.
// Only trusted adapter may certify calibration, preflight and event source.
const finite=Number.isFinite;
const median=a=>{const s=[...a].sort((a,b)=>a-b),i=Math.floor(s.length/2);return s.length%2?s[i]:(s[i-1]+s[i])/2};
function calibrate(samples,id){
 if(!id||typeof id.device!=="string"||!id.device||!Number.isInteger(id.channel)||id.channel<0||id.channel>15||typeof id.clockId!=="string"||!id.clockId||id.referenceKind!=="measured_same_clock"||!Array.isArray(samples)||samples.length<12||samples.some(s=>!finite(s.referenceMs)||!finite(s.receivedMs)))return {status:"unverified"};
 const offsets=samples.map(s=>s.receivedMs-s.referenceMs),offsetMs=median(offsets),maxDeviationMs=Math.max(...offsets.map(x=>Math.abs(x-offsetMs)));
 if(offsetMs<0||offsetMs>150||maxDeviationMs>30)return {status:"unstable",offsetMs,maxDeviationMs};
 return {...id,status:"reference_candidate",offsetMs,maxDeviationMs,sampleCount:samples.length,approved:false};
}
function evaluateTimed(events,expected,o){
 if(!o||!finite(o.bpm)||o.bpm<40||o.bpm>60||!finite(o.startMs)||typeof o.device!=="string"||!Number.isInteger(o.channel)||o.channel<0||o.channel>15||typeof o.clockId!=="string")throw Error("invalid attempt configuration");
 if(!Array.isArray(expected)||!expected.length||expected.some((x,i)=>!Number.isInteger(x.note)||x.note<0||x.note>127||!finite(x.beat)||x.beat<0||!finite(x.holdBeats)||x.holdBeats<=0||(i>0&&x.beat<expected[i-1].beat+expected[i-1].holdBeats)))throw Error("invalid monophonic score");
 const required=o.requiredHoldIndices??[];
 if(!Number.isInteger(o.minTimed)||o.minTimed<0||o.minTimed>expected.length||!Array.isArray(required)||new Set(required).size!==required.length||required.some(i=>!Number.isInteger(i)||i<0||i>=expected.length))throw Error("invalid threshold");
 const result=(status,reason,detail={})=>({status,reason,assessmentEnabled:false,...detail});
 if(o.connected!==true||o.pedalOff!==true||o.keysReleased!==true)return result("not_verified","preflight");
 const p=o.calibration;
 if(!p||p.status!=="reference_candidate"||p.approved!==true||p.device!==o.device||p.channel!==o.channel||p.clockId!==o.clockId||p.referenceKind!=="measured_same_clock"||!finite(p.offsetMs)||p.offsetMs<0||p.offsetMs>150||!finite(p.maxDeviationMs)||p.maxDeviationMs<0||p.maxDeviationMs>30||!Number.isInteger(p.sampleCount)||p.sampleCount<12)return result("not_verified","calibration_required");
 if(!Array.isArray(events))throw Error("invalid events");
 const beatMs=60000/o.bpm,played=[];let held=null,last=-Infinity,preHeld=null;
 for(const e of events){
   if(e.device!==o.device||e.source!=="external_midi")continue;
   if(e.type==="disconnect"||e.type==="reset")return result("aborted","device_lost");
   if(e.channel!==o.channel)continue;
   if(e.clockId!==o.clockId||!finite(e.tMs)||e.tMs<last)return result("invalid_input","timestamp");
   last=e.tMs;
   if(e.type==="cc"){
     if([120,123].includes(e.cc))return result("aborted","midi_reset");
     if(e.cc===64&&(!Number.isInteger(e.value)||e.value<0||e.value>127))return result("invalid_input","invalid_cc64");
     if(e.cc===64&&e.value>=64)return result("aborted","pedal_on");
     continue;
   }
   if(e.type!=="on"&&e.type!=="off")continue;
   if(!Number.isInteger(e.note)||e.note<0||e.note>127||e.type==="on"&&(!Number.isInteger(e.velocity)||e.velocity<0||e.velocity>127))return result("invalid_input","note_event");
   const t=e.tMs-p.offsetMs-o.startMs,on=e.type==="on"&&e.velocity!==0;
   if(t<0){
     if(on){if(preHeld!==null)return result("invalid_input","count_in_overlap");preHeld=e.note}
     else {if(preHeld!==e.note)return result("invalid_input","count_in_unmatched_release");preHeld=null}
     continue;
   }
   if(preHeld!==null)return result("aborted","held_at_start");
   if(on){
     if(held!==null)return result("failed","overlapping_or_repeated_without_release",{playedCount:played.length});
     held={note:e.note,onMs:t};played.push(held);
   }else{
     if(held===null||held.note!==e.note)return result("invalid_input","unmatched_release");
     held.offMs=t;held=null;
   }
 }
 if(preHeld!==null||held!==null)return result("incomplete","missing_release",{playedCount:played.length});
 if(played.length!==expected.length||!played.every((p,i)=>p.note===expected[i].note))return result("failed","pitch_or_count",{expectedNotes:expected.map(x=>x.note),playedNotes:played.map(x=>x.note)});
 const details=expected.map((x,i)=>{
   const p=played[i],near=[i>0?x.beat-expected[i-1].beat:Infinity,i+1<expected.length?expected[i+1].beat-x.beat:Infinity].filter(finite);
   const maxErrorMs=Math.min(.2*beatMs,250,...near.map(n=>.4*n*beatMs)),errorMs=p.onMs-x.beat*beatMs,holdMs=p.offMs-p.onMs,holdRatio=holdMs/(x.holdBeats*beatMs);
   return {index:i,note:x.note,errorMs,maxErrorMs,attackOK:Math.abs(errorMs)<=maxErrorMs+1e-8,holdMs,holdRatio,holdOK:holdRatio>=.65-1e-8&&holdRatio<=1.2+1e-8};
 });
 const timed=details.filter(x=>x.attackOK).length,requiredHoldsOK=required.every(i=>details[i].holdOK);
 const errors=details.map(x=>x.errorMs),directionalDrift=errors.every(x=>x>0)||errors.every(x=>x<0);
 return result(timed>=o.minTimed&&requiredHoldsOK?"passed_candidate":"failed",timed<o.minTimed?"attack_timing":!requiredHoldsOK?"hold_duration":"reference_criteria_met",{pitchCorrect:true,timed,total:expected.length,requiredHoldsOK,directionalDrift,details,bpm:o.bpm});
}
function runTests(){
 const id={device:"k",channel:0,clockId:"mono",referenceKind:"measured_same_clock"},samples=Array.from({length:12},(_,i)=>({referenceMs:i*100,receivedMs:i*100+20+(i%3-1)})),c=calibrate(samples,id),cal={...c,approved:true};
 const opts={bpm:60,startMs:1000,device:"k",channel:0,clockId:"mono",connected:true,pedalOff:true,keysReleased:true,calibration:cal,minTimed:3,requiredHoldIndices:[2]};
 const score=[{note:64,beat:0,holdBeats:1},{note:60,beat:1,holdBeats:1},{note:62,beat:2,holdBeats:2}];
 const ev=(type,n,t,extra={})=>({type,note:n,tMs:1020+t,velocity:80,source:"external_midi",device:"k",channel:0,clockId:"mono",...extra});
 const play=(s=score,offsets=[],ratios=[])=>s.flatMap((x,i)=>[ev("on",x.note,x.beat*1000+(offsets[i]??0)),ev("off",x.note,x.beat*1000+(offsets[i]??0)+x.holdBeats*1000*(ratios[i]??.9))]).sort((a,b)=>a.tMs-b.tMs);
 const run=(e=play(),o={},s=score)=>evaluateTimed(e,s,{...opts,...o});
 const cases=[
 ["calibration_12_samples",()=>c.status==="reference_candidate"&&c.offsetMs===20&&!c.approved],
 ["no_human_tap_calibration",()=>calibrate(samples,{...id,referenceKind:"human_tap"}).status==="unverified"],
 ["too_few_samples",()=>calibrate(samples.slice(0,11),id).status==="unverified"],
 ["unstable",()=>calibrate(samples.map((s,i)=>i===0?{...s,receivedMs:s.receivedMs+80}:s),id).status==="unstable"],
 ["negative_offset",()=>calibrate(samples.map(s=>({...s,receivedMs:s.referenceMs-10})),id).status==="unstable"],
 ["unapproved_calibration",()=>run(play(),{calibration:c}).status==="not_verified"],
 ["wrong_device_calibration",()=>run(play(),{calibration:{...cal,device:"other"}}).status==="not_verified"],
 ["wrong_clock_calibration",()=>run(play(),{calibration:{...cal,clockId:"other"}}).status==="not_verified"],
 ["no_midi",()=>run([],{connected:false}).status==="not_verified"],
 ["pedal_preflight",()=>run(play(),{pedalOff:false}).status==="not_verified"],
 ["keys_held_preflight",()=>run(play(),{keysReleased:false}).status==="not_verified"],
 ["perfect",()=>run().status==="passed_candidate"&&run().timed===3],
 ["corrected_latency",()=>run().details[0].errorMs===0],
 ["no_automatic_award",()=>run().assessmentEnabled===false],
 ["late_within",()=>run(play(score,[0,100,150],[.7,.7,.9])).status==="passed_candidate"],
 ["late_outside",()=>run(play(score,[0,250,0],[.6,.6,.9])).reason==="attack_timing"],
 ["early_inside",()=>run(play(score,[0,-100,0],[.6,.6,.9])).status==="passed_candidate"],
 ["one_timing_miss_allowed",()=>run(play(score,[0,250,0],[.6,.6,.9]),{minTimed:2}).status==="passed_candidate"],
 ["half_too_short",()=>run(play(score,[],[.9,.9,.64])).reason==="hold_duration"],
 ["half_at_lower_limit",()=>run(play(score,[],[.9,.9,.65])).status==="passed_candidate"],
 ["half_at_upper_limit",()=>run(play(score,[],[.9,.9,1.2])).status==="passed_candidate"],
 ["half_too_long",()=>run(play(score,[],[.9,.9,1.21])).reason==="hold_duration"],
 ["hold_not_required_for_pulse",()=>run(play(score,[],[.1,.1,.1]),{requiredHoldIndices:[]}).status==="passed_candidate"],
 ["wrong_pitch",()=>run(play().map(e=>e.note===62?{...e,note:63}:e)).reason==="pitch_or_count"],
 ["extra_note",()=>run([...play(),ev("on",60,4500),ev("off",60,4600)]).reason==="pitch_or_count"],
 ["missing_note",()=>run(play().filter(e=>e.note!==62)).reason==="pitch_or_count"],
 ["zero_velocity_off",()=>run(play().map(e=>e.type==="off"?{...e,type:"on",velocity:0}:e)).status==="passed_candidate"],
 ["missing_release",()=>run(play().slice(0,-1)).status==="incomplete"],
 ["unmatched_release",()=>run([ev("off",64,0)]).status==="invalid_input"],
 ["repeat_without_release",()=>run([ev("on",64,0),ev("on",64,100)]).reason==="overlapping_or_repeated_without_release"],
 ["overlap",()=>run([ev("on",64,0),ev("on",60,100)]).status==="failed"],
 ["count_in_not_credit",()=>run([ev("on",60,-500),ev("off",60,-300),...play()]).status==="passed_candidate"],
 ["held_across_start",()=>run([ev("on",60,-500),...play()]).reason==="held_at_start"],
 ["early_first_held_across_start",()=>run(play(score,[-100,0,0],[.5,.9,.9])).status==="aborted"],
 ["foreign_device_ignored",()=>run([ev("on",99,0,{device:"other"}),...play()]).status==="passed_candidate"],
 ["foreign_channel_ignored",()=>run([ev("on",99,0,{channel:1}),...play()]).status==="passed_candidate"],
 ["internal_audio_ignored",()=>run([ev("on",99,0,{source:"internal_audio"}),...play()]).status==="passed_candidate"],
 ["simulator_ignored",()=>run([ev("on",99,0,{source:"simulator"}),...play()]).status==="passed_candidate"],
 ["disconnect",()=>run([ev("disconnect",0,0)]).status==="aborted"],
 ["reset",()=>run([ev("cc",0,0,{cc:123,value:0})]).status==="aborted"],
 ["pedal_during",()=>run([ev("cc",0,0,{cc:64,value:127})]).reason==="pedal_on"],
 ["nonmonotonic",()=>run([ev("on",64,100),ev("off",64,90)]).reason==="timestamp"],
 ["wrong_clock",()=>run([ev("on",64,0,{clockId:"wrong"})]).reason==="timestamp"],
 ["whole_note_single_attack",()=>{const s=[{note:60,beat:0,holdBeats:4}];return run(play(s),{minTimed:1,requiredHoldIndices:[0]},s).status==="passed_candidate"}],
 ["two_real_repeat_attacks",()=>{const s=[{note:60,beat:0,holdBeats:1},{note:60,beat:1,holdBeats:1}];return run(play(s),{minTimed:2,requiredHoldIndices:[]},s).status==="passed_candidate"}],
 ["no_time_rebase",()=>run(play(score,[0,250,250],[.6,.6,.8])).timed===1],
 ["40_bpm_cap_250",()=>{const s=[{note:60,beat:0,holdBeats:1}];return run([ev("on",60,250),ev("off",60,1500)],{bpm:40,minTimed:1,requiredHoldIndices:[]},s).details[0].maxErrorMs===250}]
 ];
 return cases.map(([name,fn])=>{if(!fn())throw Error(name);return {name,passed:true}});
}
export {calibrate,evaluateTimed,runTests};
