from __future__ import annotations
import argparse, json, math, random, wave
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W,H=1080,1920
PALETTES={
 "t92b658":((5,18,34),(11,65,82),(91,180,178)),
 "t4ff6b5":((5,12,34),(30,44,91),(100,170,218)),
 "t4a109e":((9,7,31),(50,17,73),(205,91,100)),
}
def audio_duration(path):
 with wave.open(str(path),"rb") as w: return w.getnframes()/float(w.getframerate())
def font(size,bold=False):
 names=["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf","/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf"]
 for name in names:
  try: return ImageFont.truetype(name,size)
  except OSError: pass
 return ImageFont.load_default()
def glow(im,x,y,r,color,alpha=130):
 layer=Image.new("RGBA",(W,H),(0,0,0,0)); ImageDraw.Draw(layer).ellipse((x-r,y-r,x+r,y+r),fill=(*color,alpha))
 return Image.alpha_composite(im.convert("RGBA"),layer.filter(ImageFilter.GaussianBlur(max(8,r//2))))
def base(topic,index):
 top,mid,accent=PALETTES[topic]; im=Image.new("RGB",(W,H)); pix=im.load()
 bottom=tuple(int(v*.45) for v in top)
 for y in range(H):
  t=y/(H-1); a,b=(top,mid) if t<.62 else (mid,bottom); q=t/.62 if t<.62 else (t-.62)/.38
  c=tuple(int(a[k]*(1-q)+b[k]*q) for k in range(3))
  for x in range(W): pix[x,y]=c
 d=ImageDraw.Draw(im,"RGBA"); rng=random.Random(f"{topic}-{index}")
 for _ in range(190):
  x,y=rng.randrange(W),rng.randrange(H); r=rng.choice((1,1,2,3)); d.ellipse((x-r,y-r,x+r,y+r),fill=(210,235,255,rng.randrange(35,145)))
 for y in range(170,H-170,170): d.line((54,y,W-54,y),fill=(180,220,255,18),width=2)
 d.rounded_rectangle((38,38,W-38,H-38),radius=36,outline=(*accent,90),width=3)
 d.text((72,H-116),"THE UNKNOWN FILES  /  ILLUSTRATIVE VISUAL",font=font(25,True),fill=(220,235,245,155))
 return im
def wallaby(d,x,y,s=1,color=(15,25,35,255)):
 def b(a,c,e,f): return tuple(int(v) for v in (a,c,e,f))
 d.ellipse(b(x-115*s,y-65*s,x+70*s,y+55*s),fill=color); d.ellipse(b(x+10*s,y-150*s,x+105*s,y-30*s),fill=color)
 d.ellipse(b(x+55*s,y-205*s,x+145*s,y-120*s),fill=color)
 d.polygon([(x+72*s,y-185*s),(x+80*s,y-280*s),(x+108*s,y-194*s)],fill=color)
 d.polygon([(x+111*s,y-183*s),(x+155*s,y-260*s),(x+137*s,y-170*s)],fill=color)
 d.line((x-75*s,y+20*s,x-180*s,y+115*s,x-300*s,y+120*s),fill=color,width=max(8,int(24*s)))
 d.line((x-15*s,y+35*s,x+35*s,y+120*s,x+110*s,y+125*s),fill=color,width=max(8,int(25*s)))
 d.ellipse(b(x+122*s,y-170*s,x+134*s,y-158*s),fill=(240,240,225,255))
def spacecraft(d,x,y,s=1):
 d.polygon([(x-150*s,y),(x-30*s,y-50*s),(x+125*s,y-28*s),(x+180*s,y),(x+125*s,y+28*s),(x-30*s,y+50*s)],fill=(205,220,235,255))
 d.polygon([(x-30*s,y-42*s),(x-105*s,y-130*s),(x+30*s,y-48*s)],fill=(105,145,185,255))
 d.polygon([(x-30*s,y+42*s),(x-105*s,y+130*s),(x+30*s,y+48*s)],fill=(105,145,185,255))
 d.rectangle((x-10*s,y-190*s,x+20*s,y+190*s),fill=(90,135,180,230))
def asteroid(d,x,y,r,seed=1):
 rng=random.Random(seed); pts=[]
 for i in range(24):
  a=2*math.pi*i/24; rr=r*rng.uniform(.82,1.12); pts.append((x+math.cos(a)*rr,y+math.sin(a)*rr))
 d.polygon(pts,fill=(95,104,126,255))
 for _ in range(32):
  a=rng.random()*math.tau; rr=r*rng.uniform(.15,.82); xx=x+math.cos(a)*rr; yy=y+math.sin(a)*rr; cr=rng.uniform(4,17)
  d.ellipse((xx-cr,yy-cr,xx+cr,yy+cr),fill=(35,43,62,110))
def cinematic_finish(image, topic, index):
    """Give original schematic artwork a consistent premium documentary finish."""
    image = image.convert("RGB")
    light = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(light, "RGBA")
    accent = PALETTES[topic][2]
    if topic == "t92b658":
        ld.polygon([(760, 0), (1080, 0), (650, 1180), (410, 1180)], fill=(*accent, 16))
    elif topic == "t4ff6b5":
        ld.polygon([(650, 0), (1080, 0), (850, 1050), (520, 1050)], fill=(*accent, 18))
    else:
        ld.polygon([(540, 0), (1080, 0), (760, 1180), (350, 1180)], fill=(*accent, 17))
    image = Image.alpha_composite(image.convert("RGBA"), light.filter(ImageFilter.GaussianBlur(75)))

    haze = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    hd = ImageDraw.Draw(haze, "RGBA")
    haze_y = 1180 + (index % 3) * 45
    hd.ellipse((-180, haze_y - 170, W + 180, haze_y + 210), fill=(*accent, 18))
    image = Image.alpha_composite(image, haze.filter(ImageFilter.GaussianBlur(105)))

    noise = Image.effect_noise((W, H), 22).convert("RGB")
    image = Image.blend(image.convert("RGB"), noise, 0.035).convert("RGBA")

    mask = Image.new("L", (W, H), 220)
    md = ImageDraw.Draw(mask)
    md.ellipse((-180, -170, W + 180, H + 170), fill=0)
    mask = mask.filter(ImageFilter.GaussianBlur(190))
    shade = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    shade.putalpha(mask.point(lambda value: int(value * 0.48)))
    image = Image.alpha_composite(image, shade)

    draw = ImageDraw.Draw(image, "RGBA")
    draw.rounded_rectangle((28, 28, W - 28, H - 28), radius=30, outline=(*accent, 105), width=2)
    for x, sx in ((58, 1), (W - 58, -1)):
        for y, sy in ((58, 1), (H - 58, -1)):
            draw.line((x, y, x + 42 * sx, y), fill=(*accent, 175), width=4)
            draw.line((x, y, x, y + 42 * sy), fill=(*accent, 175), width=4)
    return image.convert("RGB")


def create_art(topic,index):
 im=base(topic,index); accent=PALETTES[topic][2]; im=glow(im,540,790,480,accent,70); d=ImageDraw.Draw(im,"RGBA")
 if topic=="t92b658":
  if index in (1,7):
   d.ellipse((650,300,940,590),fill=(220,205,160,185))
   for k in range(7): d.arc((60,1000+k*85-60,1020,1130+k*85),0,180,fill=(95,205,205,100-k*9),width=5)
   d.polygon([(240,1050),(760,1050),(680,1125),(330,1125)],fill=(103,71,45,255)); d.line((430,1040,540,790,670,1040),fill=(220,190,140,230),width=15)
   d.polygon([(545,805),(545,1015),(680,1015)],fill=(225,220,190,210)); d.ellipse((390,930,455,1015),fill=(20,27,35,255)); d.ellipse((580,920,645,1010),fill=(20,27,35,255)); wallaby(d,735,1000,.48,(18,27,32,255))
  elif index==2:
   d.polygon([(180,520),(320,450),(410,500),(365,640),(220,680)],fill=(69,126,105,255)); d.polygon([(600,650),(760,560),(900,620),(830,770),(680,800)],fill=(78,145,116,255))
   for x,y in [(430,780),(500,720),(560,830),(610,900),(690,980)]: d.ellipse((x-20,y-12,x+20,y+12),fill=(100,175,135,255))
   d.line((300,610,490,750,740,690),fill=(255,207,120,240),width=8); d.text((300,1320),"ISLAND CROSSING",font=font(42,True),fill=(235,245,240,220))
  elif index==3:
   d.pieslice((130,420,950,1250),180,360,fill=(57,49,49,255)); d.rectangle((130,820,950,1250),fill=(83,62,48,255))
   for y in (930,1030,1130): d.line((150,y,930,y+20),fill=(180,135,90,100),width=9)
   for x,y in [(360,1010),(500,1080),(670,980),(750,1130)]: d.ellipse((x-35,y-12,x+35,y+12),fill=(220,197,150,230))
   d.line((260,1320,820,1320),fill=(235,205,160,180),width=8)
  elif index==4:
   wallaby(d,370,1060,.95,(22,35,40,255)); wallaby(d,700,1100,.72,(35,55,59,255)); d.ellipse((170,680,910,1360),outline=(130,205,185,120),width=5)
  elif index==5:
   d.ellipse((130,560,460,850),fill=(76,139,115,255)); d.ellipse((650,880,970,1190),fill=(82,150,122,255)); d.line((340,780,540,870,790,1030),fill=(255,215,125,255),width=10)
   for t in [0,.25,.5,.75,1]:
    x=340+450*t; y=780+250*t; d.ellipse((x-12,y-12,x+12,y+12),fill=(255,238,185,255))
   d.text((260,1330),"100+ KM",font=font(88,True),fill=(255,232,180,245))
  elif index==6:
   d.rounded_rectangle((150,760,930,1220),radius=45,fill=(38,58,68,230),outline=(150,205,205,170),width=6); d.line((250,1150,820,1150),fill=(205,220,215,180),width=8)
   for x,y,r in [(390,960,60),(540,1010,42),(690,940,70)]: d.ellipse((x-r,y-r//2,x+r,y+r//2),fill=(222,210,170,230))
   d.line((740,650,740,830,680,890),fill=(195,215,220,255),width=18); d.ellipse((670,850,760,940),outline=(195,215,220,255),width=14)
  else: wallaby(d,540,1040,.95,(19,30,36,255))
 elif topic=="t4ff6b5":
  if index==1: asteroid(d,690,930,300,3); spacecraft(d,250,760,.72); d.line((350,760,530,820),fill=(255,205,120,210),width=7)
  elif index==2:
   asteroid(d,540,880,190,9); asteroid(d,830,1110,78,12); d.arc((230,570,940,1290),205,510,fill=(130,195,235,220),width=6); d.arc((310,650,770,1110),20,300,fill=(225,190,130,180),width=4)
  elif index==3:
   asteroid(d,680,900,270,7); spacecraft(d,300,830,.5); d.ellipse((450,820,490,860),fill=(255,210,140,255)); d.line((430,850,530,870),fill=(255,210,140,160),width=5)
  elif index==4:
   asteroid(d,720,930,245,21); asteroid(d,330,1120,105,22); spacecraft(d,260,650,.43); d.line((370,690,500,780),fill=(130,200,240,200),width=5)
  elif index in (5,6):
   asteroid(d,540,920,330,31+index); d.ellipse((640,760,830,940),fill=(25,33,53,255),outline=(220,185,135,230),width=12)
   rng=random.Random(index)
   for _ in range(28):
    x=rng.randint(170,910); y=rng.randint(600,1280); d.ellipse((x-7,y-7,x+7,y+7),fill=(195,185,165,210))
  else:
   asteroid(d,570,900,230,44); d.arc((180,500,940,1360),205,500,fill=(150,205,245,230),width=8); d.ellipse((160,570,260,670),fill=(80,135,220,220))
 else:
  if index in (1,4):
   for j in range(18):
    x=180+(j*137)%720; y=500+(j*211)%850; d.ellipse((x-18,y-18,x+18,y+18),outline=(150,145,205,100),width=3)
   im=glow(im,560,850,190,(245,70,70),160); d=ImageDraw.Draw(im,"RGBA"); d.ellipse((515,805,605,895),fill=(255,125,100,255)); d.ellipse((530,820,590,880),fill=(255,225,190,255)); d.arc((350,640,770,1060),0,360,fill=(255,125,110,180),width=7)
   if index==4: d.text((240,1320),"CW-LRD-z10",font=font(54,True),fill=(255,225,220,235))
  elif index==2:
   d.polygon([(280,820),(800,820),(930,1210),(150,1210)],fill=(145,125,120,210))
   for row in range(3):
    for col in range(6):
     x=260+col*105+(row%2)*48; y=600+row*105
     d.polygon([(x,y-48),(x+46,y-24),(x+46,y+24),(x,y+48),(x-46,y+24),(x-46,y-24)],fill=(213,166,83,245),outline=(255,220,150,255))
   d.line((540,900,540,1350),fill=(200,220,235,220),width=12); d.line((360,1330,720,1330),fill=(200,220,235,220),width=10)
  elif index==3:
   for r in (80,150,240,340): d.ellipse((540-r,850-r,540+r,850+r),outline=(175,135,210,160),width=6)
   d.line((150,1250,930,1250),fill=(230,190,220,220),width=8)
   for x in (220,420,650,860): d.ellipse((x-18,1232,x+18,1268),fill=(255,220,190,255))
   im=glow(im,540,850,160,(205,95,130),150); d=ImageDraw.Draw(im,"RGBA")
  elif index==5:
   d.line((180,1180,900,1180),fill=(220,225,240,230),width=6); d.line((180,1180,180,570),fill=(220,225,240,230),width=6); pts=[]
   for x in range(190,900,5):
    y=930+45*math.sin(x/33)+25*math.sin(x/11)
    for center,amp,width in [(360,180,18),(620,250,24),(800,140,15)]: y-=amp*math.exp(-((x-center)/width)**2)
    pts.append((x,y))
   d.line(pts,fill=(255,135,145,255),width=7); d.line((360,620,800,620),fill=(255,215,170,130),width=3)
  elif index==6:
   d.ellipse((210,670,870,1120),fill=(215,115,75,100),outline=(255,175,125,220),width=12); d.ellipse((360,700,720,1060),fill=(8,9,25,255)); d.ellipse((440,780,640,980),outline=(255,220,175,180),width=8); d.text((495,1120),"?",font=font(150,True),fill=(255,225,190,245))
  else:
   for r in (120,240,360): d.arc((540-r,850-r,540+r,850+r),20,330,fill=(160,135,210,170),width=8)
   d.ellipse((500,810,580,890),fill=(245,145,140,240))
 d=ImageDraw.Draw(im,"RGBA"); d.rectangle((55,1450,W-55,1740),fill=(4,10,24,75)); d.line((95,1450,985,1450),fill=(*accent,95),width=3)
 return cinematic_finish(im, topic, index)
def generate(topic_dir):
 topic=topic_dir.name
 if topic not in PALETTES: raise ValueError(f"Unsupported topic_id: {topic}")
 reg=topic_dir/"scene_assets.json"; doc=json.loads(reg.read_text(encoding="utf-8")); scenes=doc.get("scenes")
 if not isinstance(scenes,list) or len(scenes)!=7: raise ValueError("Expected exactly seven planned scenes")
 tr=topic_dir/"audio"/"voiceover_tr.wav"; en=topic_dir/"audio"/"voiceover_en.wav"; durations=[audio_duration(tr),audio_duration(en)]; target=max(durations)
 if not 45<=target<=60: raise ValueError(f"Audio target duration outside 45–60s: {target:.3f}")
 original=[float(s["end_sec"])-float(s["start_sec"]) for s in scenes]; total=sum(original); exact=[target*x/total for x in original]; rounded=[round(x,3) for x in exact]; rounded[-1]=round(target-sum(rounded[:-1]),3)
 cursor=0.0; (topic_dir/"assets").mkdir(parents=True,exist_ok=True)
 for i,(scene,dur) in enumerate(zip(scenes,rounded),1):
  scene["start_sec"]=round(cursor,3); cursor=round(cursor+dur,3); scene["end_sec"]=cursor; image=scene.get("image") or f"assets/scene_{i:02d}.png"; scene["image"]=image
  create_art(topic,i).save(topic_dir/image,format="PNG",optimize=True)
  scene.update({"asset_source":"original:THE-UNKNOWN-FILES-procedural-artwork-v1","asset_creator":"THE UNKNOWN FILES project; original procedural artwork generated by generate_scene_art.py","asset_license":"original","asset_license_url":"internal:THE-UNKNOWN-FILES-original-artwork-rights-record-v1","asset_attribution":"Original project artwork; no external attribution required","commercial_use_allowed":True})
 doc["visuals_disclosure"]="All scene images are original procedural illustrations, not authentic archival, mission, telescope or excavation photographs."
 doc["target_duration_seconds"]=round(target,3); reg.write_text(json.dumps(doc,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
 return {"topic_id":topic,"scene_count":len(scenes),"audio_durations":durations,"render_duration":round(target,3)}
if __name__=="__main__":
 p=argparse.ArgumentParser(); p.add_argument("--topic-dir",type=Path,required=True); a=p.parse_args(); print(json.dumps(generate(a.topic_dir),ensure_ascii=False,indent=2))
