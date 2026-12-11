import {readFileSync} from "node:fs";
import * as api from "./world7-expression.mjs";
function runTests(profiles,tasks,api){
 const {capture,velocityCalibrationFromCapture,calibrateVelocity,calibratePedal,evaluateExpression,compileRules}=api,results=[],profileChecks=[];
 const test=(arr,name,fn)=>{try{arr.push({name,pass:!!fn()})}catch(e){arr.push({name,pass:false,error:String(e)})}};
 const id={device:"k",channel:0,clockId:"mono"},base={...id,attemptId:"a",generation:"g",captureStartMs:3000,captureEndMs:60000,startMs:10000,bpm:50,connected:true,keysReleased:true,pedalInitiallyOff:true,captureContinuous:true,hardwareRhythmOff:true,loopbackExcluded:true,pedalOffVerified:true,audioClockVerified:true,physicalPedalConfirmed:true,jack:"SUS",touch:"1",tone:"piano",nowMs:100000,velocityCalibrationConfirmed:true,timingCalibration:{...id,status:"reference_candidate",approved:true,referenceKind:"measured_same_clock",offsetMs:20,maxDeviationMs:1,sampleCount:12}};
 const packet=(type,n,t,extra={},outer={})=>({attemptId:"a",generation:"g",ingress:"physical_usb",event:{...id,type,note:n,velocity:60,tMs:10020+t,...extra},...outer});
 const cc=(down,t)=>packet("cc",0,t,{cc:64,value:down?127:0});
 const sort=a=>a.sort((x,y)=>x.event.tMs-y.event.tMs||((x.event.type==="off")?0:1)-((y.event.type==="off")?0:1));
 const cal=calibrateVelocity([{soft:[30,31,32,33],firm:[70,71,72,73]},{soft:[31,32,33,34],firm:[71,72,73,74]}],base);
 const ped=calibratePedal([cc(true,0),cc(false,100),cc(true,200),cc(false,300),cc(true,400),cc(false,500),packet("on",60,600),cc(true,700),packet("off",60,800),cc(false,900)],base);
 const rules=compileRules(profiles,tasks),find=id=>rules.find(p=>p.id.includes(id));
 const play=(p,mutate=()=>({}),withPedal=true)=>{
  const beat=60000/p.bpm,r=p.rule,s=p.score,v=s.attacks.map((a,i)=>a.part==="LH"?40:60);
  if(r.contrast){for(const i of r.contrast.a)v[i]=r.contrast.direction===1?35:75;for(const i of r.contrast.b)v[i]=r.contrast.direction===1?75:35}
  for(const tr of r.trends??[])for(const [j,i] of tr.indices.entries())v[i]=tr.direction===1?35+12*j:71-12*j;
  for(const i of r.accentIndices??[])v[i]=95;
  const internal=(r.slurs??[]).flatMap(([a,b])=>Array.from({length:b-a},(_,i)=>a+i));
  const events=s.attacks.flatMap((a,i)=>a.midi.flatMap(n=>{const m=mutate(a,i,n);if(m.skip)return [];const t=a.at/480*beat+(m.shift??0),ratio=m.ratio??((r.staccatoIndices??[]).includes(i)?.4:internal.includes(i)?.98:.95);return [packet("on",n,t,{velocity:m.velocity??v[i]}),packet("off",n,t+a.duration/480*beat*ratio)]}));
  if(withPedal&&r.pedal){const q=r.pedal;if(q.method==="single")events.push(cc(true,q.down*beat),cc(false,q.up*beat));else if(q.method==="before")q.down.forEach((d,i)=>events.push(cc(true,d*beat),cc(false,q.up[i]*beat)));else {events.push(cc(true,.3*beat));s.attacks.slice(1).forEach(a=>events.push(cc(false,(a.at/480+.1)*beat),cc(true,(a.at/480+.25)*beat)));events.push(cc(false,(s.totalTicks/480-.25)*beat))}}
  return sort(events);
 };
 const run=(p,packets=play(p),o={})=>evaluateExpression(p.score,p.rule,packets,{...base,bpm:p.bpm,velocityCalibration:cal,pedalCalibration:ped,...o});
 for(const p of rules)test(profileChecks,p.id,()=>run(p).status==="passed_candidate");
 const mixed=find("064.4-N001"),guard=find("070.3-N001"),trend=find("062.3"),before=find("068A.4-N001"),after=find("068B.4-N001"),single=find("067.4-N002"),phrase=find("066.4-N001"),balance=find("061B.4-balance");
 const has=(r,k)=>r.failures?.includes(k);
 const tests=[
 ["velocity_calibration_valid",()=>cal.span===40&&cal.status==="reference_candidate"],
 ["velocity_constant_rejected",()=>calibrateVelocity(Array(2).fill({soft:[40,40,40,40],firm:[40,40,40,40]}),base).status==="not_verified"],
 ["velocity_reversed_series_rejected",()=>calibrateVelocity([{soft:[30,31,32,33],firm:[70,71,72,73]},{soft:[70,71,72,73],firm:[30,31,32,33]}],base).status==="not_verified"],
 ["velocity_overlapping_groups_rejected",()=>calibrateVelocity(Array(2).fill({soft:[30,31,32,70],firm:[60,71,72,73]}),base).status==="not_verified"],
 ["velocity_calibration_from_capture",()=>velocityCalibrationFromCapture(sort([30,31,32,33,70,71,72,73,31,32,33,34,71,72,73,74].flatMap((velocity,i)=>[packet("on",60,i*200,{velocity}),packet("off",60,i*200+100)])),base).span===40],
 ["pedal_calibration_valid",()=>ped.independentNoteOff===true],
 ["pedal_delayed_noteoff_rejected",()=>calibratePedal([cc(true,0),cc(false,100),cc(true,200),cc(false,300),cc(true,400),cc(false,500),packet("on",60,600),cc(true,700),cc(false,800),packet("off",60,900)],base).status==="not_verified"],
 ["pedal_missing_pairs_rejected",()=>calibratePedal([cc(true,0),cc(false,100)],base).status==="not_verified"],
 ["pedal_unconfirmed_rejected",()=>calibratePedal([], {...base,physicalPedalConfirmed:false}).status==="not_verified"],
 ["no_velocity_not_full_pass",()=>run(guard,play(guard),{velocityCalibration:null}).status==="partially_verified"],
 ["changed_touch_invalidates",()=>run(guard,play(guard),{touch:"2"}).dynamics.status==="not_verified"],
 ["changed_tone_invalidates",()=>run(guard,play(guard),{tone:"other"}).dynamics.status==="not_verified"],
 ["expired_calibration",()=>run(guard,play(guard),{nowMs:90000000}).dynamics.status==="not_verified"],
 ["flat_dynamics_fails",()=>has(run(guard,play(guard,()=>({velocity:60}))),"dynamics")],
 ["trend_reverse_fails",()=>has(run(trend,play(trend,(a,i)=>({velocity:i<4?80-i*10:30+(i-4)*10}))),"dynamics")],
 ["trend_step_fails",()=>has(run(trend,play(trend,(a,i)=>({velocity:[30,30,70,70,70,70,30,30][i]}))),"dynamics")],
 ["balance_equal_fails",()=>has(run(balance,play(balance,()=>({velocity:60}))),"dynamics")],
 ["short_staccato_not_normal_hold_failure",()=>run(mixed).hold.ok&&run(mixed).articulation.ok],
 ["staccato_too_long",()=>has(run(mixed,play(mixed,(a,i)=>({ratio:i>=4?.9:.98}))),"articulation")],
 ["legato_large_gap",()=>has(run(mixed,play(mixed,(a,i)=>({ratio:i<3?.45:undefined}))),"articulation")],
 ["legato_one_bad_allowed",()=>run(mixed,play(mixed,(a,i)=>({ratio:i===0?.45:undefined}))).status==="passed_candidate"],
 ["legato_excess_overlap_fails",()=>has(run(mixed,play(mixed,(a,i)=>({ratio:i===0?1.4:undefined}))),"articulation")],
 ["staccato_one_bad_allowed",()=>run(mixed,play(mixed,(a,i)=>({ratio:i===4?.9:undefined}))).status==="passed_candidate"],
 ["missing_note_prevents_dynamics",()=>run(guard,play(guard,(a,i)=>({skip:i===2}))).dynamics.status==="not_evaluated"],
 ["rhythm_not_compensated",()=>has(run(guard,play(guard,(a,i)=>({shift:i<3?400:0,ratio:.4}))),"rhythm")],
 ["phrase_rest_violation",()=>!run(phrase,play(phrase,(a,i)=>({ratio:i===4?1.8:undefined}))).hold.restOK],
 ["final_hold_short",()=>has(run(guard,play(guard,(a,i)=>({ratio:i===12?.2:undefined}))),"hold_or_rest")],
 ["pedal_on_during_articulation_aborts",()=>run(mixed,sort([...play(mixed),cc(true,200),cc(false,400)])).reason==="pedal_not_allowed"],
 ["pedal_state_not_assumed",()=>run(mixed,play(mixed),{pedalOffVerified:false}).status==="not_verified"],
 ["simple_pedal_pass",()=>run(before).status==="passed_candidate"],
 ["late_pedal_pass",()=>run(after).status==="passed_candidate"],
 ["simple_does_not_pass_late",()=>has(run(after,play({...after,rule:{...after.rule,pedal:{method:"before",down:[.25,2.25,4.25,6.25],up:[1.75,3.75,5.75,7.75]}}})),"pedal")],
 ["late_does_not_pass_simple",()=>has(run(before,play({...before,rule:{...before.rule,pedal:{method:"after"}}})),"pedal")],
 ["pedal_missing_events",()=>has(run(before,play(before,()=>({}),false)),"pedal")],
 ["pedal_unverified",()=>run(before,play(before),{pedalCalibration:null}).status==="not_verified"],
 ["pedal_final_on_incomplete",()=>run(before,play(before).filter((p,i,a)=>i!==a.findLastIndex(x=>x.event.type==="cc"))).reason==="pedal_not_released"],
 ["holding_key_instead_of_pedal_fails",()=>has(run(single,play(single,()=>({ratio:2}))),"pedal")],
 ["pedal_new_chord_not_held",()=>has(run(after,play(after,(a,i)=>({ratio:i===1?.1:undefined}))),"pedal")],
 ["single_service_grid_no_acoustic_silence",()=>run(single).hold.restOK],
 ["old_attempt_ignored",()=>run(mixed,sort([...play(mixed),packet("on",90,100,{}, {attemptId:"old"})])).status==="passed_candidate"],
 ["internal_sound_not_credit",()=>run(mixed,play(mixed).map(p=>({...p,ingress:"internal_audio"}))).reason==="pitch_or_count"],
 ["unverified_loopback",()=>run(mixed,play(mixed),{loopbackExcluded:false}).status==="not_verified"],
 ["missing_timing_calibration",()=>run(mixed,play(mixed),{timingCalibration:null}).status==="not_verified"],
 ["zero_velocity_off",()=>run(mixed,play(mixed).map(p=>p.event.type==="off"?{...p,event:{...p.event,type:"on",velocity:0}}:p)).status==="passed_candidate"],
 ["no_automatic_award",()=>run(guard).assessmentEnabled===false&&run(guard).acousticLoudnessMeasured===false]
 ];
 for(const [name,fn] of tests)test(results,name,fn);
 return {results,profileChecks,rules};
}
const read=name=>JSON.parse(readFileSync(new URL(name,import.meta.url),"utf8"));
const report=runTests(read("./WORLD7_EXPRESSION_PROFILES.json"),read("./LESSON_061_070_TASK_MAP.json").tasks,api);console.log(JSON.stringify(report,null,2));if([...report.results,...report.profileChecks].some(x=>!x.pass))process.exitCode=1;
