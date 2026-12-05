"""Waraqa motion catalog. Original deterministic effects, connected Arabic text.
Preview at 540x960; all coordinate math scales to 1080x1920.
"""
import math, numpy as np, cv2
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from functools import lru_cache
from base_transitions import transition as base,NAMES as BASE
EXTRA=('vertical-curtain','diagonal-cross','radial-sweep','diamond-aperture','horizontal-blinds','vertical-blinds','checker-weave','venetian-stagger','ink-spread','water-ripple','wave-wipe','paper-strips','light-sweep','focus-pull','luma-dissolve','tile-assemble','perspective-door','orbit-roll','elastic-push')
TRANSITIONS=BASE+EXTRA
ARABIC=('rtl-wipe','rise','focus','underline','word-reveal','fade','scale-settle','baseline-mask','top-mask','center-out','ink-fill','outline-to-fill','shadow-settle','tracking-rule','line-draw','word-swap','stacked-lines','word-spotlight','word-color','word-mask','word-scale','word-slide','word-focus','word-underlines','word-stagger-drop','word-stagger-rise','word-stagger-fade','word-stagger-wipe','word-stagger-turn','phrase-reframe')
def e(x):
    x=np.clip(x,0,1);return x*x*(3-2*x)
def mix(a,b,m):
    m=np.clip(m,0,1);return (a*(1-m[...,None])+b*m[...,None]).astype(np.uint8)
def warp(a,z=1,angle=0,x=0,y=0):
    h,w=a.shape[:2];m=cv2.getRotationMatrix2D((w/2,h/2),angle,z);m[:,2]+=(x,y);return cv2.warpAffine(a,m,(w,h),borderMode=cv2.BORDER_REFLECT_101)
def trans(a,b,p,name):
    if p<=0:return a.copy()
    if p>=1:return b.copy()
    if name in BASE:return base(a,b,p,name)
    h,w=a.shape[:2];y,x=np.ogrid[:h,:w];X=x/(w-1);Y=y/(h-1);q=e(p)
    def reveal(d,soft=.022):return mix(a,b,np.clip((q*(1+2*soft)-soft-d)/soft+.5,0,1))
    if name=='vertical-curtain':d=abs(X-.5)*2+Y*0
    elif name=='diagonal-cross':d=(X+Y)/2
    elif name=='radial-sweep':d=(np.arctan2(Y-.5,X-.5)+np.pi)/(2*np.pi)
    elif name=='diamond-aperture':d=abs(X-.5)+abs(Y-.5)
    elif name=='horizontal-blinds':d=(Y*8)%1+X*0
    elif name=='vertical-blinds':d=(X*6)%1+Y*0
    elif name=='checker-weave':d=np.where((np.floor(X*6)+np.floor(Y*8))%2==0,((X*6)%1)*.65,.35+((Y*8)%1)*.65)
    elif name=='venetian-stagger':d=.68*((Y*9)%1)+.32*X
    elif name=='ink-spread':d=np.clip(np.sqrt((X-.53)**2+(Y-.46)**2)/.76+.035*np.sin(39*X)*np.cos(31*Y),0,1)
    elif name=='water-ripple':
        radius=np.sqrt((X-.5)**2+(Y-.5)**2);d=np.clip(radius/.71+.025*np.sin(75*radius-8*q),0,1)
        amp=7*math.sin(math.pi*q);mx=np.broadcast_to(x,(h,w)).astype(np.float32)+amp*np.sin(54*radius-9*q);my=np.broadcast_to(y,(h,w)).astype(np.float32)+amp*np.cos(54*radius-9*q);a=cv2.remap(a,mx.astype(np.float32),my.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
    elif name=='wave-wipe':d=np.clip((X+.09*np.sin(Y*math.tau*2))*.85+.075,0,1)
    elif name=='paper-strips':d=.72*X+.28*((np.floor(Y*8)%3)/2)
    elif name=='light-sweep':
        d=(X+.55*Y)/1.55;out=reveal(d,.09);m=np.exp(-((d-q)/.045)**2)*.35*math.sin(math.pi*q);return mix(out,np.full_like(out,(225,239,247)),m)
    elif name=='focus-pull':
        k=1+2*int(14*math.sin(math.pi*q));return mix(cv2.GaussianBlur(a,(k,k),0),cv2.GaussianBlur(b,(k,k),0),np.full((h,w),q))
    elif name=='luma-dissolve':d=(cv2.cvtColor(a,cv2.COLOR_BGR2GRAY)/255)*.78+.22*X
    elif name=='tile-assemble':d=.68*((X*5)%1)+.32*((np.floor(X*5)+np.floor(Y*7))%4)/3
    elif name=='perspective-door':
        width=max(1,int(w*(1-q)));out=b.copy();out[:,:width]=cv2.resize(a,(width,h));out[:,:width]=(out[:,:width]*(1-.2*math.sin(math.pi*q))).astype(np.uint8);return out
    elif name=='orbit-roll':return mix(warp(a,1+.12*q,12*q),warp(b,1+.12*(1-q),-12*(1-q)),np.full((h,w),q))
    elif name=='elastic-push':
        shift=max(1,min(w-1,int(w*q)));out=b.copy();out[:,:w-shift]=a[:,shift:];out[:,w-shift:]=b[:,:shift];return out
    else:raise ValueError(name)
    return reveal(d)
INK=(36,62,48);PAPER=(247,239,225);SAGE=(175,193,165);PEACH=(231,175,139)
@lru_cache(None)
def font(n,ar=True):return ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf' if ar else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',n,layout_engine=ImageFont.Layout.RAQM)
@lru_cache(None)
def glyph(text,size=64,color=INK,outline=False):
    f=font(size);b=f.getbbox(text,direction='rtl',stroke_width=2 if outline else 0);im=Image.new('RGBA',(b[2]-b[0]+12,b[3]-b[1]+12));ImageDraw.Draw(im).text((6-b[0],6-b[1]),text,font=f,fill=(0,0,0,0) if outline else color,stroke_width=2 if outline else 0,stroke_fill=color,direction='rtl');return im
