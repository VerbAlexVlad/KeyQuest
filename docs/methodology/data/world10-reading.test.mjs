import {readFileSync} from "node:fs";
import * as api from "./world10-reading.mjs";
import {capture} from "./world7-expression.mjs";
function runTests(profiles,tasks,api,capture){
 const {compilePlans,fingerprint,newJournal,journalStep,evaluate}=api,plans=compilePlans(profiles,tasks),results=[],profileChecks=[];
 const test=(arr,name,fn)=>{try{arr.push({name,pass:!!fn()})}catch(e){arr.push({name,pass:false,error:String(e)})}},throws=fn=>{try{fn();return false}catch{return true}};
 const find=id=>plans.find(p=>p.id===id),id={device:"k",channel:0,clockId:"mono"},base={...id,attemptId:"a",generation:"g",captureStartMs:0,captureEndMs:90000,startMs:10000,connected:true,keysReleased:true,pedalInitiallyOff:true,captureContinuous:true,hardwareRhythmOff:true,loopbackExcluded:true,pedalOffVerified:true,audioClockVerified:true,rangeVerified:true,instrumentRange:[36,96],continuousTransport:true,restartCount:0,tempoChanged:false,timingCalibration:{...id,status:"reference_candidate",approved:true,referenceKind:"measured_same_clock",offsetMs:20,maxDeviationMs:1,sampleCount:12}};
 const packet=(type,n,t,extra={},outer={})=>({attemptId:"a",generation:"g",ingress:"physical_usb",event:{...id,type,note:n,velocity:65,tMs:10020+t,...extra},...outer});
 const sort=a=>a.sort((x,y)=>x.event.tMs-y.event.tMs||((x.event.type==="off")?0:1)-((y.event.type==="off")?0:1));
 const bpm=p=>p.bpmRange?.[0]??45,ms=(p,t)=>t/p.pulseTicks*60000/bpm(p);
 const play=(p,mutate=()=>({}))=>sort(p.groups.flatMap(g=>g.midi.flatMap(n=>{const m=mutate(g,n);if(m.skip)return [];const t=ms(p,g.at)+(m.shift??0),d=ms(p,g.duration)*(m.ratio??.95),nn=m.note??n;return [packet("on",nn,t),packet("off",nn,t+d)]})));
 const run=(p,ev=play(p),o={})=>evaluate(p,ev,{...base,bpm:bpm(p),...o},capture),has=(r,k)=>r.failures?.includes(k);
 for(const p of plans)test(profileChecks,p.id,()=>run(p).status==="passed_candidate");
 const a=find("093.4-N002"),six=find("094.4-N001"),bass=find("100.3-T03"),sharp=find("098A.4-N001"),ch=find("095A.4-N001"),low=find("096B.4-N001"),short=find("091.4-N002"),repeat=find("092.4-N002");
 const step=(j,type,p=a,more={})=>journalStep(j,{type,token:"s1",now:100,...more},p);
 const j0=newJournal(),j1=step(j0,"expose",a,{mode:"reading"}),j2=step(j1,"start",a,{attemptId:"a",bpm:bpm(a),now:101}),j3=step(j2,"finish",a,{attemptId:"a",result:run(a),now:102});
 const jAbort=step(j1,"abort"),jHint=step(j1,"hint"),alias={...a,id:"renamed"};
 const testCases=[
 ["first_preview_eligible",()=>j1.active.eligible],
 ["first_result_saved",()=>j3.attempts[0].firstReading&&j3.active===null],
 ["same_id_not_new",()=>!step(j3,"expose",a,{token:"s2",mode:"reading",now:103}).active.eligible],
 ["same_fingerprint_new_id_not_new",()=>!step(j3,"expose",alias,{token:"s2",mode:"reading",now:103}).active.eligible],
 ["aborted_exposure_stays_seen",()=>!step(jAbort,"expose",a,{token:"s2",mode:"reading",now:103}).active.eligible],
 ["practice_exposure_consumes_freshness",()=>{const j=step(step(j0,"expose",a,{mode:"practice"}),"abort");return !step(j,"expose",a,{token:"s2",mode:"reading",now:103}).active.eligible}],
 ["hint_disqualifies",()=>!jHint.active.eligible],
 ["target_audio_disqualifies",()=>!step(j1,"target_audio").active.eligible],
 ["restart_disqualifies",()=>!step(j2,"restart",a,{now:102}).active.eligible],
 ["no_second_start",()=>throws(()=>step(j2,"start",a,{attemptId:"b",bpm:bpm(a),now:102}))],
 ["stale_token_rejected",()=>throws(()=>step(j2,"finish",a,{token:"s2",attemptId:"a",result:run(a),now:102}))],
 ["wrong_result_attempt_rejected",()=>throws(()=>step(j2,"finish",a,{attemptId:"a",result:{...run(a),attemptId:"b"},now:102}))],
 ["known_chord_not_first",()=>!step(j0,"expose",ch,{mode:"reading"}).active.eligible],
 ["fingerprint_ignores_alias_and_order",()=>{const s=profiles.scoreProfiles[0],t=profiles.scoreProfiles[1];return fingerprint({RH:s,LH:t})===fingerprint({b:{...t,id:"new"},a:s})}],
 ["one_missing_realigns",()=>{const r=run(a,play(a,g=>({skip:g.i===1})));return r.status==="passed_candidate"&&r.partResults.solo.pitch===11&&r.recoveries[0].nextTimelyAt===a.groups[2].at}],
 ["two_missing_not_hidden",()=>has(run(a,play(a,g=>({skip:[1,2].includes(g.i)}))),"accuracy")],
 ["extra_one_allowed",()=>run(a,sort([...play(a),packet("on",90,100),packet("off",90,200)])).status==="passed_candidate"],
 ["extra_two_rejected",()=>has(run(a,sort([...play(a),packet("on",90,100),packet("off",90,200),packet("on",91,300),packet("off",91,400)])),"accuracy")],
 ["wrong_pitch_realigns",()=>{const r=run(a,play(a,g=>({note:g.i===1?90:undefined})));return r.partResults.solo.pitch===11&&r.partResults.solo.extras===1&&r.recoveries[0].nextTimelyAt===a.groups[2].at}],
 ["two_consecutive_late_continuity",()=>has(run(a,play(a,g=>({shift:[1,2].includes(g.i)?350:0,ratio:.7}))),"continuity")],
 ["last_group_missing_continuity",()=>has(run(a,play(a,g=>({skip:g.i===11}))),"continuity")],
 ["critical_sharp_required",()=>has(run(sharp,play(sharp,g=>({skip:g.at===480}))),"critical")],
 ["critical_sixteenth_required",()=>has(run(six,play(six,g=>({skip:g.at===120}))),"critical")],
 ["critical_syncopation_hold",()=>has(run(six,play(six,g=>({ratio:g.at===2160?.3:undefined}))),"critical")],
 ["bass_rest_rh_can_sound",()=>run(bass).rests.every(x=>x.ok)],
 ["bass_rest_violated",()=>has(run(bass,play(bass,g=>({ratio:g.part==="LH"&&g.at===0?1.5:undefined}))),"rest")],
 ["bass_final_hold_required",()=>has(run(bass,play(bass,g=>({ratio:g.part==="LH"&&g.at===1920?.3:undefined}))),"critical")],
 ["bass_wrong_part_extra_unattributed",()=>has(run(bass,sort([...play(bass),packet("on",42,ms(bass,1200)),packet("off",42,ms(bass,1300))])),"accuracy")],
 ["bass_missing_not_compensated",()=>has(run(bass,play(bass,g=>({skip:g.part==="LH"&&g.i===0}))),"accuracy")],
 ["pair_unsynced",()=>has(run(bass,play(bass,g=>({shift:g.part==="LH"&&g.i===0?180:0,ratio:.8}))),"synchrony")],
 ["chord_one_pitch_missing",()=>has(run(ch,play(ch,(g,n)=>({skip:g.i===1&&n===64}))),"critical")],
 ["chord_three_of_four_timed",()=>run(ch,play(ch,g=>({shift:g.i===1?350:0,ratio:.8}))).partResults.solo.timed===3],
 ["repeat_distinct_critical",()=>{const g=repeat.groups.at(-1);return has(run(repeat,play(repeat,x=>({skip:x.id===g.id}))),"critical")}],
 ["2_4_count_in_two_beats",()=>{const start=10020-ms(short,short.barTicks);return run(short,play(short),{captureStartMs:start}).status==="passed_candidate"&&run(short,play(short),{captureStartMs:start+1}).reason==="capture_coverage"}],
 ["35_bpm_compound_allowed",()=>run(find("094.4-N002")).status==="passed_candidate"],
 ["low_range_unavailable",()=>run(low,play(low),{instrumentRange:[48,96]}).reason==="instrument_range"],
 ["range_not_confirmed",()=>run(a,play(a),{rangeVerified:false}).status==="not_verified"],
 ["restart_aborts",()=>run(a,play(a),{restartCount:1}).reason==="transport_discontinuity"],
 ["tempo_change_aborts",()=>run(a,play(a),{tempoChanged:true}).status==="aborted"],
 ["uncalibrated_not_verified",()=>run(a,play(a),{timingCalibration:null}).status==="not_verified"],
 ["capture_truncated",()=>run(a,[],{captureEndMs:11000}).reason==="capture_coverage"],
 ["internal_sound_no_credit",()=>has(run(a,play(a).map(x=>({...x,ingress:"internal_audio"}))),"accuracy")],
 ["pedal_not_allowed",()=>run(a,sort([...play(a),packet("cc",0,200,{cc:64,value:127}),packet("cc",0,400,{cc:64,value:0})])).reason==="pedal_not_allowed"],
 ["disconnect_aborted",()=>run(a,[packet("disconnect",0,0)]).status==="aborted"],
 ["no_hand_or_award",()=>run(a).physicalHandVerified===false&&run(a).assessmentEnabled===false]
 ];
 for(const [n,fn] of testCases)test(results,n,fn);
 return {plans,results,profileChecks};
}
const read=n=>JSON.parse(readFileSync(new URL(n,import.meta.url),"utf8"));
const r=runTests(read("./WORLD10_READING_PROFILES.json"),read("./LESSON_091_100_TASK_MAP.json").tasks,api,capture);console.log(JSON.stringify(r,null,2));if([...r.results,...r.profileChecks].some(x=>!x.pass))process.exitCode=1;
