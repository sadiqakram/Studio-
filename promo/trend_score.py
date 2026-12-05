import wave, math, array, pathlib, random
SR=44100; D=20; y=array.array('f',[0])*(SR*D)
def synth(start,freq,dur,amp,decay=5,kind='pluck'):
    n0=int(start*SR); n=min(int(dur*SR),len(y)-n0)
    for i in range(n):
        t=i/SR; a=min(1,t/.008)*math.exp(-decay*t)*min(1,(dur-t)/.05)
        if kind=='kick': s=math.sin(2*math.pi*(48*t+3*(1-math.exp(-40*t))))
        else: s=math.sin(2*math.pi*freq*t)+.22*math.sin(2*math.pi*freq*2*t)*math.exp(-t*8)
        y[n0+i]+=amp*a*s
chords=[[130.81,164.81,196,261.63],[110,130.81,164.81,220],[87.31,130.81,174.61,261.63],[98,146.83,196,246.94]]
for i in range(40):
    t=i*.5;c=chords[(i//4)%4]
    synth(t,52,.23,.19,14,'kick')
    synth(t,c[0],.47,.09,4)
    synth(t+.25,c[(i+1)%4]*2,.38,.12,6)
    if i%4==0:
        for f in c: synth(t,f,1.95,.046,1.6)
for t in [0,4,8,14,16,17]:
    synth(t,880,.3,.07,11);synth(t+.08,1318.51,.3,.038,8)
rng=random.Random(42)
for start in [3.65,7.65,13.65,16.0]:
    for i in range(int(.35*SR)):
        t=i/SR; y[int(start*SR)+i]+=.045*rng.uniform(-1,1)*math.sin(math.pi*t/.35)**2
peak=max(abs(v) for v in y)
gain=min(3,.82/max(.001,peak))
pathlib.Path("public").mkdir(exist_ok=True)
with wave.open("public/trend-score.wav","wb") as w:
    w.setparams((1,2,SR,0,"NONE","not compressed"))
    w.writeframes(array.array('h',(int(v*gain*32767*min(1,(D-i/SR)/.55)) for i,v in enumerate(y))).tobytes())
