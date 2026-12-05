"""WaraqaOffice / TIME IN TYPE. Editable frame-by-frame editorial motion film.
Dependencies: Pillow with libraqm, NumPy, FFmpeg, Noto Sans Arabic, Inter.
Private logo input assets/logo.png. All decorative graphics are original code.
"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from pathlib import Path
from functools import lru_cache
import math, subprocess as sp, numpy as np, argparse
ROOT=Path(__file__).parent
W,H,FPS=1080,1920,30
DURATION=16
INK=(36,62,48); PAPER=(247,239,225); SAGE=(175,193,165); PEACH=(231,175,139); WHITE=(255,250,239); MUTED=(100,125,95)
FONTS={'ar':'/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf','arm':'/usr/share/fonts/truetype/noto/NotoSansArabic-Medium.ttf','en':'/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf','reg':'/usr/share/fonts/opentype/inter/Inter-Medium.otf'}
@lru_cache(None)
def font(face,size):return ImageFont.truetype(FONTS[face],size,layout_engine=ImageFont.Layout.RAQM)
@lru_cache(None)
def glyph(s,face,size,color):
    f=font(face,size); direction='rtl' if face.startswith('ar') else 'ltr'
    bbox=f.getbbox(s,direction=direction); pad=6
    im=Image.new('RGBA',(bbox[2]-bbox[0]+2*pad,bbox[3]-bbox[1]+2*pad))
    ImageDraw.Draw(im).text((pad-bbox[0],pad-bbox[1]),s,font=f,fill=color,direction=direction)
    return im

def txt(im,s,x,y,size,face='en',color=INK,align='left',alpha=1,scale=1):
    if alpha<=0:return
    a=glyph(s,face,size,color)
    if scale!=1:a=a.resize((max(1,round(a.width*scale)),max(1,round(a.height*scale))),Image.Resampling.BICUBIC)
    if alpha<.999:a=a.copy();a.putalpha(a.getchannel('A').point(lambda z:round(z*alpha)))
    x=x-a.width/2 if align=='center' else x-a.width if align=='right' else x
    im.paste(a,(round(x),round(y)),a)

def ease(v):v=max(0,min(1,v));return v*v*v*(10+v*(-15+6*v))
def p(t,a,b):return ease((t-a)/(b-a))
def lerp(a,b,q):return a+(b-a)*q

def texture(color):
    rng=np.random.default_rng(742); yy,xx=np.mgrid[0:H,0:W]; noise=rng.normal(0,1.35,(H,W)); light=2.5*np.cos((xx/W-.1)*2.1)-3.2*(yy/H)
    a=np.clip(np.array(color)[None,None,:]+(noise+light)[...,None],0,255).astype('uint8');return Image.fromarray(a,'RGB')
CREAM=texture(PAPER); GREEN=texture(INK); SAGEBG=texture(SAGE)

def line(d,coords,fill,width=2):d.line(coords,fill=fill,width=width)
def dot(d,x,y,r,c):d.ellipse((x-r,y-r,x+r,y+r),fill=c)
def header(im,n,dark=False):
    c=PAPER if dark else INK;d=ImageDraw.Draw(im)
    txt(im,'WARAQA  /  ENGLISH',76,94,27,'reg',c)
    txt(im,'FIELD NOTES   '+n,1004,94,27,'reg',c,'right')
    line(d,(80,146,1000,146),MUTED if not dark else SAGE,2)

def bottom(im,caption,dark=False):
    c=PAPER if dark else INK
    d=ImageDraw.Draw(im);line(d,(80,1642,1000,1642),MUTED if not dark else SAGE,2)
    txt(im,caption,1000,1670,37,'arm',c,'right')
    txt(im,'@WaraqaOffice',80,1740,28,'reg',c)

def ring(im,t,cx,cy,r,ink=INK):
    d=ImageDraw.Draw(im)
    for i in range(60):
        a=i*math.tau/60-math.pi/2; inner=r-(24 if i%5==0 else 11)
        line(d,(cx+math.cos(a)*inner,cy+math.sin(a)*inner,cx+math.cos(a)*r,cy+math.sin(a)*r),ink,4 if i%5==0 else 2)
    theta=-math.pi/2+math.tau*(.12+.55*p(t,0,2.55));d.arc((cx-r+46,cy-r+46,cx+r-46,cy+r-46),-90,math.degrees(theta),fill=PEACH,width=12)
    dot(d,cx+math.cos(theta)*(r-46),cy+math.sin(theta)*(r-46),11,ink)

def hook(t):
    im=CREAM.copy();header(im,'007');d=ImageDraw.Draw(im)
    q=p(t,0,.65);txt(im,'نفس المثال،',1000,236+45*(1-q),87,'ar',INK,'right',q);q2=p(t,.15,.85);txt(im,'بس شنو الفرق؟',1000,361+45*(1-q2),78,'ar',INK,'right',q2)
    # The face is a designed kinetic typographic dial, not a decorative illustration.
    ring(im,t,540,930,344)
    q1=p(t,.25,.85);q2=p(t,.44,1.08);txt(im,'since',540,700+44*(1-q1),204,'en',INK,'center',q1);txt(im,'for',540,956+44*(1-q2),224,'en',INK,'center',q2);dot(d,540,917,9,INK)
    # A single peach rule becomes the time axis in the following scene.
    q=p(t,1.1,2.1);line(d,(80,1428,80+920*q,1428),MUTED,3);dot(d,80+920*q,1428,8,INK)
    bottom(im,'نقطة بداية لو مدة؟');return im

def axis(im,t,start,dark=False,interval=False):
    d=ImageDraw.Draw(im);c=PAPER if dark else INK; xs=[146,408,670,932];y=1040
    # Actual equal intervals: hypothetical Monday through Thursday, three days.
    line(d,(xs[0],y,xs[-1],y),SAGE if dark else MUTED,3)
    q=p(t,start+.18,start+1.05)
    if interval:
        d.rounded_rectangle((xs[0],y-22,max(xs[0]+1,xs[0]+(xs[-1]-xs[0])*q),y+22),radius=min(22,max(0,(xs[-1]-xs[0])*q/2)),fill=PEACH)
    else:
        line(d,(xs[0],y,xs[0]+(xs[-1]-xs[0])*q,y),INK,7);dot(d,xs[0],y,29,INK);dot(d,xs[0],y,9,PAPER)
    for i,x in enumerate(xs):
        if interval:dot(d,x,y,8 if i in (0,3) else 5,INK)
        elif i:dot(d,x,y,7,INK)
        txt(im,['MON','TUE','WED','THU'][i],x,1100,33,'reg',c,'center')
    txt(im,'NOW',xs[-1],970,25,'reg',c,'center')
    if interval:
        line(d,(xs[0],1195,xs[0],1224,xs[-1],1224,xs[-1],1195),PEACH,4)
        txt(im,'3 DAYS',540,1252,43,'en',PAPER,'center',p(t,start+.4,start+1.1))
    else:
        line(d,(xs[0],947,xs[0],1011),INK,3);txt(im,'START',xs[0],901,28,'reg',INK,'center')

def since(t):
    im=CREAM.copy();header(im,'01  /  POINT');d=ImageDraw.Draw(im)
    q=p(t,2.48,3.12);txt(im,'since',80,250+70*(1-q),238,'en',INK,'left',q)
    txt(im,'من متى؟',1000,555,106,'ar',INK,'right',p(t,2.7,3.3));txt(im,'نقطة بداية محددة',1000,705,50,'arm',INK,'right',p(t,2.9,3.5))
    axis(im,t,2.65)
    q=p(t,3.65,4.3);txt(im,"I've been studying",80,1290+35*(1-q),57,'reg',INK,'left',q);txt(im,'since Monday.',80,1376+35*(1-q),84,'en',INK,'left',q)
    q=p(t,4,4.65);line(d,(84,1486,84+570*q,1486),MUTED,6)
    bottom(im,'منذ يوم الاثنين');return im

def for_scene(t):
    im=GREEN.copy();header(im,'02  /  DURATION',True)
    q=p(t,6.18,6.8);txt(im,'for',80,245+70*(1-q),258,'en',PAPER,'left',q)
    txt(im,'شكد صارلك؟',1000,558,98,'ar',PAPER,'right',p(t,6.3,6.95));txt(im,'نحسب طول الفترة',1000,710,51,'arm',PAPER,'right',p(t,6.55,7.1))
    axis(im,t,6.3,True,True)
    q=p(t,7.4,8.0);txt(im,"I've been studying",80,1370+30*(1-q),57,'reg',PAPER,'left',q);txt(im,'for three days.',80,1450+30*(1-q),84,'en',PEACH,'left',q)
    bottom(im,'لمدة ثلاثة أيام',True);return im

def recap(t):
    im=CREAM.copy();header(im,'03  /  REMEMBER');d=ImageDraw.Draw(im)
    txt(im,'الفرق بنظرة',1000,240,86,'ar',INK,'right',p(t,10.18,10.75))
    q=p(t,10.1,10.75);txt(im,'since',80,500+45*(1-q),156,'en',INK,'left',q);dot(d,120,760,25,INK);line(d,(120,760,960,760),INK,3);txt(im,'نقطة بداية',1000,810,60,'ar',INK,'right',q)
    q=p(t,10.5,11.15);txt(im,'for',80,1010+45*(1-q),176,'en',INK,'left',q);d.rounded_rectangle((120,1280,max(121,120+840*q),1322),radius=21,fill=MUTED);dot(d,120,1301,8,INK);dot(d,960,1301,8,INK);txt(im,'مدة زمنية',1000,1374,60,'ar',INK,'right',q)
    bottom(im,'احفظ الفرق للمرة الجاية');return im

@lru_cache(None)
def logo():
    source=ROOT/'assets/logo.png'
    if not source.exists():return None
    im=Image.open(source).convert('RGB').resize((480,480),Image.Resampling.LANCZOS)
    mask=Image.new('L',im.size);ImageDraw.Draw(mask).ellipse((0,0,479,479),fill=255);im.putalpha(mask);return im

def outro(t):
    im=CREAM.copy();d=ImageDraw.Draw(im);q=p(t,13,13.8)
    txt(im,'مكتب ورقة',540,260,48,'arm',INK,'center',q)
    a=logo()
    if a:
        im.paste(a,(300,465+round(36*(1-q))),a)
    else:txt(im,'WARAQA OFFICE',540,640,78,'en',INK,'center')
    txt(im,'أفكارك ويا ورقة',540,1080,76,'ar',INK,'center',q);txt(im,'تتحول حقيقة',540,1200,76,'ar',INK,'center',q)
    line(d,(392,1364,688,1364),MUTED,2);txt(im,'@WaraqaOffice',540,1410,45,'reg',INK,'center',q)
    # Restrained hand-drawn botanical line accents.
    for flip in [False,True]:
        def x(v):return W-v if flip else v
        pts=[(x(76+100*u),1650-180*u) for u in np.linspace(0,1,36)];d.line(pts,fill=MUTED,width=4)
        for i in range(3):
            xx=x(95+25*i); yy=1605-45*i;d.ellipse((xx-20,yy-12,xx+17,yy+12),fill=SAGE)
        dot(d,x(176),1470,10,PEACH)
    return im

SCENES=[(0,hook),(2.5,since),(6.2,for_scene),(10.2,recap),(13.0,outro)]
def frame(t):
    index=max(i for i,(s,_) in enumerate(SCENES) if t>=s);start,fn=SCENES[index];im=fn(t)
    # A narrow tactile diagonal reveal joins successive scenes; moving image continues underneath.
    if index and t<start+.34:
        q=p(t,start,start+.34);prev=SCENES[index-1][1](start-.001)
        mask=Image.new('L',(W,H));d=ImageDraw.Draw(mask);edge=-.11*H+q*(W+.22*H+32)
        d.polygon([(0,0),(edge+.11*H,0),(edge-.11*H,H),(0,H)],fill=255) if edge+.11*H>0 else None
        im=Image.composite(im,prev,mask)
    return im

def render(out):
    cmd=['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-threads','4','-preset','fast','-crf','17','-pix_fmt','yuv420p',str(out)]
    proc=sp.Popen(cmd,stdin=sp.PIPE)
    for i in range(DURATION*FPS):proc.stdin.write(frame(i/FPS).tobytes())
    proc.stdin.close();assert proc.wait()==0
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--stills',action='store_true');ap.add_argument('--output',default=str(ROOT/'silent.mp4'));args=ap.parse_args()
    if args.stills:
        (ROOT/'qa').mkdir(exist_ok=True)
        times=[1.8,4.7,8.6,11.6,14.6];sheet=Image.new('RGB',(1080,1280),PAPER)
        for i,t in enumerate(times):
            im=frame(t);im.resize((360,640),Image.Resampling.LANCZOS).save(ROOT/'qa'/f'{t}.png');sheet.paste(im.resize((360,640),Image.Resampling.LANCZOS),(i%3*360,i//3*640))
        sheet.save(ROOT/'qa/contact.jpg',quality=94)
    else:render(Path(args.output))
