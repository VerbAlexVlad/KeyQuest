"""Verify score paths against the upstream tree; never match by title alone."""
from pathlib import Path, PurePosixPath
from urllib.parse import unquote,quote,urlparse
from urllib.request import Request,urlopen
import json,re
from collections import defaultdict

index=Path("KeyQuest-v2.0/app/src/main/assets/repertoire.tsv")
audit=Path("course-audit")
audit.mkdir(exist_ok=True)
prefix="https://raw.githubusercontent.com/OpenScore/Lieder/refs/heads/main/"
def path_for(url):
    path=unquote(urlparse(url).path)
    marker="/scores/"
    if marker not in path:return None
    return "scores/"+path.split(marker,1)[1]
def select(path,paths,by_id):
    if path in paths:return path
    pieces=PurePosixPath(path).parts
    if len(pieces)<3:return None
    name=pieces[-1]
    if not re.fullmatch(r"lc\d+\.(mxl|musicxml|xml)",name,re.I):return None
    candidates=[p for p in by_id[name] if PurePosixPath(p).parts[1:2]==pieces[1:2]]
    return candidates[0] if len(candidates)==1 else None
def repair(rows,paths):
    by_id=defaultdict(list)
    for p in paths:by_id[PurePosixPath(p).name].append(p)
    out=[];changes=[];unresolved=[]
    for row in rows:
        a=row.split("\t")
        if len(a)!=4:out.append(row);continue
        old=a[3];path=path_for(old)
        chosen=select(path,paths,by_id) if path else None
        if chosen is None:
            unresolved.append(old)
        elif chosen!=path:
            a[3]=prefix+quote(chosen,safe="/")
            changes.append((old,a[3]))
        out.append("\t".join(a))
    return out,changes,unresolved

# Test identity and ambiguity guards independently of remote data.
fake={"scores/Composer/New/lc123.mxl","scores/Other/New/lc123.mxl"}
rows=["Title\tComposer\tCollection\t"+prefix+"scores/Composer/Old/lc123.mxl"]
assert len(repair(rows,fake)[1])==1
assert len(repair(rows,{"scores/Other/New/lc123.mxl"})[1])==0
assert len(repair(rows,fake|{"scores/Composer/Another/lc123.mxl"})[1])==0
try:
    req=Request("https://api.github.com/repos/OpenScore/Lieder/git/trees/main?recursive=1",
        headers={"User-Agent":"KeyQuest-catalogue-path-audit","Accept":"application/vnd.github+json"})
    with urlopen(req,timeout=35) as f:data=json.loads(f.read(25*1024*1024))
    if data.get("truncated"):raise ValueError("Upstream tree truncated")
    paths={e["path"] for e in data["tree"] if e["type"]=="blob" and e["path"].startswith("scores/")}
    if not paths:raise ValueError("Empty upstream tree")
    rows,changes,missing=repair(index.read_text(encoding="utf-8").splitlines(),paths)
    index.write_text("\n".join(rows)+"\n",encoding="utf-8")
    (audit/"40-repertoire-link-repairs.tsv").write_text("old_url\tnew_url\n"+"\n".join("\t".join(x) for x in changes)+"\n",encoding="utf-8")
    (audit/"41-repertoire-unresolved-links.tsv").write_text("url\n"+"\n".join(missing)+"\n",encoding="utf-8")
    print("REPERTOIRE LINK REPAIR:",len(changes),"changed,",len(missing),"unresolved")
except Exception as exc:
    print("::warning::Upstream path verification unavailable: "+str(exc))
