from html.parser import HTMLParser
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.parse import urlparse,urljoin
import sys
import re

SOURCE="https://fourscoreandmore.org/openscore/lieder/"
TARGET=Path("KeyQuest-v2.0/app/src/main/assets/repertoire.tsv")
class Catalogue(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.rows=[];self.row=None;self.cell=None;self.links=None
    def handle_starttag(self,tag,attrs):
        if tag=="tr": self.row=[]
        elif tag=="td" and self.row is not None: self.cell=[];self.links=[]
        elif tag=="a" and self.cell is not None:
            self.links.append(dict(attrs).get("href",""))
    def handle_data(self,data):
        if self.cell is not None:self.cell.append(data)
    def handle_endtag(self,tag):
        if tag=="td" and self.cell is not None:
            self.row.append((" ".join("".join(self.cell).split()),self.links))
            self.cell=None;self.links=None
        elif tag=="tr" and self.row is not None:
            if len(self.row)>=6:
                composer,collection,title=(self.row[i][0] for i in range(3))
                urls=[urljoin(SOURCE,x) for x in self.row[5][1]]
                midi=[x for x in urls if urlparse(x).scheme=="https" and urlparse(x).netloc=="raw.githubusercontent.com"
                      and urlparse(x).path.startswith("/OpenScore/Lieder/") and urlparse(x).path.lower().endswith((".mxl",".musicxml",".xml"))]
                if composer and title and midi:
                    self.rows.append((title,composer,collection,midi[0]))
            self.row=None

TARGET.parent.mkdir(parents=True,exist_ok=True)
try:
    req=Request(SOURCE,headers={"User-Agent":"KeyQuest-catalogue/1.0 (metadata only)"})
    with urlopen(req,timeout=35) as response:
        data=response.read(12*1024*1024)
    parser=Catalogue();parser.feed(data.decode("utf-8"))
    rows=list(dict.fromkeys(parser.rows))
    if len(rows)<1000:raise ValueError(f"Only {len(rows)} rows; source format may have changed")
    TARGET.write_text("\n".join("\t".join(row) for row in rows)+"\n",encoding="utf-8")
    print(f"OpenScore catalogue: {len(rows)} metadata records, no scores downloaded.")
except Exception as error:
    print("::warning::OpenScore catalogue unavailable; only bundled demo is available: "+str(error))
    TARGET.write_text("",encoding="utf-8")
