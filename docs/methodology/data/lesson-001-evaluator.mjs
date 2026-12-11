// Standalone reference only; not wired into Android application.
function evaluateSequence(events, expected, opts={}){
 // Offline reference for a monophonic, untimed attempt. Caller ends the attempt explicitly.
 const device=opts.device??"keyboard",channel=opts.channel??0;
 if(opts.connected===false)return {status:"not_verified"};
 if(!Array.isArray(expected)||!expected.length||expected.some(x=>!Number.isInteger(x)||x<0||x>127))throw Error("invalid expected notes");
 let pressed=new Set(),played=[],shift=null,problem=null;
 const finish=(status,reason)=>({status,...(reason?{reason}:{}),played:[...played]});
 for(const e of events){
   if(e.type==="disconnect"&&e.device===device)return finish("aborted","device_disconnected");
   if(e.device!==device||e.channel!==channel)continue;
   if(e.type!=="on"&&e.type!=="off")continue;
   if(!Number.isInteger(e.note)||e.note<0||e.note>127)return finish("invalid_input","invalid_midi_note");
   const off=e.type==="off"||(e.type==="on"&&e.velocity===0);
   if(off){pressed.delete(e.note);continue;}
   if(!Number.isInteger(e.velocity)||e.velocity<1||e.velocity>127)return finish("invalid_input","invalid_velocity");
   if(pressed.has(e.note)){problem??="retrigger_without_release";continue;}
   if(pressed.size)problem??="overlapping_notes";
   pressed.add(e.note);played.push(e.note);
   const i=played.length-1;
   if(i===0){shift=opts.transposeOctave?e.note-expected[0]:0;if(shift%12!==0)problem??="wrong_pitch";}
   if(i>=expected.length)problem??="extra_note";
   else if(e.note!==expected[i]+shift)problem??="wrong_pitch";
 }
 if(pressed.size)return finish("incomplete","release_pending");
 if(problem)return finish("failed",problem);
 if(played.length!==expected.length)return finish("incomplete","missing_notes");
 return finish("passed");
}
function evaluateDistinctC(events,opts={}){
 if(opts.connected===false)return {status:"not_verified"};
 const device=opts.device??"keyboard",channel=opts.channel??0;
 const actual=opts.availableC;
 if(!Number.isInteger(actual)||actual<0)return {status:"not_verified",reason:"range_unknown"};
 if(actual<2)return {status:"range_limited"};
 const target=Math.min(opts.count??3,actual);
 let pressed=new Set(),notes=[];
 for(const e of events){
   if(e.type==="disconnect"&&e.device===device)return {status:"aborted"};
   if(e.device!==device||e.channel!==channel||!["on","off"].includes(e.type))continue;
   if(!Number.isInteger(e.note)||e.note<0||e.note>127)return {status:"invalid_input"};
   if(e.type==="off"||e.velocity===0){pressed.delete(e.note);continue;}
   if(!Number.isInteger(e.velocity)||e.velocity<1||e.velocity>127)return {status:"invalid_input"};
   if(pressed.size||e.note%12!==0||notes.includes(e.note)||(opts.ascending&&notes.length&&e.note<=notes.at(-1)))return {status:"failed"};
   pressed.add(e.note);notes.push(e.note);
 }
 if(pressed.size||notes.length<target)return {status:"incomplete"};
 return {status:notes.length===target?"passed":"failed",rangeAdapted:target<(opts.count??3)};
}
function runTests(){
 const ev=(notes,device="keyboard",channel=0)=>notes.flatMap(note=>[{type:"on",device,channel,note,velocity:75},{type:"off",device,channel,note,velocity:0}]);
 const A=[60,64,62,60], opts={transposeOctave:true};
 const cases=[
 ["exact",()=>evaluateSequence(ev(A),A,opts),"passed"],
 ["octave_up",()=>evaluateSequence(ev(A.map(x=>x+12)),A,opts),"passed"],
 ["octave_down",()=>evaluateSequence(ev(A.map(x=>x-12)),A,opts),"passed"],
 ["wrong_first_name",()=>evaluateSequence(ev([61,65,63,61]),A,opts),"failed"],
 ["mixed_octaves",()=>evaluateSequence(ev([60,76,62,60]),A,opts),"failed"],
 ["extra_attack",()=>evaluateSequence(ev([...A,60]),A,opts),"failed"],
 ["missing_attack",()=>evaluateSequence(ev(A.slice(0,3)),A,opts),"incomplete"],
 ["zero_velocity_off",()=>evaluateSequence(ev(A).map(x=>x.type==="off"?{...x,type:"on"}:x),A,opts),"passed"],
 ["repeated_pitch_separate",()=>evaluateSequence(ev([60,60]),[60,60],opts),"passed"],
 ["overlap",()=>evaluateSequence([ev(A)[0],ev(A)[2],ev(A)[1],ev(A)[3],...ev(A).slice(4)],A,opts),"failed"],
 ["no_release",()=>evaluateSequence(ev(A).slice(0,-1),A,opts),"incomplete"],
 ["retrigger",()=>evaluateSequence([ev(A)[0],ev(A)[0],...ev(A).slice(1)],A,opts),"failed"],
 ["unrelated_device",()=>evaluateSequence([...ev([61],"other"),...ev(A)],A,opts),"passed"],
 ["unrelated_channel",()=>evaluateSequence([...ev([61],"keyboard",1),...ev(A)],A,opts),"passed"],
 ["disconnect",()=>evaluateSequence([...ev(A).slice(0,2),{type:"disconnect",device:"keyboard"}],A,opts),"aborted"],
 ["no_connection",()=>evaluateSequence([],A,{connected:false}),"not_verified"],
 ["wrong_octave_fixed",()=>evaluateSequence(ev(A.map(x=>x+12)),A,{}),"failed"],
 ["invalid_note",()=>evaluateSequence([{type:"on",device:"keyboard",channel:0,note:130,velocity:75}],A,opts),"invalid_input"],
 ["three_C",()=>evaluateDistinctC(ev([48,60,72]),{availableC:3,ascending:true}),"passed"],
 ["two_C_adapted",()=>evaluateDistinctC(ev([48,60]),{availableC:2,ascending:true}),"passed"],
 ["one_C_range_limit",()=>evaluateDistinctC(ev([60]),{availableC:1}),"range_limited"],
 ["same_C_repeated",()=>evaluateDistinctC(ev([60,60]),{availableC:2}),"failed"],
 ["descending_when_ascending_required",()=>evaluateDistinctC(ev([72,60,48]),{availableC:3,ascending:true}),"failed"],
 ["unknown_range",()=>evaluateDistinctC(ev([48,60]),{}),"not_verified"],
 ["unconnected_range",()=>evaluateDistinctC([],{connected:false}),"not_verified"],
 ["range_disconnect",()=>evaluateDistinctC([{type:"disconnect",device:"keyboard"}],{availableC:3}),"aborted"]
 ];
 return cases.map(([name,fn,expected])=>{const actual=fn().status;if(actual!==expected)throw Error(name+": "+actual+" != "+expected);return {name,expected,actual};});
}
export {evaluateSequence,evaluateDistinctC,runTests};
