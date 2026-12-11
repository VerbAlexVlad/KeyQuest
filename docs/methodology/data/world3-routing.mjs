// World 3 reference. All timestamps are scheduled on a shared monotonic clock.
// Trusted adapter must establish physical device identity, disable hardware Rhythm
// and MIDI loopback; an indistinguishable hardware echo cannot be detected here.
const PPQ=480;
function makePlan(t,notes,drums,compile,phase,bpm){
 if(!t||!Number.isFinite(bpm)||bpm<40||bpm>65)throw Error("tempo");
 const p=t.payload,meter=p.meter??[4,4],bar=meter[0]*PPQ;
 if(p.bpm!==undefined&&p.bpm!==bpm||p.bpmRange&&(bpm<p.bpmRange[0]||bpm>p.bpmRange[1]))throw Error("task tempo");
 const allowed=p.phases??[p.background??(p.playbackRefs?.length?"bass":"metronome")];
 if(!allowed.includes(phase))throw Error("phase");
 const lookup=id=>{let r=notes.find(x=>x.id===id);if(!r)throw Error("missing note");return compile(r.measures,{meter})};
 const demo=t.mode==="demonstration",studentRefs=p.studentRefs??(demo?[]:p.scoreRefs??[]);
 if(studentRefs.length>1)throw Error("one student part only");
 let student=studentRefs.length?lookup(studentRefs[0]):null;
 if(!student&&!demo&&p.notes){const measures=[p.notes.map((note,i)=>({at:i*480,duration:480,notation:"q",midi:[note]}))];student=compile(measures,{meter})}
 if(!student&&!demo)throw Error("missing student");
 let playback=(p.playbackRefs??[]).map(id=>({id,timeline:lookup(id)}));
 if(playback.some(x=>studentRefs.includes(x.id)))throw Error("shared source");
 if(demo){if(phase==="melody")playback=playback.slice(0,1);if(phase==="bass")playback=playback.slice(1,2)}
 const total=student?.totalTicks??playback[0]?.timeline.totalTicks;
 if(!total||playback.some(x=>x.timeline.totalTicks!==total))throw Error("length mismatch");
 const countIn=(p.countInBeats??(demo?0:4))*PPQ;
 const out=[];
 if(phase==="bass"||phase==="melody"||phase==="both")for(const x of playback)for(const a of x.timeline.attacks)out.push({at:a.at,duration:a.duration,note:a.note,kind:"note",ref:x.id,source:"internal_audio",assessmentInput:false});
 const drum=drums.find(x=>x.id===phase)||(phase==="metronome"?drums.find(x=>x.id==="metronome4"):null);
 if(drum){if(drum.totalTicks!==bar)throw Error("drum meter");for(let offset=0;offset<total;offset+=bar)for(const e of drum.events)if(offset+e.at<total)out.push({...e,at:offset+e.at,kind:"drum",ref:drum.id,source:"internal_audio",assessmentInput:false})}
 if(!demo){
  // 022.05's two bars are the specified background, not student notes.
  const pre=t.id==="022.05-T02"?drums.find(x=>x.id==="drums4b"):null;
  if(pre){for(let start=-countIn;start<0;start+=bar)for(const e of pre.events)out.push({...e,at:start+e.at,kind:"drum",ref:pre.id,source:"internal_audio",assessmentInput:false})}
  else for(let at=-countIn;at<0;at+=PPQ)out.push({at,kind:"click",source:"internal_audio",assessmentInput:false})
 }
 return {taskId:t.id,phase,bpm,ppq:PPQ,countInTicks:countIn,totalTicks:total,studentRefs,student,output:out.sort((a,b)=>a.at-b.at),assessmentEnabled:false};
}
function schedule(plan,startMs){
 if(!Number.isFinite(startMs))throw Error("start");
 return plan.output.map(e=>({...e,dueMs:startMs+e.at/PPQ*60000/plan.bpm,...(e.duration?{releaseMs:startMs+(e.at+e.duration)/PPQ*60000/plan.bpm}:{})}));
}
function capture(plan,ctx,packets,evaluate){
 const no=(status,reason)=>({status,reason,assessmentEnabled:false});
 if(!plan.student)return no("not_verified","demo_only");
 if(!ctx||ctx.hardwareRhythmOff!==true||ctx.loopbackExcluded!==true||ctx.audioClockVerified!==true||ctx.captureContinuous!==true)return no("not_verified","source_or_clock_unverified");
 if(ctx.cancelled===true)return no("aborted","cancelled");
 if(!Array.isArray(packets)||typeof ctx.attemptId!=="string"||!ctx.attemptId||typeof ctx.generation!=="string"||!ctx.generation)return no("not_verified","capture_identity");
 const events=[];
 for(const packet of packets){
  if(packet.attemptId!==ctx.attemptId||packet.generation!==ctx.generation)continue;
  // ingress is a trusted adapter attribute, not a MIDI payload or UI claim.
  if(packet.ingress!=="physical_usb")continue;
  const e=packet.event;
  if(!e||e.device!==ctx.device)continue;
  if(["disconnect","reset"].includes(e.type))return no("aborted","device_lost");
  if(e.channel!==ctx.channel)continue;
  events.push({...e,source:"external_midi"});
 }
 return evaluate(plan.student,events,{...ctx,bpm:plan.bpm});
}
export {makePlan,schedule,capture};
