from PIL import Image, ImageDraw, ImageFont, ImageFilter
import math, random, os
from pathlib import Path

OUT=Path(__file__).resolve().parents[1] / 'assets' / 'nebulaverse'
OUT.mkdir(parents=True,exist_ok=True)
random.seed(20261129)

FONT_REG='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
FONT_BOLD='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FONT_MONO='/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
FONT_MONO_B='/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'

def F(size,kind='reg'):
    path={'reg':FONT_REG,'bold':FONT_BOLD,'mono':FONT_MONO,'monob':FONT_MONO_B}[kind]
    return ImageFont.truetype(path,size)

def mix(a,b,t):
    return tuple(int(a[i]*(1-t)+b[i]*t) for i in range(3))

def base_bg(w,h,seed=0):
    rng=random.Random(seed)
    im=Image.new('RGB',(w,h))
    d=ImageDraw.Draw(im)
    c1=(5,8,27); c2=(16,8,37); c3=(5,20,34)
    for y in range(h):
        ty=y/max(1,h-1)
        color=mix(c1,c2,0.60*ty)
        color=mix(color,c3,0.20*math.sin(ty*math.pi))
        d.line((0,y,w,y),fill=color)
    bloom=Image.new('RGBA',(w,h),(0,0,0,0)); bd=ImageDraw.Draw(bloom,'RGBA')
    bd.ellipse((int(w*.05),int(h*.05),int(w*.52),int(h*.82)),fill=(99,42,182,35))
    bd.ellipse((int(w*.52),int(h*.00),int(w*.98),int(h*.86)),fill=(23,111,197,32))
    bloom=bloom.filter(ImageFilter.GaussianBlur(max(18,int(h*.13))))
    im=Image.alpha_composite(im.convert('RGBA'),bloom)
    d=ImageDraw.Draw(im,'RGBA')
    for i in range(int(w*h/1700)):
        x=rng.randrange(w); y=rng.randrange(h); r=rng.choice([1,1,1,2])
        color=rng.choice([(180,210,255,110),(230,180,255,120),(130,235,255,120),(255,210,235,90)])
        d.ellipse((x-r,y-r,x+r,y+r),fill=color)
    for x in range(0,w,48): d.line((x,0,x,h),fill=(60,100,180,14),width=1)
    for y in range(0,h,48): d.line((0,y,w,y),fill=(60,100,180,12),width=1)
    return im

def glow(im, box, color, blur=24, alpha=120):
    layer=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(layer,'RGBA')
    d.ellipse(box,fill=(*color,alpha))
    layer=layer.filter(ImageFilter.GaussianBlur(blur))
    return Image.alpha_composite(im.convert('RGBA'),layer)

def round_panel(d,box,outline=(80,160,255,180),fill=(8,14,38,220),radius=16,width=2):
    d.rounded_rectangle(box,radius=radius,fill=fill,outline=outline,width=width)

def label(d,xy,text,size=16,color=(225,235,255),kind='mono',anchor=None):
    d.text(xy,text,font=F(size,kind),fill=color,anchor=anchor)

def draw_planet(im,cx,cy,r,color,phase=0):
    im=glow(im,(cx-r*1.25,cy-r*1.25,cx+r*1.25,cy+r*1.25),color,blur=int(r*.35),alpha=95)
    d=ImageDraw.Draw(im,'RGBA')
    disc=Image.new('RGBA',(r*2+4,r*2+4),(0,0,0,0)); p=disc.load()
    for y in range(disc.height):
      for x in range(disc.width):
        dx=(x-r-2)/r; dy=(y-r-2)/r; rr=dx*dx+dy*dy
        if rr<=1:
          shade=max(0,1-math.sqrt(rr))
          p[x,y]=(*tuple(int(v*(0.42+0.58*shade)) for v in color),255)
    im.alpha_composite(disc,(int(cx-r-2),int(cy-r-2)))
    d=ImageDraw.Draw(im,'RGBA')
    for k in range(7):
      yy=cy-r*.65+k*r*.19
      d.arc((cx-r*.82,yy-r*.18,cx+r*.82,yy+r*.28),start=0,end=180,fill=(235,245,255,32),width=2)
    for k in range(5):
      ang=phase+k*1.37
      px=cx+math.cos(ang)*r*.55; py=cy+math.sin(ang)*r*.55
      d.ellipse((px-3,py-3,px+3,py+3),fill=(255,255,255,70))
    pts=[]; angle=phase*.5
    for q in range(181):
      a=2*math.pi*q/180
      pts.append((cx+math.cos(a+angle)*r*1.55,cy+math.sin(a+angle)*r*.42))
    d.line(pts,fill=(*color,190),width=3)
    ma=phase*1.8
    mx=cx+math.cos(ma)*r*1.55; my=cy+math.sin(ma)*r*.42
    d.ellipse((mx-6,my-6,mx+6,my+6),fill=(245,245,255,240),outline=(*color,230),width=2)
    return im

def icon_chat(d,cx,cy,col):
    d.rounded_rectangle((cx-23,cy-15,cx+23,cy+15),radius=8,outline=(*col,255),width=3)
    d.polygon([(cx-10,cy+14),(cx-18,cy+25),(cx+2,cy+14)],fill=(*col,255))
    for k in [-10,0,10]:d.ellipse((cx+k-2,cy-2,cx+k+2,cy+2),fill=(*col,255))
