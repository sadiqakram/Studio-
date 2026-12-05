import pathlib,sys,subprocess as sp,json,hashlib,math
import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont,features
from expanded import TRANSITIONS,ARABIC,trans,arabic,font,place,glyph,INK,PAPER,SAGE,PEACH
assert features.check('raqm'),"Arabic shaping required"
OUT=pathlib.Path(sys.argv[1]);OUT.mkdir(exist_ok=True,parents=True)
kind=sys.argv[2];names=TRANSITIONS if kind=='transition' else ARABIC
W,H=540,960
def editorial(dark):
    im=Image.new('RGB',(W,H),INK if dark else PAPER);d=ImageDraw.Draw(im);fg=PAPER if dark else INK
    d.text((38,48),'WARAQA / EDITORIAL STUDIES',font=font(16,False),fill=fg);d.line((38,78,502,78),fill=fg,width=1)
    d.text((38,140),'DURATION' if dark else 'START',font=font(64,False),fill=fg)
    place(im,glyph('المدة الزمنية' if dark else 'نقطة البداية',51,fg),270,310)
    d.line((76,530,464,530),fill=fg,width=2)
    if dark:d.rounded_rectangle((76,508,464,552),radius=22,fill=PEACH)
    else:d.ellipse((60,514,92,546),fill=INK)
    for i,x in enumerate([76,205,335,464]):
        d.ellipse((x-4,526,x+4,534),fill=fg if not dark else INK)
        d.text((x-18,580),['MON','TUE','WED','THU'][i],font=font(15,False),fill=fg)
    d.text((38,850),'FIELD NOTES / 007',font=font(18,False),fill=fg)
    return cv2.cvtColor(np.array(im),cv2.COLOR_RGB2BGR)
a,b=editorial(False),editorial(True)
def render(name,frames):
    path=OUT/(name+'.mp4');proc=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-threads','2','-preset','ultrafast','-crf','19','-pix_fmt','yuv420p',str(path)],stdin=sp.PIPE)
    for im in frames:proc.stdin.write(im.tobytes())
    proc.stdin.close();assert proc.wait()==0
    sp.run(['ffmpeg','-v','error','-i',str(path),'-f','null','-'],check=True)
    m=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(path)]))['streams'][0];assert (m['width'],m['height'],m['r_frame_rate'])==(W,H,'30/1') and int(m['nb_frames'])==45
    return {'file':path.name,'frames':45,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
sheet=Image.new('RGB',(1080,((len(names)+4)//5)*414),PAPER);d=ImageDraw.Draw(sheet);f=font(12,False);results=[];paths=[]
for i,n in enumerate(names):
    if kind=='transition':
        assert np.array_equal(trans(a,b,0,n),a) and np.array_equal(trans(a,b,1,n),b)
        assert not np.array_equal(trans(a,b,.5,n),a) and not np.array_equal(trans(a,b,.5,n),b)
        def frame(q):return Image.fromarray(cv2.cvtColor(trans(a,b,q,n),cv2.COLOR_BGR2RGB))
    else:
        def frame(q):return arabic(n,q)
        assert frame(.2).size==(W,H) and frame(.2).tobytes()!=frame(.9).tobytes(),n
    rec=render(n,(frame(min(1,max(0,(j-3)/34))) for j in range(45)));rec.update({'name':n,'type':kind});results.append(rec);paths.append(rec['file']);x=i%5*216;y=i//5*414;sheet.paste(frame(.68).resize((216,384),Image.Resampling.LANCZOS),(x,y));d.text((x+4,y+389),n,font=f,fill=INK);print(kind,n,'PASS',flush=True)
sheet.save(OUT/'mobile-contact.jpg',quality=93)
(OUT/'concat.txt').write_text(''.join("file '"+p+"'\n" for p in paths))
sp.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(OUT/'concat.txt'),'-c','copy',str(OUT/'showcase.mp4')],check=True)
(OUT/'report.json').write_text(json.dumps({'count':len(names),'resolution':[W,H],'fps':30,'tests':results},indent=2))
