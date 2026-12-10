from pathlib import Path
from urllib.request import urlopen, Request
from urllib.parse import urlparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import time, threading
from collections import Counter

index=Path("KeyQuest-v2.0/app/src/main/assets/repertoire.tsv")
audit=Path("course-audit")
audit.mkdir(exist_ok=True)
cache=Path("repertoire-audit-cache")
cache.mkdir(exist_ok=True)
urls=list(dict.fromkeys(row.split("\t")[3] for row in index.read_text(encoding="utf-8").splitlines() if len(row.split("\t"))==4))
deadline=time.monotonic()+300
max_file=2*1024*1024
max_total=128*1024*1024
used=0
lock=threading.Lock()

def download(url):
    global used
    name=sha256(url.encode()).hexdigest()+".mxl"
    def row(status,message=""):
        return (url,name,status,str(message).replace("\t"," ").replace("\n"," ").replace("\r"," "))
    if time.monotonic()>deadline:return row("UNCHECKED","Лимит времени проверки")
    try:
        p=urlparse(url)
        if p.scheme!="https" or p.netloc!="raw.githubusercontent.com" or not (p.path.startswith("/OpenScore/Lieder/") or p.path.startswith("/musetrainer/library/9128876f6164d96997c877a2be843349a32bdabb/scores/")):
            return row("UNCHECKED","Недопустимый источник")
        path=cache/name
        if not path.is_file():
            with urlopen(Request(url,headers={"User-Agent":"KeyQuest-catalogue-validation/1.0"}),timeout=10) as f:
                final=urlparse(f.geturl())
                if final.scheme!="https" or final.netloc!="raw.githubusercontent.com":raise ValueError("unexpected redirect")
                data=f.read(max_file+1)
            if len(data)>max_file:raise ValueError("file exceeds audit size limit")
            with lock:
                if used+len(data)>max_total:return row("UNCHECKED","Лимит общего объёма проверки")
                used+=len(data)
            path.write_bytes(data)
        return row("DOWNLOADED")
    except Exception as e:
        return row("UNCHECKED",e)

with ThreadPoolExecutor(max_workers=8) as executor:
    rows=list(executor.map(download,urls))
(audit/"repertoire-downloads.tsv").write_text("url\tfile\tstatus\tdetail\n"+"\n".join("\t".join(r) for r in rows)+"\n",encoding="utf-8")
print("REPERTOIRE DOWNLOADS:",sum(r[2]=="DOWNLOADED" for r in rows),"/",len(rows),"bytes",used)

for reason,count in Counter(r[3] for r in rows if r[2]!="DOWNLOADED").most_common(10):
    print("REPERTOIRE DOWNLOAD BLOCKER:",count,reason[:240])
