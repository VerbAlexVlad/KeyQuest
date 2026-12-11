import fs from 'node:fs';
import path from 'node:path';
import {compileGlossary,linkTerms,learnerDefinition} from '../../docs/methodology/data/music-glossary.mjs';
const out=process.argv[2];
if(!out)throw Error("asset directory required");
const read=p=>JSON.parse(fs.readFileSync(p,'utf8'));
const write=(p,v)=>fs.writeFileSync(p,JSON.stringify(v),'utf8');
const book=read('docs/methodology/data/MUSIC_GLOSSARY_0292.json');
const route=read('docs/methodology/ROUTE.json');
const compiled=compileGlossary(book,route);
const lessons=route.lessons.map(l=>({path:path.join(out,l.id+'.json'),data:read(path.join(out,l.id+'.json'))}));
const withText=new Set(lessons.flatMap(l=>l.data.screens).filter(s=>s.text.trim()).map(s=>s.id));
// Candidate availability is based on the documented introduction and available learner text,
// not proof that the learner mastered a term. No links are placed inside answer/assessment UI.
const explainedTermIds=book.terms.filter(t=>t.introducedAt&&withText.has(t.introducedAt)).map(t=>t.id);
let total=0, linkedScreens=0;
for(const l of lessons){
 for(const s of l.data.screens){
  s.text=s.text.replaceAll('**','').replaceAll('\u0060','');
  const ctx={screenId:s.id,surface:'lesson',answerLocked:true,explainedTermIds};
  s.links=linkTerms(compiled,s.text,ctx).map(x=>{
   const term=learnerDefinition(compiled,x.termId,ctx);
   if(!term||x.start<0||x.end>s.text.length||x.start>=x.end)throw Error("bad glossary span "+s.id);
   return {...x,...term};
  });
  for(let i=1;i<s.links.length;i++)if(s.links[i-1].end>s.links[i].start)throw Error("overlap "+s.id);
  if(s.links.length)linkedScreens++;
  total+=s.links.length;
 }
 write(l.path,l.data);
}
write(path.join(out,'glossary.json'),{terms:book.terms.map(t=>({title:t.title,definition:t.definition}))});
const idx=read(path.join(out,'index.json'));
idx.glossaryTerms=book.terms.length;idx.glossaryLinks=total;idx.glossaryLinkedScreens=linkedScreens;
write(path.join(out,'index.json'),idx);
if(book.terms.length!==303||total<=0)throw Error("missing glossary");
console.log('Glossary terms:',book.terms.length,'links:',total,'screens:',linkedScreens);
