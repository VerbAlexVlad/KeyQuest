import {readFileSync} from "node:fs";
import * as api from "./world8-rhythm.mjs";
import {capture} from "./world7-expression.mjs";
function runTests(profiles,tasks,api,capture){
 const {makePlan,evaluate,compilePlans,transposeParts}=api,results=[],profileChecks=[],bankChecks=[];
 const test=(arr,name,fn)=>{try{arr.push({name,pass:!!fn()})}catch(e){arr.push({name,pass:false,error:String(e)})}};
 const id={device:"k",channel:0,clockId:"mono"},base={...id,attemptId:"a",generation:"g",captureStartMs:1000,captureEndMs:90000,startMs:10000,bpm:45,connected:true,keysReleased:true,pedalInitiallyOff:true,captureContinuous:true,hardwareRhythmOff:true,loopbackExcluded:true,pedalOffVerified:true,audioClockVerified:true,timingCalibration:{...id,status:"reference_candidate",approved:true,referenceKind:"measured_same_clock",offsetMs:20,maxDeviationMs:1,sampleCount:12}};
 const packet=(type,n,t,extra={},outer={})=>({attemptId:"a",generation:"g",ingress:"physical_usb",event:{...id,type,note:n,velocity:70,tMs:10020+t,...extra},...outer});
 const sort=a=>a.sort((x,y)=>x.event.tMs-y.event.tMs||((x.event.type==="off"||x.event.velocity===0)?0:1)-((y.event.type==="off"||y.event.velocity===0)?0:1));
 const play=(p,mutate=()=>({}),ingress="physical_usb")=>sort(p.plan.expected.flatMap((a,i)=>{const m=mutate(a,i);if(m.skip)return [];const t=a.at/p.plan.pulseTicks*60000/p.bpm+(m.shift??0),d=a.duration/p.plan.pulseTicks*60000/p.bpm*(m.ratio??.95),n=m.note??a.note;return [packet("on",n,t,{}, {ingress}),packet("off",n,t+d,{}, {ingress})]}));
 const run=(p,ev=play(p),o={})=>evaluate(p.plan,ev,{...base,bpm:p.bpm,...o},capture),has=(r,k)=>r.failures?.includes(k),throws=fn=>{try{fn();return false}catch{return true}};
 const plans=compilePlans(profiles,tasks),find=id=>{const p=plans.find(x=>x.id===id);if(!p)throw Error(id);return p};
 for(const p of plans)test(profileChecks,p.id,()=>run(p).status==="passed_candidate");
 for(const s of profiles.scoreProfiles)test(bankChecks,s.id,()=>run({plan:makePlan(s.id,{solo:s},{sixteenth:true,dotted:true,triplet:true,following:true,bigBeat:true}),bpm:45}).status==="passed_candidate");
 const guard=find("080.3-T01/080.3-N001"),trip=find("079A.4-T01/079A.4-N001"),six=find("077A.4-T02/077A.4-N001"),dot=find("077B.4-T02/077B.4-N002"),rest=find("077B.3-T01/077B.3-N001"),tie=find("078B.4-T01/078B.4-N001"),compound=find("079B.5-T01/079B.5-N001"),up=find("074.5-T01/074.4-T01"),down=find("074.5-T01/074.4-T02"),bass=find("079B.5-T02/079B.5-T01");
 const shiftAt=(p,t,n=200)=>play(p,a=>({shift:a.at===t?n:0,ratio:a.at===t?.7:.95}));
 const tests=[
 ["sixteenth_critical_despite_7_of_8",()=>{const r=run(six,shiftAt(six,120,190));return r.partResults.solo.timed>=7&&has(r,"critical_rhythm")}],
 ["triplet_critical_despite_11_of_13",()=>{const r=run(trip,shiftAt(trip,160,240));return r.partResults.solo.timed>=11&&has(r,"critical_rhythm")}],
 ["triplet_following_beat_required",()=>has(run(trip,shiftAt(trip,480,230)),"critical_rhythm")],
 ["dotted_pair_critical",()=>has(run(dot,shiftAt(dot,840,300)),"critical_rhythm")],
 ["sixteenth_pause_first_attack",()=>has(run(rest,shiftAt(rest,120,-155)),"critical_rhythm")],
 ["sixteenth_pause_held_note",()=>has(run(rest,play(rest,a=>({ratio:a.at===480?1.5:undefined}))),"rest_violation")],
 ["cross_bar_tie_one_attack",()=>run(tie).tieChecks.every(x=>x.ok)&&tie.plan.ties.some(x=>x.crossBar)],
 ["tie_early_release_before_boundary",()=>has(run(tie,play(tie,a=>({ratio:a.at===1680?.4:undefined}))),"tie")],
 ["tie_short_after_boundary",()=>has(run(tie,play(tie,a=>({ratio:a.at===1680?.7:undefined}))),"tie")],
 ["tie_reattack_rejected",()=>{const beat=60000/tie.bpm,t=1680/480*beat,ev=play(tie,a=>({ratio:a.at===1680?.45:undefined}));ev.push(packet("on",67,t+.5*beat),packet("off",67,t+.95*beat));return has(run(tie,sort(ev)),"pitch_or_count")}],
 ["both_guard_ties_critical",()=>guard.plan.ties.length===2&&has(run(guard,play(guard,a=>({ratio:a.at===5520?.4:undefined}))),"tie")],
 ["guard_noncritical_late_may_pass",()=>run(guard,shiftAt(guard,6240,300)).status==="passed_candidate"],
 ["compound_pulse_720",()=>compound.plan.pulseTicks===720&&compound.plan.barTicks===1440],
 ["compound_eighth_at_40_is_500ms",()=>60000/40*240/compound.plan.pulseTicks===500],
 ["compound_big_beat_critical",()=>has(run(compound,shiftAt(compound,720,240)),"critical_rhythm")],
 ["compound_not_quarter_tempo",()=>{const p={...compound,plan:{...compound.plan,pulseTicks:480}};return run(compound,play(p)).status!=="passed_candidate"}],
 ["up_shared_c4_time_local",()=>{const r=run(up),a=r.details.filter(x=>x.note===60);return r.status==="passed_candidate"&&a.length===2&&a[0].part==="RH"&&a[1].part==="LH"}],
 ["down_shared_c4_time_local",()=>{const r=run(down),a=r.details.filter(x=>x.note===60);return r.status==="passed_candidate"&&a[0].part==="LH"&&a[1].part==="RH"}],
 ["pair_order_independent",()=>run(up,sort(play(up).reverse())).status==="passed_candidate"],
 ["one_unsynced_pair_allowed",()=>{const r=run(up,play(up,a=>({shift:a.part==="LH"&&a.i===2?170:0,ratio:.8})));return r.pairs.filter(x=>x.syncOK).length===7&&r.status==="passed_candidate"}],
 ["two_unsynced_pairs_fail",()=>has(run(up,play(up,a=>({shift:a.part==="LH"&&[2,3].includes(a.i)?170:0,ratio:.8}))),"synchrony")],
 ["pair_timing_separate",()=>has(run(up,play(up,a=>({shift:[2,3].includes(a.i)?300:0,ratio:.75}))),"attack_timing")],
 ["bass_all_attacks_required",()=>has(run(bass,play(bass,a=>({shift:a.part==="LH"&&a.i===2?260:0,ratio:.7}))),"attack_timing")],
 ["bass_missing_not_compensated",()=>has(run(bass,play(bass,a=>({skip:a.part==="LH"&&a.i===1}))),"pitch_or_count")],
 ["extra_note_rejected",()=>has(run(six,sort([...play(six),packet("on",90,200),packet("off",90,300)])),"pitch_or_count")],
 ["wrong_pitch_rejected",()=>has(run(six,play(six,a=>({note:a.i===0?90:undefined}))),"pitch_or_count")],
 ["no_internal_credit",()=>has(run(six,play(six,()=>({}),"internal_audio")),"pitch_or_count")],
 ["old_attempt_ignored",()=>run(six,sort([...play(six),packet("on",90,100,{}, {attemptId:"old"})])).status==="passed_candidate"],
 ["pedal_state_not_assumed",()=>run(six,play(six),{pedalOffVerified:false}).status==="not_verified"],
 ["pedal_on_aborts",()=>run(six,sort([...play(six),packet("cc",0,200,{cc:64,value:127}),packet("cc",0,300,{cc:64,value:0})])).reason==="pedal_not_allowed"],
 ["disconnect_aborts",()=>run(six,[packet("disconnect",0,0)]).status==="aborted"],
 ["missing_calibration",()=>run(six,play(six),{timingCalibration:null}).reason==="timing_calibration"],
 ["unstable_clock",()=>run(six,play(six),{timingCalibration:{...base.timingCalibration,maxDeviationMs:31}}).status==="not_verified"],
 ["count_in_6_8_two_pulses",()=>{const end=10020-2*60000/compound.bpm;return run(compound,play(compound),{captureStartMs:end}).status==="passed_candidate"&&run(compound,play(compound),{captureStartMs:end+1}).reason==="capture_coverage"}],
 ["count_in_activity_aborts",()=>run(six,sort([...play(six),packet("on",90,-400),packet("off",90,-100)])).reason==="count_in_activity"],
 ["capture_truncated",()=>run(six,[],{captureEndMs:11000}).reason==="capture_coverage"],
 ["range_transpose_all_parts",()=>{const p=profiles.partProfiles.find(x=>x.id==="074.2-T01"),q=transposeParts(p.parts,12,[48,96]);return q.RH.attacks[0].midi[0]===72&&q.LH.attacks.at(-1).midi[0]===48}],
 ["range_missing_low_key_rejected",()=>throws(()=>transposeParts(profiles.partProfiles.find(x=>x.id==="074.2-T01").parts,0,[48,96]))],
 ["same_key_concurrent_rejected",()=>{const s=profiles.scoreProfiles[0];return throws(()=>makePlan("bad",{RH:s,LH:s}))}],
 ["no_award_or_hand_inference",()=>run(up).assessmentEnabled===false&&run(up).physicalHandVerified===false],
 ["reserve_not_same_as_full",()=>{const p=find("080.3-T02/080.3-N002"),q=find("080.3-T02/080.3-N003");return p.reserve&&q.reserve&&p.plan.ties.every(t=>!t.crossBar)&&q.plan.ties.some(t=>t.crossBar)&&p.plan.critical.some(t=>t.kind==="sixteenth")}],
 ["range_original_c2_midi36",()=>profiles.partProfiles.find(x=>x.id==="074.2-T01").parts.LH.attacks.at(-1).midi[0]===36],
 ["dotted_shift_inside_tolerance",()=>run(dot,shiftAt(dot,840,190)).criticalChecks.every(x=>x.ok)],
 ["rest_shift_inside_timing_tolerance",()=>run(rest,shiftAt(rest,120,-100)).criticalChecks.every(x=>x.ok)],
 ["tempo_outside_task_range",()=>run(six,play(six),{bpm:60}).reason==="tempo_outside_profile"],
 ["zero_velocity_release",()=>run(six,play(six).map(p=>p.event.type==="off"?{...p,event:{...p.event,type:"on",velocity:0}}:p)).status==="passed_candidate"]
 ];
 for(const [name,fn] of tests)test(results,name,fn);
 return {results,profileChecks,bankChecks,plans};
}
const read=name=>JSON.parse(readFileSync(new URL(name,import.meta.url),"utf8"));
const report=runTests(read("./WORLD8_TECHNIQUE_RHYTHM_PROFILES.json"),read("./LESSON_071_080_TASK_MAP.json").tasks,api,capture);console.log(JSON.stringify(report,null,2));if([...report.results,...report.profileChecks,...report.bankChecks].some(x=>!x.pass))process.exitCode=1;
