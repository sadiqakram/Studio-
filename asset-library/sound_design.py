"""Original sound-design assets, synthesized rather than field recordings."""
import numpy as np
import wave
from scipy.signal import butter, sosfilt
SR=44100
rng=np.random.default_rng(3217)
def times(d):return np.arange(round(d*SR))/SR
def tone(t,f):return np.sin(2*np.pi*f*t)
def noise(t,lo=250,hi=5000):
    return sosfilt(butter(2,[lo,hi],fs=SR,btype="bandpass",output="sos"),rng.standard_normal(len(t)))
def fade(t,attack=.025,release=.12):
    return np.minimum(1,t/attack)*np.minimum(1,np.maximum(0,(t[-1]-t)/release))
def write(p,y,peak=.68):
    p.parent.mkdir(parents=True,exist_ok=True)
    y=y*min(4,peak/max(.00001,np.max(np.abs(y))))
    with wave.open(str(p),"wb") as w:
        w.setparams((1,2,SR,0,"NONE","not compressed"))
        w.writeframes((np.clip(y,-1,1)*32767).astype("<i2").tobytes())
def music(d,bpm,mode):
    t=times(d);y=np.zeros_like(t);beat=60/bpm
    chords=[[130.81,164.81,196,246.94],[110,130.81,164.81,196],[87.31,130.81,174.61,220],[98,146.83,196,233.08]]
    if mode=="study":chords=[[130.81,164.81,196,261.63],[146.83,174.61,220,293.66],[110,130.81,164.81,220],[98,146.83,196,293.66]]
    def add(start,dur,f,amp,decay=2,kind="keys"):
        n0=int(start*SR);q=times(dur)[:len(y)-n0]
        if len(q)<=0:return
        envelope=fade(q,.018 if kind=="keys" else .32,.20)*np.exp(-q*decay)
        sound=tone(q,f)+.16*tone(q,f*2)*np.exp(-q*3)
        y[n0:n0+len(q)]+=amp*envelope*sound
    for b in range(int(d/beat)):
        start=b*beat;c=chords[(b//4)%4]
        if b%4==0:
            for f in c:add(start,beat*4.5,f,.055,.32 if mode=="heavenly" else 1,"pad")
        add(start,beat*1.6,c[b%4]*(2 if mode!="heavenly" else 4),.075,2.5)
        if mode in {"office","study"}:
            add(start,.12,55,.08,25)
            add(start+beat/2,.16,c[(b+1)%4]*2,.035,8)
    return y*fade(t,.18,1.1)
def build_sound(out,entry):
    for level in ["elegant-prestige","everyday"]:
        elegant=level=="elegant-prestige"
        for kind in ["paper-turn","pen-tap","keyboard-tick","soft-whoosh","soft-impact","heavenly-chime","gentle-riser","room-tone"]:
            d={"paper-turn":.65,"pen-tap":.20,"keyboard-tick":.12,"soft-whoosh":.75,"soft-impact":.45,"heavenly-chime":2.7,"gentle-riser":1.35,"room-tone":8}[kind]
            t=times(d)
            if kind=="paper-turn":y=.18*noise(t,650,9000)*(np.sin(np.pi*t/d)**2)*(.65+.35*np.sin(2*np.pi*13*t)**2)
            elif kind=="pen-tap":y=.12*noise(t,500,4200)*np.exp(-30*t)+.16*tone(t,650)*np.exp(-40*t)
            elif kind=="keyboard-tick":y=.19*noise(t,1100,8500)*np.exp(-48*t)+.06*tone(t,440)*np.exp(-40*t)
            elif kind=="soft-whoosh":y=.22*noise(t,180,2200 if elegant else 5200)*np.sin(np.pi*t/d)**2
            elif kind=="soft-impact":y=.20*tone(t,76 if elegant else 110)*np.exp(-13*t)+.07*noise(t,200,2200)*np.exp(-22*t)
            elif kind=="heavenly-chime":y=sum(.045*tone(t,f)*np.exp(-t*(1.6+i*.4)) for i,f in enumerate([523.25,659.25,783.99,1046.5])) 
            elif kind=="gentle-riser":y=.12*noise(t,220,2400)*np.sin(np.pi*t/(2*d))**2+.025*tone(t,280)*t/d
            else:y=.06*noise(t,70,500)+.015*noise(t,500,1800)
            y*=fade(t,.014,.10 if d>.25 else .035)
            p=out/"collections"/level/"audio"/"sfx"/(kind+".wav")
            write(p,y,.45 if elegant else .60)
            entry(p,"WaraqaOffice original synthesis","Original studio audio","WaraqaOffice"," ".join([level,kind,"sfx foley synthetic office academic"]))
    for name,level,bpm,mode in [("quiet-library","elegant-prestige",72,"heavenly"),("editorial-classical","elegant-prestige",86,"keys"),("study-desk","everyday",96,"study"),("office-focus","everyday",112,"office")]:
        p=out/"collections"/level/"audio"/"music"/(name+".wav")
        write(p,music(30,bpm,mode))
        entry(p,"WaraqaOffice original synthesis","Original studio audio","WaraqaOffice",f"{level} background music {mode} {bpm} bpm {name} instrumental")
