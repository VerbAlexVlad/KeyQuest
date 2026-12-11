// Candidate-only metadata extraction. Node >=18, no dependencies.
import fs from 'node:fs';
import crypto from 'node:crypto';
function contextReview(bank,route,lines){
 const screenMap=new Map(route.lessons.flatMap(l=>l.screens.map(s=>[s.id,{...s,lesson:l.id}])));
 const entries=[];
 for(const e of bank.bank){
   const line=lines[e.source.line-1],raw=e.source.raw,col=e.source.column-1;
   if(line.slice(col,col+raw.length)!==raw)throw Error("source anchor mismatch "+e.id);
   // Ignore quoted score bodies while retaining their positions.
   const prose=line.replace(/`[^`]*`/g,m=>" ".repeat(m.length));
   const sc=screenMap.get(e.screen);
   const screenHeading=lines[sc.line-1];
   const meterEvidence=[...prose.matchAll(/(?<![\d/])([23456789]|1[012])\/(2|4|8|16)(?![\d/])/g)].map(m=>({meter:[+m[1],+m[2]],column:m.index+1,sourceLine:e.source.line,text:m[0]}));
   // Ratios can be mastery thresholds. Do not treat them as explicit meters without a musical cue.
   const qualified=meterEvidence.filter(m=>{
     const x=prose.slice(Math.max(0,m.column-35),m.column+22);
     return /(?:размер|такт|дол[ияей]|ритм|метр|в\s+|партитур|скрипичн|басов|запис[ьи]|темп|BPM)/i.test(x)||/^\s*[,;.]?\s*(?:темп|четверть|BPM)/i.test(prose.slice(m.column-1+m.text.length));
   });
   const lengths=e.mode==="timed"?e.measures.map(bar=>bar.reduce((a,x)=>a+x.duration,0)):[];
   const compatible=qualified.filter(m=>lengths.length&&lengths.every(t=>t===1920*m.meter[0]/m.meter[1]));
   const distinct=[...new Set(compatible.map(m=>m.meter.join("/")))];
   let meterStatus=e.meter?"explicit_in_score":e.mode==="free"?"not_applicable_free":distinct.length===1?"candidate_same_line":distinct.length>1?"ambiguous_same_line":"unresolved";
   let candidate=distinct.length===1?compatible[0].meter:null;
   // All automatic assignments remain hypotheses, not scoring metadata.
   const before=line.slice(0,col).replace(/`[^`]*`/g,m=>" ".repeat(m.length)).replace(/`$/,"").trimEnd();
   const partMatch=/(?:^|[\s;,.])((?:RH|LH)(?:\s+[AB])?|верх(?:няя партия)?|низ(?:кая партия)?|фон|мелодия|бас)\s*[:=]?\s*$/i.exec(before);
   let partHint=partMatch?.[1]||null;
   const tempoEvidence=[...prose.matchAll(/(?:четверть(?:\s+с\s+точкой)?\s*=\s*(\d{2,3})(?:[–-](\d{2,3}))?|(?:темп(?:\s+четверть(?:\s+с\s+точкой)?)?\s*[:=]?\s*)(\d{2,3})(?:[–-](\d{2,3}))?|(\d{2,3})(?:[–-](\d{2,3}))?\s*BPM)/gi)].map(m=>({text:m[0],column:m.index+1,sourceLine:e.source.line}));
   entries.push({id:e.id,screen:e.screen,sourceLine:e.source.line,sourceColumn:e.source.column,barTicks:lengths,meterStatus,explicitMeter:e.meter,meterCandidate:candidate,meterEvidence,qualifiedMeterEvidence:qualified,partHint,tempoEvidence,assessmentStatus:"unreviewed_not_scorable"});
 }
 // A source-confirmed demonstration, not a mastery criterion.
 const first=entries.find(x=>x.id==="001.01-N001");
 first.meterStatus="manual_source_confirmed";first.meterCandidate=[4,4];first.manual={meter:[4,4],tempo:{bpm:60,unit:"quarter"},role:"demo",evidence:"001.01, line 223; developer-only music, not scored"};
 return {schemaVersion:"0.2.0",curriculumBlob:bank.curriculumBlob,status:"context_review_candidates_not_assessment_metadata",entries,summary:{records:entries.length,byMeterStatus:entries.reduce((a,e)=>(a[e.meterStatus]=(a[e.meterStatus]||0)+1,a),{}),withPartHint:entries.filter(e=>e.partHint).length,withTempoEvidence:entries.filter(e=>e.tempoEvidence.length).length}};
}
const [source,routeFile,bankFile,out]=process.argv.slice(2);
if(!out)throw Error('Usage: node review-note-context.mjs CURRICULUM.md ROUTE.json NOTE_BANK.json NOTE_CONTEXT.json');
const bytes=fs.readFileSync(source), sha=crypto.createHash('sha1').update('blob '+bytes.length).update(Buffer.from([0])).update(bytes).digest('hex');
const route=JSON.parse(fs.readFileSync(routeFile,'utf8')),bank=JSON.parse(fs.readFileSync(bankFile,'utf8'));if(sha!==bank.curriculumBlob||sha!==route.curriculum_git_blob)throw Error('source mismatch');
const result=contextReview(bank,route,bytes.toString('utf8').split('\n'));fs.writeFileSync(out,JSON.stringify(result)+'\n');console.log(result.summary);