def icon_cart(d,cx,cy,col):
    d.line((cx-23,cy-19,cx-15,cy-19,cx-8,cy+9,cx+20,cy+9),fill=(*col,255),width=3)
    d.line((cx-10,cy-8,cx+23,cy-8,cx+16,cy+7,cx-7,cy+7),fill=(*col,255),width=3)
    d.ellipse((cx-6,cy+15,cx+1,cy+22),outline=(*col,255),width=3);d.ellipse((cx+12,cy+15,cx+19,cy+22),outline=(*col,255),width=3)
def icon_browser(d,cx,cy,col):
    d.rounded_rectangle((cx-25,cy-20,cx+25,cy+20),radius=5,outline=(*col,255),width=3)
    d.line((cx-25,cy-8,cx+25,cy-8),fill=(*col,255),width=2)
    for k in [-16,-8,0]:d.ellipse((cx+k-2,cy-15,cx+k+2,cy-11),fill=(*col,255))
    d.line((cx-12,cy+2,cx-3,cy+10,cx+12,cy-1),fill=(*col,255),width=3)
def icon_android(d,cx,cy,col):
    d.arc((cx-20,cy-18,cx+20,cy+15),180,360,fill=(*col,255),width=4)
    d.line((cx-20,cy-2,cx-20,cy+18),fill=(*col,255),width=4);d.line((cx+20,cy-2,cx+20,cy+18),fill=(*col,255),width=4)
    d.line((cx-10,cy-22,cx-18,cy-32),fill=(*col,255),width=3);d.line((cx+10,cy-22,cx+18,cy-32),fill=(*col,255),width=3)
    d.ellipse((cx-8,cy-12,cx-4,cy-8),fill=(*col,255));d.ellipse((cx+4,cy-12,cx+8,cy-8),fill=(*col,255))

def save_gif(frames,path,duration=160):
    rgb=[f.convert('RGB') for f in frames]
    pal=rgb[0].quantize(colors=256,method=Image.Quantize.MEDIANCUT)
    pal.info.pop('transparency', None)
    q=[f.quantize(palette=pal,dither=Image.Dither.NONE) for f in rgb]
    for img in q: img.info.clear()
    q[0].save(path,save_all=True,append_images=q[1:],duration=duration,loop=0,optimize=True,disposal=2)

def project_worlds():
    w,h=1200,420; frames=[]
    names=['RETRO CHAT','UNIMART','PORTFOLIO','TESSERA']
    subs=['SOCIAL PLATFORM','CAMPUS MARKETPLACE','PERSONAL WEB','ANDROID LAUNCHER']
    stacks=['React  ·  FastAPI','React  ·  PostgreSQL','Next.js  ·  TypeScript','Android  ·  Java']
    colors=[(255,74,199),(42,223,255),(171,101,255),(255,190,77)]
    icons=[icon_chat,icon_cart,icon_browser,icon_android]
    for fi in range(10):
      t=2*math.pi*fi/10
      im=base_bg(w,h,44); d=ImageDraw.Draw(im,'RGBA')
      label(d,(32,24),'NEBULAVERSE  /  FEATURED PROJECT WORLDS',18,(200,205,255),'monob')
      label(d,(1168,26),'04 SYSTEMS ONLINE',12,(100,220,255),'monob','ra')
      d.line((32,54,1168,54),fill=(91,83,190,130),width=1)
      for i in range(4):
        x=26+i*292; box=(x,72,x+270,394)
        round_panel(d,box,outline=(*colors[i],210),fill=(7,10,31,235),radius=20,width=2)
        d.line((x+18,83,x+252,83),fill=(*colors[i],150),width=2)
        for k in range(12):
          sx=x+random.Random(i*100+k).randrange(20,250); sy=random.Random(i*200+k).randrange(95,250)
          a=120+int(80*(.5+.5*math.sin(t*2+k)))
          d.ellipse((sx-1,sy-1,sx+1,sy+1),fill=(*colors[i],a))
        cx=x+135; cy=190
        im=draw_planet(im,cx,cy,64,colors[i],phase=t+i*.85)
        d=ImageDraw.Draw(im,'RGBA')
        icons[i](d,cx,cy,colors[i])
        ox=cx+math.cos(t+i)*95; oy=cy+math.sin(t+i)*24
        d.ellipse((ox-5,oy-5,ox+5,oy+5),fill=(255,255,255,245),outline=(*colors[i],255),width=2)
        label(d,(cx,278),names[i],20,(245,245,255),'bold','mm')
        label(d,(cx,305),subs[i],10,(*colors[i],255),'monob','mm')
        label(d,(cx,344),stacks[i],12,(201,214,245),'mono','mm')
        barw=180; bx=x+45; by=367
        d.rounded_rectangle((bx,by,bx+barw,by+7),radius=4,fill=(28,33,68,255))
        d.rounded_rectangle((bx,by,bx+barw*(.62+.2*(.5+.5*math.sin(t*2+i))),by+7),radius=4,fill=(*colors[i],220))
      label(d,(600,410),'OPEN THE SOURCE  ·  EXPLORE THE WORLD',11,(144,160,225),'monob','mm')
      frames.append(im)
    save_gif(frames,OUT/'project-worlds.gif',duration=170)

