"""Original procedural scenic banners, not photographic artwork.
The course map remains native; these images carry no interactive elements."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter,ImageChops
import math,random,hashlib,json
root=Path("KeyQuest-v2.0/app/src/main/assets/art_v33")
preview=Path("world-scenes-preview");preview.mkdir(exist_ok=True)
W,H=1080,360
palettes=[
("#253b36","#14252c","#e6c681"),("#3c3152","#20223e","#d7b5f1"),
("#573927","#292b39","#f0b87a"),("#23505c","#192e46","#9bddd9"),
("#2b4c37","#1c2934","#c2dfa0"),("#503d5c","#25243d","#e1b9dd"),
("#20445b","#1c2a42","#a6d8fa"),("#57313e","#312333","#f1bbc0"),
("#344754","#202d3b","#b5dae7"),("#514332","#302c37","#f2d5a1"),
("#43335e","#282642","#d9b9f5"),("#62452e","#312b40","#f6d991")]
def rgb(x):return tuple(bytes.fromhex(x.lstrip("#")))
def mix(a,b,t):return tuple(round(x+(y-x)*t) for x,y in zip(a,b))
def render(n,palette):
    sky,base,gold=map(rgb,palette)
    rng=random.Random(3100+n)
    im=Image.new("RGB",(W,H));d=ImageDraw.Draw(im)
    for y in range(H):
        d.line((0,y,W,y),fill=mix(sky,base,y/H))
    glow=Image.new("RGB",im.size);g=ImageDraw.Draw(glow)
    g.ellipse((260,-180,820,330),fill=mix(sky,gold,.42))
    im=ImageChops.screen(im,glow.filter(ImageFilter.GaussianBlur(105)))
    d=ImageDraw.Draw(im)
    for _ in range(90):
        x=rng.randrange(W);y=rng.randrange(0,210)
        rr=rng.choice([1,1,1,2])
        d.ellipse((x-rr,y-rr,x+rr,y+rr),fill=mix(sky,gold,rng.uniform(.25,.65)))
    for layer in range(3):
        pts=[(0,H)]
        for x in range(0,W+80,80):
            y=205+layer*37+round(22*math.sin(x/110+n+layer))+rng.randrange(-18,18)
            pts.append((x,y))
        pts += [(W,H)]
        d.polygon(pts,fill=mix(base,sky,.42-layer*.13))
    shadow=mix(base,(4,8,17),.52)
    wall=mix(base,gold,.17)
    edge=mix(base,gold,.40)
    def rect(x,y,w,h,fill=shadow):d.rectangle((x,y,x+w,y+h),fill=fill)
    def arch(x,y,w,h):
        rect(x,y+w//2,w,h-w//2,wall)
        d.ellipse((x,y,x+w,y+w),fill=wall)
        rect(x+8,y+w//2,w-16,h-w//2,shadow)
        d.ellipse((x+8,y+8,x+w-8,y+w-8),fill=shadow)
        d.arc((x,y,x+w,y+w),180,360,fill=edge,width=3)
    def tower(x,y,w,h):
        rect(x,y,w,h,wall)
        d.polygon([(x-9,y),(x+w/2,y-w*.78),(x+w+9,y)],fill=shadow)
        for k in range(2):
            yy=y+18+k*42
            if yy+17<y+h:rect(x+w//2-4,yy,8,16,gold)
    def pine(x,y,h):
        rect(x-3,y-h//2,6,h//2,shadow)
        for k in range(3):
            yy=y-h+k*h*.21
            d.polygon([(x,yy),(x-h*(.20+k*.03),yy+h*.53),(x+h*(.20+k*.03),yy+h*.53)],fill=shadow)
    def orb(x,y,r):
        d.ellipse((x-r,y-r,x+r,y+r),fill=mix(base,gold,.65),outline=gold,width=2)
    if n==1:
        tower(310,142,88,174);tower(690,142,88,174)
        rect(386,168,315,148,wall);arch(480,183,120,133)
        for x in range(395,690,33):rect(x,153,19,17,wall)
        for x in (100,170,910,980):pine(x,330,120)
    elif n==2:
        for x in (80,250,700,870):
            rect(x,80,130,242,wall)
            for y in (95,150,205,260):
                rect(x+6,y+35,118,5,edge)
                for j in range(11):
                    h=rng.randint(19,33);rect(x+10+j*10,y+35-h,7,h,mix(base,gold,rng.uniform(.22,.72)))
        arch(455,88,170,224)
        orb(540,137,19)
    elif n==3:
        for x,y in [(200,250),(420,205),(660,220),(875,255)]:
            rect(x-22,y,44,74,wall)
            d.ellipse((x-36,y-14,x+36,y+14),fill=edge)
            for j in range(3):d.line((x-24+j*24,y+9,x-24+j*24,y+64),fill=shadow,width=3)
        for j in range(5):d.arc((100+j*36,55+j*16,980-j*36,320-j*6),195,345,fill=mix(base,gold,.45),width=2)
    elif n==4:
        for x in (230,550):
            d.arc((x,162,x+300,350),180,360,fill=edge,width=15)
            rect(x,238,300,12,wall)
            for j in range(6):rect(x+j*60,228,7,40,edge)
        for y in range(290,350,13):d.line((110,y,970,y),fill=mix(base,gold,.17),width=2)
    elif n==5:
        for x in range(75,1050,100):pine(x,325,rng.randint(85,170))
        for j in range(7):
            x=350+j*55;y=304-j*13
            rect(x,y,52,10,edge)
            orb(x+26,y-11,6)
    elif n==6:
        for x in (160,330,500,670,840):
            rect(x,104,24,216,wall);rect(x-9,100,42,12,edge)
        for x in (185,355,525,695):arch(x,110,142,185)
        for x,y,r in [(450,137,14),(540,102,18),(630,137,14)]:orb(x,y,r)
        d.line((450,137,540,102,630,137),fill=gold,width=2)
    elif n==7:
        for y in range(245,350,9):
            x=rng.randrange(140,310)
            d.line((x,y,W-x,y),fill=mix(base,gold,rng.uniform(.12,.32)),width=2)
        for j in range(5):
            d.ellipse((540-32-j*55,248-j*6,540+32+j*55,260+j*10),outline=mix(base,gold,.4-j*.05),width=2)
        orb(540,96,39)
    elif n==8:
        tower(465,100,150,230)
        for j in range(3):
            d.arc((350-j*35,65-j*15,730+j*35,330+j*10),205,330,fill=edge,width=3)
        orb(540,150,14)
    elif n==9:
        rect(175,160,730,153,wall)
        d.polygon([(145,160),(540,82),(935,160)],fill=shadow)
        for x in (250,740):arch(x,174,90,125)
        rect(385,221,310,64,shadow)
        for j in range(18):
            rect(391+j*16,228,14,48,mix(base,gold,.75))
            if j%7 in (0,1,3,4,5):rect(401+j*16,228,9,29,shadow)
    elif n==10:
        for x in (165,355,545,735):
            arch(x,155,140,165)
            for j in range(5):d.line((x+36,212+j*10,x+104,212+j*10),fill=edge,width=2)
            orb(x+70,230,6)
    elif n==11:
        for x,y,r in [(280,215,48),(410,145,35),(540,110,24),(670,145,35),(800,215,48)]:
            orb(x,y,r);d.arc((x-r-12,y-r-12,x+r+12,y+r+12),10,300,fill=edge,width=2)
        d.line((280,215,410,145,540,110,670,145,800,215),fill=gold,width=2)
    else:
        rect(130,100,820,240,wall)
        arch(385,85,310,255)
        for x in (145,205,855,915):rect(x,102,28,234,shadow)
        for x in (285,795):orb(x,160,13)
        for y in (290,307,324):rect(315-(y-290),y,450+2*(y-290),8,edge)
    # Foreground vignette keeps decorative panoramas calm.
    shade=Image.new("RGBA",im.size);sd=ImageDraw.Draw(shade)
    for y in range(65):
        sd.line((0,H-65+y,W,H-65+y),fill=(5,9,17,round(y*1.6)))
    im=Image.alpha_composite(im.convert("RGBA"),shade).convert("RGB")
    name=f"world_scene_{n}.jpg";out=root/name
    im.save(out,quality=94,optimize=True,subsampling=0)
    with Image.open(out) as check:assert check.size==(W,H);check.verify()
    (preview/name).write_bytes(out.read_bytes())
    return hashlib.sha256(out.read_bytes()).hexdigest()
manifest={f"world_scene_{i}.jpg":render(i,p) for i,p in enumerate(palettes,1)}
assert len(manifest)==len(set(manifest.values()))==12
(preview/"manifest.json").write_text(json.dumps(manifest,indent=2),encoding="utf-8")
