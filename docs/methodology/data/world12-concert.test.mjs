import {evaluateConcert,compareTakes} from "./world12-concert.mjs";
import {readFileSync} from "node:fs";
import assert from "node:assert/strict";
const bank=JSON.parse(readFileSync(new URL("./WORLD12_CONCERT_PROFILES.json",import.meta.url)));
let count=0; const check=(name,fn)=>{fn();count++;console.log("PASS",name);};
for(const v of bank.versions){
 const p=bank.concertProfiles.find(x=>x.id===v.id),bar=v.totalTicks/v.bars,intro=p.introBars*bar;
 const keys=v.studentParts.flatMap(part=>bank.repertoireScores.find(s=>s.id===v.parts[part]).attacks.flatMap(a=>a.midi.map(midi=>({midi,at:a.at+intro,off:a.at+intro+a.duration,source:"student"}))));
 const t={id:"a",scoreVersion:v.scoreVersion,bpm:60,keys,endTick:intro+v.totalTicks+p.endingBars*bar,interruptions:0,restarts:0,targetHints:false};
 const run=(patch={})=>evaluateConcert(bank,v.id,{...t,...patch});
 check(v.id+" ideal",()=>assert.equal(run().pass,true));
 check(v.id+" empty",()=>assert.equal(run({keys:[]}).pass,false));
 check(v.id+" incomplete",()=>assert.equal(run({keys:[],endTick:0}).complete,false));
 check(v.id+" restart",()=>assert.equal(run({restarts:1}).pass,false));
 check(v.id+" hint",()=>assert.equal(run({targetHints:true}).pass,false));
 check(v.id+" wrong version",()=>assert.throws(()=>run({scoreVersion:"wrong"})));
 check(v.id+" missing ending",()=>assert.equal(run({keys:keys.filter(k=>k.off<intro+v.totalTicks)}).pass,false));
 check(v.id+" early note",()=>assert.equal(run({keys:[...keys,{midi:100,at:0,off:20,source:"student"}]}).pass,false));
 check(v.id+" playback rejected",()=>assert.throws(()=>run({keys:[{...keys[0],source:"playback"}]})));
 check(v.id+" same take rejected",()=>assert.throws(()=>compareTakes(run(),run())));
 check(v.id+" comparable",()=>assert.equal(compareTakes(run(),run({id:"b"})).delta[v.studentParts[0]].pitch,0));
 check(v.id+" tempo mismatch",()=>assert.throws(()=>compareTakes(run(),run({id:"b",bpm:61}))));
 const fragmentKeys=keys.filter(k=>k.at>=intro&&k.at<intro+bar).map(k=>({...k,at:k.at-intro,off:k.off-intro}));
 check(v.id+" fragment",()=>assert.equal(evaluateConcert(bank,v.id,{...t,keys:fragmentKeys,endTick:Math.max(bar,...fragmentKeys.map(k=>k.off))},{bars:[1,1]}).full,false));
}
console.log(count+" checks");
