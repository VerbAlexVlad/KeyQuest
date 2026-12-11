// World 11 reference, not app runtime.

const clone=x=>JSON.parse(JSON.stringify(x));
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const int=Number.isSafeInteger;
const pc=n=>n%12;
const chord={C:[0,4,7],F:[5,9,0],G:[7,11,2],Am:[9,0,4]};
const white=Array.from({length:128},(_,i)=>i).filter(n=>[0,2,4,5,7,9,11].includes(pc(n)));
const result=(failures,more={})=>({status:failures.length?"failed":"passed_candidate",failures,assessmentEnabled:false,tasteScored:false,...more});
const unknown=reason=>({status:"not_verified",reason,assessmentEnabled:false,tasteScored:false});
const rangeOK=r=>Array.isArray(r)&&r.length===2&&r.every(n=>int(n)&&n>=0&&n<=127)&&r[0]<=r[1];
const nonempty=x=>typeof x==="string"&&x.trim().length>0;
const unique=a=>[...new Set(a)].sort((a,b)=>a-b);
function validateScore(s,{mono=true}={}){
 if(!s||!["2,4","3,4","4,4"].includes(s.meter?.join())||!Array.isArray(s.attacks)||!Array.isArray(s.rests)||!Array.isArray(s.ties??[]))throw Error("score");
 const barTicks=s.meter[0]*480,total=s.totalTicks;
 if(!int(total)||total<=0||total%barTicks||total/barTicks>32||s.attacks.length+s.rests.length>1024)throw Error("score_length");
 const attacks=s.attacks.map(a=>{if(!Array.isArray(a.midi)||!a.midi.length||mono&&a.midi.length!==1||a.midi.some(n=>!int(n)||n<0||n>127)||unique(a.midi).length!==a.midi.length)throw Error("pitches");return {at:a.at,duration:a.duration,midi:unique(a.midi)}});
 const rests=s.rests.map(a=>({at:a.at,duration:a.duration})),all=[...attacks,...rests].sort((a,b)=>a.at-b.at);let end=0;
 for(const a of all){if(!int(a.at)||!int(a.duration)||a.at!==end||a.duration<=0||a.duration%40)throw Error("coverage");end+=a.duration}
 if(end!==total)throw Error("coverage_end");
 const ties=(s.ties??[]).map(t=>{const a=attacks.find(a=>a.at===t.attackAt);if(!a||!int(t.continuationAt)||t.continuationAt<=a.at||t.continuationAt>=a.at+a.duration||!eq(unique(t.midi??[]),a.midi))throw Error("tie");return {attackAt:t.attackAt,continuationAt:t.continuationAt,midi:a.midi}});
 if(new Set(ties.map(t=>t.attackAt+":"+t.continuationAt)).size!==ties.length)throw Error("duplicate_tie");
 for(const a of attacks)for(let b=Math.floor(a.at/barTicks)*barTicks+barTicks;b<a.at+a.duration;b+=barTicks)if(!ties.some(t=>t.attackAt===a.at&&t.continuationAt===b))throw Error("missing_bar_tie");
 return {meter:[...s.meter],barTicks,totalTicks:total,attacks:attacks.sort((a,b)=>a.at-b.at),rests:rests.sort((a,b)=>a.at-b.at),ties};
}
function signature(s){return [s.meter,s.totalTicks,s.attacks.map(a=>[a.at,a.duration,a.midi])]}
function rhythmSignature(s){return [s.meter,s.totalTicks,s.attacks.map(a=>[a.at,a.duration])]}
function notes(s){return s.attacks.flatMap(a=>a.midi)}
function sliceBars(s,start,count){
 const lo=start*s.barTicks,hi=lo+count*s.barTicks;
 if(lo<0||hi>s.totalTicks||s.attacks.some(a=>a.at<lo&&a.at+a.duration>lo||a.at<hi&&a.at+a.duration>hi))throw Error("section_crossing");
 return validateScore({meter:s.meter,totalTicks:hi-lo,attacks:s.attacks.filter(a=>a.at>=lo&&a.at<hi).map(a=>({...a,at:a.at-lo})),rests:s.rests.flatMap(a=>{const a0=Math.max(lo,a.at),a1=Math.min(hi,a.at+a.duration);return a1>a0?[{at:a0-lo,duration:a1-a0}]:[]}),ties:s.ties.filter(t=>t.attackAt>=lo&&t.attackAt<hi).map(t=>({...t,attackAt:t.attackAt-lo,continuationAt:t.continuationAt-lo}))},{mono:false});
}
function gradeScore(r,input,o={}){
 let s;try{s=validateScore(input,{mono:r.monophonic!==false})}catch(e){return result([e.message])}
 const bad=[],need=(x,k)=>{if(!x)bad.push(k)},n=notes(s),last=s.attacks.at(-1),range=r.range??o.range;
 if(r.rangeRequired&&!rangeOK(range))return unknown("range_required");
 if(range!==undefined&&!rangeOK(range))return unknown("invalid_range");
 if(r.meter)need(eq(s.meter,r.meter),"meter");if(r.bars)need(s.totalTicks===s.barTicks*r.bars,"bars");
 if(r.allowedMidi)need(n.every(x=>r.allowedMidi.includes(x)),"note_set");
 if(r.allowedPitchClasses)need(n.every(x=>r.allowedPitchClasses.includes(pc(x))),"pitch_classes");
 if(range)need(n.every(x=>x>=range[0]&&x<=range[1]),"range");
 if(r.minAttacks!==undefined)need(s.attacks.length>=r.minAttacks,"min_attacks");
 if(r.maxAttacks!==undefined)need(s.attacks.length<=r.maxAttacks,"max_attacks");
 if(r.minDistinct)need(unique(n).length>=r.minDistinct,"distinct");
 if(r.minAttacksPerBar)for(let b=0;b<s.totalTicks/s.barTicks;b++)need(s.attacks.filter(a=>Math.floor(a.at/s.barTicks)===b).length>=r.minAttacksPerBar,"bar_attacks_"+(b+1));
 if(r.finalMidi!==undefined)need(last?.midi.length===1&&last.midi[0]===r.finalMidi,"final_pitch");
 if(r.minFinalTicks)need(last?.duration>=r.minFinalTicks,"final_duration");
 if(r.finalAtEnd)need(last&&last.at+last.duration===s.totalTicks,"final_end");
 if(r.durations){const d={q:480,e:240,h:960};const allowed=r.durations.map(k=>d[k]);for(const a of s.attacks){const cuts=[a.at,...s.ties.filter(t=>t.attackAt===a.at).map(t=>t.continuationAt).sort((a,b)=>a-b),a.at+a.duration];need(cuts.slice(1).every((v,i)=>allowed.includes(v-cuts[i])),"duration_vocabulary")}need(s.rests.every(a=>allowed.includes(a.duration)),"rest_vocabulary")}
 if(r.minSilenceTicks){let longest=0,end=-1,start=0;for(const a of s.rests){if(a.at!==end)start=a.at;end=a.at+a.duration;longest=Math.max(longest,end-start)}need(longest>=r.minSilenceTicks,"written_rest")}
 return result(bad,{normalized:s});
}
function gradeVariation(id,base,input,r,o={}){
 let a,b;try{a=validateScore(base);b=validateScore(input)}catch(e){return result([e.message])}
 if(!eq(a.meter,b.meter)||a.totalTicks!==b.totalTicks)return result(["length_or_meter"]);
 const A=notes(a),B=notes(b),sameR=eq(rhythmSignature(a),rhythmSignature(b)),sameP=eq(A,B),bad=[];
 if(id==="rhythm_variation"){if(!sameP)bad.push("pitch_sequence");if(sameR)bad.push("no_rhythm_change")}
 else if(id==="pitch_variation"){if(!sameR)bad.push("rhythm_changed");if(A.length!==B.length||A.length<3||A[0]!==B[0]||A.at(-1)!==B.at(-1)||A.filter((n,i)=>n!==B[i]).length!==1)bad.push("not_one_interior_pitch");if(B.some(n=>!r.allowedMidi.includes(n)))bad.push("note_set")}
 else if(id==="period_variant"){try{if(!eq(signature(sliceBars(a,0,3)),signature(sliceBars(b,0,3))))bad.push("other_bars_changed");if(eq(signature(sliceBars(a,3,1)),signature(sliceBars(b,3,1))))bad.push("no_change")}catch(e){bad.push(e.message)}}
 else {if(!sameR)bad.push("rhythm_changed");if(r.sourceAttacks&&A.length!==r.sourceAttacks)bad.push("source_count");
 if(r.rangeRequired&&!rangeOK(o.range))return unknown("range_required");
 const expected=A.map(n=>r.scale==="white"?(white.includes(n)?white[white.indexOf(n)+r.step]:undefined):n+r.semitones);
 if(expected.some(n=>!int(n))||!eq(expected,B))bad.push("transpose");
 if(o.range&&[...A,...B].some(n=>n<o.range[0]||n>o.range[1]))bad.push("range");
 }
 return result(bad);
}
function gradeForm(id,rule,sections,baseRule,o={}){
 let ss;try{ss=sections.map(x=>validateScore(x))}catch(e){return result([e.message])}
 const bad=[],need=(x,k)=>{if(!x)bad.push(k)};
 if(id==="motif_repeat"){
  if(ss.length!==2)return result(["section_count"]);
  for(const s of ss)bad.push(...gradeScore(baseRule,s).failures);
  need(eq(signature(ss[0]),signature(ss[1])),"repeat_not_equal");
 }else{
  const count=id==="aba_middle"?2:3;if(ss.length!==count)return result(["section_count"]);
  need(ss.every(s=>s.totalTicks===2*s.barTicks&&eq(s.meter,ss[0].meter)),"section_length_meter");
  need((rule.meters??[rule.meter]).some(m=>eq(m,ss[0].meter)),"meter");
  if(rule.keyChoices)need(rule.keyChoices.includes(o.key),"key");
  if(rule.range)need(notes(ss[1]).every(n=>n>=rule.range[0]&&n<=rule.range[1]),"middle_range");
  need(!eq(signature(ss[0]),signature(ss[1])),"middle_not_different");
  if(count===3)need(eq(signature(ss[0]),signature(ss[2])),"return_not_equal");
 }
 return result(bad);
}
function gradeHarmony(id,r,maps,explanation){
 if(id==="anchor_harmony"){
  const ok=Array.isArray(maps)&&maps.length===r.anchorNotes.length&&maps.every((k,i)=>r.allowed.includes(k)&&r.anchorNotes[i].every(n=>chord[k].includes(pc(n))))&&maps.at(-1)===r.requiredFinal;
  return result(ok?[]:["anchors_or_final"]);
 }
 const ok=Array.isArray(maps)&&maps.length===2&&maps.every(m=>Array.isArray(m)&&m.length===r.bars&&m.every(k=>r.allowed.includes(k)))&&!eq(maps[0],maps[1]);
 return result([...(ok?[]:["maps"]),...(nonempty(explanation)?[]:["explanation"])]);
}
function gradeArrangement(id,r,A,B,o={}){
 let a,b,x,y;try{a=validateScore(A.melody);b=validateScore(B.melody);x=validateScore(A.background,{mono:false});y=validateScore(B.background,{mono:false})}catch(e){return result([e.message])}
 const bad=[],need=(x,k)=>{if(!x)bad.push(k)};
 need(eq(signature(a),signature(b)),"melody_changed");need(Number.isFinite(A.bpm)&&A.bpm>0&&A.bpm===B.bpm,"tempo_changed");need(Array.isArray(A.harmony)&&eq(A.harmony,B.harmony)&&A.harmony.length===a.totalTicks/a.barTicks&&A.harmony.every(k=>Object.hasOwn(chord,k)),"harmony_changed");
 need(eq(a.meter,x.meter)&&eq(b.meter,y.meter)&&x.totalTicks===a.totalTicks&&y.totalTicks===b.totalTicks,"background_length");
 need(!eq(signature(x),signature(y))||A.timbre!==B.timbre,"no_arrangement_change");
 if(id==="arrangement_control"){
  if(!rangeOK(o.range))return unknown("range_required");
  need(eq(A.harmony,r.harmony)&&eq(a.meter,[4,4])&&a.totalTicks===7680,"map");
  for(let i=0;i<4;i++){const k=r.harmony[i],g=x.attacks.filter(t=>Math.floor(t.at/1920)===i),h=y.attacks.filter(t=>Math.floor(t.at/1920)===i);
   need(g.length===1&&g[0].at===i*1920&&g[0].duration===1920&&g[0].midi.length===1&&pc(g[0].midi[0])===chord[k][0],"whole_root_"+i);
   need([2,4].includes(h.length)&&h.every((t,j)=>t.duration===1920/h.length&&t.at===i*1920+j*1920/h.length&&t.midi.every(n=>chord[k].includes(pc(n)))),"alternate_"+i);
  }
  need([...notes(x),...notes(y)].every(n=>n>=o.range[0]&&n<=o.range[1]),"bass_range");
  if(o.twoHands===true)for(const [mel,bass] of [[a,x],[b,y]])need(bass.attacks.every(l=>mel.attacks.filter(h=>h.at<l.at+l.duration&&l.at<h.at+h.duration).every(h=>Math.max(...l.midi)<Math.min(...h.midi))),"part_crossing");
 }
 return result(bad);
}
function gradeCycle(r,s,o={}){
 let x;try{x=validateScore(s,{mono:r.octaveDeclared===true})}catch(e){return result([e.message])}
 const bad=[],need=(x,k)=>{if(!x)bad.push(k)};
 if(!eq(x.meter,r.meter)||x.totalTicks!==r.bars*1920||x.attacks.length!==r.bars||x.rests.length)return result(["cycle_structure"]);
 if(r.octaveDeclared&&(!o.bassByChord||r.harmony.some(k=>!int(o.bassByChord[k])||o.bassByChord[k]<0||o.bassByChord[k]>127||pc(o.bassByChord[k])!==chord[k][0])))return unknown("bass_octave");
 if(r.voicingDeclared&&(!o.voicings||r.harmony.some(k=>!Array.isArray(o.voicings[k])||o.voicings[k].length!==3||o.voicings[k].some(n=>!int(n)||n<0||n>127)||!eq(unique(o.voicings[k].map(pc)),unique(chord[k])))))return unknown("voicing");
 x.attacks.forEach((a,i)=>{const k=r.harmony[i];need(a.at===i*1920&&a.duration===1920,"bar_"+(i+1));need(eq(a.midi,r.octaveDeclared?[o.bassByChord[k]]:unique(o.voicings[k])),"harmony_"+(i+1))});
 return result(bad,{criticalBars:r.criticalBars,performanceVerified:false});
}
function gradeLive(r,packets,o,capture){
 if(!o||!Number.isFinite(o.bpm)||o.bpm<35||o.bpm>90||!Number.isFinite(o.startMs)||o.transportContinuous!==true||o.audioClockVerified!==true||o.pedalOffVerified!==true)return unknown("live_preflight");
 if(r.bpmRange&&(o.bpm<r.bpmRange[0]||o.bpm>r.bpmRange[1]))return unknown("tempo");
 if(r.rangeRequired&&!rangeOK(o.range))return unknown("range_required");
 if(r.harmony&&(!eq(o.harmony,r.harmony)||o.backgroundVerified!==true))return unknown("background");
 const k=o.timingCalibration;
 if(!k||k.approved!==true||k.status!=="reference_candidate"||k.referenceKind!=="measured_same_clock"||k.device!==o.device||k.channel!==o.channel||k.clockId!==o.clockId||!Number.isFinite(k.offsetMs)||k.offsetMs<0||k.offsetMs>150||!Number.isFinite(k.maxDeviationMs)||k.maxDeviationMs<0||k.maxDeviationMs>30||!int(k.sampleCount)||k.sampleCount<12)return unknown("clock_calibration");
 const c=capture(packets,o);if(c.status!=="captured")return {...c,tasteScored:false};
 const pulse=60000/o.bpm,end=r.bars*r.meter[0]*pulse,rel=t=>t-o.startMs-k.offsetMs;
 if(rel(o.captureStartMs)>-r.meter[0]*pulse||rel(o.captureEndMs)<end)return unknown("capture_coverage");
 if(c.pedals.length)return result(["pedal"]);
 const ns=c.notes.map(n=>({...n,on:rel(n.onMs),off:rel(n.offMs)})),bad=[];
 if(ns.some(n=>n.on<0))return {...unknown("count_in_activity"),status:"aborted"};
 if(ns.some(n=>n.on>=end||n.off>end))bad.push("outside_grid");
 const inside=ns.filter(n=>n.on>=0&&n.on<end);
 if(r.allowedMidi&&inside.some(n=>!r.allowedMidi.includes(n.note)))bad.push("note_set");
 if(r.allowedPitchClasses&&inside.some(n=>!r.allowedPitchClasses.includes(pc(n.note))))bad.push("pitch_classes");
 if(o.range&&(!rangeOK(o.range)||inside.some(n=>n.note<o.range[0]||n.note>o.range[1])))bad.push("range");
 if(inside.length<(r.minAttacks??1))bad.push("min_attacks");
 if(unique(inside.map(n=>n.note)).length<(r.minDistinct??1))bad.push("distinct");
 let last=0,longest=0;for(const n of inside){longest=Math.max(longest,n.on-last);last=Math.max(last,n.off)}longest=Math.max(longest,end-last);
 if(longest+1e-6<(r.minSilenceTicks??0)/480*pulse)bad.push("silence");
 if(r.monophonic&&inside.some((n,i)=>i>0&&n.on<inside[i-1].off))bad.push("polyphony");
 return result(bad,{attacks:inside.length,distinct:unique(inside.map(n=>n.note)).length,longestSilenceMs:longest,rawUnchanged:true});
}
function newArchive(){return {takes:[],versions:[],assessmentEnabled:false}}
function saveTake(archive,id,packets,o,capture){
 if(!nonempty(id)||archive.takes.some(t=>t.id===id)||archive.versions.some(t=>t.id===id))throw Error("duplicate_id");
 const raw=clone(packets),c=capture(raw,o),full=Number.isFinite(o.startMs)&&Number.isFinite(o.bpm)&&o.bpm>0&&int(o.bars)&&o.bars>0&&o.bars<=32&&[3,4].includes(o.beatsPerBar)&&o.captureStartMs<=o.startMs&&o.captureEndMs>=o.startMs+o.bars*o.beatsPerBar*60000/o.bpm&&o.transportContinuous===true;
 // Candidate completeness floor: two completed physical note pairs within the selected window.
 const start=o.startMs,end=start+o.bars*o.beatsPerBar*60000/o.bpm;
 const completed=c.status==="captured"&&full?c.notes.filter(n=>n.onMs>=start&&n.onMs<end).length:0;
 const t={id,raw,config:clone(o),status:c.status==="captured"&&full&&completed>=2?"completed_take":"incomplete",captureStatus:c.status,completedPairs:completed,playbackConfirmed:false,assessmentEnabled:false};
 return {...clone(archive),takes:[...clone(archive.takes),t]};
}
function confirmPlayback(archive,id){const a=clone(archive),t=a.takes.find(t=>t.id===id);if(!t||t.status!=="completed_take")throw Error("playback_unverified");t.playbackConfirmed=true;return a}
function quantizePreview(t,grid,capture){
 if(![120,160,240,480,960].includes(grid)||t.status!=="completed_take")throw Error("quantize");
 const c=capture(t.raw,t.config);if(c.status!=="captured"||c.pedals.length)throw Error("quantize_capture");
 const o=t.config,pulse=60000/o.bpm,round=t=>Math.round((t-o.startMs)/pulse*480/grid)*grid;
 const events=c.notes.map(n=>({note:n.note,at:round(n.onMs),end:round(n.offMs)}));
 const warnings=[];
 if(events.some(n=>n.at<0||n.end<=n.at||n.end>o.bars*o.beatsPerBar*480))warnings.push("ambiguous_duration_or_boundary");
 if(events.some((n,i)=>events.slice(0,i).some(m=>m.note===n.note&&m.end>n.at)))warnings.push("same_pitch_overlap");
 return {sourceId:t.id,grid,events,warnings,requiresConfirmation:true,assessmentEnabled:false};
}
function saveVersion(archive,id,preview,confirmed,capture){
 const t=archive.takes.find(t=>t.id===preview.sourceId);
 if(!t||!confirmed||!nonempty(id)||[...archive.takes,...archive.versions].some(x=>x.id===id))throw Error("version");
 if(!eq(preview,quantizePreview(t,preview.grid,capture))||preview.warnings.length)throw Error("unverified_edit");
 const a=clone(archive);a.versions.push({id,...clone(preview),assessmentEnabled:false});return a;
}
function gradeRecord(archive,id,secondId){
 const t=archive.takes.find(t=>t.id===id),s=archive.takes.find(t=>t.id===secondId),v=archive.versions.find(v=>v.id===secondId&&v.sourceId===id);
 return result(t?.status==="completed_take"&&t.playbackConfirmed&&t.config.bars===4&&secondId!==id&&(s?.status==="completed_take"&&s.config.bars===4||v)?[]:["record_workflow"]);
}
function gradeProjectA(r,s,key){if(!r.keyChoices.includes(key))return result(["key"]);const q=gradeScore({meter:r.meter,bars:r.bars},s);if(q.status!=="passed_candidate")return q;return result(pc(q.normalized.attacks.at(-1)?.midi[0])===(key==="C"?0:9)?[]:["final_tonic"])}
function gradeMetadata(id,p,archive){
 if(id==="project_expression")return result(Array.isArray(p.decisions)&&p.decisions.some(nonempty)?[]:["decision"]);
 if(id==="portfolio"){
 const saved=nonempty(p.title)&&p.savedProject===true&&nonempty(p.explanation);
 const take=archive?.takes.find(t=>t.id===p.takeId&&t.status==="completed_take");
 return result([...(saved?[]:["metadata"]),...(["completed_take","not_verified"].includes(p.performanceStatus)&& (p.performanceStatus!=="completed_take"||take)?[]:["performance_status"])],{compositionSaved:saved,performanceVerified:p.performanceStatus==="completed_take"&&!!take});
 }
 return unknown("record_project_binding_pending");
}

export {validateScore,gradeScore,gradeVariation,gradeForm,gradeHarmony,gradeArrangement,gradeCycle,gradeLive,newArchive,saveTake,confirmPlayback,quantizePreview,saveVersion,gradeRecord,gradeProjectA,gradeMetadata,sliceBars,signature};
