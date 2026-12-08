"""Original schematic panels, not copied manual artwork or live LCD."""
from pathlib import Path
import re, json, hashlib, shutil
from PIL import Image, ImageDraw, ImageFont, ImageOps

root=Path("KeyQuest-v2.0")
assets=root/"app/src/main/assets/art_v33"
preview=Path("batch10-preview")
preview.mkdir(exist_ok=True)
source=Path("overlays/v39/GuidedCasio.kt").read_text(encoding="utf-8")
fontpath="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
boldpath="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
ink="#f6e8cd"; gold="#edbd63"; deep="#162237"
def txt(d,x,y,s,size=30,bold=False,color=ink,limit=900):
    f=ImageFont.truetype(boldpath if bold else fontpath,size)
    while f.getlength(s)>limit and size>12:
        size-=1; f=ImageFont.truetype(boldpath if bold else fontpath,size)
    d.text((x,y),s,font=f,fill=color,anchor="mm")
def button(d,x,y,w,h,key,label,active):
    on=key in active
    d.rounded_rectangle((x,y,x+w,y+h),radius=9,fill="#eac16e" if on else "#444e5e",outline="#ffe6aa" if on else "#788493",width=4 if on else 2)
    if on:d.rounded_rectangle((x-5,y-5,x+w+5,y+h+5),radius=13,outline=gold,width=3)
    parts=label.split("/")
    if len(parts)>1 and w<170:
        for i,s in enumerate(parts):txt(d,x+w/2,y+h/2+(i-(len(parts)-1)/2)*27,s,24,True,"#28251e" if on else ink,limit=w-12)
    else:txt(d,x+w/2,y+h/2,label,29,True,"#28251e" if on else ink,limit=w-12)
def render(skill,index,row):
    group,target=row[5].split(":");active=set(target.split(","))
    title=row[0]
    bg=ImageOps.fit(Image.open(assets/"background.jpg").convert("RGB"),(1080,670),method=Image.Resampling.LANCZOS)
    im=Image.blend(bg,Image.new("RGB",bg.size,deep),.23)
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((25,22,1055,648),radius=26,fill="#192436",outline=gold,width=3)
    txt(d,540,65,title,43,True,limit=970)
    txt(d,540,113,"CASIO WK-240 · условная схема панели",25,color="#d8c6a5")
    # Overview, actual relative groups: left controls, LCD, modes and keypad above right controls.
    d.rounded_rectangle((74,151,1006,269),radius=15,fill="#2c3646",outline="#8591a0",width=2)
    regions={"left":(93,169,340,248),"registration":(363,218,625,248),"modes":(664,167,795,210),"digits":(815,167,984,210),"right":(664,218,984,248)}
    d.rounded_rectangle((363,169,625,210),radius=5,fill="#83baca",outline="#9cccd6")
    txt(d,494,189,"ДИСПЛЕЙ",20,True,"#17374b")
    for g,(x,y,x2,y2) in regions.items():
        d.rounded_rectangle((x,y,x2,y2),radius=5,fill="#d5aa57" if g==group else "#566170",outline=gold if g==group else "#7c8897",width=3)
        txt(d,(x+x2)/2,(y+y2)/2,{"left":"Слева","registration":"REGISTRATION","modes":"Режимы","digits":"Цифры","right":"Нижняя правая группа"}[g],18,True,"#27221a" if g==group else ink,limit=x2-x-8)
    d.rounded_rectangle((63,293,1017,583),radius=15,fill="#2e394a",outline="#8793a1",width=2)
    known=set()
    def b(x,y,w,h,key,label=None):
        known.add(key);button(d,x,y,w,h,key,label or key,active)
    if group=="left":
        txt(d,540,316,"Слева от дисплея",24,True)
        for k,name in enumerate(("VIRTUAL HALL","RHYTHM EDITOR","METRONOME")):b(102+k*296,345,280,58,name)
        for k,(key,label) in enumerate((("INTRO","INTRO"),("NORMAL","NORMAL/FILL-IN"),("VAR.","VAR./FILL-IN"),("SYNCHRO/ENDING","SYNCHRO/ENDING"),("START/STOP","START/STOP"),("ACCOMP","ACCOMP/CHORDS"),("TEMPO−","TEMPO −"),("TEMPO+","TEMPO +"))):
            b(90+k*113,446,102,107,key,label)
    elif group=="modes":
        txt(d,540,316,"Между дисплеем и цифровым блоком",24,True)
        for k,name in enumerate(("TONE","RHYTHM","SONG BANK","MUSIC PRESET")):b(330,348+k*53,420,43,name)
    elif group=="digits":
        txt(d,540,315,"Цифровой блок справа от кнопок выбора режима",24,True)
        for k,name in enumerate(("7","8","9","4","5","6","1","2","3","0","−","+")):
            b(270+(k%3)*184,345+(k//3)*55,168,45,name)
    elif group=="right":
        txt(d,540,316,"Нижняя группа справа от дисплея",24,True)
        for k,(key,label) in enumerate((("SPLIT","SPLIT"),("LAYER","LAYER"),("AUTO","AUTO HARMONIZE/ARPEGGIATOR"),("PIANO/ORGAN","PIANO/ORGAN"),("RECORDER","RECORDER"),("FUNCTION","FUNCTION"))):
            b(83+k*153,405,140,110,key,label)
    elif group=="registration":
        txt(d,540,316,"REGISTRATION · под дисплеем",24,True)
        for k,key in enumerate(("BANK","AREA 1","AREA 2","AREA 3","AREA 4","STORE")):b(83+k*153,405,140,110,key)
    else:raise ValueError(group)
    assert active<=known,(skill,index,active-known)
    txt(d,540,615,"Золотым отмечены нужные органы управления",27,True)
    name="cas10_"+skill.lower()+"_"+str(index+1)+".jpg"
    out=assets/name;assert not out.exists()
    im.save(out,quality=92,optimize=True,subsampling=0)
    with Image.open(out) as check:assert check.size==(1080,670);check.verify()
    shutil.copyfile(out,preview/name)
    return name,{"skill":skill,"step":index+1,"target":row[5],"caption":row[6],"sha256":hashlib.sha256(out.read_bytes()).hexdigest()}
manifest={}
for skill,block in re.findall(r'unit\(Skill\.(CAS_\w+),"""\s*(.*?)\s*"""\)',source,re.S):
    rows=[l.strip().split("|") for l in block.splitlines() if l.strip()]
    assert len(rows)==4 and all(len(r)==7 for r in rows),skill
    for i,row in enumerate(rows):
        name,entry=render(skill,i,row);manifest[name]=entry
assert len(manifest)==40
(preview/"manifest.json").write_text(json.dumps({"batch":10,"files":manifest},ensure_ascii=False,indent=2),encoding="utf-8")
print("World 9: forty original schematic panels, verified control targets.")