def open_source_network():
    w,h=1100,310;frames=[]
    for fi in range(10):
      t=2*math.pi*fi/10
      im=base_bg(w,h,71); d=ImageDraw.Draw(im,'RGBA')
      label(d,(30,25),'OPEN SOURCE  /  UPSTREAM CONTRIBUTION NETWORK',18,(223,226,255),'monob')
      label(d,(1070,27),'VERIFIED MERGES',12,(126,243,192),'monob','ra')
      d.line((30,50,1070,50),fill=(78,100,190,150),width=1)
      im=glow(im,(470,80,630,240),(138,80,255),blur=32,alpha=100);d=ImageDraw.Draw(im,'RGBA')
      d.ellipse((493,101,607,215),fill=(12,18,55,230),outline=(153,112,255,255),width=3)
      d.ellipse((507,115,593,201),outline=(69,220,255,190),width=2)
      label(d,(550,151),'< >',27,(226,243,255),'monob','mm')
      label(d,(550,185),'UPSTREAM',10,(161,190,255),'monob','mm')
      cards=[(40,93,335,270,'ShareNova','03 MERGED PRs',[2,7,8],(255,93,205)),(765,93,1060,270,'VGLUG / Python Blog','02 MERGED PRs',[86,88],(67,221,255))]
      for x1,y1,x2,y2,name,meta,prs,col in cards:
        round_panel(d,(x1,y1,x2,y2),outline=(*col,210),fill=(8,13,37,242),radius=16,width=2)
        d.ellipse((x1+18,y1+17,x1+48,y1+47),fill=(*col,70),outline=(*col,255),width=2)
        d.ellipse((x1+28,y1+27,x1+38,y1+37),fill=(245,250,255,255))
        label(d,(x1+60,y1+34),name,16,(240,244,255),'bold')
        label(d,(x1+18,y1+72),meta,12,(*col,255),'monob')
        px=x1+22
        for p in prs:
          d.rounded_rectangle((px,y1+103,px+74,y1+139),radius=8,fill=(18,25,58,250),outline=(*col,190),width=1)
          label(d,(px+37,y1+121),f'PR #{p}',10,(245,245,255),'monob','mm')
          px+=82
        label(d,(x1+18,y1+157),'MERGED INTO UPSTREAM',9,(135,175,201),'monob')
      left=(335,180); center=(493,158); right=(607,158); right_end=(765,180)
      d.line((left,center),fill=(255,93,205,140),width=3)
      d.line((right,right_end),fill=(67,221,255,140),width=3)
      for sx,ex,sy,ey,col,phase in [(335,493,180,158,(255,93,205),0),(607,765,158,180,(67,221,255),1.4)]:
        for k in range(3):
          q=(t/(2*math.pi)+k/3+phase*.1)%1
          x=sx+(ex-sx)*q; y=sy+(ey-sy)*q
          d.ellipse((x-5,y-5,x+5,y+5),fill=(*col,220),outline=(255,255,255,170),width=1)
      im=glow(im,(510,238,590,296),(80,255,180),blur=18,alpha=55);d=ImageDraw.Draw(im,'RGBA')
      label(d,(550,256),'05',27,(122,255,175),'bold','mm')
      label(d,(550,283),'MERGED',10,(187,218,232),'monob','mm')
      frames.append(im)
    save_gif(frames,OUT/'opensource-network.gif',duration=180)

def tech_constellation():
    w,h=1100,320;frames=[]
    groups=[
      ('LANGUAGES',['JavaScript','TypeScript','Python','Java'],(255,194,93)),
      ('FRONTEND',['React','Next.js','Vite','Tailwind'],(82,219,255)),
      ('BACKEND + DATA',['FastAPI','PostgreSQL','Redis'],(176,119,255)),
      ('CLOUD + DEVICE',['Cloudflare','R2','Android','GitHub Actions'],(80,244,178)),
    ]
    for fi in range(10):
      t=2*math.pi*fi/10
      im=base_bg(w,h,91);d=ImageDraw.Draw(im,'RGBA')
      label(d,(30,25),'TECHNOLOGY UNIVERSE  /  SYSTEMS I BUILD WITH',18,(225,230,255),'monob')
      d.line((30,51,1070,51),fill=(89,98,180,140),width=1)
      im=glow(im,(478,90,622,255),(127,78,255),blur=28,alpha=70);d=ImageDraw.Draw(im,'RGBA')
      d.ellipse((497,110,603,216),fill=(9,16,44,245),outline=(131,105,255,230),width=3)
      d.ellipse((509,122,591,204),outline=(71,212,255,170),width=2)
      label(d,(550,157),'{ }',27,(235,240,255),'monob','mm')
      label(d,(550,185),'BUILD',10,(127,225,255),'monob','mm')
      d.ellipse((441,86,659,241),outline=(93,92,209,105),width=2)
      d.arc((426,68,674,258),start=int((fi*36)%360),end=int((fi*36)%360)+120,fill=(87,222,255,180),width=3)
      for k in range(3):
        ang=t+k*2*math.pi/3
        x=550+115*math.cos(ang);y=164+80*math.sin(ang)
        d.ellipse((x-4,y-4,x+4,y+4),fill=(240,250,255,240))
      positions=[(24,75),(278,75),(532,75),(786,75)]
      for gi,(title,items,col) in enumerate(groups):
        x,y=positions[gi];ww=236;hh=216
        round_panel(d,(x,y,x+ww,y+hh),outline=(*col,190),fill=(7,12,33,235),radius=14,width=2)
        label(d,(x+14,y+23),title,11,(*col,255),'monob')
        d.line((x+14,y+39,x+ww-14,y+39),fill=(*col,95),width=1)
        yy=y+65
        for item in items:
          a=150+int(90*(.5+.5*math.sin(t*2+yy)))
          d.ellipse((x+17,yy-6,x+29,yy+6),fill=(*col,a),outline=(255,255,255,150),width=1)
          label(d,(x+41,yy+1),item,13,(226,234,250),'reg','lm')
          yy+=34
        d.rounded_rectangle((x+15,y+hh-22,x+ww-15,y+hh-15),radius=4,fill=(25,34,70,255))
        level=.55+.35*(.5+.5*math.sin(t*2+gi))
        d.rounded_rectangle((x+15,y+hh-22,x+15+(ww-30)*level,y+hh-15),radius=4,fill=(*col,220))
      frames.append(im)
    save_gif(frames,OUT/'technology-constellation.gif',duration=180)

