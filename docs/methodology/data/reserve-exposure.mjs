// KeyQuest 0.29.3. Reference journal; a trusted persistent adapter is still required.
// Selection is deterministic for testing. No result or mastery is awarded.
const need=(ok,msg)=>{if(!ok)throw Error(msg)};
const clone=x=>JSON.parse(JSON.stringify(x));
const norm=(a,kind)=>a.map(n=>n-(kind==="echo"?a[0]:Math.floor(a[0]/12)*12)).join(",");
const contains=(a,b,kind)=>a.length<=b.length&&b.some((_,i)=>i+a.length<=b.length&&norm(a,kind)===norm(b.slice(i,i+a.length),kind));
function containsExposure(a,b){
 if(a.id===b.id)return true;
 if(!a.notes?.length||!b.notes?.length)return false;
 const kind=a.slot==="echo"||b.slot==="echo"?"echo":"pitch";
 return contains(a.notes,b.notes,kind);
}
function conflicts(a,b){
 if(a.id===b.id)return true;
 if(!a.notes?.length||!b.notes?.length)return false;
 const kind=a.slot==="echo"||b.slot==="echo"?"echo":"pitch";
 return contains(a.notes,b.notes,kind)||contains(b.notes,a.notes,kind);
}
export function compileReserves(book){
 need(book?.version==="0.29.3"&&book.assessmentEnabled===false,"invalid catalog");
 const variants=new Map(book.entries.map(x=>[x.id,x]));
 need(variants.size===book.entries.length,"duplicate variants");
 const sources=new Map();
 for(const x of book.sourceInventory){need(!sources.has(x.id)&&!variants.has(x.id),"duplicate material ID");sources.set(x.id,x);}
 const review=new Map(book.review.map(x=>[x.id,x]));
 for(const v of variants.values()){need(v.assessmentEnabled===false&&["independent","retention"].includes(v.mode),"invalid variant");if(v.mode==="independent")need(review.has(v.id)&&v.notes?.length,"missing review");}
 return {version:book.version,variants,sources,review};
}
function material(c,id){return c.variants.get(id)??c.sources.get(id)}
function eligible(c,state,v){
 if(v.mode!=="independent")return {eligible:true,fresh:false,reason:"retention_only"};
 if(state.coverage!=="verified_complete")return {eligible:false,fresh:false,reason:"unknown_legacy_history"};
 if(c.review.get(v.id)?.decision!=="candidate_no_match_in_checked_scope")return {eligible:false,fresh:false,reason:"prior_source_match_review"};
 if(state.exposed.some(id=>containsExposure(v,material(c,id))))return {eligible:false,fresh:false,reason:"prior_exposure"};
 return {eligible:true,fresh:true,reason:"candidate_fresh"};
}
export function newJournal(c,{profileId,coverage}){
 need(typeof profileId==="string"&&profileId.length>0&&["unknown_legacy_history","verified_complete"].includes(coverage),"invalid genesis");
 return {version:c.version,profileId,coverage,events:[]};
}
// Rebuild rather than trust cached fresh/exposed flags. A storage adapter must enforce
// per-profile atomic append, source/version identity, and provenance of genesis.
export function replayJournal(c,j){
 need(j.version===c.version&&typeof j.profileId==="string"&&j.profileId.length>0&&["unknown_legacy_history","verified_complete"].includes(j.coverage)&&Array.isArray(j.events),"invalid journal");
 const s={coverage:j.coverage,exposed:[],active:null,attempts:[],seenIds:new Set()};
 const expose=id=>{if(!s.exposed.includes(id))s.exposed.push(id)};
 for(const [i,e] of j.events.entries()){
  need(e.seq===i+1&&typeof e.id==="string"&&e.id.length>0&&!s.seenIds.has(e.id),"event order or duplicate ID");s.seenIds.add(e.id);
  if(e.kind==="expose"){
   need(material(c,e.materialId)&&["practice","demo","preview","feedback","imported"].includes(e.surface),"invalid external exposure");
   expose(e.materialId);
   if(s.active)s.active.invalidated=true;
  }else if(e.kind==="start"){
   need(!s.active&&Array.isArray(e.variantIds)&&e.variantIds.length>0&&new Set(e.variantIds).size===e.variantIds.length,"invalid start");
   const vs=e.variantIds.map(id=>c.variants.get(id));
   need(vs.every(v=>v&&v.task===e.task&&v.slot===e.slot&&v.mode===e.mode),"invalid selection");
   need(e.slot==="echo"?vs.length===2:vs.length===1,"invalid batch size");
   need(vs.every(v=>eligible(c,s,v).eligible),"not eligible");
   need(vs.every((v,i)=>vs.slice(0,i).every(x=>!conflicts(v,x))),"overlapping batch");
   s.active={id:e.id,task:e.task,slot:e.slot,mode:e.mode,variantIds:[...e.variantIds],fresh:e.mode==="independent",invalidated:false,presentations:[],audioCounts:{}};
   // Burn before first rendering, even if the learner cancels or the app crashes.
   for(const v of vs)expose(v.id);
  }else if(e.kind==="present"){
   const a=s.active;need(a&&a.id===e.attemptId&&a.variantIds.includes(e.materialId),"presentation outside attempt");
   const allowed=a.slot==="echo"?["audio","start_pitch"]:a.mode==="retention"?["question"]:["score"];
   need(allowed.includes(e.surface),"forbidden answer-revealing presentation");
   if(e.surface==="audio"){const n=(a.audioCounts[e.materialId]??0)+1;need(n<=2,"audio replay limit");a.audioCounts[e.materialId]=n;}
   a.presentations.push({materialId:e.materialId,surface:e.surface});
  }else if(e.kind==="finish"){
   const a=s.active;need(a&&a.id===e.attemptId&&["locked","aborted","interrupted"].includes(e.outcome),"invalid finish");
   const shown=a.variantIds.every(id=>a.slot==="echo"?["audio","start_pitch"].every(surface=>a.presentations.some(p=>p.materialId===id&&p.surface===surface)):a.presentations.some(p=>p.materialId===id));
   s.attempts.push({id:a.id,task:a.task,slot:a.slot,mode:a.mode,variantIds:a.variantIds,outcome:e.outcome,freshCandidate:a.fresh&&shown&&!a.invalidated&&e.outcome==="locked",presented:shown,credit:false});s.active=null;
  }else throw Error("unknown event");
 }
 return {coverage:s.coverage,exposed:s.exposed,active:s.active,attempts:s.attempts,credit:false};
}
export function selectReserve(c,j,{task,slot="main"}){
 const s=replayJournal(c,j);
 if(s.active)return {status:"active_attempt",variantIds:[],credit:false};
 const options=[...c.variants.values()].filter(v=>v.task===task&&v.slot===slot);
 const eligibleVariants=options.filter(v=>eligible(c,s,v).eligible);
 const independent=eligibleVariants.filter(v=>v.mode==="independent");
 const pool=options.some(v=>v.mode==="independent")?independent:eligibleVariants;
 let selected=[];
 if(slot==="echo"){outer:for(let i=0;i<pool.length;i++)for(let k=i+1;k<pool.length;k++)if(!conflicts(pool[i],pool[k])){selected=[pool[i],pool[k]];break outer;}}
 else if(pool.length)selected=[pool[0]];
 return {status:selected.length?(selected[0].mode==="independent"?"candidate_fresh":"retention_only"):options.length?"no_eligible_reserve":"unknown_slot",variantIds:selected.map(x=>x.id),mode:selected[0]?.mode??null,reasons:options.map(v=>({id:v.id,...eligible(c,s,v)})),credit:false};
}
export function appendEvent(c,j,event){
 need(!Object.hasOwn(event,"seq"),"caller must not assign sequence");
 const next={...clone(j),events:[...clone(j.events),{...clone(event),seq:j.events.length+1}]};
 replayJournal(c,next);
 return next;
}
export function beginReserve(c,j,request,id){
 const selection=selectReserve(c,j,request);
 if(!selection.variantIds.length)return {journal:j,selection};
 return {journal:appendEvent(c,j,{id,kind:"start",task:request.task,slot:request.slot??"main",mode:selection.mode,variantIds:selection.variantIds}),selection};
}
export function evaluateQuizCandidate(variant,firstAnswers){
 need(variant.type==="quiz"&&variant.assessmentEnabled===false,"not a candidate quiz");
 const items=variant.payload.items,known=new Set(items.map(x=>x.id));
 need(Array.isArray(firstAnswers)&&new Set(firstAnswers.map(a=>a.id)).size===firstAnswers.length&&firstAnswers.every(a=>known.has(a.id)&&Number.isInteger(a.choice)&&a.choice>=0&&a.choice<3),"invalid first answers");
 const scored=items.map(x=>({id:x.id,component:x.component,correct:firstAnswers.find(a=>a.id===x.id)?.choice===x.correct,answered:firstAnswers.some(a=>a.id===x.id)}));
 const components=variant.criteria.requiredComponents.map(id=>({id,confirmed:scored.some(a=>a.component===id&&a.correct)}));
 const complete=scored.every(a=>a.answered),correct=scored.filter(a=>a.correct).length;
 return {complete,correct,total:items.length,seriesPass:complete&&correct>=variant.criteria.minCorrect,coveragePass:complete&&correct>=variant.criteria.minCorrect&&components.every(x=>x.confirmed),components,credit:false};
}
