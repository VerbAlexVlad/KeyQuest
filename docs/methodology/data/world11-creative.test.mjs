import {readFileSync} from "node:fs";
import * as api from "./world11-creative.mjs";
import {capture} from "./world7-expression.mjs";

function runTests(profiles,api,capture){
 const {validateScore,gradeScore,gradeVariation,gradeForm,gradeHarmony,gradeArrangement,gradeCycle,gradeLive,newArchive,saveTake,confirmPlayback,quantizePreview,saveVersion,gradeRecord,gradeProjectA,gradeMetadata,sliceBars}=api;
 const R=profiles.rules,S=new Map(profiles.scoreProfiles.map(s=>[s.id,s])),results=[],bank=[],examples=[];
 const test=(arr,name,fn)=>{try{arr.push({name,pass:!!fn()})}catch(e){arr.push({name,pass:false,error:String(e)})}},ok=r=>r.status==="passed_candidate",bad=r=>r.status==="failed",throws=fn=>{try{fn();return false}catch{return true}},copy=x=>JSON.parse(JSON.stringify(x));
 const score=(seq,dur=[480,480,960],meter=[4,4])=>{let at=0;return {meter,totalTicks:dur.reduce((a,b)=>a+b,0),attacks:seq.map((n,i)=>{const a={at,duration:dur[i],midi:[n]};at+=dur[i];return a}),rests:[],ties:[]}};
 for(const s of profiles.scoreProfiles)test(bank,s.id,()=>validateScore(s,{mono:false}).totalTicks===s.totalTicks);
 for(const e of profiles.examples)test(examples,e.ruleId+"/"+e.refs.join("/"),()=>{const a=e.refs.map(x=>S.get(x)),r=R[e.ruleId];if(e.ruleId==="motif_repeat")return ok(gradeForm(e.ruleId,r,[sliceBars(a[0],0,1),sliceBars(a[0],1,1)],R.motif));if(r.kind==="variation"||r.kind==="transpose")return ok(gradeVariation(e.ruleId,a[0],a[1],r));if(e.ruleId==="blues_bass")return ok(gradeCycle(r,a[0],{bassByChord:{C:48,F:53,G:55}}));return ok(gradeScore(r,a[0],{range:[36,96]}))});
 const m=score([60,62,64]),n=score([67,65,60]),v=score([60,65,64]),rr=score([60,62,64],[240,240,1440]),a=S.get("107.1-N001"),b=S.get("107.1-N002"),h=S.get("108B.1-N001"),bg1=S.get("108B.1-N002"),bg2=S.get("108B.1-N003"),harm=["C","F","G","C"],arr1={melody:h,background:bg1,bpm:55,harmony:harm,timbre:"piano"},arr2={...arr1,background:bg2};
 const id={device:"k",channel:0,clockId:"mono"},base={...id,attemptId:"a",generation:"g",captureStartMs:0,captureEndMs:90000,startMs:10000,bpm:60,bars:4,beatsPerBar:4,connected:true,keysReleased:true,pedalInitiallyOff:true,captureContinuous:true,hardwareRhythmOff:true,loopbackExcluded:true,pedalOffVerified:true,audioClockVerified:true,transportContinuous:true,backgroundVerified:true,harmony:R.improv.harmony,range:[36,96],timingCalibration:{...id,status:"reference_candidate",approved:true,referenceKind:"measured_same_clock",offsetMs:0,maxDeviationMs:1,sampleCount:12}};
 const packet=(type,n,t,extra={},ingress="physical_usb")=>({attemptId:"a",generation:"g",ingress,event:{...id,type,note:n,velocity:70,tMs:10000+t,...extra}});
 const play=(ns,ingress)=>ns.flatMap(([n,on,off])=>[packet("on",n,on,{},ingress),packet("off",n,off,{},ingress)]).sort((a,b)=>a.event.tMs-b.event.tMs||(a.event.type==="off"?-1:1));
 const live=play([[60,0,500],[62,1000,1500],[64,3000,3500],[67,5000,6000]]);
 const liveRun=(p=live,o={})=>gradeLive(R.improv,p,{...base,...o},capture);
 const raw=play([[60,0,960],[62,1040,1940],[64,1990,3990]]),arch0=newArchive(),arch1=saveTake(arch0,"one",raw,base,capture),arch2=confirmPlayback(arch1,"one"),preview=quantizePreview(arch2.takes[0],480,capture),arch3=saveVersion(arch2,"edit",preview,true,capture);
 const cycle=S.get("105A.2-N001"),cv={C:[60,64,67],F:[65,69,72],G:[67,71,74]},ch={...cycle,attacks:cycle.attacks.map((a,i)=>({...a,midi:cv[R.blues_chords.harmony[i]]}))};
 for(const [name,fn] of [
 ["different_own_motifs",()=>ok(gradeScore(R.motif,m))&&ok(gradeScore(R.motif,n))],
 ["motif_wrong_note",()=>bad(gradeScore(R.motif,score([60,61,64])))],
 ["motif_bad_duration",()=>bad(gradeScore(R.motif,score([60,62,64],[120,360,1440])))],
 ["motif_two_attacks",()=>bad(gradeScore(R.motif,score([60,62],[960,960])))],
 ["motif_overfull",()=>bad(gradeScore(R.motif,score([60,62,64],[480,480,1440])))],
 ["motif_with_rest",()=>ok(gradeScore(R.motif,{...m,attacks:[{at:0,duration:480,midi:[60]},{at:960,duration:480,midi:[62]},{at:1440,duration:480,midi:[64]}],rests:[{at:480,duration:480}]}))],
 ["empty_score_invalid",()=>throws(()=>validateScore({...m,attacks:[]}))],
 ["duplicate_pitch_invalid",()=>throws(()=>validateScore({...m,attacks:m.attacks.map(a=>({...a,midi:[60,60]}))},{mono:false}))],
 ["exact_repeat",()=>ok(gradeForm("motif_repeat",R.motif_repeat,[m,copy(m)],R.motif))],
 ["repeat_not_equal",()=>bad(gradeForm("motif_repeat",R.motif_repeat,[m,n],R.motif))],
 ["variation_rhythm",()=>ok(gradeVariation("rhythm_variation",m,rr,R.rhythm_variation))],
 ["variation_no_change",()=>bad(gradeVariation("rhythm_variation",m,m,R.rhythm_variation))],
 ["variation_pitch",()=>ok(gradeVariation("pitch_variation",m,v,R.pitch_variation))],
 ["variation_changes_ends",()=>bad(gradeVariation("pitch_variation",m,n,R.pitch_variation))],
 ["variation_both_parameters",()=>bad(gradeVariation("pitch_variation",m,score([60,65,64],[240,240,1440]),R.pitch_variation))],
 ["diatonic_not_chromatic",()=>ok(gradeVariation("diatonic_up",m,score([62,64,65]),R.diatonic_up))&&bad(gradeVariation("diatonic_up",m,score([62,64,66]),R.diatonic_up))],
 ["own_range_required",()=>gradeVariation("own_diatonic_up",m,score([62,64,65]),R.own_diatonic_up).status==="not_verified"],
 ["own_range_boundary",()=>bad(gradeVariation("own_diatonic_up",m,score([62,64,65]),R.own_diatonic_up,{range:[60,64]}))],
 ["diatonic_down",()=>ok(gradeVariation("diatonic_down",sliceBars(S.get("103B.3-N001"),2,1),S.get("103B.3-N002"),R.diatonic_down))],
 ["period_change_last_only",()=>{const s=copy(S.get("102.3-N001"));s.attacks.at(-1).midi=[62];return ok(gradeVariation("period_variant",S.get("102.3-N001"),s,R.period_variant))}],
 ["black_only",()=>ok(gradeScore(R.black_pentatonic,score([66,68,70])))&&bad(gradeScore(R.black_pentatonic,score([66,69,70])))],
 ["pentatonic_range_required",()=>gradeScore(R.pentatonic_C,S.get("104.4-N001")).status==="not_verified"],
 ["pentatonic_wrong_tonic",()=>bad(gradeScore(R.pentatonic_Am,S.get("104.4-N001"),{range:[36,96]}))],
 ["aba_correct",()=>ok(gradeForm("aba",R.aba,[a,b,a]))],
 ["aba_no_contrast",()=>bad(gradeForm("aba",R.aba,[a,a,a]))],
 ["aba_changed_return",()=>bad(gradeForm("aba",R.aba,[a,b,b]))],
 ["aba_wrong_section_count",()=>bad(gradeForm("aba",R.aba,[a,b]))],
 ["aba_middle",()=>ok(gradeForm("aba_middle",R.aba_middle,[a,b]))],
 ["project_B_key",()=>ok(gradeForm("project_B",R.project_B,[a,b,a],null,{key:"G"}))&&bad(gradeForm("project_B",R.project_B,[a,b,a],null,{key:"D"}))],
 ["anchor_harmony",()=>ok(gradeHarmony("anchor_harmony",R.anchor_harmony,harm))],
 ["anchor_final_constraint",()=>bad(gradeHarmony("anchor_harmony",R.anchor_harmony,["C","F","G","Am"]))],
 ["two_maps_multiple_solutions",()=>ok(gradeHarmony("two_harmony_maps",R.two_harmony_maps,[harm,["Am","F","G","C"]],"выбрал фон"))],
 ["same_maps_rejected",()=>bad(gradeHarmony("two_harmony_maps",R.two_harmony_maps,[harm,harm],"выбрал фон"))],
 ["arrangement_same_melody",()=>ok(gradeArrangement("arrangement_control",R.arrangement_control,arr1,arr2,{range:[40,60],twoHands:true}))],
 ["arrangement_tempo_change",()=>bad(gradeArrangement("arrangement_compare",R.arrangement_compare,arr1,{...arr2,bpm:60}))],
 ["arrangement_no_difference",()=>bad(gradeArrangement("arrangement_compare",R.arrangement_compare,arr1,arr1))],
 ["arrangement_range_required",()=>gradeArrangement("arrangement_control",R.arrangement_control,arr1,arr2).status==="not_verified"],
 ["cycle_chords",()=>ok(gradeCycle(R.blues_chords,ch,{voicings:cv}))],
 ["cycle_no_voicing",()=>gradeCycle(R.blues_chords,ch).status==="not_verified"],
 ["cycle_wrong_bar",()=>{const z=copy(ch);z.attacks[4].midi=cv.C;return bad(gradeCycle(R.blues_chords,z,{voicings:cv}))}],
 ["improv_correct",()=>ok(liveRun())],
 ["improv_wrong_note",()=>bad(liveRun(play([[61,0,500],[62,1000,1500],[64,3000,3500],[67,5000,6000]])))],
 ["improv_minimum_attacks",()=>bad(liveRun(play([[60,0,500],[62,1000,1500],[64,3000,3500]])))],
 ["improv_no_silence",()=>liveRun(play([[60,0,4000],[62,4000,8000],[64,8000,12000],[67,12000,16000]])).failures.includes("silence")],
 ["improv_overlap_union",()=>liveRun(play([[60,0,8000],[62,2000,3000],[64,7000,14000],[67,13000,16000]])).failures.includes("silence")],
 ["improv_release_after_end",()=>liveRun(play([[60,0,500],[62,1000,1500],[64,3000,3500],[67,15000,17000]])).failures.includes("outside_grid")],
 ["improv_internal_excluded",()=>bad(liveRun(play([[60,0,500],[62,1000,1500],[64,3000,3500],[67,5000,6000]],"internal_audio")))],
 ["improv_wrong_background",()=>liveRun(live,{harmony:harm}).status==="not_verified"],
 ["improv_pedal_unknown",()=>liveRun(live,{pedalOffVerified:false}).status==="not_verified"],
 ["improv_pedal_on",()=>bad(liveRun([...live,packet("cc",0,7000,{cc:64,value:127}),packet("cc",0,8000,{cc:64,value:0})]))],
 ["improv_disconnect",()=>liveRun([packet("disconnect",0,0)]).status==="aborted"],
 ["improv_uncalibrated",()=>liveRun(live,{timingCalibration:null}).status==="not_verified"],
 ["improv_capture_truncated",()=>liveRun(live,{captureEndMs:20000}).status==="not_verified"],
 ["project_A_final",()=>ok(gradeProjectA(R.project_A,S.get("110.2-N001"),"C"))&&bad(gradeProjectA(R.project_A,S.get("110.2-N001"),"Am"))],
 ["project_C_valid",()=>ok(gradeLive(R.project_C,play(Array.from({length:8},(_,i)=>[[60,63,65][i%3],i*4000,i*4000+500])),{...base,harmony:R.project_C.harmony},capture))],
 ["archive_original_immutable",()=>arch0.takes.length===0&&JSON.stringify(arch3.takes[0].raw)===JSON.stringify(raw)&&arch1.takes[0].playbackConfirmed===false],
 ["quantize_expected_grid",()=>JSON.stringify(preview.events.map(n=>[n.at,n.end]))===JSON.stringify([[0,480],[480,960],[960,1920]])],
 ["edit_requires_confirmation",()=>throws(()=>saveVersion(arch2,"x",preview,false,capture))],
 ["tampered_preview_rejected",()=>throws(()=>saveVersion(arch2,"x",{...preview,events:[]},true,capture))],
 ["duplicate_id_rejected",()=>throws(()=>saveTake(arch1,"one",raw,base,capture))],
 ["empty_take_not_complete",()=>saveTake(arch0,"empty",[],base,capture).takes[0].status==="incomplete"],
 ["single_note_not_complete",()=>saveTake(arch0,"single",play([[60,0,500]]),base,capture).takes[0].status==="incomplete"],
 ["incomplete_release_preserved",()=>{const a=saveTake(arch0,"lost",[packet("on",60,0)],base,capture);return a.takes[0].status==="incomplete"&&a.takes[0].raw.length===1}],
 ["record_workflow",()=>ok(gradeRecord(arch3,"one","edit"))&&!ok(gradeRecord(arch1,"one","edit"))],
 ["portfolio_save_without_midi",()=>{const r=gradeMetadata("portfolio",{title:"Пьеса",savedProject:true,explanation:"мой мотив",performanceStatus:"not_verified"},arch0);return ok(r)&&r.compositionSaved&&!r.performanceVerified}],
 ["portfolio_fake_take_rejected",()=>bad(gradeMetadata("portfolio",{title:"Пьеса",savedProject:true,explanation:"мой мотив",performanceStatus:"completed_take",takeId:"fake"},arch0))],
 ["expression_metadata",()=>ok(gradeMetadata("project_expression",{decisions:["тише в конце"]}))],
 ["no_taste_or_award",()=>liveRun().tasteScored===false&&liveRun().assessmentEnabled===false]
 ])test(results,name,fn);
 return {results,bank,examples};
}

const p=JSON.parse(readFileSync(new URL("./WORLD11_CREATIVE_PROFILES.json",import.meta.url),"utf8"));const r=runTests(p,api,capture);console.log(JSON.stringify(r,null,2));if([...r.results,...r.bank,...r.examples].some(x=>!x.pass))process.exitCode=1;
