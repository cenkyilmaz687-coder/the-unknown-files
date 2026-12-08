from __future__ import annotations
import argparse, json, math, random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W,H=1280,720
PALETTES={
 "t92b658":((5,22,38),(15,87,91),(238,190,112)),
 "t4ff6b5":((7,15,39),(35,53,103),(105,190,238)),
 "t4a109e":((19,9,35),(76,22,67),(245,117,112)),
}
def font(size,bold=False):
 paths=["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]
 for p in paths:
  try:return ImageFont.truetype(p,size)
  except OSError:pass
 return ImageFont.load_default()
def make_bg(topic):
 a,b,accent=PALETTES[topic]; im=Image.new("RGB",(W,H)); px=im.load()
 for y in range(H):
  t=y/(H-1); c=tuple(int(a[k]*(1-t)+b[k]*t) for k in range(3))
  for x in range(W): px[x,y]=c
 glow=Image.new("RGBA",(W,H),(0,0,0,0)); gd=ImageDraw.Draw(glow)
 gd.ellipse((760,70,1390,700),fill=(*accent,90))
 im=Image.alpha_composite(im.convert("RGBA"),glow.filter(ImageFilter.GaussianBlur(95)))
 d=ImageDraw.Draw(im,"RGBA"); rng=random.Random(topic)
 for _ in range(150):
  x=rng.randrange(650,1260); y=rng.randrange(30,690); r=rng.choice((1,2,3))
  d.ellipse((x-r,y-r,x+r,y+r),fill=(235,240,255,rng.randrange(55,170)))
 d.rounded_rectangle((30,30,W-30,H-30),radius=28,outline=(*accent,130),width=2)
 return im
def draw_subject(d,topic):
 if topic=="t92b658":
  # Island crossing + wallaby silhouette
  d.ellipse((850,105,1120,375),fill=(242,188,105,220))
  d.polygon([(700,500),(860,360),(1010,420),(1280,330),(1280,720),(650,720)],fill=(22,92,83,255))
  d.polygon([(760,550),(980,470),(1180,530),(1280,500),(1280,720),(700,720)],fill=(10,57,68,255))
  d.ellipse((890,365,1080,475),fill=(13,27,32,255)); d.ellipse((1030,310,1115,415),fill=(13,27,32,255))
  d.ellipse((1070,280,1150,355),fill=(13,27,32,255))
  d.polygon([(1080,300),(1090,215),(1120,300)],fill=(13,27,32,255)); d.polygon([(1120,300),(1170,230),(1150,325)],fill=(13,27,32,255))
  d.line((900,440,800,530,730,530),fill=(13,27,32,255),width=24)
  for x in (770,880,1010): d.arc((x,520,x+150,620),180,350,fill=(125,210,200,180),width=5)
 elif topic=="t4ff6b5":
  d.ellipse((850,150,1220,520),fill=(94,104,130,255),outline=(190,205,225,255),width=8)
  for x,y,r in [(930,270,38),(1080,220,52),(1030,400,30),(1150,370,35)]:
   d.ellipse((x-r,y-r,x+r,y+r),fill=(39,48,70,255))
  d.ellipse((985,300,1095,410),fill=(20,25,48,255),outline=(245,183,115,255),width=12)
  d.polygon([(700,330),(810,300),(850,340),(810,380)],fill=(220,230,240,255))
  d.polygon([(750,315),(710,245),(790,310)],fill=(90,150,195,255)); d.polygon([(750,355),(710,425),(790,360)],fill=(90,150,195,255))
  d.line((820,340,915,350),fill=(255,207,130,240),width=7)
 else:
  # stylized red dot / deep-field lens
  for i in range(9):
   r=35+i*29; d.ellipse((1030-r,365-r,1030+r,365+r),outline=(170,115,180,90-i*5),width=3)
  for i in range(32):
   x=770+(i*71)%480; y=100+(i*113)%520; r=2+(i%4)
   d.ellipse((x-r,y-r,x+r,y+r),fill=(210,205,245,170))
  d.ellipse((960,295,1100,435),fill=(255,130,112,255),outline=(255,220,190,255),width=10)
  d.ellipse((990,325,1070,405),fill=(255,224,195,255))
  d.ellipse((1008,343,1052,387),fill=(255,105,105,255))
def render(meta,out):
 for topic,record in meta["videos"].items():
  for lang in ("tr","en"):
   item=record[lang]; im=make_bg(topic); d=ImageDraw.Draw(im,"RGBA"); accent=PALETTES[topic][2]
   draw_subject(d,topic)
   d.rounded_rectangle((64,76,750,642),radius=30,fill=(2,9,22,165),outline=(*accent,125),width=2)
   d.text((105,112),"THE UNKNOWN FILES",font=font(27,True),fill=(*accent,255))
   d.rounded_rectangle((105,165,260,174),radius=4,fill=(*accent,220))
   title=item["thumbnail_text"]
   words=title.split(); lines=[]; line=""
   for word in words:
    candidate=(line+" "+word).strip()
    if d.textbbox((0,0),candidate,font=font(62,True))[2] > 600 and line:
     lines.append(line); line=word
    else: line=candidate
   if line:lines.append(line)
   y=220
   for line in lines[:4]:
    d.text((103,y),line,font=font(62,True),fill=(255,255,255,255),stroke_width=2,stroke_fill=(0,0,0,120)); y+=78
   d.text((105,590),"HER SIRRIN BİR HİKÂYESİ VARDIR" if lang=="tr" else "EVERY MYSTERY HAS A STORY",font=font(17,True),fill=(215,225,238,210))
   dest=out/topic; dest.mkdir(parents=True,exist_ok=True)
   im.convert("RGB").save(dest/f"thumbnail_{lang}.jpg",quality=94,optimize=True,progressive=True)
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("--metadata",type=Path,required=True);p.add_argument("--out",type=Path,required=True);a=p.parse_args()
 render(json.loads(a.metadata.read_text(encoding="utf-8")),a.out)
