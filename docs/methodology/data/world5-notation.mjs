// World 5 research reference: explicit spelling to MIDI; no renderer or runtime award.
function resolveScore(profile){
 const natural={C:0,D:2,E:4,F:5,G:7,A:9,B:11},keys={C:{},Am:{},G:{F:1},F:{B:-1}},alter={"#":1,b:-1,n:0},int=Number.isSafeInteger;
 if(!profile||typeof profile.id!=="string"||!Object.hasOwn(keys,profile.key)||!Array.isArray(profile.bars)||!profile.bars.length||profile.bars.length>64)throw Error("profile");
 const key=keys[profile.key],provided=profile.keyAlterations;
 if(!provided||Object.keys(provided).length!==Object.keys(key).length||Object.keys(key).some(k=>provided[k]!==key[k]))throw Error("key_signature");
 const meter=profile.meter??[4,4];
 if(!Array.isArray(meter)||meter.length!==2||![2,3,4].includes(meter[0])||meter[1]!==4)throw Error("meter");
 const segments=[],attacks=[];let tick=0,previous=null;
 for(const [barIndex,bar] of profile.bars.entries()){
  if(!Array.isArray(bar)||!bar.length)throw Error("empty_bar");
  const local=new Map(),start=tick;
  for(const n of bar){
   if(!n||!Object.hasOwn(natural,n.letter)||!int(n.octave)||n.octave< -1||n.octave>9||!int(n.at)||n.at!==tick||!int(n.duration)||![240,480,720,960,1440,1920].includes(n.duration)||!(n.sign===null||Object.hasOwn(alter,n.sign))||typeof n.tieFromPrevious!=="boolean"||typeof n.tieToNext!=="boolean")throw Error("note");
   const naturalMidi=(n.octave+1)*12+natural[n.letter],scope=n.letter+n.octave;
   if(n.tieFromPrevious!==!!previous?.tieToNext)throw Error("broken_tie");
   let accidental,reason;
   if(n.tieFromPrevious){
    if(previous.letter!==n.letter||previous.octave!==n.octave||n.sign!==null)throw Error("tie_spelling");
    accidental=previous.accidental;reason="tie";
   }else if(n.sign!==null){accidental=alter[n.sign];local.set(scope,accidental);reason="explicit"}
   else if(local.has(scope)){accidental=local.get(scope);reason="bar"}
   else {accidental=key[n.letter]??0;reason=Object.hasOwn(key,n.letter)?"key":"natural"}
   const midi=naturalMidi+accidental;
   if(!int(midi)||midi<0||midi>127)throw Error("midi_range");
   const seg={bar:barIndex+1,at:tick,duration:n.duration,letter:n.letter,octave:n.octave,sign:n.sign,accidental,midi,reason,tieFromPrevious:n.tieFromPrevious,tieToNext:n.tieToNext};
   segments.push(seg);
   if(n.tieFromPrevious)attacks.at(-1).duration+=n.duration;
   else attacks.push({at:tick,duration:n.duration,midi:[midi]});
   previous=seg;tick+=n.duration;
  }
  if(tick-start!==meter[0]*480)throw Error("bar_length");
 }
 if(previous.tieToNext)throw Error("dangling_tie");
 return {id:profile.id,key:profile.key,meter,ppq:480,totalTicks:tick,segments,attacks,assessmentEnabled:false};
}
function verifyMajorTranspose(source,target,semitones){
 if(!Number.isSafeInteger(semitones)||!["C","F","G"].includes(source.key)||!["C","F","G"].includes(target.key))throw Error("major_only");
 const tonics={C:0,F:5,G:7},letters=["C","D","E","F","G","A","B"],steps=[0,2,4,5,7,9,11];
 const degree=(s,key)=>{const i=(letters.indexOf(s.letter)-letters.indexOf(key)+7)%7;return (s.midi-tonics[key]+1200)%12===steps[i]?i:null};
 const issues=[];
 if((tonics[source.key]+semitones+1200)%12!==tonics[target.key])issues.push("tonic");
 if(source.totalTicks!==target.totalTicks||source.meter.join()!==target.meter.join()||source.segments.length!==target.segments.length||source.attacks.length!==target.attacks.length)issues.push("structure");
 for(let i=0;i<Math.min(source.segments.length,target.segments.length);i++){
  const a=source.segments[i],b=target.segments[i],da=degree(a,source.key),db=degree(b,target.key);
  if(a.at!==b.at||a.duration!==b.duration||a.tieFromPrevious!==b.tieFromPrevious||a.tieToNext!==b.tieToNext)issues.push("rhythm:"+i);
  if(b.midi-a.midi!==semitones)issues.push("pitch:"+i);
  if(da===null||db===null||da!==db)issues.push("degree_or_spelling:"+i);
 }
 return {ok:issues.length===0,issues,assessmentEnabled:false};
}
function makeMinorProfiles(resolved){
 if(resolved.id!=="048.04-N001"||resolved.key!=="Am"||resolved.totalTicks!==7680||resolved.meter.join()!=="4,4")throw Error("minor_source");
 const parts={RH:{ref:resolved.id,attacks:resolved.attacks,rests:[]},LH:{ref:null,source:"CURRICULUM.md:1542; derived whole-note A3 accompaniment",attacks:[0,1920,3840,5760].map(at=>({at,duration:1920,midi:[57]})),rests:[]}};
 return [{id:"048.04-background",taskId:"048.04-T01",studentParts:["RH"],backgroundParts:["LH"]},{id:"048.04-student-both",taskId:"048.04-T02",studentParts:["RH","LH"],backgroundParts:[]}].map(p=>({...p,mode:"practice",meter:[4,4],totalTicks:7680,parts,tempoStatus:"pending",assessmentEnabled:false}));
}
export {resolveScore,verifyMajorTranspose,makeMinorProfiles};
