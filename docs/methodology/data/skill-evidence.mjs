// Candidate evidence coverage only; this does not evaluate raw MIDI or grant mastery.
const req=(ok,msg)=>{if(!ok)throw Error(msg)};
const candidate=new Set(["knowledge_candidate","retention_candidate","independent_candidate","interaction_candidate"]);
export function summarizeEvidence(map, attempts){
 req(map?.status==="candidate_evidence_map_not_runtime"&&Array.isArray(attempts),"invalid input");
 const tasks=new Map(map.rows.map(t=>[t.task,t]));
 const ids=new Set(), accepted=new Map(), rejected=[];
 for(const a of attempts){
  req(typeof a.id==="string"&&a.id.length>0&&!ids.has(a.id),"duplicate or invalid attempt");
  ids.add(a.id);const t=tasks.get(a.task);
  req(t,"unknown task");
  req(Array.isArray(a.components)&&new Set(a.components.map(c=>c.id)).size===a.components.length&&a.components.every(c=>t.components.includes(c.id)&&["pass","fail","not_checked","not_supported"].includes(c.status)),"unknown or invalid component");
  let why=null;
  if(a.trustedAdapter!==true)why="unverified_adapter";
  else if(a.complete!==true||a.interrupted!==false)why="incomplete";
  else if(a.responseLocked!==true)why="unlocked_response";
  else if(candidate.has(t.role)){
   const expected=["independent_candidate","retention_candidate"].includes(t.role)?"student_midi":t.role==="interaction_candidate"?"app_interaction":"locked_answer";
   if(a.inputKind!==expected)why="wrong_input_kind";
   else if(a.targetHints!==false)why="assisted";
   else if(t.role==="independent_candidate"&&a.fresh!==true)why="prior_or_unknown_exposure";
  }else if(t.role==="self_report"){
   if(a.inputKind!=="self_report")why="wrong_input_kind";
  }else why="non_evidence_role";
  if(why){rejected.push({id:a.id,task:a.task,reason:why});continue;}
  if(!accepted.has(a.task))accepted.set(a.task,[]);
  accepted.get(a.task).push(a);
 }
 const skills=map.skills.map(k=>{
  const groups=new Map();
  for(const e of k.requiredEvidence){if(!groups.has(e.task))groups.set(e.task,[]);groups.get(e.task).push(e.component);}
  const parts=[...groups].map(([task,components])=>{
   const eligible=accepted.get(task)??[];
   // All components of one task must be satisfied in the same attempt, not assembled from failed takes.
   const pass=eligible.some(a=>components.every(id=>a.components.some(c=>c.id===id&&c.status==="pass")));
   const observed=eligible.some(a=>a.components.some(c=>components.includes(c.id)&&["pass","fail"].includes(c.status)));
   const unsupported=eligible.some(a=>a.components.some(c=>components.includes(c.id)&&c.status==="not_supported"));
   return {task,components,status:pass?"candidate_pass":observed?"needs_review":unsupported?"not_supported":"not_checked"};
  });
  const complete=parts.length>0&&parts.every(p=>p.status==="candidate_pass");
  let status=k.policy==="project_status_only"?"project_status_only":k.policy==="self_report_only"?(complete?"self_report_recorded":parts.some(p=>p.status==="not_supported")?"not_supported":"self_report_pending"):k.coverageGap?"coverage_gap":complete?"candidate_coverage_met":parts.some(p=>p.status==="needs_review")?"needs_review":parts.some(p=>p.status==="not_supported")?"not_supported":"not_checked";
  return {skill:k.id,status,parts,coverageGap:k.coverageGap,credit:false};
 });
 return {skills,rejected,credit:false};
}
