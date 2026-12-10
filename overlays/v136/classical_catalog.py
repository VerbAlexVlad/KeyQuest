from pathlib import Path
from urllib.parse import urlparse
import json
target=Path("KeyQuest-v2.0/app/src/main/assets/repertoire.tsv")
prefix="/musetrainer/library/9128876f6164d96997c877a2be843349a32bdabb/scores/"
rows=Path("overlays/v136/classical.tsv").read_text(encoding="utf-8").splitlines()
existing=target.read_text(encoding="utf-8").splitlines()
assert len(rows)==24
urls=set()
for row in rows:
    a=row.split("\t")
    assert len(a)==4 and all(a)
    u=urlparse(a[3])
    assert u.scheme=="https" and u.netloc=="raw.githubusercontent.com" and u.path.startswith(prefix) and u.path.endswith(".mxl")
    assert a[3] not in urls
    urls.add(a[3])
known={row.split("\t")[-1] for row in existing}
new=[row for row in rows if row.split("\t")[-1] not in known]
target.write_text("\n".join(existing+new)+"\n",encoding="utf-8")
audit=Path("course-audit")
audit.mkdir(exist_ok=True)
(audit/"42-classical-catalogue.tsv").write_text("\n".join(new)+"\n",encoding="utf-8")
print("CLASSICAL CATALOGUE:",len(new),"added;",len(existing+new),"total")
