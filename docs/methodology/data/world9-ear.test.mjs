import {readFileSync} from "node:fs";
import * as api from "./world9-ear.mjs";
import * as rhythm from "./world8-rhythm.mjs";
import {capture} from "./world7-expression.mjs";
function runTests(profiles,tasks,api,rhythm,capture){
 const {newSession,transition,publicView,responseWindow,exactSequence,freeResponse,gradeBatch,parseNotation,checkDictation,referenceInput,compileControls}=api,results=[],dictation=[],controlChecks=[],timed=[];
 const test=(arr,name,fn)=>{try{arr.push({name,pass:!!fn()})}catch(e){arr.push({name,pass:false,error:String(e)})}},throws=fn=>{try{fn();return false}catch{return true}};
 const sm=new Map(profiles.scoreProfiles.map(s=>[s.id,s])),controls=compileControls(profiles,tasks,rhythm),get=id=>controls.find(c=>c.taskId===id);
 const cfg={id:"090.2",stages:[{id:"pitch",limit:2},{id:"rhythm",limit:2},{id:"timed",limit:2}]};
 const advance=(s,t=1000,answer=[60])=>{s=transition(s,{type:"play",now:t});s=transition(s,{type:"complete",now:t+100,token:s.playToken});s=transition(s,{type:"respond",now:t+100+(s.config.stages[s.stage].silenceMs??0)});return transition(s,{type:"submit",now:t+101+(s.config.stages[s.stage].silenceMs??0),answer})};
 const s0=newSession(cfg),s1=advance(s0),s2=advance(s1,2000),s3=advance(s2,3000);
 const ref=sm.get("088A.1-N001"),input=referenceInput(ref,"C","treble","rhythm"),clone=x=>JSON.parse(JSON.stringify(x));
 const tied=clone(input);tied.bars[0].splice(2,1,{duration:"q",tieTo:true},{duration:"q",tieFrom:true});
 const reattack=clone(tied);delete reattack.bars[0][2].tieTo;delete reattack.bars[0][3].tieFrom;
 const g=sm.get("089B.4-N002"),gi=referenceInput(g,"G"),wrongKey=referenceInput(g,"C"),enh=clone(gi);enh.bars[1][0]={duration:"q",letter:"G",octave:4,sign:"b"};const badEnh=clone(enh);enh.bars[1][1].sign="n";
 const ID={device:"k",channel:0,clockId:"mono"},base={...ID,attemptId:"a",generation:"g",captureStartMs:0,captureEndMs:90000,startMs:10000,bpm:50,connected:true,keysReleased:true,pedalInitiallyOff:true,captureContinuous:true,hardwareRhythmOff:true,loopbackExcluded:true,pedalOffVerified:true,audioClockVerified:true,timingCalibration:{...ID,status:"reference_candidate",approved:true,referenceKind:"measured_same_clock",offsetMs:20,maxDeviationMs:1,sampleCount:12}};
 const packet=(type,n,t,ingress="physical_usb")=>({attemptId:"a",generation:"g",ingress,event:{...ID,type,note:n,velocity:70,tMs:10020+t}});
 const play=(ns,ingress)=>ns.flatMap((n,i)=>[packet("on",n,i*300,ingress),packet("off",n,i*300+200,ingress)]);
 for(const c of controls)test(controlChecks,c.taskId,()=>c.cards.length>0&&c.minCorrect<=c.cards.length&&c.assessmentEnabled===false);
 for(const c of controls.filter(c=>c.kind==="classification"||c.kind==="free_sequence"))test(controlChecks,c.taskId+" exact batch",()=>gradeBatch(c.cards,c.cards.map(x=>({id:x.id,answer:x.answer,eligible:true})),c).status==="passed_candidate");
 for(const c of controls.filter(c=>c.kind==="timed"))for(const p of c.cards)test(timed,p.id,()=>{const e=p.plan.expected.flatMap(a=>{const t=a.at/p.plan.pulseTicks*60000/p.bpm,d=a.duration/p.plan.pulseTicks*60000/p.bpm*.95;return [packet("on",a.note,t),packet("off",a.note,t+d)]}).sort((a,b)=>a.event.tMs-b.event.tMs);return rhythm.evaluate(p.plan,e,{...base,bpm:p.bpm},capture).status==="passed_candidate"});
 for(const s of profiles.scoreProfiles.filter(s=>s.answerViews.pitchSequence))test(dictation,s.id,()=>checkDictation(s,referenceInput(s),{key:"C",clef:"treble"}).status==="passed_candidate");
 const batch=get("084A.4-T01"),answers=batch.cards.map(x=>({id:x.id,answer:x.answer,eligible:true})),weak=get("085.4-T01"),weakAnswers=weak.cards.map((x,i)=>({id:x.id,answer:i===0?"wrong":x.answer,eligible:true}));
 for(const [name,fn] of [
 ["session_hides_answers",()=>!JSON.stringify(publicView(s1)).includes("answer")&&!publicView(s1).canReveal],
 ["stage1_locked",()=>s1.locked.length===1&&s1.stage===1&&s1.status==="ready"],
 ["stage2_locked_no_reveal",()=>s2.locked.length===2&&!publicView(s2).canReveal],
 ["stage3_unlocks",()=>s3.locked.length===3&&publicView(s3).canReveal],
 ["cannot_resubmit",()=>throws(()=>transition(s3,{type:"submit",now:4000,answer:[]}))],
 ["no_response_before_play",()=>throws(()=>transition(s0,{type:"respond",now:1}))],
 ["stale_audio_callback",()=>throws(()=>transition(transition(s0,{type:"play",now:1}),{type:"complete",now:2,token:0}))],
 ["stop_not_full_play",()=>{const s=transition(transition(s0,{type:"play",now:1}),{type:"stop",now:2,token:1});return s.counts[0].completed===0&&s.counts[0].partial===1}],
 ["third_start_practice",()=>{let s=s0;for(let i=0;i<2;i++){s=transition(s,{type:"play",now:i*10});s=transition(s,{type:"stop",now:i*10+1,token:s.playToken})}return transition(s,{type:"play",now:20}).practiceOnly}],
 ["silence_5_seconds",()=>{let s=newSession({id:"memory",stages:[{id:"m",limit:2,silenceMs:5000}]});s=transition(s,{type:"play",now:1});s=transition(s,{type:"complete",now:100,token:1});return throws(()=>transition(s,{type:"respond",now:5099}))&&transition(s,{type:"respond",now:5100}).status==="responding"}],
 ["interrupt_not_failure",()=>transition(s1,{type:"interrupt",now:2000,reason:"disconnect"}).status==="aborted"],
 ["hint_practice_only",()=>transition(s0,{type:"hint",now:0}).practiceOnly],
 ["response_window_only",()=>responseWindow(s0)===null&&responseWindow(transition(transition(transition(s0,{type:"play",now:1}),{type:"complete",now:2,token:1}),{type:"respond",now:3})).openedAt===3],
 ["class_threshold_not_total_only",()=>{const a=answers.map((x,i)=>i<2?{...x,answer:"wrong"}:x);return gradeBatch(batch.cards,a,batch).correct===8&&gradeBatch(batch.cards,a,batch).status==="failed"}],
 ["weak_class_retest",()=>gradeBatch(weak.cards,weakAnswers,weak).status==="retest_required"],
 ["practice_answer_not_credit",()=>gradeBatch(batch.cards,answers.map((x,i)=>i===0?{...x,eligible:false}:x),batch).status==="not_verified"],
 ["unknown_card_rejected",()=>throws(()=>gradeBatch(batch.cards,[{id:"bogus",answer:"m2"}],batch))],
 ["free_sequence_order",()=>exactSequence([60,64,62],[60,62,64]).firstMismatch===1],
 ["free_octave_not_equal",()=>!exactSequence([60],[72]).ok],
 ["free_repeat_correct",()=>freeResponse([60,60],play([60,60]),base,capture).ok],
 ["free_internal_ignored",()=>!freeResponse([60],play([60],"internal_audio"),base,capture).ok],
 ["free_overlap_rejected",()=>!freeResponse([60,64],[packet("on",60,0),packet("on",64,10),packet("off",60,100),packet("off",64,110)],base,capture).ok],
 ["equivalent_tie_accepted",()=>checkDictation(ref,tied,{mode:"rhythm"}).rhythmOK],
 ["reattack_not_equivalent",()=>!checkDictation(ref,reattack,{mode:"rhythm"}).rhythmOK],
 ["underfilled_bar_rejected",()=>{const x=clone(input);x.bars[0].pop();return !checkDictation(ref,x,{mode:"rhythm"}).structureOK}],
 ["overfilled_bar_rejected",()=>{const x=clone(input);x.bars[0].push({duration:"q",rest:true});return !checkDictation(ref,x,{mode:"rhythm"}).structureOK}],
 ["correct_key_implicit_sharp",()=>checkDictation(g,gi,{key:"G",clef:"treble"}).notationOK],
 ["wrong_key_sound_correct_separate",()=>{const r=checkDictation(g,wrongKey,{key:"G"});return r.soundOK&&!r.notationOK}],
 ["enharmonic_sound_correct_spelling_wrong",()=>{const r=checkDictation(g,enh,{key:"G"});return r.soundOK&&!r.spellingOK}],
 ["accidental_persists_until_cancelled",()=>!checkDictation(g,badEnh,{key:"G"}).pitchOK],
 ["wrong_pitch_keeps_rhythm",()=>{const x=clone(gi);x.bars[0][1].letter="C";return checkDictation(g,x,{key:"G"}).rhythmOK&&!checkDictation(g,x,{key:"G"}).pitchOK}],
 ["wrong_clef_separate",()=>checkDictation(g,{...gi,clef:"bass"},{key:"G",clef:"treble"}).soundOK&&!checkDictation(g,{...gi,clef:"bass"},{key:"G",clef:"treble"}).notationOK],
 ["cross_bar_tie_valid",()=>{const s=sm.get("088B.4-N005");return checkDictation(s,referenceInput(s,"C","treble","rhythm"),{mode:"rhythm"}).rhythmOK}],
 ["dangling_tie_rejected",()=>{const x=clone(input);x.bars[0][2].tieTo=true;return !checkDictation(ref,x,{mode:"rhythm"}).structureOK}],
 ["triplet_160",()=>{const s=sm.get("088B.4-N003");return parseNotation(referenceInput(s)).attacks[0].duration===160}],
 ["6_8_not_3_4",()=>{const s=sm.get("088B.4-N004"),x=referenceInput(s);x.meter=[3,4];return !checkDictation(s,x).rhythmOK}],
 ["no_award",()=>s3.assessmentEnabled===false&&checkDictation(g,gi).assessmentEnabled===false],
 ["response_window_invalidated_by_replay",()=>{let s=transition(transition(transition(s0,{type:"play",now:1}),{type:"complete",now:2,token:1}),{type:"respond",now:3});return responseWindow(transition(s,{type:"play",now:4}))===null}],
 ["clock_cannot_go_backwards",()=>throws(()=>transition(s1,{type:"play",now:10}))]
 ])test(results,name,fn);
 return {results,dictation,controlChecks,timed,controls};
}
const read=name=>JSON.parse(readFileSync(new URL(name,import.meta.url),"utf8"));
const report=runTests(read("./WORLD9_EAR_DICTATION_PROFILES.json"),read("./LESSON_081_090_TASK_MAP.json").tasks,api,rhythm,capture);console.log(JSON.stringify(report,null,2));if([...report.results,...report.dictation,...report.controlChecks,...report.timed].some(x=>!x.pass))process.exitCode=1;
