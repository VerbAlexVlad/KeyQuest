// Reference prototype, not Android; trusted adapter must validate approval and evaluator outputs.
function initial(legacy={}){
 return {schema:1,revision:"17.0",lesson:"001",cursor:1,seen:[],theory:{first:null,corrections:[],passed:false},practice:{distinctC:false,motive:false},selfCheck:null,diagnostic:"unknown",legacyArchive:legacy,attempt:null,usedFamilies:[],results:[],nextAttempt:1};
}

function transition(s,e){
 s=JSON.parse(JSON.stringify(s)); const assert=(ok,msg)=>{if(!ok)throw Error(msg)};
 const addSeen=n=>{if(!s.seen.includes(n))s.seen.push(n);s.seen.sort((a,b)=>a-b)};
 const close=(status,reason)=>{if(s.attempt){s.results.push({...s.attempt,status,reason});s.attempt=null}};
 switch(e.type){
 case "screen_done":
   assert(Number.isInteger(e.screen)&&e.screen>=1&&e.screen<=12,"invalid screen");
   assert(e.screen<=s.cursor,"cannot skip");
   addSeen(e.screen);if(e.screen===s.cursor)s.cursor=Math.min(12,s.cursor+1);break;
 case "diagnostic":
   assert(["connected","unavailable","disconnected"].includes(e.status),"bad diagnostic");
   s.diagnostic=e.status;if(e.status!=="connected")close("aborted","connection_lost");break;
 case "quiz_first":
   assert(s.cursor>=11&&s.theory.first===null,"first quiz immutable");
   assert(Array.isArray(e.correct)&&e.correct.length===5&&e.correct.every(x=>typeof x==="boolean"),"invalid quiz");
   s.theory.first=e.correct.slice();
   s.theory.passed=e.correct.every(Boolean);break;
 case "quiz_correct":
   assert(s.theory.first!==null&&Number.isInteger(e.index)&&e.index>=0&&e.index<5&&s.theory.first[e.index]===false,"invalid correction");
   assert(typeof e.correct==="boolean","invalid correction answer");
   // A delayed correction from the first attempt must never revoke a completed theory result.
   if(s.theory.passed)break;
   if(e.correct&&!s.theory.corrections.includes(e.index))s.theory.corrections.push(e.index);
   s.theory.passed=s.theory.first.filter(Boolean).length>=4&&s.theory.first.every((x,i)=>x||s.theory.corrections.includes(i));break;
 case "quiz_retry":
   assert(s.cursor>=11&&s.theory.first!==null&&!s.theory.passed,"not eligible");
   assert(Array.isArray(e.correct)&&e.correct.length===5&&e.correct.every(x=>typeof x==="boolean"),"invalid retry");
   // A retry is remediation, not a new independent first attempt.
   s.results.push({kind:"quiz_retry",correct:e.correct.slice(),status:e.correct.every(Boolean)?"remediated":"needs_review"});
   if(e.correct.every(Boolean))s.theory.passed=true;break;
 case "self_check":
   assert(e.value==="comfortable"||e.value==="stop"||e.value==="not_reported","bad self check");s.selfCheck=e.value;break;
 case "start_control":
   assert(s.cursor>=11&&!s.attempt&&s.diagnostic==="connected","not ready");
   assert(["distinctC","motive"].includes(e.kind),"bad control");
   assert(typeof e.family==="string"&&e.family.length>0&&typeof e.variant==="string"&&e.variant.length>0,"missing content identity");
   assert(e.approved===true,"unapproved variant");
   const mode=e.kind==="distinctC"?"retention":"independent";
   if(mode==="retention")assert(e.family==="find-two-distinct-c","invalid retention family");
   else {assert(e.family!=="find-two-distinct-c","wrong family for motive");assert(!s.usedFamilies.includes(e.family),"already exposed");s.usedFamilies.push(e.family);}
   // Persist independent reservation atomically before showing content. Retention uses the same skill family on every attempt.
   s.attempt={id:s.nextAttempt++,kind:e.kind,mode,family:e.family,variant:e.variant};break;
 case "start_rehearsal":
   assert(s.cursor>=11&&!s.attempt&&s.diagnostic==="connected","not ready");
   assert(typeof e.family==="string"&&e.family.length>0&&e.family!=="find-two-distinct-c"&&typeof e.variant==="string"&&e.variant.length>0,"invalid motive");
   if(!s.usedFamilies.includes(e.family))s.usedFamilies.push(e.family);
   s.attempt={id:s.nextAttempt++,kind:"motive",mode:"rehearsal",family:e.family,variant:e.variant};break;
 case "exposure":
   assert(typeof e.family==="string"&&e.family.length>0,"missing family");if(!s.usedFamilies.includes(e.family))s.usedFamilies.push(e.family);
   if(s.attempt&&s.attempt.family===e.family)close("aborted","answer_exposed");break;
 case "finish_control":
   assert(s.attempt&&e.id===s.attempt.id&&s.diagnostic==="connected","stale or absent attempt");
   assert(["passed","failed","incomplete","aborted","range_limited","not_verified","invalid_input"].includes(e.result),"bad result");
   if(e.result==="passed"&&s.attempt.mode!=="rehearsal")s.practice[s.attempt.kind]=true;
   close(e.result,"evaluator_result");break;
 case "cancel_control":
   assert(s.attempt&&e.id===s.attempt.id,"stale or absent attempt");
   assert(["page_exit","midi_reset","focus_lost","device_changed","user_cancel"].includes(e.reason),"invalid cancel reason");
   close("aborted",e.reason);if(e.reason==="device_changed"||e.reason==="midi_reset")s.diagnostic="unknown";break;
 case "restore":
   close("aborted","process_restart");s.diagnostic="unknown";break;
 default: throw Error("unknown event");
 } return s;
}

