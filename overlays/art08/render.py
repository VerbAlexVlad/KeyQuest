"""World 7: exact educational artwork on the academy's existing painted background."""
from pathlib import Path
import hashlib, json, re, shutil
from PIL import Image, ImageDraw, ImageFont, ImageOps

root = Path("KeyQuest-v2.0")
assets = root / "app/src/main/assets/art_v33"
preview = Path("batch08-preview")
preview.mkdir(exist_ok=True)
source = Path("overlays/v38/GuidedExpression.kt").read_text(encoding="utf-8")
# Skill, step, stable asset, title, instruction, verified source example.
cards = [
    ("EAR_DIRECTION",0,"ear08_direction","Движение вверх","Каждый следующий звук выше предыдущего.","60 62 64"),
    ("EAR_COMPARE",1,"ear08_compare","Высота и громкость","Вторая нота выше, хотя её атака мягче.","60:800:650:100 64:800:650:38"),
    ("EAR_VOICE",2,"ear08_voice","Повтори голосом","Послушай, напой, затем проверь на клавишах.","60 62 60"),
    ("EAR_INTERVAL",0,"ear08_interval","Две терции","Малая: 3 полутона. Большая: 4 полутона.","60 63 60 64"),
    ("EAR_MODE",1,"ear08_mode","До мажор","От тоники до тоники: восемь нот по порядку.","60 62 64 65 67 69 71 72"),
    ("EAR_CHORD",1,"ear08_chord","Мажор и минор","Нажимай три ноты каждого аккорда вместе.","60+64+67:1000 60+63+67:1000"),
    ("EAR_RHYTHM",2,"ear08_rhythm","Ритмический диктант","Две восьмые, четверть и половинная.","60:250 60:250 60:500 60:1000"),
    ("EAR_DICTATION",2,"ear08_dictation","Запомни мелодию","Подъём, повтор, спуск. Сначала слушай.","60 67 67 64"),
    ("EAR_PICK",2,"ear08_pick","Подбор на слух","Нажимай ноты именно в указанной октаве.","60 65 62 60"),
    ("EAR_INNER",1,"ear08_inner","Внутренний слух","Представь звучание, затем включи пример.","60 62 64 62 60"),
]
assert len(cards) == len({c[2] for c in cards}) == 10
names = {60:"C4",62:"D4",63:"E♭4",64:"E4",65:"F4",67:"G4",69:"A4",71:"B4",72:"C5"}
steps = {60:0,62:1,63:2,64:2,65:3,67:4,69:5,71:6,72:7}
white = [60,62,64,65,67,69,71,72]
black = {0:61,1:63,3:66,4:68,5:70}
ink = "#29271f"
paper = "#f4e7ca"
gold = "#d9ab57"
selected = "#ebc26e"
dark = "#17233b"
serif = "/usr/share/fonts/truetype/freefont/FreeSerif.ttf"
sans = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
bold = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

def font(size, strong=False):
    return ImageFont.truetype(bold if strong else sans,size)

def centered(d, x, y, txt, size=32, color=ink, strong=False, max_width=900):
    f = font(size,strong)
    while f.getlength(txt) > max_width and size > 20:
        size -= 1
        f = font(size,strong)
    d.text((x,y),txt,font=f,fill=color,anchor="mm")

def source_spec(skill, index):
    m = re.search(r'unit\(Skill\.'+skill+r',"""\s*(.*?)\s*"""\)',source,re.S)
    assert m, skill
    rows = [line.strip().split("|") for line in m.group(1).splitlines() if line.strip()]
    assert len(rows)==4 and all(len(r)==8 for r in rows), skill
    return rows[index][6]

