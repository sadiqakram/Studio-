"""7-second editable Arabic typography + verified transparent Blender PNGs.
Usage: python composite.py --teacher teacher/motion --out output
Requires Pillow with RAQM, Noto Sans Arabic, Inter, FFmpeg. No font files bundled.
"""
import argparse, json, math, subprocess, pathlib, hashlib
from PIL import Image, ImageDraw, ImageFont, features
P=argparse.ArgumentParser();P.add_argument('--teacher',type=pathlib.Path,required=True);P.add_argument('--out',type=pathlib.Path,required=True);a=P.parse_args();a.out.mkdir(parents=True,exist_ok=True)
assert features.check('raqm'), 'Arabic shaping requires RAQM'
W,H,FPS,N=1080,1920,30,210
C={'cream':'#F6EFE3','ink':'#304D40','sage':'#A9BBA2','olive':'#657D63','peach':'#E6AD88','white':'#FFFDF7'}
def font(family,size):
    path=subprocess.check_output(['fc-match','-f','%{file}',family],text=True).strip();return ImageFont.truetype(path,size,layout_engine=ImageFont.Layout.RAQM)
AR='Noto Sans Arabic:style=Bold';EN='Inter:style=Bold'
fonts={(f,s):font(f,s) for f,s in [(AR,78),(AR,55),(AR,43),(AR,36),(EN,34),(EN,45),(EN,48),(EN,28)]}
def text(d,xy,t,f,s,fill=None,anchor='mm',rtl=False):
    kwargs={'direction':'rtl' if rtl else 'ltr','language':'ar' if rtl else 'en'}
    d.text(xy,t,font=fonts[(f,s)],fill=fill or C['ink'],anchor=anchor,**kwargs)
def rounded(d,box,r,fill,outline=None,width=1):d.rounded_rectangle(box,r,fill=fill,outline=outline,width=width)
def ease(x):x=max(0,min(1,x));return x*x*(3-2*x)
# Editable text and stage timing. Quotes are generic placeholders, not attributed quotations.
stages=[{'start':0,'end':75,'label':'01 / APA 7','title':'اقتباس مباشر','subtitle':'هيچ توثّقه بطريقة صحيحة','example':'“Quoted words”','note':'(Author, Year, p. 12)'}, {'start':75,'end':145,'label':'02 / PAGE NUMBER','title':'عندك رقم صفحة؟','subtitle':'ضيفه بعد اسم المؤلف والسنة','example':'(Author, Year, p. 12)','note':'المؤلف، السنة، الصفحة'}, {'start':145,'end':210,'label':'03 / NO PAGE NUMBER','title':'ماكو رقم صفحة؟','subtitle':'استخدم محدّد موضع مناسب','example':'(Author, Year, para. 3)','note':'مثلاً: رقم الفقرة'}]
base=Image.new('RGBA',(W,H),C['cream']);d=ImageDraw.Draw(base);d.rectangle((0,0,W,20),fill=C['ink']);d.line((84,170,996,170),fill=C['olive'],width=2);text(d,(84,111),'WARAQA OFFICE',EN,34,anchor='lm');text(d,(996,111),'APA / TEST',EN,28,anchor='rm');rounded(d,(84,1000,996,1570),44,C['sage']);d.ellipse((145,1490,480,1550),fill='#8FA88A');text(d,(960,1078),'مثال توضيحي',AR,43,anchor='rm',rtl=True);text(d,(960,1160),'مو اقتباس حقيقي',AR,36,anchor='rm',rtl=True);d.line((650,1215,960,1215),fill=C['olive'],width=3);text(d,(960,1270),'APA 7',EN,48,anchor='rm');text(d,(540,1640),'أفكارك ويا ورقة تتحول حقيقة',AR,55,rtl=True);text(d,(540,1740),'@WaraqaOffice',EN,34);d.line((84,1800,996,1800),fill=C['olive'],width=2);text(d,(540,1840),'COMPOSITING TEST  /  NOT A FINAL REEL',EN,28)
# Pre-render each shaped text panel at full output resolution.
labels=[]
for st in stages:
    layer=Image.new('RGBA',(W,780));dr=ImageDraw.Draw(layer)
    text(dr,(84,48),st['label'],EN,34,anchor='lm');text(dr,(996,170),st['title'],AR,78,anchor='rm',rtl=True);text(dr,(996,280),st['subtitle'],AR,43,anchor='rm',rtl=True)
    rounded(dr,(84,360,996,640),34,C['white'],C['olive'],2);dr.rectangle((84,398,97,600),fill=C['peach'])
    text(dr,(540,448),st['example'],EN,45);text(dr,(540,550),st['note'],EN if st['note'].startswith('(') else AR,43 if not st['note'].startswith('(') else 45,rtl=not st['note'].startswith('('));labels.append(layer)
files=sorted(a.teacher.glob('frame-*.png'));assert len(files)==45
teacher=[];alpha_ranges=[]
for p in files:
    im=Image.open(p).convert('RGBA');assert im.size==(540,960);lo,hi=im.getchannel('A').getextrema();assert lo==0 and hi==255;alpha_ranges.append([lo,hi]);teacher.append(im.resize((390,693),Image.Resampling.LANCZOS))
assert len({hashlib.sha256(p.read_bytes()).hexdigest() for p in files})==45
v=a.out/'Waraqa-Composite-07.mp4';proc=subprocess.Popen(['ffmpeg','-nostdin','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(v)],stdin=subprocess.PIPE)
qa=[20,60,95,130,165,200];sheet=Image.new('RGB',(1080,1280));
for f in range(N):
    img=base.copy();idx=next(i for i,st in enumerate(stages) if st['start']<=f<st['end']);st=stages[idx];q=ease((f-st['start'])/12)
    panel=labels[idx];shift=round((1-q)*34);img.alpha_composite(panel,(0,200+shift))
    # Continuous forward/reverse motion, no hard jump at frame boundaries.
    phase=f/1.65; k=round(44-abs((phase%88)-44)); sprite=teacher[k];img.alpha_composite(sprite,(118,940+round(5*math.sin(f/45))))
    dr=ImageDraw.Draw(img);rounded(dr,(84,915,996,928),6,C['white']);rounded(dr,(84,915,84+round(912*(f+1)/N),928),6,C['olive'])
    frame=img.convert('RGB')
    if f in qa:
        small=frame.resize((360,640),Image.Resampling.LANCZOS);small.save(a.out/f'mobile-{f:03d}.png');i=qa.index(f);sheet.paste(small,((i%3)*360,(i//3)*640))
    proc.stdin.write(frame.tobytes())
proc.stdin.close();assert proc.wait()==0
sheet.save(a.out/'mobile-contact.jpg',quality=94)
subprocess.run(['ffmpeg','-v','error','-i',str(v),'-f','null','-'],check=True)
meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_format','-show_streams','-of','json',str(v)]));stream=meta['streams'][0];assert (stream['width'],stream['height'],stream['r_frame_rate'],int(stream['nb_frames']))==(1080,1920,'30/1',210);assert abs(float(meta['format']['duration'])-7)<.01
(a.out/'qa.json').write_text(json.dumps({'input_frames':45,'unique_input_frames':45,'alpha_extrema':alpha_ranges,'output_frames':210,'fps':30,'duration':7,'size':[1080,1920],'decoded':True,'arabic_shaping':'Pillow RAQM / Noto Sans Arabic','audio':'silent compositing test','source':'GitHub run 47508905803 artifact 15927639699','license':'Original WaraqaOffice character; scene credits in source archive','mobile_samples':qa},indent=2));print('PASS',v)
