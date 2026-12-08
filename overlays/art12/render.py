"""World 11: original exact treble-staff cards. Each measure is validated in eighth units."""
from pathlib import Path
import re, json, hashlib, shutil
from PIL import Image, ImageDraw, ImageFont, ImageOps
root=Path("KeyQuest-v2.0")
assets=root/"app/src/main/assets/art_v33"
preview=Path("batch12-preview");preview.mkdir(exist_ok=True)
source=Path("overlays/v41/GuidedCreativity.kt").read_text(encoding="utf-8")
fontpath="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
boldpath="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
musicpath="/usr/share/fonts/truetype/freefont/FreeSerif.ttf"
ink="#28271f";paper="#f4e7ca";gold="#d6aa59"
def txt(d,x,y,s,size=30,bold=False,limit=900):
    f=ImageFont.truetype(boldpath if bold else fontpath,size)
    while f.getlength(s)>limit and size>14:
        size-=1;f=ImageFont.truetype(boldpath if bold else fontpath,size)
    d.text((x,y),s,font=f,fill=ink,anchor="mm")
def render(skill,index,row):
    meter,body=row[5].split(" ",1)
    num,den=map(int,meter.split("/"));assert den==4 and num in (2,3,4)
    bars=[]
    lengths={"e":1,"q":2,"h":4,"w":8}
    for b in body.split("/"):
        events=[]
        for token in b.split():
            pitches,dur=token.split(":");assert dur in lengths
            ns=pitches.split("+");assert ns==["r"] or all(re.fullmatch(r"[A-G]b?[45]",n) for n in ns)
            assert ns!=["r"] or dur=="q"
            events.append((ns,dur))
        assert sum(lengths[dur] for _,dur in events)==num*2,(skill,index,b)
        bars.append(events)
    assert 1<=len(bars)<=4
    tall=len(bars)>2
    height=900 if tall else 620
    im=ImageOps.fit(Image.open(assets/"background.jpg").convert("RGB"),(1080,height),method=Image.Resampling.LANCZOS)
    im=Image.blend(im,Image.new("RGB",im.size,"#142136"),.2);d=ImageDraw.Draw(im)
    d.rounded_rectangle((24,23,1056,height-23),radius=29,fill="#10192a",outline=gold,width=3)
    d.rounded_rectangle((38,37,1042,height-37),radius=23,fill=paper,outline="#8c693a",width=3)
    txt(d,540,84,row[0],44,True,950);txt(d,540,133,"Мастерская музыки · учебный пример",29)
    gap=26
    mf=ImageFont.truetype(musicpath,155)
    def step(n):return (int(n[-1])-4)*7+"CDEFGAB".index(n[0])-2
    left,right=250,1000
    def staff(top):
        bottom=top+4*gap
        for i in range(5):d.line((75,top+i*gap,1005,top+i*gap),fill=ink,width=3)
        d.text((123,(top+bottom)/2),"\U0001d11e",font=mf,fill=ink,anchor="mm")
        txt(d,200,top+gap,str(num),47,True);txt(d,200,top+3*gap,str(den),47,True)
    staff(238)
    if tall:staff(528)
    forms={("CREATE_FORM",2):"ABA",("CREATE_FORM",3):"AABA",("CREATE_SONG",1):"AABA"}
    form=forms.get((skill,index))
    for j,bar in enumerate(bars):
        line=j//2
        slot=j%2
        top=238+line*290;bottom=top+4*gap
        def y(n):return bottom-step(n)*gap/2
        count=min(2,len(bars)-line*2)
        barw=(right-left)/count
        if form:txt(d,left+(slot+.5)*barw,top-49,form[j],32,True)
        start=0
        altered=set()
        for ns,dur in bar:
            # Slot centre respects written duration; independent eighth flags, never invented beams.
            x=left+slot*barw+25+(barw-50)*(start+lengths[dur]/2)/(num*2)
            start+=lengths[dur]
            if ns==["r"]:
                # Conventional quarter-rest zigzag and hook.
                d.line([(x-8,top+17),(x+9,top+43),(x-7,top+62),(x+9,top+78)],fill=ink,width=6,joint="curve")
                d.arc((x-9,top+71,x+12,top+91),65,285,fill=ink,width=5)
                continue
            ys=sorted(y(n) for n in ns)
            for n in ns:
                k=step(n)
                for ledger in range(-2,k-1,-2) if k<=-2 else range(10,k+1,2) if k>=10 else ():
                    ly=bottom-ledger*gap/2
                    d.line((x-25,ly,x+25,ly),fill=ink,width=3)
                yy=y(n)
                pitch=(n[0],n[-1])
                accidental=None
                if "b" in n:
                    if pitch not in altered: accidental="♭"
                    altered.add(pitch)
                elif pitch in altered:
                    accidental="♮"
                    altered.remove(pitch)
                if accidental:
                    d.text((x-29,yy-9),accidental,font=ImageFont.truetype(musicpath,43),fill=ink,anchor="mm")
                d.ellipse((x-15,yy-9,x+15,yy+9),fill=ink if dur in ("e","q") else paper,outline=ink,width=4)
            if dur!="w":
                up=sum(ys)/len(ys)>top+2*gap
                sx=x+13 if up else x-13
                sy=ys[-1] if up else ys[0];end=ys[0]-70 if up else ys[-1]+70
                d.line((sx,sy,sx,end),fill=ink,width=4)
                if dur=="e":
                    if up:d.line([(sx,end),(sx+17,end+18),(sx+23,end+36),(sx+12,end+48)],fill=ink,width=5,joint="curve")
                    else:d.line([(sx,end),(sx+17,end-18),(sx+23,end-36),(sx+12,end-48)],fill=ink,width=5,joint="curve")
        xx=left+(slot+1)*barw
        d.line((xx,top,xx,bottom),fill=ink,width=4)
    txt(d,540,height-169,"Размер "+meter+" · "+str(len(bars))+" "+("такт" if len(bars)==1 else "такта"),29,True)
    txt(d,540,height-118,"Сыграй пример, затем придумай свой вариант.",27)
    name="create12_"+skill.lower()+"_"+str(index+1)+".jpg"
    out=assets/name;assert not out.exists();im.save(out,quality=94,optimize=True,subsampling=0)
    with Image.open(out) as check:assert check.size==(1080,height);check.verify()
    shutil.copyfile(out,preview/name)
    return name,{"skill":skill,"step":index+1,"score":row[5],"bars":len(bars),"height":height,"caption":row[6],"sha256":hashlib.sha256(out.read_bytes()).hexdigest()}
manifest={}
for skill,block in re.findall(r'unit\(Skill\.(CREATE_\w+),"""\s*(.*?)\s*"""\)',source,re.S):
    rows=[l.strip().split("|") for l in block.splitlines() if l.strip()]
    assert len(rows)==4 and all(len(r)==7 for r in rows),skill
    for i,row in enumerate(rows):
        name,entry=render(skill,i,row);manifest[name]=entry
assert len(manifest)==40
(preview/"manifest.json").write_text(json.dumps({"batch":12,"files":manifest},ensure_ascii=False,indent=2),encoding="utf-8")
print("World 11: 40 original scores, validated measure durations.")