def closing_portal():
    w,h=1100,235;frames=[]
    for fi in range(10):
      t=2*math.pi*fi/10
      im=base_bg(w,h,110);d=ImageDraw.Draw(im,'RGBA')
      cx,cy=550,126
      im=glow(im,(cx-170,cy-130,cx+170,cy+130),(128,73,255),blur=34,alpha=70);d=ImageDraw.Draw(im,'RGBA')
      for r,col,offset,width in [(138,(93,217,255),0,3),(118,(192,90,255),1.6,2),(98,(255,90,205),3.1,2)]:
        box=(cx-r,cy-r*.58,cx+r,cy+r*.58)
        d.arc(box,start=int((fi*36+offset*30)%360),end=int((fi*36+offset*30)%360)+300,fill=(*col,200),width=width)
      ang=t
      px=cx+138*math.cos(ang);py=cy+80*math.sin(ang)
      d.ellipse((px-6,py-6,px+6,py+6),fill=(245,255,255,255),outline=(115,225,255,230),width=2)
      label(d,(cx,94),'BUILD  ·  LEARN  ·  SHARE',18,(237,242,255),'monob','mm')
      label(d,(cx,129),'CONTRIBUTE',27,(120,255,194),'bold','mm')
      label(d,(cx,159),'TO THE OPEN-SOURCE UNIVERSE',12,(185,200,240),'monob','mm')
      label(d,(cx,208),'LET’S BUILD SOMETHING MEANINGFUL, TOGETHER',11,(123,166,210),'monob','mm')
      frames.append(im)
    save_gif(frames,OUT/'closing-portal.gif',duration=190)

def nebula_hero():
    w,h=1200,520; frames=[]
    feature_names=['RETRO CHAT','UNIMART','PORTFOLIO','TESSERA']
    feature_colors=[(255,76,203),(46,220,255),(171,108,255),(255,190,77)]
    for fi in range(12):
      t=2*math.pi*fi/12
      im=base_bg(w,h,121); d=ImageDraw.Draw(im,'RGBA')
      im=glow(im,(80,30,520,440),(133,65,255),blur=95,alpha=85)
      im=glow(im,(650,35,1160,455),(30,150,255),blur=105,alpha=75)
      im=glow(im,(360,270,900,520),(222,51,171),blur=90,alpha=50)
      d=ImageDraw.Draw(im,'RGBA')
      d.arc((110,95,1090,590),180,360,fill=(77,136,255,100),width=3)
      d.arc((140,120,1060,590),180,360,fill=(205,78,255,65),width=2)
      im=draw_planet(im,855,240,142,(58,117,255),phase=t*.55)
      d=ImageDraw.Draw(im,'RGBA')
      for r,col,off in [(190,(79,219,255),0),(220,(176,91,255),1.7),(246,(255,84,196),3.2)]:
        pts=[]
        for q in range(181):
          a=2*math.pi*q/180+t*.16+off
          pts.append((855+math.cos(a)*r,240+math.sin(a)*r*.25))
        d.line(pts,fill=(*col,165),width=3 if r==190 else 2)
      for k in range(4):
        a=t*1.2+k*math.pi/2
        x=855+math.cos(a)*210; y=240+math.sin(a)*52
        d.ellipse((x-7,y-7,x+7,y+7),fill=(240,248,255,245),outline=(100,220,255,240),width=2)
      im=draw_planet(im,250,178,70,(207,75,210),phase=-t*.8)
      d=ImageDraw.Draw(im,'RGBA')
      d.rounded_rectangle((65,76,168,108),radius=12,fill=(16,23,61,210),outline=(76,203,255,180),width=2)
      d.line((79,108,154,108),fill=(76,203,255,210),width=3)
      d.ellipse((107,85,126,104),outline=(255,215,255,210),width=2)
      d.rounded_rectangle((250,66,950,319),radius=30,fill=(5,8,27,205),outline=(132,112,255,190),width=2)
      d.rounded_rectangle((262,78,938,307),radius=24,outline=(45,210,255,90),width=1)
      label(d,(600,122),'NEBULAVERSE  /  OPEN-SOURCE PROFILE',15,(171,190,255),'monob','mm')
      label(d,(600,191),'NUMAN KHAN',56,(245,245,255),'bold','mm')
      label(d,(600,231),'OPEN-SOURCE BUILDER  ·  FULL-STACK DEVELOPER',17,(104,229,255),'monob','mm')
      d.line((400,250,800,250),fill=(164,100,255,170),width=2)
      label(d,(600,278),'BUILD IN PUBLIC  ·  CONTRIBUTE UPSTREAM  ·  SHARE KNOWLEDGE',12,(219,205,255),'monob','mm')
      base_x=[370,520,680,830]
      for j,name in enumerate(feature_names):
        x=base_x[j]+math.sin(t+j*1.4)*5
        col=feature_colors[j]
        im=glow(im,(x-34,340,x+34,410),col,blur=16,alpha=62)
        d=ImageDraw.Draw(im,'RGBA')
        d.ellipse((x-28,348,x+28,404),fill=(9,15,40,235),outline=(*col,245),width=2)
        if j==0:
          d.rounded_rectangle((x-14,362,x+14,383),radius=6,outline=(*col,255),width=2)
          d.polygon([(x-7,382),(x-13,391),(x+1,382)],fill=(*col,255))
        elif j==1:
          d.line((x-14,362,x-8,362,x-3,381,x+14,381),fill=(*col,255),width=3)
          d.ellipse((x-2,386,x+3,391),fill=(*col,255));d.ellipse((x+9,386,x+14,391),fill=(*col,255))
        elif j==2:
          d.rounded_rectangle((x-15,360,x+15,390),radius=4,outline=(*col,255),width=2)
          d.line((x-15,369,x+15,369),fill=(*col,255),width=2)
        else:
          d.arc((x-13,362,x+13,386),180,360,fill=(*col,255),width=3)
          d.line((x-13,375,x-13,389,x+13,389,x+13,375),fill=(*col,255),width=3)
        label(d,(x,425),name,11,(235,238,255),'monob','mm')
      d.line((55,463,1145,463),fill=(93,106,195,115),width=1)
      a=150+int(100*(.5+.5*math.sin(t*2)))
      d.ellipse((72,484,84,496),fill=(91,255,169,a),outline=(215,255,234,180),width=1)
      label(d,(98,490),'OPEN SOURCE  /  READY TO COLLABORATE',12,(134,249,190),'monob','lm')
      label(d,(1127,490),'VILLUPURAM, INDIA',11,(162,173,220),'monob','rm')
      frames.append(im)
    save_gif(frames,OUT/'nebula-hero.gif',duration=170)

