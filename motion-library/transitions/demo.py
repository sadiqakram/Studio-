"""Render six distinct transitions on actual verified Waraqa 3D shot footage."""
import pathlib,sys,json,subprocess as sp,hashlib
import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
from transitions import transition,NAMES
root=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
W,H,FPS=1080,1920,30
def load(p):
    cap=cv2.VideoCapture(str(p));frames=[]
    while True:
        ok,f=cap.read()
        if not ok:break
        frames.append(cv2.resize(f,(W,H),interpolation=cv2.INTER_CUBIC))
    cap.release();assert len(frames)>=30,p
    return frames
a=load(root/"teacher.mp4");b=load(root/"desk.mp4")
font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",48)
small=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",29)
def decorate(frame,name,i):
    im=Image.fromarray(cv2.cvtColor(frame,cv2.COLOR_BGR2RGB));d=ImageDraw.Draw(im)
    d.rounded_rectangle((48,64,1032,222),radius=26,fill="#F6EFE3")
    d.text((80,84),"WARAQA / TRANSITION LAB",font=small,fill="#304D40")
    d.text((80,130),f"{i:02d}  {name.replace('-',' ').upper()}",font=font,fill="#304D40")
    return cv2.cvtColor(np.array(im),cv2.COLOR_RGB2BGR)
def write(path,frames):
    cmd=["ffmpeg","-nostdin","-v","error","-y","-f","rawvideo","-pixel_format","bgr24","-video_size",f"{W}x{H}","-framerate","30","-i","-","-c:v","libx264","-threads","4","-preset","fast","-crf","19","-pix_fmt","yuv420p","-movflags","+faststart",str(path)]
    proc=sp.Popen(cmd,stdin=sp.PIPE)
    for f in frames:proc.stdin.write(f.tobytes())
    proc.stdin.close();assert proc.wait()==0
    sp.run(["ffmpeg","-v","error","-i",str(path),"-f","null","-"],check=True)
report=[]
sheet=Image.new("RGB",(1080,1280))
for i,name in enumerate(NAMES,1):
    x,y=(a,b) if i%2 else (b,a)
    assert np.array_equal(transition(x[0],y[0],0,name),x[0])
    assert np.array_equal(transition(x[0],y[0],1,name),y[0])
    mid=transition(x[15],y[15],.5,name)
    assert not np.array_equal(mid,x[15]) and not np.array_equal(mid,y[15])
    im=Image.fromarray(cv2.cvtColor(decorate(mid,name,i),cv2.COLOR_BGR2RGB)).resize((360,640),Image.Resampling.LANCZOS)
    sheet.paste(im,((i-1)%3*360,(i-1)//3*640))
    def frames():
        for f in range(60):
            # 0.5s A, 1s transition, 0.5s B. Source motion continues throughout.
            z=max(0,min(1,(f-15)/29))
            yield decorate(transition(x[round(f*(len(x)-1)/59)],y[round(f*(len(y)-1)/59)],z,name),name,i)
    path=out/(name+".mp4");write(path,frames())
    m=json.loads(sp.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(path)]))
    v=m["streams"][0];assert (v["width"],v["height"],v["r_frame_rate"])==(W,H,"30/1")
    assert abs(float(m["format"]["duration"])-2)<.1
    report.append({"name":name,"endpoint_test":True,"midpoint_test":True,"resolution":[W,H],"fps":30,"duration_seconds":2,"sha256":hashlib.sha256(path.read_bytes()).hexdigest()})
sheet.save(out/"mobile-contact.jpg",quality=92)
(out/"concat.txt").write_text("".join("file '"+n+".mp4'\n" for n in NAMES))
sp.run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",str(out/"concat.txt"),"-c","copy",str(out/"Transition-Lab.mp4")],check=True)
sp.run(["ffmpeg","-v","error","-i",str(out/"Transition-Lab.mp4"),"-f","null","-"],check=True)
(out/"report.json").write_text(json.dumps({"tests":report,"count":len(report),"sources":["verified teacher-close footage","verified research-desk footage"],"note":"Silent transition assets; not a publication reel."},indent=2))
