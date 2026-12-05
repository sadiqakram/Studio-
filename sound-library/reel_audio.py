"""Reuse verified licensed recordings; render distinct synchronized masters and phone QA."""
from pathlib import Path
import subprocess as sp,json,hashlib,re,shutil,sys
base=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
def ff(*a):sp.run(["ffmpeg","-nostdin","-y","-v","error",*map(str,a)],check=True)
def measure(p):
    s=sp.run(["ffmpeg","-hide_banner","-i",str(p),"-af","loudnorm=I=-16:TP=-1.5:LRA=8:print_format=json","-f","null","-"],capture_output=True,text=True,check=True).stderr
    return json.loads(s[s.rfind("{"):s.rfind("}")+1])
def norm(src,dst,target=-17.4,peak=-2.8,extra=""):
    # Two-pass loudness measurement, then conservative limiter.
    pre=extra+"," if extra else ""
    s=sp.run(["ffmpeg","-hide_banner","-i",str(src),"-af",pre+f"loudnorm=I={target}:TP={peak}:LRA=8:print_format=json","-f","null","-"],capture_output=True,text=True,check=True).stderr
    m=json.loads(s[s.rfind("{"):s.rfind("}")+1])
    f=pre+f"loudnorm=I={target}:TP={peak}:LRA=8:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,alimiter=limit=0.70:level=false"
    if dst.suffix==".mp3":ff("-i",src,"-af",f,"-ar",44100,"-ac",1,"-c:a","libmp3lame","-b:a","128k",dst)
    else:ff("-i",src,"-af",f,"-ar",48000,"-ac",2,"-c:a","aac","-b:a","192k",dst)
    measured=measure(dst)
    assert float(measured["input_tp"])<=-1.5,measured
    assert -20<=float(measured["input_i"])<=-14,measured
    return measured
shutil.copy2(base/"CREDITS.md",out/"CREDITS.md")
shutil.copy2(base/"catalog.json",out/"catalog.json")
shutil.copy2(base/"master.m4a",out/"original-master.m4a")
report={"mobile-preview":norm(base/"master.m4a",out/"mobile-preview.mp3",extra="aformat=channel_layouts=mono,highpass=f=180,lowpass=f=7000")}
# Each cue is a source, timeline position, duration, dB, source offset.
plans={
"18":[["life-is",0,22,-12,10],["office",0,17,-29,2],["paper",.6,1.1,-6,0],["writing",3.5,2.1,-8,.4],["paper",7.4,.8,-7,.3],["writing",11.1,2,-9,1.6],["book",15.3,1.3,-8,0],["paper",17.2,.8,-9,0]],
"11":[["life-is",0,22,-12,44],["library",0,18,-26,5],["book",1.5,1.3,-6,0],["paper",4.1,.9,-6,.2],["writing",7.9,1.3,-12,0],["paper",11.1,1,-8,.1],["writing",14.2,1.4,-10,1],["book",17.1,1.2,-7,0]]}
for id,cues in plans.items():
    args=[];filters=[];labels=[]
    for i,(name,start,dur,gain,offset) in enumerate(cues):
        args+=["-i",base/"recordings"/(name+".mp3")]
        fade=min(.30,dur/3)
        filters.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=start={offset}:duration={dur},asetpts=PTS-STARTPTS,highpass=f=50,volume={gain}dB,afade=t=in:d=0.035,afade=t=out:st={dur-fade}:d={fade},adelay={int(start*1000)}:all=1[a{i}]")
        labels.append(f"[a{i}]")
    filters.append("".join(labels)+f"amix=inputs={len(labels)}:duration=longest:normalize=0,apad=whole_dur=22,atrim=duration=22,alimiter=limit=0.8:level=false[m]")
    tmp=out/("mix-"+id+".wav")
    ff(*args,"-filter_complex",";".join(filters),"-map","[m]","-ar",48000,"-c:a","pcm_s24le",tmp)
    report[id]=norm(tmp,out/("master-"+id+".m4a"),target=-16.5,peak=-2)
    report[id]["sha256"]=hashlib.sha256((out/("master-"+id+".m4a")).read_bytes()).hexdigest()
    tmp.unlink()
assert report["18"]["sha256"]!=report["11"]["sha256"]
(out/"cue-sheets.json").write_text(json.dumps(plans,indent=2))
(out/"measurements.json").write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