def place(im,g,x,y,alpha=1,scale=1,angle=0,mask=None,blur=0):
    if alpha<=0:return
    if scale!=1:g=g.resize((max(1,round(g.width*scale)),max(1,round(g.height*scale))),Image.Resampling.BICUBIC)
    if angle:g=g.rotate(angle,resample=Image.Resampling.BICUBIC,expand=True)
    if blur:g=g.filter(ImageFilter.GaussianBlur(blur))
    if alpha<.999 or mask:
        g=g.copy();a=np.array(g.getchannel('A'),dtype=float)*alpha
        if mask:
            axis,amt=mask;yy,xx=np.ogrid[:g.height,:g.width];dist={'rtl':1-xx/max(1,g.width-1),'bottom':1-yy/max(1,g.height-1),'top':yy/max(1,g.height-1),'center':abs(xx-g.width/2)/(g.width/2)}[axis];a*=np.clip((amt-dist)*12+.5,0,1)
        g.putalpha(Image.fromarray(a.astype(np.uint8)))
    im.paste(g,(round(x-g.width/2),round(y-g.height/2)),g)
def arabic(name,t,w=540,h=960,text="أفكارك تتحول حقيقة"):
    q=float(e(t));im=Image.new('RGB',(540,960),PAPER);d=ImageDraw.Draw(im);d.text((38,48),'WARAQA / TYPE STUDIES',font=font(16,False),fill=INK);d.line((38,77,502,77),fill=INK,width=1);d.text((38,875),name.replace('-',' ').upper(),font=font(17,False),fill=INK);d.line((38,858,502,858),fill=INK,width=1)
    words=text.split();g=glyph(text,48);x,y=270,464
    if name.startswith('word-'):
        gs=[glyph(z,44) for z in words];total=sum(z.width for z in gs)+12*(len(gs)-1);right=270+total/2
        for i,(word,gg) in enumerate(zip(words,gs)):
            cx=right-gg.width/2;right-=gg.width+12;r=float(e((t-i*.12)/.72));opts={}
            if name=='word-reveal':opts={'alpha':r}
            elif name=='word-swap':opts={'alpha':r,'scale':.82+.18*r};gg=glyph(word,44,INK if r>.5 else SAGE)
            elif name=='word-spotlight':gg=glyph(word,44,INK if i<=min(len(words)-1,int(t*len(words))) else (100,125,95))
            elif name=='word-color':gg=glyph(word,44,tuple(int(a+(b-a)*r) for a,b in zip((100,125,95),INK)))
            elif name in ('word-mask','word-stagger-wipe'):opts={'mask':('rtl' if name=='word-mask' else 'bottom',r)}
            elif name=='word-scale':opts={'scale':.65+.35*r,'alpha':r}
            elif name=='word-slide':cx+=35*(1-r);opts={'alpha':r}
            elif name=='word-focus':opts={'blur':6*(1-r),'alpha':r}
            elif name=='word-underlines':d.line((cx+gg.width/2,y+50,cx+gg.width/2-gg.width*r,y+50),fill=PEACH,width=5)
            elif name=='word-stagger-drop':place(im,gg,cx,y-80*(1-r),alpha=r);continue
            elif name=='word-stagger-rise':place(im,gg,cx,y+80*(1-r),alpha=r);continue
            elif name=='word-stagger-fade':opts={'alpha':r*r}
            elif name=='word-stagger-turn':opts={'angle':-16*(1-r),'alpha':r}
            place(im,gg,cx,y,**opts)
    elif name=='stacked-lines':
        for i,z in enumerate(words):r=float(e((t-i*.13)/.7));place(im,glyph(z,64),270,345+i*110+30*(1-r),r)
    elif name=='phrase-reframe':
        place(im,glyph(words[0],62),270,350+45*q);place(im,glyph(' '.join(words[1:]),54),270,530-25*q,alpha=q)
    else:
        opts={}
        if name=='rtl-wipe':opts={'mask':('rtl',q)}
        elif name=='rise':y+=90*(1-q);opts={'alpha':q}
        elif name=='focus':opts={'blur':7*(1-q),'alpha':q}
        elif name=='underline':d.line((445,525,445-350*q,525),fill=PEACH,width=6)
        elif name=='fade':opts={'alpha':q}
        elif name=='scale-settle':opts={'scale':.75+.25*q,'alpha':q}
        elif name=='baseline-mask':opts={'mask':('bottom',q)}
        elif name=='top-mask':opts={'mask':('top',q)}
        elif name=='center-out':opts={'mask':('center',q)}
        elif name=='ink-fill':place(im,glyph(text,48,(100,125,95)),x,y);opts={'mask':('rtl',q)}
        elif name=='outline-to-fill':place(im,glyph(text,48,INK,True),x,y);opts={'alpha':q}
        elif name=='shadow-settle':place(im,glyph(text,48,(100,125,95)),x+12*(1-q),y+16*(1-q),alpha=1-q);opts={'alpha':q}
        elif name=='tracking-rule':d.line((270-190*q,400,270+190*q,400),fill=INK,width=3);opts={'alpha':q}
        elif name=='line-draw':d.rectangle((70,380,70+400*q,555),outline=SAGE,width=3);opts={'alpha':q}
        else:raise ValueError(name)
        place(im,g,x,y,**opts)
    return im.resize((w,h),Image.Resampling.LANCZOS) if (w,h)!=(540,960) else im
