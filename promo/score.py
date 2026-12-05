# Original synthesized music and cue sound design; no third-party recordings.
import math, wave, array
from pathlib import Path
SR=44100
D=18
y=array.array('f',[0])*(SR*D)
def note(start,freq,dur,amp,decay=3):
    n0=int(start*SR); n=min(int(dur*SR),len(y)-n0)
    for i in range(n):
        t=i/SR; env=min(1,t/.035)*math.exp(-decay*t)*min(1,(dur-t)/.12)
        y[n0+i]+=amp*env*(math.sin(2*math.pi*freq*t)+.13*math.sin(4*math.pi*freq*t))
# 120 bpm grid. Soft felt-piano-like chords, arpeggio, sparse scene cues.
chords=[[130.81,164.81,196,261.63],[110,130.81,164.81,220],[87.31,130.81,174.61,261.63],[98,146.83,196,246.94]]
for beat in range(36):
    t=beat*.5;c=chords[(beat//4)%4]
    note(t,c[beat%4]*2,1.1,.075,3.5)
    if beat%4==0:
        for f in c:note(t,f,2,.035,1.5)
for t in [0,3,7.5,13,14.3,16.6]:
    note(t,523.25,.6,.045,7);note(t+.07,659.25,.5,.035,6)
for t in [7.58,8.1,8.55,8.85,9.0]:
    note(t,180,.18,.035,17)
Path("public").mkdir(exist_ok=True)
with wave.open("public/waraqa-score.wav","wb") as w:
    w.setparams((1,2,SR,0,"NONE","not compressed"))
    pcm=array.array('h',(int(max(-1,min(1,v))*27000*min(1,(D-i/SR)/.7)) for i,v in enumerate(y)))
    w.writeframes(pcm.tobytes())