function summary(s){
 return {theory:s.theory.passed?"passed":"pending",physical:s.practice.distinctC&&s.practice.motive?"passed":"not_verified",fingerTechnique:"self_report_only",completed:s.seen.length===12&&s.theory.passed&&s.practice.distinctC&&s.practice.motive,theoryRouteOpen:s.seen.length===12&&s.theory.passed};
}

function runTests(){
 const ready=()=>{let s=initial({legacyCursor:8});for(let i=1;i<=10;i++)s=transition(s,{type:"screen_done",screen:i});return s};
 const connected=()=>transition(ready(),{type:"diagnostic",status:"connected"});
 const start=(s,kind="motive",family="f1")=>transition(s,{type:"start_control",kind,family:kind==="distinctC"?"find-two-distinct-c":family,variant:"v1",approved:true});
 const fin=(s,result="passed")=>transition(s,{type:"finish_control",id:s.attempt.id,result});
 const quiz=(s,correct=[true,true,true,true,true])=>transition(s,{type:"quiz_first",correct});
 const end=s=>[11,12].reduce((x,screen)=>transition(x,{type:"screen_done",screen}),s);
 const cases=[
 ["legacy_is_not_mastery",()=>!summary(initial({cursor:8,passed:true})).completed],
 ["legacy_preserved",()=>initial({extra_1:true}).legacyArchive.extra_1],
 ["screen_order",()=>ready().cursor===11],
 ["skip_rejected",()=>{try{transition(initial(),{type:"screen_done",screen:4});return false}catch{return true}}],
 ["first_quiz_pass",()=>quiz(ready()).theory.passed],
 ["4_of_5_requires_correction",()=>!quiz(ready(),[true,true,false,true,true]).theory.passed],
 ["correction_pass",()=>transition(quiz(ready(),[true,true,false,true,true]),{type:"quiz_correct",index:2,correct:true}).theory.passed],
 ["3_of_5_not_pass_by_correction",()=>!transition(transition(quiz(ready(),[true,true,false,false,true]),{type:"quiz_correct",index:2,correct:true}),{type:"quiz_correct",index:3,correct:true}).theory.passed],
 ["retry_preserves_first",()=>{let s=transition(quiz(ready(),[false,false,false,true,true]),{type:"quiz_retry",correct:[true,true,true,true,true]});return s.theory.passed&&s.theory.first[0]===false}],
 ["no_midi_theory_route",()=>summary(end(quiz(ready()))).theoryRouteOpen&&!summary(end(quiz(ready()))).completed],
 ["diagnostic_no_credit",()=>!connected().practice.motive],
 ["control_requires_connection",()=>{try{start(ready());return false}catch{return true}}],
 ["unapproved_blocked",()=>{try{transition(connected(),{type:"start_control",kind:"motive",family:"f",variant:"v",approved:false});return false}catch{return true}}],
 ["family_reserved_before_display",()=>start(connected()).usedFamilies.includes("f1")],
 ["fail_no_credit",()=>!fin(start(connected()),"failed").practice.motive],
 ["range_limit_no_credit",()=>!fin(start(connected(),"distinctC"),"range_limited").practice.distinctC],
 ["incomplete_no_credit",()=>!fin(start(connected()),"incomplete").practice.motive],
 ["one_part_not_full",()=>summary(fin(start(connected()))).physical==="not_verified"],
 ["both_parts_pass",()=>summary(fin(start(fin(start(connected())),"distinctC","f2"))).physical==="passed"],
 ["disconnect_aborts",()=>{let s=transition(start(connected()),{type:"diagnostic",status:"disconnected"});return !s.attempt&&s.results[0].status==="aborted"&&!s.practice.motive}],
 ["restart_no_credit",()=>{let s=transition(start(connected()),{type:"restore"});return s.diagnostic==="unknown"&&s.results[0].status==="aborted"&&s.usedFamilies.includes("f1")}],
 ["same_family_rejected",()=>{try{start(fin(start(connected()),"failed"));return false}catch{return true}}],
 ["exposure_aborts",()=>transition(start(connected()),{type:"exposure",family:"f1"}).attempt===null],
 ["prior_exposure_rejected",()=>{try{start(transition(connected(),{type:"exposure",family:"f1"}));return false}catch{return true}}],
 ["stale_result_rejected",()=>{try{transition(start(connected()),{type:"finish_control",id:999,result:"passed"});return false}catch{return true}}],
 ["full_completion",()=>summary(end(quiz(fin(start(fin(start(connected())),"distinctC","f2"))))).completed],
 ["self_check_not_midi",()=>summary(transition(connected(),{type:"self_check",value:"comfortable"})).fingerTechnique==="self_report_only"],
 ["no_mutation",()=>{let s=initial();transition(s,{type:"screen_done",screen:1});return s.cursor===1&&s.seen.length===0}],
 ["retry_success_late_correct_is_noop",()=>{let s=transition(quiz(ready(),[false,false,false,true,true]),{type:"quiz_retry",correct:[true,true,true,true,true]});let t=transition(s,{type:"quiz_correct",index:0,correct:true});return t.theory.passed&&JSON.stringify(t)===JSON.stringify(s)}],
 ["retry_success_late_wrong_is_noop",()=>{let s=transition(quiz(ready(),[false,false,false,true,true]),{type:"quiz_retry",correct:[true,true,true,true,true]});return transition(s,{type:"quiz_correct",index:0,correct:false}).theory.passed}],
 ["corrected_success_late_wrong_is_noop",()=>{let s=transition(quiz(ready(),[true,true,false,true,true]),{type:"quiz_correct",index:2,correct:true});return transition(s,{type:"quiz_correct",index:2,correct:false}).theory.passed}],
 ["invalid_correction_type_rejected",()=>{try{transition(quiz(ready(),[true,true,false,true,true]),{type:"quiz_correct",index:2,correct:"true"});return false}catch{return true}}],
 ["failed_retry_not_passed",()=>!transition(quiz(ready(),[false,false,false,true,true]),{type:"quiz_retry",correct:[true,true,true,true,false]}).theory.passed],
 ["restart_preserves_remediation",()=>{let s=transition(quiz(ready(),[false,false,false,true,true]),{type:"quiz_retry",correct:[true,true,true,true,true]});return transition(s,{type:"restore"}).theory.passed}],
 ["cancel_reasons_abort",()=>["page_exit","midi_reset","focus_lost","device_changed","user_cancel"].every(reason=>{let s=start(connected());s=transition(s,{type:"cancel_control",id:s.attempt.id,reason});return !s.attempt&&!s.practice.motive&&s.results[0].reason===reason&&s.usedFamilies.includes("f1")&&(!["device_changed","midi_reset"].includes(reason)||s.diagnostic==="unknown")})],
 ["cancel_stale_rejected",()=>{try{transition(start(connected()),{type:"cancel_control",id:999,reason:"page_exit"});return false}catch{return true}}],
 ["late_result_after_cancel_rejected",()=>{let s=start(connected());let id=s.attempt.id;s=transition(s,{type:"cancel_control",id,reason:"focus_lost"});try{transition(s,{type:"finish_control",id,result:"passed"});return false}catch{return true}}],
 ["cancel_does_not_revoke_prior_pass",()=>{let s=start(fin(start(connected())),"distinctC","f2");s=transition(s,{type:"cancel_control",id:s.attempt.id,reason:"page_exit"});return s.practice.motive&&!s.practice.distinctC}],
 ["retention_retry_same_family",()=>{let s=fin(start(connected(),"distinctC"),"failed");s=fin(start(s,"distinctC"));return s.practice.distinctC&&s.results.every(r=>r.mode==="retention")&&!s.usedFamilies.includes("find-two-distinct-c")}],
 ["retention_after_range_limit",()=>fin(start(fin(start(connected(),"distinctC"),"range_limited"),"distinctC")).practice.distinctC],
 ["retention_after_disconnect",()=>{let s=start(connected(),"distinctC");s=transition(s,{type:"diagnostic",status:"disconnected"});s=transition(s,{type:"diagnostic",status:"connected"});return fin(start(s,"distinctC")).practice.distinctC}],
 ["retention_wrong_family_rejected",()=>{try{transition(connected(),{type:"start_control",kind:"distinctC",family:"fake",variant:"v",approved:true});return false}catch{return true}}],
 ["motive_cannot_use_retention_family",()=>{try{start(connected(),"motive","find-two-distinct-c");return false}catch{return true}}],
 ["rehearsal_pass_no_mastery",()=>{let s=transition(connected(),{type:"start_rehearsal",family:"f1",variant:"v1"});s=fin(s);return !s.practice.motive&&s.results[0].mode==="rehearsal"&&s.usedFamilies.includes("f1")}],
 ["rehearsal_consumes_independence",()=>{let s=fin(transition(connected(),{type:"start_rehearsal",family:"f1",variant:"v1"}));try{start(s);return false}catch{return true}}],
 ["rehearsal_never_revokes_prior_pass",()=>{let s=fin(start(connected()));s=transition(s,{type:"start_rehearsal",family:"f1",variant:"v1"});return fin(s,"failed").practice.motive}],
 ["rehearsal_requires_connection",()=>{try{transition(ready(),{type:"start_rehearsal",family:"f1",variant:"v1"});return false}catch{return true}}],
 ["retention_and_independent_separate",()=>{let s=fin(start(connected(),"distinctC"));s=fin(start(s));return s.results[0].mode==="retention"&&s.results[1].mode==="independent"&&summary(s).physical==="passed"}]

 ];
 return cases.map(([name,fn])=>{if(!fn())throw Error(name);return {name,passed:true}});
}
export {initial,transition,summary,runTests};