def render(card):
    skill,index,asset,title,subtitle,spec = card
    assert source_spec(skill,index)==spec,(skill,index,source_spec(skill,index),spec)
    tones = [tuple(map(int,t.split(":")[0].split("+"))) for t in spec.split()]
    assert all(n in names for chord in tones for n in chord)
    pitches = {n for chord in tones for n in chord}
    # Keep the original painted academy art visible around the sheet.
    bg = ImageOps.fit(Image.open(assets/"background.jpg").convert("RGB"),(1000,660),method=Image.Resampling.LANCZOS)
    im = Image.blend(bg,Image.new("RGB",bg.size,dark),.22)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((24,23,976,638),radius=29,fill="#10192a",outline=gold,width=3)
    d.rounded_rectangle((38,37,962,624),radius=23,fill=paper,outline="#8c693a",width=3)
    d.rounded_rectangle((48,47,952,614),radius=17,outline="#c4a575",width=2)
    centered(d,500,83,title,46,strong=True,max_width=865)
    centered(d,500,136,subtitle,30,max_width=865)
    d.line((82,164,918,164),fill="#b79a65",width=2)
    # Staff: E4 bottom line; C4 ledger; 11 px per diatonic step.
    top,bottom = 192,280
    for i in range(5):
        d.line((90,top+i*22,928,top+i*22),fill=ink,width=2)
    # Real treble-clef font, not a decorative music symbol.
    cf=ImageFont.truetype(serif,126)
    bb=cf.getbbox("𝄞")
    d.text((96,155-bb[1]),"𝄞",font=cf,fill=ink)
    rhythm = skill=="EAR_RHYTHM"
    if rhythm:
        centered(d,184,225,"4",35,strong=True)
        centered(d,184,269,"4",35,strong=True)
    left,right = (275,815) if rhythm else (220,875)
    xs = [round(left+(right-left)*i/max(1,len(tones)-1)) for i in range(len(tones))]
    if len(tones)==2:
        xs=[360,690]
    if skill=="EAR_INTERVAL":
        xs=[260,390,640,770]
    ys = lambda n: 302-11*steps[n]
    # Head/stem construction: quarter heads, except the beamed eighths and half in rhythm.
    for i,(x,chord) in enumerate(zip(xs,tones)):
        for n in chord:
            y=ys(n)
            if n==60:
                d.line((x-25,y,x+25,y),fill=ink,width=3)
            if n==63:
                centered(d,x-34,y,"♭",38,strong=False)
            hollow = rhythm and i==3
            # Tilted engraved note head.
            head = Image.new("RGBA",(48,38),(0,0,0,0))
            hd = ImageDraw.Draw(head)
            hd.ellipse((6,10,42,29),fill=paper if hollow else ink,outline=ink,width=3 if hollow else 1)
            head = head.rotate(15,resample=Image.Resampling.BICUBIC)
            im.paste(head,(x-24,y-19),head)
        low_y=max(ys(n) for n in chord)
        high_y=min(ys(n) for n in chord)
        stem_top = high_y-63
        d.line((x+15,low_y,x+15,stem_top),fill=ink,width=4)
        label = ("1","и","2","3–4")[i] if rhythm else " + ".join(names[n] for n in chord)
        centered(d,x,344,label,31 if len(chord)==1 else 28,strong=True,max_width=275)
    if rhythm:
        d.line((xs[0]+15,ys(60)-63,xs[1]+15,ys(60)-63),fill=ink,width=9)
        d.line((902,top,902,bottom),fill=ink,width=3)
        centered(d,500,386,"Счёт: 1-и-2-3-4",31,strong=True)
    elif skill=="EAR_COMPARE":
        centered(d,360,386,"Velocity 100",30,strong=True)
        centered(d,690,386,"Velocity 38",30,strong=True)
    elif skill=="EAR_INTERVAL":
        centered(d,325,386,"Малая",30,strong=True)
        centered(d,705,386,"Большая",30,strong=True)
    elif skill=="EAR_CHORD":
        centered(d,360,386,"Мажор",30,strong=True)
        centered(d,690,386,"Минор",30,strong=True)
    else:
        centered(d,500,386,"Порядок звуков показан на нотном стане",28)
    # Accurate C4–C5 keyboard: two and three black keys in the correct positions.
    x0,w,y0,y1 = 108,98,426,552
    for i,n in enumerate(white):
        x=x0+i*w
        d.rounded_rectangle((x,y0,x+w-2,y1),radius=6,fill=selected if n in pitches else "#fffaf0",outline="#504839",width=2)
    for i,n in black.items():
        x=x0+(i+1)*w-29
        d.rounded_rectangle((x,y0,x+56,y0+78),radius=5,fill="#a56821" if n in pitches else "#20252c",outline="#111a24",width=2)
        if n in pitches:
            centered(d,x+28,y0+50,"E♭",24,color="#ffffff",strong=True,max_width=52)
    for i,n in enumerate(white):
        centered(d,x0+i*w+w/2,529,names[n],29,strong=n in pitches,max_width=90)
    centered(d,500,587,"Золотые клавиши: используемые в примере",28,strong=True,max_width=870)
    out=assets/(asset+".jpg")
    assert not out.exists(),out
    im.save(out,quality=94,subsampling=0,optimize=True)
    with Image.open(out) as check:
        assert check.size==(1000,660)
        check.verify()
    shutil.copyfile(out,preview/out.name)
    return {"skill":skill,"step":index+1,"spec":spec,"sha256":hashlib.sha256(out.read_bytes()).hexdigest()}

manifest={card[2]+".jpg":render(card) for card in cards}
(preview/"manifest.json").write_text(json.dumps({"batch":8,"art":"Existing academy background, exact newly engraved diagrams","files":manifest},ensure_ascii=False,indent=2),encoding="utf-8")
assert len(list(preview.glob("*.jpg")))==10
print("Batch 08: ten JPEGs, all examples matched to GuidedExpression, keyboard and note positions derived from MIDI.")
