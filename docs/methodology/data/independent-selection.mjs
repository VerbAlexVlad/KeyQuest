// Reference only, not Android implementation. Caller must persist exposure and attempts atomically.
function selectIndependent(variants,history,skill,version){
 if(!skill||!version)throw Error("skill/version required");
 // Content family is cross-version and cross-skill exposure identity, not merely a variant ID.
 const seen=new Set(history.filter(h=>h.exposesAnswer===true).map(h=>h.family));
 const attempted=new Set(history.filter(h=>h.attempted===true).map(h=>h.family));
 const eligible=variants.filter(v=>v.skill===skill&&v.version===version&&v.approved===true&&typeof v.family==="string"&&v.family.length>0&&typeof v.id==="string"&&v.id.length>0&&!seen.has(v.family)&&!attempted.has(v.family));
 if(!eligible.length)return {status:"no_independent_variant",variantId:null,allowPractice:true};
 return {status:"available",variantId:eligible[0].id};
}
function runTests(){
 const v=(id,family,extra={})=>({id,family,skill:"reading",version:"1",approved:true,...extra});
 const a=v("A","a"),b=v("B","b"),c=v("C","a");
 const cases=[
 ["fresh",[a,b],[],"A"],
 ["shown answer",[a,b],[{family:"a",exposesAnswer:true}],"B"],
 ["attempted no feedback",[a,b],[{family:"a",attempted:true}],"B"],
 ["same family alternate ID",[c,b],[{family:"a",exposesAnswer:true}],"B"],
 ["cross version",[a,b],[{family:"a",version:"old",exposesAnswer:true}],"B"],
 ["cross skill",[a,b],[{family:"a",skill:"other",exposesAnswer:true}],"B"],
 ["wrong skill",[v("X","x",{skill:"rhythm"}),b],[],"B"],
 ["wrong version",[v("X","x",{version:"0"}),b],[],"B"],
 ["unapproved",[v("X","x",{approved:false}),b],[],"B"],
 ["missing family",[v("X",""),b],[],"B"],
 ["nonanswer metadata",[a,b],[{family:"a",exposesAnswer:false,attempted:false}],"A"],
 ["exhausted",[a,c],[{family:"a",attempted:true}],null],
 ["empty",[],[],null]
 ];
 return cases.map(([name,variants,history,expected])=>{const actual=selectIndependent(variants,history,"reading","1");if(actual.variantId!==expected||actual.status!==(expected===null?"no_independent_variant":"available"))throw Error(name);return {name,expected,actual};});
}
export {selectIndependent,runTests};
