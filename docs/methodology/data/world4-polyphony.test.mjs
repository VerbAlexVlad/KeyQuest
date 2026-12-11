import {readFileSync} from "node:fs";
import {makePlan,evaluate} from "./world4-polyphony.mjs";
function runTests(profiles,makePlan,evaluate){
 const id={device:"k",channel:0,clockId:"mono",referenceKind:"measured_same_clock"},base={...id,attemptId:"a",generation:"g",bpm:60,startMs:10000,captureStartMs:5020,captureEndMs:100000,connected:true,pedalOff:true,keysReleased:true,captureContinuous:true,hardwareRhythmOff:true,loopbackExcluded:true,audioClockVerified:true,calibration:{...id,status:"reference_candidate",approved:true,offsetMs:20,maxDeviationMs:1,sampleCount:12}};
 const packet=(type,n,t,extra={},outer={})=>({attemptId:"a",generation:"g",ingress:"physical_usb",event:{...id,type,note:n,tMs:10020+t,velocity:80,...extra},...outer});
 const sort=p=>p.sort((a,b)=>a.event.tMs-b.event.tMs||((a.event.type==="off"||a.event.velocity===0)?0:1)-((b.event.type==="off"||b.event.velocity===0)?0:1));
 const plan=(id,phase)=>makePlan(profiles.find(p=>p.id===id),phase),play=(p,mutate=()=>({}))=>sort(p.expected.flatMap((a,i)=>{const m=mutate(a,i);if(m.skip)return [];const t=a.at/480*1000+(m.shift??0),d=a.duration/480*1000*(m.ratio??.95),n=m.note??a.note;return [packet("on",n,t),packet("off",n,t+d)]}));
 const run=(p,events=play(p),o={})=>evaluate(p,events,{...base,...o}),has=(r,k)=>r.failures?.includes(k),throws=fn=>{try{fn();return false}catch{return true}},copy=x=>JSON.parse(JSON.stringify(x));
 const a=plan("035.03-T01"),b=plan("037.01-T01"),r=plan("036.02-T01"),f=plan("038.04-T03"),bg=plan("039.03-T01"),fin=plan("040.01-T01","performance"),finB=plan("040.01-variant-B","performance"),pair=plan("034.04-T01"),change=plan("039.04-T02");
 const cases=[
 ["held_bass_four_notes",()=>run(a).status==="passed_candidate"&&run(a).parts.LH.expectedKeys===1],
 ["bass_early_release",()=>has(run(a,play(a,x=>({ratio:x.part==="LH"?.3:.95}))),"hold_duration")],
 ["bass_overhold",()=>has(run(a,play(a,x=>({ratio:x.part==="LH"?1.3:.95}))),"hold_duration")],
 ["bass_repeated_inside_bar",()=>has(run(a,sort([...play(a).filter(x=>x.event.note!==48),packet("on",48,0),packet("off",48,1900),packet("on",48,2000),packet("off",48,3900)])),"pitch_or_count")],
 ["missing_bass_not_rescued_by_rh",()=>has(run(a,play(a,x=>({skip:x.part==="LH"}))),"pitch_or_count")],
 ["four_repeated_rh_attacks",()=>run(b).parts.RH.expectedGroups===4&&run(b).status==="passed_candidate"],
 ["repeat_same_pitch_without_release",()=>run(b,[packet("on",60,0),packet("on",60,100)]).reason==="repeat_without_release"],
 ["simultaneous_order_independent",()=>run(pair,play(pair).sort((a,b)=>a.event.tMs-b.event.tMs||b.event.note-a.event.note)).status==="passed_candidate"],
 ["off_on_same_timestamp",()=>run(b,play(b,()=>({ratio:1}))).status==="passed_candidate"],
 ["velocity_zero_release",()=>run(b,play(b).map(p=>p.event.type==="off"?{...p,event:{...p.event,type:"on",velocity:0}}:p)).status==="passed_candidate"],
 ["sync_separate_from_pulse",()=>{const x=run(pair,play(pair,a=>({shift:a.part==="RH"?175:0})));return has(x,"synchrony")&&x.details.every(d=>d.attackOK)}],
 ["sync_boundary_150",()=>run(pair,play(pair,a=>({shift:a.part==="RH"?150:0}))).status==="passed_candidate"],
 ["both_late_but_together",()=>{const x=run(pair,play(pair,()=>({shift:250})));return has(x,"attack_timing")&&x.syncDetails.every(d=>d.ok)}],
 ["no_time_rebase",()=>run(pair,play(pair,()=>({shift:250}))).details[0].errorMs===250],
 ["correct_alternating_rests",()=>run(r).restDetails.every(x=>x.ok)&&run(r).status==="passed_candidate"],
 ["right_rest_not_violated_by_left",()=>run(r).restDetails.find(x=>x.part==="RH").ok],
 ["left_rest_not_violated_by_right",()=>run(r).restDetails.find(x=>x.part==="LH").ok],
 ["overlap_into_rest",()=>has(run(r,play(r,x=>({ratio:x.part==="RH"&&x.at===480?1.2:.95}))),"rest_violation")],
 ["extra_in_own_rest",()=>has(run(r,sort([...play(r),packet("on",64,2700),packet("off",64,2800)])),"rest_violation")],
 ["unknown_pitch_extra",()=>has(run(r,sort([...play(r),packet("on",90,2700),packet("off",90,2800)])),"pitch_or_count")],
 ["fifth_two_keys_one_group",()=>{const x=run(f);return x.parts.LH.expectedKeys===2&&x.parts.LH.expectedGroups===1&&x.status==="passed_candidate"}],
 ["fifth_missing_one_key",()=>has(run(f,play(f,x=>({skip:x.note===55}))),"pitch_or_count")],
 ["fifth_spread",()=>has(run(f,play(f,x=>({shift:x.note===55?180:0}))),"synchrony")],
 ["background_not_expected",()=>bg.expected.every(x=>x.part==="RH")&&bg.backgroundParts.join()==="LH"],
 ["background_ignored",()=>run(bg,sort([...play(bg),packet("on",48,0,{}, {ingress:"internal_audio"}),packet("off",48,3900,{}, {ingress:"internal_audio"})])).status==="passed_candidate"],
 ["physical_background_extra",()=>has(run(bg,sort([...play(bg),packet("on",48,0),packet("off",48,3900)])),"pitch_or_count")],
 ["background_alone_no_pass",()=>run(bg,[packet("on",48,0,{}, {ingress:"internal_audio"})]).status==="failed"],
 ["rh_only_phase",()=>plan("039.03-T01","RH_only").backgroundParts.length===0],
 ["demo_rejected",()=>throws(()=>plan("033.03-T01"))],
 ["unrelated_performance_rejected",()=>throws(()=>plan("034.04-T01","performance"))],
 ["final_a",()=>run(fin).status==="passed_candidate"&&fin.knownMaterial],
 ["final_b",()=>run(finB).status==="passed_candidate"&&finB.expected.length===fin.expected.length+1],
 ["final_b_cannot_pass_a",()=>run(finB,play(fin)).status==="failed"],
 ["bass_change_required",()=>has(run(change,play(change,a=>({shift:a.part==="LH"&&a.at>0?250:0,ratio:.9}))),"attack_timing")],
 ["cancel",()=>run(a,play(a),{cancelled:true}).status==="aborted"],
 ["disconnected",()=>run(a,play(a),{connected:false}).status==="not_verified"],
 ["unverified_loopback",()=>run(a,play(a),{loopbackExcluded:false}).status==="not_verified"],
 ["unverified_capture",()=>run(a,play(a),{captureContinuous:false}).status==="not_verified"],
 ["calibration_wrong_clock",()=>run(a,play(a),{calibration:{...base.calibration,clockId:"other"}}).reason==="calibration_required"],
 ["calibration_not_approved",()=>run(a,play(a),{calibration:{...base.calibration,approved:false}}).reason==="calibration_required"],
 ["short_count_in",()=>run(a,play(a),{captureStartMs:9000}).reason==="count_in_not_observed"],
 ["short_capture_even_if_released",()=>run(a,play(a,()=>({ratio:.8})),{captureEndMs:13900}).reason==="capture_ended_before_score"],
 ["missing_release",()=>run(a,play(a).filter(x=>!(x.event.note===48&&x.event.type==="off"))).reason==="missing_release"],
 ["unmatched_release",()=>run(a,[packet("off",48,0)]).reason==="unmatched_release"],
 ["held_across_start",()=>run(a,sort([packet("on",48,-100),...play(a)])).reason==="held_at_start"],
 ["count_in_completed_note_ignored",()=>run(a,sort([packet("on",48,-800),packet("off",48,-300),...play(a)])).status==="passed_candidate"],
 ["pedal_mid",()=>run(a,sort([...play(a),packet("cc",0,200,{cc:64,value:127})])).reason==="pedal_on"],
 ["pedal_up",()=>run(a,sort([...play(a),packet("cc",0,200,{cc:64,value:0})])).status==="passed_candidate"],
 ["bad_cc",()=>run(a,[packet("cc",0,0,{cc:64,value:128})]).reason==="cc"],
 ["reset",()=>run(a,[packet("cc",0,0,{cc:123,value:0})]).reason==="midi_reset"],
 ["disconnect",()=>run(a,[packet("disconnect",0,0,{channel:undefined})]).reason==="device_lost"],
 ["stale_attempt",()=>run(a,sort([...play(a),packet("on",99,0,{}, {attemptId:"old"})])).status==="passed_candidate"],
 ["stale_generation",()=>run(a,sort([...play(a),packet("on",99,0,{}, {generation:"old"})])).status==="passed_candidate"],
 ["simulator_ignored",()=>run(a,sort([...play(a),packet("on",99,0,{}, {ingress:"simulator"})])).status==="passed_candidate"],
 ["other_channel_ignored",()=>run(a,sort([...play(a),packet("on",99,0,{channel:1})])).status==="passed_candidate"],
 ["other_device_ignored",()=>run(a,sort([...play(a),packet("on",99,0,{device:"other"})])).status==="passed_candidate"],
 ["wrong_clock",()=>run(a,[packet("on",48,0,{clockId:"other"})]).reason==="timestamp"],
 ["nonmonotonic",()=>run(a,[packet("on",48,100),packet("off",48,90)]).reason==="timestamp"],
 ["outside_capture",()=>run(a,[packet("on",48,100000)]).reason==="timestamp"],
 ["wrong_pitch_replaced",()=>has(run(a,play(a,x=>({note:x.note===48?49:x.note}))),"pitch_or_count")],
 ["no_award_no_hand_claim",()=>run(a).assessmentEnabled===false&&run(a).physicalHandVerified===false],
 ["invalid_score_shared_pitch",()=>{const p=copy(profiles.find(x=>x.id==="035.03-T01"));p.parts.LH.attacks[0].midi=[60];return throws(()=>makePlan(p))}],
 ["invalid_score_gap",()=>{const p=copy(profiles.find(x=>x.id==="035.03-T01"));p.parts.LH.attacks[0].duration-=1;return throws(()=>makePlan(p))}],
 ["invalid_score_duplicate_pitch",()=>{const p=copy(profiles.find(x=>x.id==="038.04-T03"));p.parts.LH.attacks[0].midi=[48,48];return throws(()=>makePlan(p))}]
 ];
 const results=cases.map(([name,fn])=>{try{return {name,pass:!!fn()}}catch(e){return {name,pass:false,error:String(e)}}});
 const profileChecks=profiles.map(p=>{const phase=p.mode==="demo"?["040.01-T01","040.01-variant-B"].includes(p.id)?"performance":null:"student";if(!phase)return {id:p.id,phase:"demo",pass:throws(()=>makePlan(p))};try{const t=makePlan(p,phase),x=run(t);return {id:p.id,phase,pass:x.status==="passed_candidate",reason:x.reason,expectedKeys:t.expected.length}}catch(e){return {id:p.id,phase,pass:false,error:String(e)}}});
 return {results,profileChecks};
}
const profiles=JSON.parse(readFileSync(new URL("./WORLD4_PART_PROFILES.json",import.meta.url),"utf8")).profiles;
const report=runTests(profiles,makePlan,evaluate);console.log(JSON.stringify(report,null,2));if([...report.results,...report.profileChecks].some(x=>!x.pass))process.exitCode=1;
