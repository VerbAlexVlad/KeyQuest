// KeyQuest: deterministic draft note-bank extractor; Node.js >=18, no dependencies.
// Usage: node build-note-bank.mjs CURRICULUM.md ROUTE.json output-directory
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
function buildBank(text,route,sha){
 const ppq=480, dur={w:1920,h:960,q:480,e:240,s:120,t:160,de:360,dq:720,dh:1440};
 const pitch="[A-G](?:#|b)?-?\\d", chord=`(?:${pitch}(?:\\+${pitch})*|\\[${pitch}(?:\\+${pitch})*\\])`, note=`(?:${chord}|R)`, length="(?:dh|dq|de|w|h|q|e|s|t)";
 const midi=p=>{const m=/^([A-G])([#b]?)(-?\d)$/.exec(p);if(!m)throw Error("pitch");const n=(+m[3]+1)*12+({C:0,D:2,E:4,F:5,G:7,A:9,B:11}[m[1]])+(m[2]==="#"?1:m[2]==="b"?-1:0);if(n<0||n>127)throw Error("MIDI range");return n;};
 function parse(raw){
  let x=raw.trim(),meter=null;const mm=x.match(/^\[(\d+)\/(\d+)\]\s*/);if(mm){meter=[+mm[1],+mm[2]];x=x.slice(mm[0].length);if(!x)return null;}
  if(!x)return null;
  const timed=new RegExp(`^(${note})\\s*(${length})(?:\\s*(~))?`), free=new RegExp(`^(${chord})(?=\\s|\\||$)`);
  let mode=null, measures=[[]], pos=0, pending=null, attacks=[],issues=[];
  while(x.trim()){
   x=x.trimStart();if(x[0]==="|"){if(!measures.at(-1).length)throw Error("empty measure");measures.push([]);x=x.slice(1);continue;}
   let m=timed.exec(x),kind="timed";if(!m){m=free.exec(x);kind="free";}
   if(!m)throw Error("unparsed: "+x.slice(0,40));if(mode&&mode!==kind)throw Error("mixed timed/free");mode=kind;
   const names=m[1]==="R"?[]:m[1].replace(/^\[|\]$/g,"").split("+"), pitches=names.map(midi);
   if(new Set(pitches).size!==pitches.length)throw Error("duplicate pitch in chord");
   if(kind==="free"){measures.at(-1).push({names,midi:pitches});}
   else{
    const ticks=dur[m[2]],tie=!!m[3],e={at:pos,duration:ticks,notation:m[2],names,midi:pitches,...(tie?{tieToNext:true}:{})};
    if(pending){if(!names.length||pending.names.join("+")!==names.join("+"))throw Error("tie mismatch");e.tieFromPrevious=true;pending.attack.duration+=ticks;if(tie){pending={names,attack:pending.attack};}else pending=null;}
    else if(names.length){const a={at:pos,duration:ticks,midi:pitches};attacks.push(a);if(tie)pending={names,attack:a};}else if(tie)throw Error("rest tie");
    measures.at(-1).push(e);pos+=ticks;
   }
   x=x.slice(m[0].length);
  }
  if(!measures.at(-1).length||pending)throw Error("unfinished measure/tie");
  if(meter&&mode!=="timed")throw Error("meter without durations");
  if(mode==="timed"&&meter){const expected=meter[0]*ppq*4/meter[1];if(!Number.isInteger(expected)||expected<=0)throw Error("meter ticks");measures.forEach((b,i)=>{const actual=b.reduce((t,e)=>t+e.duration,0);if(actual!==expected)issues.push({type:"measure_length",bar:i+1,expected,actual});});}
  return {mode,meter,measures,...(mode==="timed"?{totalTicks:pos,attacks}:{}),issues};
 }
 const lines=text.split("\n"),screens=route.lessons.flatMap(l=>l.screens.map(s=>({...s,lesson:l.id,block:l.block}))).sort((a,b)=>a.line-b.line);
 const annex=lines.findIndex(l=>l.startsWith("## Приложение A."));const bank=[],unparsed=[],coverage=[],seen=new Set();
 const codeRe=/`([^`\n]+)`/g;
 const inline=new RegExp(`(?<![A-Za-z0-9#])${note}\\s*${length}(?:\\s*~)?(?:\\s*(?:\\|\\s*)?${note}\\s*${length}(?:\\s*~)?)+`,"g");
 const freeLike=new RegExp(`^${chord}(?:\\s+${chord})*$`);
 const candidate=new RegExp(`^(?:\\[\\d+/\\d+\\]\\s*|${note}(?:\\s|[a-z]|$))`);
 function register(sc,line,col,raw,kind,context,forced={}){
  const key=line+":"+col;if(seen.has(key))throw Error("duplicate anchor "+key);seen.add(key);
  let p;try{p=parse(raw);}catch(e){unparsed.push({screen:sc.id,line,col,raw,kind,reason:e.message});return;}
  if(!p)return;
  // Metadata is intentionally not inferred from surrounding prose except explicit local markers.
  const before=context.slice(0,col-1);
  const marker=[...before.matchAll(/\*\*(Контроль|Экран|Демонстрация|Практика(?: \d+)?|Задание|Звук|MIDI)[^*]*\*\*/gi)].at(-1)?.[1]||null;
  const party=/\b(RH|LH)\s*[:=]?\s*$/i.exec(before)?.[1]?.toUpperCase()||null;
  const n=bank.filter(e=>e.screen===sc.id).length+1;
  bank.push({id:`${sc.id}-N${String(n).padStart(3,"0")}`,screen:sc.id,lesson:sc.lesson,block:sc.block,source:{line,column:col,kind,raw},roleHint:marker,partHint:party,tempo:null,clef:null,keySignature:null,assessmentStatus:"unreviewed_not_scorable",...p,...forced});
 }
 for(let i=0;i<screens.length;i++){
  const sc=screens[i],start=sc.line-1,end=Math.min((screens[i+1]?.line||annex+1)-1,annex);
  if(!lines[start].startsWith("#### "+sc.id+".")&&!lines[start].startsWith("#### "+sc.id.replace(/\.0(\d)$/,'.$1')+"."))throw Error("route mismatch "+sc.id);
  let count0=bank.length,bad0=unparsed.length;
  for(let k=start+1;k<end;k++){
   let l=lines[k];if(/^#{1,3} |^---$/.test(l))break;
   let masked=l.replace(codeRe,(full,raw,offset)=>{
    const v=raw.trim();if((candidate.test(v)||freeLike.test(v))&&!/^\[\d+\/\d+\]$/.test(v)&&v!=="R"){
     // exclude standalone pitches: they may be labels, not exercises
     if(!new RegExp(`^${pitch}$`).test(v))register(sc,k+1,offset+2,raw,"code",l);
    }
    return " ".repeat(full.length);
   });
   for(const m of masked.matchAll(inline)){register(sc,k+1,m.index+1,m[0],"inline_candidate",l);}
  }
  coverage.push({screen:sc.id,examples:bank.length-count0,unparsed:unparsed.length-bad0,requiresManualReview:true});
 }
 // Appendix: explicit complete parties, not accompaniment chord-symbol column.
 let project=null,rows={};for(let k=annex;k<lines.length;k++){
  const l=lines[k];if(l.startsWith("## Приложение B."))break;const ph=/^### Проект ([ABD])\./.exec(l);if(ph){project=ph[1];rows[project]=[];continue;}if(/^### Проект C\./.test(l)){project=null;continue;}
  if(project&&/^\|\s*\d+\s*\|/.test(l)){const cells=l.split("|").map(x=>x.trim());rows[project].push({bar:+cells[1],rh:cells[2],lh:project==="B"?null:cells[3],chord:project==="B"?cells[3]:null,line:k+1});}
 }
 const repertoire=[];for(const [p,rs] of Object.entries(rows)){
  if(rs.length!==8||rs.some((v,i)=>v.bar!==i+1))throw Error("repertoire bar count");
  const meter=p==="B"?"3/4":"4/4",parts={RH:parse(`[${meter}] `+rs.map(v=>v.rh).join(" | "))};
  if(p!=="B")parts.LH=parse(`[${meter}] `+rs.map(v=>v.lh).join(" | "));
  if(Object.values(parts).some(v=>v.issues.length))throw Error("invalid repertoire");
  if(parts.LH&&parts.RH.totalTicks!==parts.LH.totalTicks)throw Error("party mismatch");
  repertoire.push({id:`APP-A-${p}`,sourceLines:rs.map(v=>v.line),parts,key:p==="B"?"G major":"C major",keySignature:p==="B"?["F#"]:[],clefs:{RH:"treble",...(parts.LH?{LH:"bass"}:{})},tempoUnit:"quarter",tempo:p==="B"?{initial:60,target:[60,80]}:p==="A"?{initial:45,target:[50,70]}:{initialRange:[45,60],target:null},...(p==="B"?{accompanimentSymbols:rs.map(v=>v.chord),introBars:2,endingBars:1}:{}),assessmentStatus:"unreviewed_not_scorable"});
 }
 // Exact performed-event duplicate detection, not a proof of independent test.
 const signatures=new Map();for(const e of bank){
  const sig=JSON.stringify(e.mode==="timed"?[e.mode,e.totalTicks,e.attacks.map(a=>[a.at,a.duration,[...a.midi].sort((a,b)=>a-b)])]:[e.mode,e.measures.flat().map(a=>[...a.midi].sort((a,b)=>a-b))]);
  if(!signatures.has(sig))signatures.set(sig,[]);signatures.get(sig).push(e);
 }
 const duplicates=[...signatures.values()].filter(g=>g.length>1).map(g=>({ids:g.map(e=>e.id),screens:[...new Set(g.map(e=>e.screen))],crossScreen:new Set(g.map(e=>e.screen)).size>1,controlHint:g.some(e=>/^Контроль$/i.test(e.roleHint||""))}));
 const summary={screens:coverage.length,screensWithExamples:coverage.filter(v=>v.examples).length,examples:bank.length,explicitMeter:bank.filter(e=>e.meter).length,timedWithoutMeter:bank.filter(e=>e.mode==="timed"&&!e.meter).length,free:bank.filter(e=>e.mode==="free").length,code:bank.filter(e=>e.source.kind==="code").length,inlineCandidates:bank.filter(e=>e.source.kind==="inline_candidate").length,measureIssues:bank.filter(e=>e.issues.length).length,unparsed:unparsed.length,repertoire:repertoire.length,duplicateGroups:duplicates.length,crossScreenGroups:duplicates.filter(d=>d.crossScreen).length,controlHintGroups:duplicates.filter(d=>d.controlHint).length};
 return {schemaVersion:"0.1.0",curriculumRevision:route.revision,curriculumBlob:sha,ppq,summary,bank,coverage,unparsed,duplicates,repertoire,parse};
}

const [source,routeFile,out]=process.argv.slice(2);
if(!source||!routeFile||!out)throw Error('Usage: node build-note-bank.mjs CURRICULUM.md ROUTE.json output-directory');
const bytes=fs.readFileSync(source), sha=crypto.createHash('sha1').update('blob '+bytes.length+'\\0'.replace('\\0','\0')).update(bytes).digest('hex');
const route=JSON.parse(fs.readFileSync(routeFile,'utf8'));if(route.curriculum_git_blob!==sha)throw Error('CURRICULUM/ROUTE blob mismatch');
const b=buildBank(bytes.toString('utf8'),route,sha);
fs.mkdirSync(out,{recursive:true});
const write=(n,v)=>fs.writeFileSync(path.join(out,n),JSON.stringify(v)+'\n');
const {bank,coverage,unparsed,duplicates,repertoire,parse,...meta}=b;
write('NOTE_BANK.json',{...meta,bank,repertoire});write('NOTE_REVIEW.json',{...meta,coverage,unparsed,duplicates,measureIssues:bank.filter(e=>e.issues.length).map(e=>({id:e.id,issues:e.issues}))});console.log(meta.summary);
