// Stage-aware glossary reference. Only plain student-facing text is allowed.
const need=(ok,msg)=>{if(!ok)throw Error(msg)};
const norm=s=>s.replace(/ё/g,"е").replace(/Ё/g,"Е");
const escape=s=>s.replace(/[.*+?^$\x7B\x7D()|[\]\\]/g,"\\$&");
const word="[\\p{L}\\p{N}\\p{M}]";
const pattern=a=>norm(a).trim().split(/\s+/).map(w=>w.split("*").map(escape).join("\\p{L}*")).join("\\s+");
export function compileGlossary(book,route){
 const terms=new Map(book.terms.map(t=>[t.id,t])), order=new Map(route.lessons.flatMap(l=>l.screens).map((s,i)=>[s.id,i]));
 need(terms.size===book.terms.length,"duplicate term ID");
 const aliases=[];
 for(const t of terms.values()){
  need(typeof t.definition==="string"&&t.definition.trim()&&(!t.introducedAt||order.has(t.introducedAt)),"invalid term");
  for(const a of t.autoAliases){need(a.trim()&&t.introducedAt,"invalid automatic alias");aliases.push({t,a,re:new RegExp("(?<!"+word+")"+pattern(a)+"(?!"+word+")","giu")});}
 }
 return {terms,order,aliases};
}
const known=(compiled,t,ctx)=>t.introducedAt&&compiled.order.get(t.introducedAt)<=compiled.order.get(ctx.screenId)&&(ctx.explainedTermIds??[]).includes(t.id);
export function linkTerms(compiled,text,ctx,annotations=[]){
 need(typeof text==="string"&&compiled.order.has(ctx.screenId),"invalid text context");
 need(["lesson","practice_feedback","assessment","reference"].includes(ctx.surface),"invalid surface");
 need(Array.isArray(annotations),"invalid annotations");
 if(ctx.surface==="assessment"||ctx.answerLocked===false||ctx.surface==="reference")return [];
 const found=[],explicit=[];
 for(const a of annotations){
  const t=compiled.terms.get(a.termId);
  need(t&&Number.isInteger(a.start)&&Number.isInteger(a.end)&&a.start>=0&&a.end<=text.length&&a.end>a.start&&text.slice(a.start,a.end)===a.text,"invalid annotation");
  need(known(compiled,t,ctx)||(ctx.surface==="lesson"&&a.introduction===true&&t.introducedAt===ctx.screenId),"term not explained");
  need(!explicit.some(x=>x.start<a.end&&a.start<x.end),"overlapping annotations");
  explicit.push({start:a.start,end:a.end,termId:t.id,source:"explicit"});
 }
 const normalized=norm(text);
 for(const {t,a,re} of compiled.aliases){
  if(!known(compiled,t,ctx))continue;
  for(const m of normalized.matchAll(re)){
   const start=m.index,end=start+m[0].length;
   if(explicit.some(x=>x.start<end&&start<x.end))continue;
   found.push({start,end,termId:t.id,source:"automatic",specificity:a.replace(/\*/g,"").length});
  }
 }
 // Prefer the most specific literal alias for an identical span; suppress equally specific conflicting terms.
 const grouped=new Map();
 for(const x of found){const key=x.start+":"+x.end;if(!grouped.has(key))grouped.set(key,[]);grouped.get(key).push(x);}
 const candidates=[...grouped.values()].flatMap(g=>{const max=Math.max(...g.map(x=>x.specificity));const best=g.filter(x=>x.specificity===max);return new Set(best.map(x=>x.termId)).size===1?[best[0]]:[];}).sort((a,b)=>a.start-b.start||b.end-a.end);
 const chosen=[...explicit];
 for(const c of candidates)if(!chosen.some(x=>x.start<c.end&&c.start<x.end))chosen.push(c);
 return chosen.sort((a,b)=>a.start-b.start).map(({specificity,...link})=>link);
}
const natural={C:"До",D:"Ре",E:"Ми",F:"Фа",G:"Соль",A:"Ля",B:"Си"};
export function explainSymbol(compiled,symbol,kind,ctx){
 if(ctx.surface==="assessment"||ctx.answerLocked===false)return null;
 need(compiled.order.has(ctx.screenId),"invalid screen");
 const reached=id=>compiled.order.has(id)&&compiled.order.get(ctx.screenId)>=compiled.order.get(id)&&(ctx.explainedScreens??[]).includes(id);
 if(kind==="note_letter"){
  if(!/^[A-G]$/.test(symbol))return null;
  const gate=symbol==="C"?"003.01":/[DE]/.test(symbol)?"003.02":"003.03";
  return reached(gate)?{title:symbol,definition:natural[symbol]+" — имя ноты."}:null;
 }
 if(kind==="absolute_note"){
  const m=/^([A-G])([#b♯♭]?)(-?[0-9])$/.exec(symbol);
  if(!m||!reached("004.04"))return null;
  const sign=m[2];
  if(sign&&!reached(/[#♯]/.test(sign)?"042.01":"043.01"))return null;
  return {title:symbol,definition:natural[m[1]]+(sign?(/[#♯]/.test(sign)?"-диез":"-бемоль"):"")+", номер октавы в принятой в KeyQuest записи — "+m[3]+". Это обозначение высоты, не номер пальца."};
 }
 if(kind==="chord_symbol"){
  // Fixed examples, not a generic chord parser or mastery check.
  const table={C:["055A.03","До, Ми, Соль"],F:["055A.03","Фа, Ля, До"],G:["055A.03","Соль, Си, Ре"],Am:["055B.01","Ля, До, Ми"],Cm:["055B.01","До, Ми-бемоль, Соль"],"C/E":["057A.03","До, Ми, Соль; ниже всех — Ми"],"G/B":["057A.03","Соль, Си, Ре; ниже всех — Си"],G7:["058.01","Соль, Си, Ре, Фа"],D7:["058.02","Ре, Фа-диез, Ля, До"],C7:["058.02","До, Ми, Соль, Си-бемоль"]};
  const item=Object.hasOwn(table,symbol)?table[symbol]:null;
  return item&&reached(item[0])?{title:symbol,definition:"Аккорд: "+item[1]+". Это подсказка к чтению символа, не подтверждение его освоения."}:null;
 }
 if(kind==="function_symbol"){
  if(symbol!=="V7"||!reached("058.02"))return null;
  return {title:"V7",definition:"Доминантсептаккорд: аккорд из четырёх звуков на пятой ступени выбранной тональности."};
 }
 if(kind==="dynamic_symbol"){
  const table={p:["061A.2","тихо"],f:["061A.2","громко"],pp:["061B.1","очень тихо"],ff:["061B.1","очень громко"],mp:["061B.1","умеренно тихо"],mf:["061B.1","умеренно громко"]};
  const x=Object.hasOwn(table,symbol)?table[symbol]:null;
  return x&&reached(x[0])?{title:symbol,definition:"Играй "+x[1]+". Это относительная подсказка о звучании."}:null;
 }
 return null;
}

export function learnerDefinition(compiled,termId,ctx,{introduction=false}={}){
 const t=compiled.terms.get(termId);
 need(t,"unknown term");
 if(ctx.surface==="assessment"||ctx.answerLocked===false)return null;
 if(ctx.surface==="reference")return {title:t.title,definition:t.definition};
 need(compiled.order.has(ctx.screenId),"invalid screen");
 if(!known(compiled,t,ctx)&&!(ctx.surface==="lesson"&&introduction===true&&t.introducedAt===ctx.screenId))return null;
 return {title:t.title,definition:t.introDefinition??t.definition};
}
