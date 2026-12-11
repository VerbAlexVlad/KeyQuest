// Reference evaluator only. Inputs are normalized physical key pairs in score ticks.
// No automatic hand identification, latency fitting or runtime credit.
export function evaluateConcert(bank, versionId, take, options={}) {
 const v=bank.versions.find(x=>x.id===versionId), profile=bank.concertProfiles.find(x=>x.id===versionId);
 if(!v||!profile) throw Error("Unknown fixed version");
 const bar=v.totalTicks/v.bars, full=!options.bars;
 const [first,last]=options.bars||[1,v.bars];
 if(!Number.isInteger(first)||!Number.isInteger(last)||first<1||last>v.bars||first>last) throw Error("Invalid fragment");
 const start=(first-1)*bar,end=last*bar, intro=full?profile.introBars*bar:0, outro=full?profile.endingBars*bar:0;
 const tol=options.attackToleranceTicks??60, hold=options.holdToleranceRatio??0.2;
 if(!Number.isFinite(tol)||tol<0||tol>120||!Number.isFinite(hold)||hold<0||hold>0.5) throw Error("Invalid tolerances");
 const keys=take.keys;
 if(take.scoreVersion!==v.scoreVersion||!Array.isArray(keys)||!take.id||!Number.isFinite(take.bpm)||take.bpm<=0||!Number.isFinite(take.endTick)||keys.some(k=>!Number.isInteger(k.midi)||k.midi<0||k.midi>127||!Number.isFinite(k.at)||!Number.isFinite(k.off)||k.off<=k.at||k.off>take.endTick)) throw Error("Invalid take or version");
 if(keys.some(k=>k.source!=="student")) throw Error("Only student MIDI accepted");
 const expected=[];
 for(const part of v.studentParts){
  const score=bank.repertoireScores.find(s=>s.id===v.parts[part]);
  for(const a of score.attacks.filter(a=>a.at>=start&&a.at<end)) expected.push({...a,part,at:a.at-start+intro,originalAt:a.at});
 }
 // One physical key pair cannot satisfy two score notes. Exact-pitch matching is
 // time-local and uses a wider diagnostic window than the timing pass threshold.
 const used=new Set(), matches=[];
 const sorted=[...keys].map((k,i)=>({...k,i})).sort((a,b)=>a.at-b.at||a.midi-b.midi);
 for(const g of expected.sort((a,b)=>a.at-b.at)){
  const pairs=[];
  for(const midi of g.midi){
   const candidates=sorted.filter(k=>!used.has(k.i)&&k.midi===midi&&Math.abs(k.at-g.at)<=Math.min(180,bank.ppq/2));
   candidates.sort((a,b)=>Math.abs(a.at-g.at)-Math.abs(b.at-g.at)||a.i-b.i);
   const k=candidates[0]; if(k) used.add(k.i);
   pairs.push({midi,found:!!k,timed:!!k&&Math.abs(k.at-g.at)<=tol,held:!!k&&Math.abs(k.off-k.at-g.duration)<=Math.max(30,g.duration*hold),key:k});
  }
  matches.push({...g,pairs,pitch:pairs.every(p=>p.found),timed:pairs.every(p=>p.timed),held:pairs.every(p=>p.held)});
 }
 const extras=sorted.filter(k=>!used.has(k.i));
 const extraGroups=[]; for(const k of extras){if(!extraGroups.length||k.at-extraGroups.at(-1)[0].at>tol)extraGroups.push([]);extraGroups.at(-1).push(k);}
 const parts={};
 for(const part of v.studentParts){
  const m=matches.filter(g=>g.part===part), n=m.length, pairs=m.flatMap(g=>g.pairs);
  const pitch=m.filter(g=>g.pitch).length,timed=m.filter(g=>g.timed).length,held=pairs.filter(p=>p.held).length;
  const final=m.at(-1), entry=m[0];
  const restViolations=bank.repertoireScores.find(s=>s.id===v.parts[part]).rests.filter(r=>r.at>=start&&r.at<end).filter(r=>sorted.some(k=>k.at>=r.at-start+intro&&k.at<r.at-start+intro+r.duration&& !used.has(k.i))).length;
  const localExtras=extraGroups.filter(group=>group.some(k=>{const nearest=matches.reduce((best,g)=>!best||Math.min(...g.midi.map(n=>Math.abs(n-k.midi)))<Math.min(...best.midi.map(n=>Math.abs(n-k.midi)))?g:best,null);return nearest?.part===part;})).length;
  const thresholds=full?profile.parts[part]:{minPitch:Math.ceil(.9*n),minTimed:Math.ceil(.8*n),minHeldKeyPairs:Math.ceil(.8*pairs.length),maxExtraGroups:Math.floor(.1*n)};
  parts[part]={groups:n,pitch,timed,held,keyPairs:pairs.length,extraGroups:localExtras,restViolations,entry:!!entry?.timed,final:!!final?.timed&&!!final?.held,pass:n>0&&pitch>=thresholds.minPitch&&timed>=thresholds.minTimed&&held>=thresholds.minHeldKeyPairs&&localExtras<=thresholds.maxExtraGroups&&restViolations===0&&!!final?.timed&&!!final?.held};
 }
 const complete=take.endTick>=intro+end-start+outro;
 const boundaries=sorted.every(k=>k.at>=intro-tol&&k.at<intro+end-start&&k.off<=intro+end-start+tol);
 const uninterrupted=take.interruptions===0&&take.restarts===0&&take.targetHints===false;
 const mandatoryEntry=!profile.mandatoryEntry||!full||Object.values(parts).every(p=>p.entry);
 const pass=complete&&boundaries&&uninterrupted&&mandatoryEntry&&extraGroups.length<=Math.floor(.1*matches.length)&&Object.values(parts).every(p=>p.pass);
 const bars=Array.from({length:last-first+1},(_,i)=>{const b=first+i,m=matches.filter(g=>Math.floor(g.originalAt/bar)+1===b);return {bar:b,groups:m.length,pitch:m.filter(g=>g.pitch).length,timed:m.filter(g=>g.timed).length,held:m.filter(g=>g.held).length};});
 return {takeId:take.id,scoreVersion:v.scoreVersion,bpm:take.bpm,scope:[first,last],full,pass,complete,boundaries,uninterrupted,mandatoryEntry,parts,bars,extraGroups:extraGroups.length,credit:false,attackToleranceTicks:tol,holdToleranceRatio:hold};
}
export function compareTakes(a,b){
 if(a.takeId===b.takeId||a.scoreVersion!==b.scoreVersion||a.bpm!==b.bpm||a.full!==b.full||String(a.scope)!==String(b.scope)||a.attackToleranceTicks!==b.attackToleranceTicks||a.holdToleranceRatio!==b.holdToleranceRatio)throw Error("Incomparable takes");
 const delta={};for(const part of Object.keys(a.parts)){delta[part]={};for(const k of ["pitch","timed","held","extraGroups"])delta[part][k]=b.parts[part][k]-a.parts[part][k];}
 return {from:a.takeId,to:b.takeId,delta,passBefore:a.pass,passAfter:b.pass,credit:false};
}