nebula_hero()
project_worlds()
open_source_network()
tech_constellation()
closing_portal()

print('Generated assets:')
for p in sorted(OUT.glob('*.gif')):
    im=Image.open(p)
    print(p.name, im.size, im.n_frames, os.path.getsize(p))


# ---------------------------------------------------------------------------
# NEBULAVERSE V2: individually animated, information-rich scene panels.
# These scenes are deliberately different from one another. They use native
# Pillow drawing so the GitHub Action can rebuild them without external hosts.
# ---------------------------------------------------------------------------

PROJECT_OUT = OUT / "projects"
PROJECT_OUT.mkdir(parents=True, exist_ok=True)

def panel_text(draw, x, y, text, size=14, color=(230,238,255), bold=False):
    draw.text((x,y), text, font=F(size, "monob" if bold else "mono"), fill=color)

def draw_glow_dot(im, x, y, color, radius=7):
    im=glow(im,(x-radius,y-radius,x+radius,y+radius),color,blur=radius*2,alpha=130)
    d=ImageDraw.Draw(im,"RGBA")
    d.ellipse((x-radius//2,y-radius//2,x+radius//2,y+radius//2),fill=(255,255,255,245),outline=(*color,255),width=2)
    return im

def project_scene(filename, name, subtitle, accent, secondary, stack, features, kind):
    w,h=900,350
    frames=[]
    for fi in range(12):
        t=2*math.pi*fi/12
        im=base_bg(w,h,310+fi)
        im=glow(im,(300,25,870,325),accent,blur=65,alpha=42)
        im=glow(im,(20,30,340,330),secondary,blur=65,alpha=30)
        d=ImageDraw.Draw(im,"RGBA")

        # Outer frame and identity rail.
        round_panel(d,(15,14,w-15,h-14),outline=(*accent,190),fill=(5,8,28,210),radius=18,width=2)
        panel_text(d,34,27,"NEBULAVERSE  /  PROJECT FILE",11,(161,177,237),True)
        panel_text(d,866,27,"ANIMATED BUILD",10,(*secondary,255),True)
        d.line((32,52,868,52),fill=(*accent,135),width=1)

        # Left-side project identity and compact engineering details.
        round_panel(d,(32,70,263,306),outline=(*secondary,190),fill=(9,12,38,235),radius=14,width=2)
        panel_text(d,50,88,name,21,(246,247,255),True)
        panel_text(d,50,119,subtitle,10,(*secondary,255),True)
        d.line((50,142,244,142),fill=(*accent,125),width=1)
        panel_text(d,50,155,"CORE SYSTEMS",10,(158,177,226),True)
        for k, feat in enumerate(features[:4]):
            yy=180+k*26
            d.ellipse((51,yy+2,62,yy+13),fill=(*accent,120),outline=(*accent,255),width=1)
            panel_text(d,72,yy,feat,10,(224,233,255),False)
        panel_text(d,50,282,stack,9,(190,199,233),False)

        # Main animated project viewport.
        round_panel(d,(282,70,868,306),outline=(*accent,195),fill=(7,11,34,242),radius=16,width=2)
        d.line((300,85,850,85),fill=(*secondary,105),width=1)
        for j,col in enumerate([(255,103,139),(255,204,94),(98,244,173)]):
            d.ellipse((301+j*17,75,309+j*17,83),fill=(*col,255))
        # Orbiting guide rings; the highlight node makes the scene visibly move.
        cx,cy=584,190
        for rr,yy,col,off in [(210,72,accent,0),(170,52,secondary,1.7)]:
            pts=[]
            for q in range(181):
                a=2*math.pi*q/180+t*.30+off
                pts.append((cx+math.cos(a)*rr,cy+math.sin(a)*yy))
            d.line(pts,fill=(*col,85),width=2)
            ang=t*1.8+off
            im=draw_glow_dot(im,int(cx+math.cos(ang)*rr),int(cy+math.sin(ang)*yy),col,6)
            d=ImageDraw.Draw(im,"RGBA")

        if kind=="chat":
            # Retro Chat: inbox rail, chat bubbles, sticker shelf and typing state.
            round_panel(d,(305,100,448,278),outline=(*secondary,190),fill=(11,17,48,245),radius=9,width=1)
            panel_text(d,320,111,"INBOX",10,(*secondary,255),True)
            for k,(nm,cc) in enumerate([("Nova",accent),("Pixel",secondary),("The Crew",(255,191,99)),("Friends",(143,123,255))]):
                yy=143+k*31
                d.ellipse((319,yy,337,yy+18),fill=(*cc,190),outline=(240,242,255,150),width=1)
                panel_text(d,345,yy+3,nm,9,(225,233,255),False)
            round_panel(d,(461,100,844,278),outline=(*accent,190),fill=(9,15,43,245),radius=9,width=1)
            panel_text(d,480,111,"RETRO CHAT  /  LIVE ROOM",10,(224,233,255),True)
            d.line((476,132,828,132),fill=(*secondary,90),width=1)
            # Messages appear in a timed sequence.
            for k in range(3):
                yy=148+k*39
                x=482 if k%2==0 else 624
                col=secondary if k%2==0 else accent
                ww=152 if k<2 else 188
                d.rounded_rectangle((x,yy,x+ww,yy+26),radius=8,fill=(*col,48),outline=(*col,185),width=1)
                panel_text(d,x+10,yy+7,["Hey, welcome back!","Let's build together.","Sticker sent  ✦"][k],8,(237,240,255),False)
            # Typing pulse and sticker shelf.
            for k in range(3):
                x=488+k*17
                rr=4+int(2*(.5+.5*math.sin(t*2+k)))
                d.ellipse((x,270-rr,x+rr*2,270+rr),fill=(*secondary,210))
            for k in range(6):
                x=684+(k%3)*43; y=145+(k//3)*43
                d.rounded_rectangle((x,y,x+32,y+31),radius=7,fill=(24,28,73,240),outline=(*accent,125),width=1)
                d.ellipse((x+9,y+7,x+23,y+21),fill=(*secondary,160))
                d.arc((x+8,y+11,x+24,y+26),0,180,fill=(255,255,255,230),width=2)

        elif kind=="market":
            # UniMart: campus buildings, verified-student marker, product cards.
            # Campus tower and market frontage.
            im=glow(im,(420,112,742,275),accent,blur=28,alpha=65); d=ImageDraw.Draw(im,"RGBA")
            d.polygon([(414,210),(550,121),(723,210)],fill=(18,33,76,255),outline=(*secondary,220))
            d.rectangle((434,209,707,262),fill=(12,24,55,255),outline=(*accent,220),width=2)
            d.polygon([(530,121),(550,104),(570,121)],fill=(*secondary,170),outline=(230,240,255,230))
            for xx in range(455,690,34):
                d.rectangle((xx,222,xx+15,243),fill=(38,85,125,230),outline=(*accent,150),width=1)
            d.rectangle((520,238,600,261),fill=(7,17,37,255),outline=(*secondary,240),width=2)
            panel_text(d,527,243,"CAMPUS SHOP",8,(237,242,255),True)
            # Verified student seal.
            d.ellipse((735,100,817,182),fill=(11,24,55,255),outline=(*secondary,255),width=3)
            d.ellipse((746,111,806,171),outline=(*accent,200),width=2)
            panel_text(d,776,126,"✓",31,(113,255,185),True)
            panel_text(d,776,159,"VERIFIED",8,(207,241,255),True)
            # Product cards.
            for k,(title,col) in enumerate([("TECH",accent),("BOOKS",secondary),("STYLE",(255,183,94))]):
                x=454+k*119; y=274-int(5*math.sin(t*2+k))
                d.rounded_rectangle((x,y-67,x+103,y-7),radius=8,fill=(10,17,47,250),outline=(*col,220),width=2)
                d.rounded_rectangle((x+8,y-58,x+95,y-27),radius=5,fill=(*col,35),outline=(*col,125),width=1)
                d.ellipse((x+37,y-52,x+66,y-24),fill=(*col,180))
                panel_text(d,x+13,y-20,title,8,(235,240,255),True)
            # Moving order trail.
            x=475+int((.5+.5*math.sin(t))*290)
            d.line((460,289,x,289),fill=(*secondary,200),width=3)
            d.ellipse((x-6,283,x+6,295),fill=(255,255,255,245),outline=(*accent,255),width=2)
            panel_text(d,476,292,"OTP ORDER HANDOFF",8,(185,231,255),True)

        elif kind=="portfolio":
            # Portfolio: creative studio, browser preview, code editor, motion cards.
            round_panel(d,(307,104,516,278),outline=(*secondary,210),fill=(6,13,39,255),radius=8,width=1)
            panel_text(d,324,115,"CODE / EDITOR",9,(*secondary,255),True)
            for k,col in enumerate([accent,secondary,(255,184,110),(145,133,255)]):
                yy=145+k*27
                d.rounded_rectangle((325,yy,496,yy+8),radius=4,fill=(28,35,77,255))
                d.rounded_rectangle((325,yy,325+75+(k%2)*48,yy+8),radius=4,fill=(*col,210))
            round_panel(d,(535,104,844,278),outline=(*accent,210),fill=(8,13,39,255),radius=8,width=1)
            panel_text(d,552,115,"LIVE PORTFOLIO PREVIEW",9,(229,237,255),True)
            # Hero composition and gallery thumbnails.
            d.rounded_rectangle((553,139,826,228),radius=8,fill=(14,19,56,255),outline=(*secondary,140),width=1)
            d.ellipse((578,154,643,219),fill=(*accent,125),outline=(*accent,255),width=2)
            d.polygon([(657,215),(710,158),(768,215)],fill=(*secondary,120),outline=(*secondary,255))
            d.polygon([(724,215),(776,177),(813,215)],fill=(255,169,112,130),outline=(255,190,130,240))
            for k in range(4):
                x=556+k*67
                d.rounded_rectangle((x,239,x+58,266),radius=5,fill=(18,26,66,255),outline=(*[accent,secondary,(255,184,110),(145,133,255)][k],180),width=1)
            # Moving cursor/selection box.
            px=560+int((.5+.5*math.sin(t))*240)
            d.ellipse((px,230,px+7,237),fill=(255,255,255,255),outline=(*accent,255),width=1)

        elif kind=="launcher":
            # Tessera: native Android home screen in a luminous device frame.
            im=glow(im,(500,78,765,300),accent,blur=35,alpha=65); d=ImageDraw.Draw(im,"RGBA")
            d.rounded_rectangle((532,86,728,291),radius=22,fill=(2,5,19,255),outline=(*accent,240),width=3)
            d.rounded_rectangle((542,99,718,278),radius=16,fill=(9,20,51,255),outline=(*secondary,140),width=1)
            # Wallpaper planet and orbit.
            d.ellipse((585,122,678,211),fill=(23,40,99,255),outline=(*secondary,230),width=2)
            d.arc((570,143,696,189),0,360,fill=(*accent,210),width=2)
            # Clock ticks change with each frame.
            label_time=f"12:{(fi*5)%60:02d}"
            panel_text(d,630,111,label_time,14,(245,243,255),True)
            panel_text(d,630,215,"MON  /  HOME",7,(177,197,237),True)
            appcols=[accent,secondary,(255,186,99),(129,141,255),(102,244,193),(255,111,183)]
            for k,col in enumerate(appcols):
                x=563+(k%3)*53; y=235+(k//3)*30
                d.rounded_rectangle((x,y,x+32,y+25),radius=8,fill=(13,21,55,255),outline=(*col,230),width=2)
                d.ellipse((x+10,y+6,x+22,y+18),fill=(*col,210))
            # Widget floating beside device.
            round_panel(d,(747,111,840,174),outline=(*secondary,200),fill=(9,15,41,245),radius=9,width=1)
            panel_text(d,760,126,"WIDGETS",9,(234,240,255),True)
            panel_text(d,760,147,"Clock · Weather",8,(*secondary,255),False)
            panel_text(d,760,159,"Workspace",8,(*accent,255),False)
            # App drawer hint and notification pulse.
            d.rounded_rectangle((586,282,674,286),radius=2,fill=(*secondary,170))
            if fi%3==0:
                d.ellipse((699,94,710,105),fill=(255,110,128,255))

        # Animated scan beam and edge glints.
        sweep=int(302+((fi/11)*520))
        d=ImageDraw.Draw(im,"RGBA")
        d.line((sweep,92,sweep,286),fill=(*secondary,38),width=3)
        for k in range(4):
            xx=303+k*176
            phase=(t+k*1.4)
            yy=93+int((.5+.5*math.sin(phase))*185)
            d.ellipse((xx-2,yy-2,xx+2,yy+2),fill=(*accent,190))
        # Footer strip.
        d.line((32,321,868,321),fill=(*accent,105),width=1)
        panel_text(d,35,330,"SOURCE OPEN  /  BUILD IN PUBLIC  /  KEEP IMPROVING",9,(158,179,226),True)
        frames.append(im)
    save_gif(frames,PROJECT_OUT/filename,duration=160)

project_scene("retro-chat.gif","RETRO CHAT","REAL-TIME SOCIAL",(255,72,197),(58,220,255),
              "React  ·  FastAPI  ·  WebSockets",
              ["Live messaging","Group conversations","Blog + stickers","Privacy + OTP"],"chat")
project_scene("unimart.gif","UNIMART","CAMPUS MARKETPLACE",(42,221,255),(112,255,190),
              "React  ·  FastAPI  ·  PostgreSQL",
              ["Verified students","Campus listings","Order + OTP handoff","Admin audit trail"],"market")
project_scene("portfolio.gif","PORTFOLIO","PERSONAL WEB STUDIO",(175,102,255),(255,105,205),
              "Next.js  ·  TypeScript  ·  Tailwind",
              ["Selected projects","Creative UI","Motion experiments","Developer story"],"portfolio")
project_scene("tessera.gif","TESSERA","NATIVE ANDROID LAUNCHER",(255,183,74),(255,111,160),
              "Android  ·  Java  ·  Launcher APIs",
              ["Wallpaper-first home","App library + folders","Native widgets","Workspace backup"],"launcher")

def about_mission_scene():
    w,h=1100,250; frames=[]
    for fi in range(12):
        t=2*math.pi*fi/12
        im=base_bg(w,h,510+fi)
        im=glow(im,(370,45,730,220),(115,75,255),blur=45,alpha=65)
        d=ImageDraw.Draw(im,"RGBA")
        round_panel(d,(14,12,w-14,h-12),outline=(124,102,255,190),fill=(6,8,29,220),radius=17,width=2)
        panel_text(d,34,28,"OPEN SOURCE  /  THE WAY I BUILD",14,(195,184,255),True)
        # Central core with orbiting collaboration nodes.
        cx,cy=550,130
        d.ellipse((cx-58,cy-58,cx+58,cy+58),fill=(13,19,53,235),outline=(135,108,255,245),width=3)
        d.ellipse((cx-43,cy-43,cx+43,cy+43),outline=(69,220,255,195),width=2)
        panel_text(d,cx,cy-8,"{ }",23,(242,246,255),True)
        panel_text(d,cx,cy+23,"OPEN",9,(122,239,255),True)
        for k,col in enumerate([(255,90,207),(73,221,255),(136,255,183),(255,190,93)]):
            a=t+k*math.pi/2
            x=cx+190*math.cos(a); y=cy+60*math.sin(a)
            d.line((cx,cy,x,y),fill=(*col,70),width=1)
            im=draw_glow_dot(im,int(x),int(y),col,6)
            d=ImageDraw.Draw(im,"RGBA")
        # Four principle panels.
        labels=[("BUILD", "Create useful software",(255,90,207)),
                ("CONTRIBUTE","Improve upstream projects",(73,221,255)),
                ("DOCUMENT","Share what I learn",(136,255,183)),
                ("COLLABORATE","Make room for others",(255,190,93))]
        for i,(a,b,col) in enumerate(labels):
            x=28+i*266
            round_panel(d,(x,190,x+246,227),outline=(*col,165),fill=(9,14,38,235),radius=9,width=1)
            panel_text(d,x+13,198,a,10,(*col,255),True)
            panel_text(d,x+13,213,b,8,(210,222,245),False)
        frames.append(im)
    save_gif(frames,OUT/"open-source-mission.gif",duration=170)

def focus_radar_scene():
    w,h=1100,230;frames=[]
    items=[("TAMIL OCR","Datasets + recognition",(255,183,74)),
           ("ANDROID","Native launcher systems",(85,220,255)),
           ("AI SYSTEMS","Local models + agents",(178,112,255)),
           ("OPEN SOURCE","Upstream collaboration",(106,245,182))]
    for fi in range(12):
        t=2*math.pi*fi/12
        im=base_bg(w,h,630+fi)
        d=ImageDraw.Draw(im,"RGBA")
        round_panel(d,(14,12,w-14,h-12),outline=(109,104,240,180),fill=(6,9,30,220),radius=16,width=2)
        panel_text(d,32,28,"CURRENT FOCUS  /  WHAT I'M EXPLORING",14,(209,195,255),True)
        # Radar at centre.
        cx,cy=550,133
        for r in [25,48,72]:
            d.ellipse((cx-r,cy-r,cx+r,cy+r),outline=(86,173,255,100),width=1)
        d.line((cx-85,cy,cx+85,cy),fill=(86,173,255,75),width=1)
        d.line((cx,cy-80,cx,cy+80),fill=(86,173,255,75),width=1)
        angle=t*1.6
        end=(cx+78*math.cos(angle),cy+78*math.sin(angle))
        d.line((cx,cy,end[0],end[1]),fill=(97,255,201,230),width=3)
        im=glow(im,(end[0]-12,end[1]-12,end[0]+12,end[1]+12),(97,255,201),blur=12,alpha=180)
        d=ImageDraw.Draw(im,"RGBA")
        for i,(title,desc,col) in enumerate(items):
            x=28+i*266
            round_panel(d,(x,73,x+245,192),outline=(*col,190),fill=(9,14,40,240),radius=12,width=2)
            panel_text(d,x+15,88,title,13,(*col,255),True)
            panel_text(d,x+15,116,desc,10,(222,232,250),False)
            # Signal bar oscillates, not a fabricated completion percentage.
            width=170+int(35*(.5+.5*math.sin(t*2+i)))
            d.rounded_rectangle((x+15,159,x+215,167),radius=4,fill=(28,33,71,255))
            d.rounded_rectangle((x+15,159,x+15+width,167),radius=4,fill=(*col,225))
            for k in range(3):
                px=x+202+k*9
                d.ellipse((px,177,px+4,181),fill=(*col,150+int(90*(.5+.5*math.sin(t*2+k)))))
        frames.append(im)
    save_gif(frames,OUT/"current-focus.gif",duration=175)

about_mission_scene()
focus_radar_scene()

print("Generated project-specific NebulaVerse scenes:")
for p in sorted(PROJECT_OUT.glob("*.gif")):
    im=Image.open(p)
    print(p.name, im.size, im.n_frames, os.path.getsize(p))
