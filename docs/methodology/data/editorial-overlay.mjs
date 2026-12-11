// KeyQuest 0.29.0 — pure, fail-closed editorial overlay.
const clone = v => JSON.parse(JSON.stringify(v));
const same = (a,b) => JSON.stringify(a)===JSON.stringify(b);
function requireValue(ok, message){if(!ok)throw new Error(message);}
export function applyEditorial(source, sourceBlob, patch) {
  requireValue(patch.assessmentEnabled===false && patch.source.blob===sourceBlob,"editorial revision mismatch");
  const lines=source.split("\n");
  for(const edit of patch.edits){
    const i=edit.line-1;
    requireValue(Number.isInteger(i)&&i>=0&&i<lines.length&&edit.before.length>0&&edit.after.length>0,"invalid line");
    requireValue(!/[\r\n]/.test(edit.before+edit.after),"line-changing edit");
    requireValue(lines[i].split(edit.before).length===2,"editorial mismatch "+edit.scope);
    lines[i]=lines[i].replace(edit.before,()=>edit.after);
  }
  return lines.join("\n");
}
export function applyTaskOverlay(original, sourceBlob, metadata, criteria) {
  const result=clone(original);
  requireValue(Array.isArray(result.tasks)&&new Set(result.tasks.map(t=>t.id)).size===result.tasks.length,"duplicate task ID");
  const index=new Map(result.tasks.map(t=>[t.id,t]));
  for(const patch of [metadata,criteria].filter(Boolean)){
    requireValue(patch.sourceBlob===sourceBlob,"task revision mismatch");
    const seen=new Set();
    for(const edit of patch.edits){
      const t=index.get(edit.task);
      requireValue(t&&t.assessmentEnabled===false&&!seen.has(edit.task),"invalid task "+edit.task);
      seen.add(edit.task);
      if(edit.expectedAbsent){
        requireValue(same([...edit.expectedAbsent].sort(),Object.keys(edit.fields).sort()),"metadata field mismatch");
        for(const [key,value] of Object.entries(edit.fields)){
          requireValue(["feedback","lesson","sourceLines"].includes(key)&&t[key]==null,"unsafe metadata "+key);
          t[key]=clone(value);
        }
      } else {
        for(const f of edit.fields){
          const parts=f.path.split(".");
          requireValue(f.path==="criterion"||(parts.length===2&&parts[0]==="payload"&&/^[A-Za-z][A-Za-z0-9_]*$/.test(parts[1])&&!["assessmentEnabled","constructor","prototype","__proto__"].includes(parts[1])),"unsafe criteria path");
          const obj=parts.length===1?t:t.payload, key=parts[parts.length-1];
          requireValue(obj&& (f.expectedAbsent?!Object.hasOwn(obj,key):Object.hasOwn(obj,key)&&same(obj[key],f.before)),"criteria mismatch "+edit.task+" "+f.path);
          obj[key]=clone(f.after);
        }
      }
      requireValue(t.assessmentEnabled===false&&t.payload?.assessmentEnabled!==true,"assessment enabled");
    }
  }
  return result;
}
