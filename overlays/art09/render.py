"""World 8: engraved time, dynamics and pedal diagrams on existing academy artwork."""
from pathlib import Path
import hashlib, json, re, shutil
from PIL import Image, ImageDraw, ImageFont, ImageOps

root=Path("KeyQuest-v2.0")
assets=root/"app/src/main/assets/art_v33"
preview=Path("batch09-preview")
preview.mkdir(exist_ok=True)
source=Path("overlays/v38/GuidedExpression.kt").read_text(encoding="utf-8")
# For @ examples, the explicit timing below is the written teaching exercise,
# not an acoustic model. Verify the prose anchors as well as the reference token.
cards=[
 ("DYN",2,"expr09_dynamics","Три уровня атаки","Одна нота, разные значения Velocity.","60:800:700:35 60:800:700:65 60:800:700:100",None,()),
 ("CRESC",0,"expr09_crescendo","Crescendo","Постепенно увеличивай скорость атаки.","60:1000:900:40 62:1000:900:55 64:1000:900:70 65:1000:900:85",None,()),
 ("LEGATO",1,"expr09_legato","Legato","Сравни короткие и почти связные удержания.","60:1000:350 62:1000:350 64:1000:350 65:1000:350 60:1000:900 62:1000:900 64:1000:900 65:1000:900",None,()),
 ("STACCATO",1,"expr09_staccato","Staccato","Короткие звуки, неизменный пульс.","60:1000:350 62:1000:350 64:1000:350 65:1000:350",None,()),
 ("DYN_ACCENT",2,"expr09_accent","Акцент","Выдели звук, не меняя темп.","60:1000:900:65 62:1000:900:65 60:1000:900:95 62:1000:900:55",None,()),
 ("PHRASE",1,"expr09_phrase","Вершина фразы","Мягкое усиление и возвращение.","60:700:650:42 62:700:650:58 64:700:650:80 62:700:650:58 60:900:800:42",None,()),
 ("PEDAL",3,"expr09_pedal","Педаль sustain","Отдельно: удержание клавиш и педали.","60:2000:1000 67:2000:1000",[(0,3500)],("на 1 нажми до и педаль","На 3 сыграй соль","На 4-и отпусти педаль")),
 ("PEDAL_CHANGE",2,"expr09_pedal_change","Смена педали","Отпусти перед новой нотой, нажми после.","60:2000:1000 67:2000:1000",[(0,1900),(2200,3500)],("на 2,2 секунды","Через секунду после атаки отпусти G4","На 4-и отпусти педаль")),
 ("RUBATO",1,"expr09_rubato","Rubato","Те же три ноты, другое движение времени.","60:700 62:700 64:700 60:650 62:550 64:900",None,()),
 ("INTERPRET",1,"expr09_interpret","Выразительное исполнение","Crescendo + legato, педаль отпущена.","60:1000:900:45 62:1000:900:60 64:1000:900:75 65:1000:900:90",[],("Атаки через секунду","удержание около 900 мс","Педаль отпущена")),
]
assert len(cards)==len({c[2] for c in cards})==10
ink="#28271f"; paper="#f4e7ca"; gold="#d6aa59"; dark="#17233b"
fontpath="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
boldpath="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
names={60:"C4",62:"D4",64:"E4",65:"F4",67:"G4"}
white=[60,62,64,65,67,69,71,72]
labels=["C4","D4","E4","F4","G4","A4","B4","C5"]

def font(size,bold=False): return ImageFont.truetype(boldpath if bold else fontpath,size)
def txt(d,x,y,s,size=30,bold=False,color=ink,limit=900):
    f=font(size,bold)
    while f.getlength(s)>limit and size>13:
        size-=1; f=font(size,bold)
    d.text((x,y),s,font=f,fill=color,anchor="mm")
def source_row(skill,i):
    m=re.search(r'unit\(Skill\.'+skill+r',"""\s*(.*?)\s*"""\)',source,re.S)
    assert m,skill
    rows=[l.strip().split("|") for l in m.group(1).splitlines() if l.strip()]
    assert len(rows)==4 and all(len(r)==8 for r in rows),skill
    return rows[i]
def parse(spec):
    result=[]; start=0
    for token in spec.split():
        p=token.split(":"); n=int(p[0]); slot=int(p[1]) if len(p)>1 else 700
        hold=int(p[2]) if len(p)>2 else slot; v=int(p[3]) if len(p)>3 else 80
        assert n in names and 100<=hold<=slot and 1<=v<=127
        result.append((n,start,slot,hold,v)); start+=slot
    return result,start
