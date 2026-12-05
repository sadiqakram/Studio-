"""Frame-deterministic transition library for WaraqaOffice. Uses two BGR frames
of identical size; p=0 is exactly A and p=1 exactly B. No external stock.
"""
import numpy as np, cv2, math
NAMES=("paper-wipe","editorial-split","soft-iris","match-zoom","fold-reveal","depth-slide")
def ease(p):
    p=float(np.clip(p,0,1));return p*p*(3-2*p)
def blend(a,b,m):
    m=np.asarray(m,dtype=np.float32)
    if m.ndim==2:m=m[...,None]
    return np.clip(a*(1-m)+b*m,0,255).astype(np.uint8)
def zoom(a,z):
    h,w=a.shape[:2]
    return cv2.warpAffine(a,cv2.getRotationMatrix2D((w/2,h/2),0,z),(w,h),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
def slide(a,x,y=0):
    h,w=a.shape[:2];return cv2.warpAffine(a,np.float32([[1,0,x],[0,1,y]]),(w,h),borderMode=cv2.BORDER_REFLECT_101)
def transition(a,b,p,name):
    if a.shape!=b.shape or a.dtype!=np.uint8 or b.dtype!=np.uint8:raise ValueError("Equal uint8 RGB frames required")
    if name not in NAMES:raise ValueError(name)
    if p<=0:return a.copy()
    if p>=1:return b.copy()
    q=ease(p);h,w=a.shape[:2]
    yy,xx=np.ogrid[:h,:w]
    if name=="paper-wipe":
        # warm cream edge and soft paper shadow on moving diagonal
        edge=-.09*h-24+q*(w+.18*h+48)
        d=edge-xx+.18*(yy-h/2);m=np.clip((d+8)/16,0,1)
        out=blend(a,b,m)
        shadow=np.exp(-((d+12)/16)**2)*.17
        out=(out*(1-shadow[...,None])).astype(np.uint8)
        edge_band=np.exp(-(d/4)**2)*.68
        return blend(out,np.full_like(out,[227,239,246]),edge_band)
    if name=="editorial-split":
        # Two independently moving halves, staggered 6% of transition.
        q1=ease(min(1,p/0.94));q2=ease(max(0,(p-.06)/.94))
        lim=np.where(yy<h/2,q1*w,(1-q2)*w)
        m=np.where(yy<h/2,xx<lim,xx>=lim)
        return blend(a,b,m)
    if name=="soft-iris":
        d=np.sqrt(((xx-w*.52)/w)**2+((yy-h*.49)/h)**2)
        radius=q*.79
        return blend(a,b,np.clip((radius-d+.025)/.05,0,1))
    if name=="match-zoom":
        # Center-preserving zoom, with a short overlap rather than a hard cut.
        aa=zoom(a,1+.18*q);bb=zoom(b,1+.18*(1-q))
        return blend(aa,bb,ease(np.clip((p-.22)/.56,0,1)))
    if name=="fold-reveal":
        # A 2D projected paper fold, not a simulated physical page.
        edge=int(w*(1-q));fold=max(2,int(w*.17*math.sin(math.pi*q)))
        out=b.copy()
        if edge>0:out[:,:edge]=cv2.resize(a,(edge,h),interpolation=cv2.INTER_LINEAR)
        end=min(w,edge+fold)
        if end>edge:
            strip=cv2.flip(a[:,max(0,w-fold):],1)
            strip=cv2.resize(strip,(end-edge,h))
            shade=np.linspace(.62,.93,end-edge)[None,:,None]
            out[:,edge:end]=(strip*shade).astype(np.uint8)
        return out
    # Depth slide: moving foreground with slower background parallax.
    x=int(w*q);out=slide(b,int(w*.13*(1-q)))
    if x<w:
        out[:,:w-x]=a[:,x:]
        band=min(24,x)
        if band:
            out[:,w-x:w-x+band]=(out[:,w-x:w-x+band]*np.linspace(.80,1,band)[None,:,None]).astype(np.uint8)
    return out