def render(card):
    skill,i,asset,title,subtitle,spec,pedal,anchors=card
    row=source_row(skill,i)
    if anchors:
        assert row[6]=="@" and all(a in row[1] for a in anchors),(skill,row[1])
    else:
        assert row[6]==spec,(skill,row[6],spec)
    if skill=="PEDAL_CHANGE":
        first=source_row(skill,1)[1]
        assert "1,9 секунды" in first and "Через одну секунду отпусти клавишу" in first
    if skill=="INTERPRET":
        assert "Practice.INTERPRET->listOf(45,60,75,90)" in source
    tones,total=parse(spec)
    has_velocity=skill in ("DYN","CRESC","DYN_ACCENT","PHRASE","INTERPRET")
    bg=ImageOps.fit(Image.open(assets/"background.jpg").convert("RGB"),(1080,760),method=Image.Resampling.LANCZOS)
    im=Image.blend(bg,Image.new("RGB",bg.size,dark),.20)
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((24,23,1056,737),radius=29,fill="#10192a",outline=gold,width=3)
    d.rounded_rectangle((38,37,1042,723),radius=23,fill=paper,outline="#8c693a",width=3)
    d.rounded_rectangle((48,47,1032,713),radius=17,outline="#c4a575",width=2)
    txt(d,540,84,title,46,True,limit=930)
    txt(d,540,136,subtitle,30,limit=930)
    d.line((82,164,998,164),fill="#b79a65",width=2)
    left,right=135,968
    x=lambda ms:left+(right-left)*ms/total
    base=340
    txt(d,540,186,"Длина полосы = удержание клавиши",26,True)
    if has_velocity:
        txt(d,540,211,"Высота и число = Velocity, не громкость в дБ",23)
    else:
        txt(d,540,211,"Расстояние между началами = время между атаками",23)
    for n,start,slot,hold,v in tones:
        xx=x(start); end=x(start+hold); center=x(start+slot/2)
        d.line((xx,236,xx,base+8),fill="#c9b994",width=2)
        h=24+v*0.68 if has_velocity else 50
        d.rounded_rectangle((xx+2,base-h,max(xx+4,end-2),base),radius=4,fill="#b27c30",outline="#754b1d",width=2)
        txt(d,center,base+23,names[n],25,True,limit=max(48,int(x(slot)-left)-3))
        if has_velocity: txt(d,(xx+end)/2,base-h-13,str(v),21,True,limit=max(34,int(end-xx)))
    d.line((left,base,right,base),fill=ink,width=2)
    d.line((right,236,right,base+8),fill="#c9b994",width=2)
    if pedal is not None:
        txt(d,540,395,"Педаль CC64: зелёная полоса = нажата",26,True)
        d.rounded_rectangle((left,416,right,448),radius=6,fill="#ded1b2",outline="#79694d",width=2)
        for a,b in pedal:
            assert 0<=a<b<=total
            d.rounded_rectangle((x(a),416,x(b),448),radius=5,fill="#46785b",outline="#274732",width=2)
        ticks=sorted({0,total,*[t for span in pedal for t in span]})
        for j,t in enumerate(ticks):
            d.line((x(t),450,x(t),460),fill=ink,width=2)
            # Adjacent marks in pedal-change stay legible on alternating rows.
            yy=474+(j%2)*25
            txt(d,x(t),yy,("{:g}".format(t/1000).replace(".",",")+" с"),22,True)
        if not pedal: txt(d,540,432,"Отпущена весь пример",23,True)
    elif skill=="LEGATO":
        split=x(4000)
        d.line((split,230,split,382),fill="#825c30",width=3)
        txt(d,(left+split)/2,410,"350 мс удержание",26,True)
        txt(d,(split+right)/2,410,"900 мс удержание",26,True)
        txt(d,540,452,"Обе группы: атаки через 1 секунду",25)
    elif skill=="RUBATO":
        split=x(2100)
        d.line((split,230,split,382),fill="#825c30",width=3)
        txt(d,(left+split)/2,410,"700 / 700 / 700 мс",25,True)
        txt(d,(split+right)/2,410,"650 / 550 / 900 мс",25,True)
        txt(d,540,452,"Одинаковая сумма: 2100 мс",25)
    elif skill=="STACCATO":
        txt(d,540,410,"350 мс звук · 650 мс пауза",30,True)
        txt(d,540,452,"Следующая атака ровно через 1 секунду",25)
    else:
        txt(d,540,424,"Время идёт слева направо",27,True)
    used={n for n,*_ in tones}
    x0,w,y0,y1=132,102,528,652
    for k,n in enumerate(white):
        xx=x0+k*w
        d.rounded_rectangle((xx,y0,xx+w-2,y1),radius=6,fill="#ebc26e" if n in used else "#fffaf0",outline="#504839",width=2)
    for k in (0,1,3,4,5):
        xx=x0+(k+1)*w-29
        d.rounded_rectangle((xx,y0,xx+56,y0+78),radius=5,fill="#20252c",outline="#111a24",width=2)
    for k,label in enumerate(labels): txt(d,x0+k*w+w/2,631,label,27,white[k] in used,limit=90)
    txt(d,540,684,"Золотые клавиши: используются в примере",27,True)
    out=assets/(asset+".jpg"); assert not out.exists()
    im.save(out,quality=94,subsampling=0,optimize=True)
    with Image.open(out) as check:
        assert check.size==(1080,760); check.verify()
    shutil.copyfile(out,preview/out.name)
    return {"skill":skill,"step":i+1,"spec":spec,"pedal_ms":pedal,"source_token":row[6],"sha256":hashlib.sha256(out.read_bytes()).hexdigest()}
manifest={c[2]+".jpg":render(c) for c in cards}
(preview/"manifest.json").write_text(json.dumps({"batch":9,"files":manifest,"art":"Existing painted academy backdrop; new precise time/key/velocity diagrams"},ensure_ascii=False,indent=2),encoding="utf-8")
assert len(list(preview.glob("*.jpg")))==10
print("Batch 09: 10 verified JPEGs; time, velocity, keyboard and pedal diagrams.")
