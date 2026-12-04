from pathlib import Path
import numpy as np
import soundfile as sf
import librosa, json
sr=22050
t=np.arange(sr*12)/sr
y=np.zeros_like(t)
for i, note in enumerate([261.63,329.63,392.,440.,392.,329.63,293.66,261.63]*3):
    x=t-i*.5
    env=np.where(x>=0,np.minimum(np.maximum(x,0)*50,1)*np.exp(-np.maximum(x,0)*7),0)
    y+=.14*env*(np.sin(2*np.pi*note*x)+.18*np.sin(4*np.pi*note*x))
clicks=librosa.clicks(times=np.arange(.5,12,.5),sr=sr,length=len(y),click_duration=.04,click_freq=1000)
y+=.24*clicks
Path("public").mkdir(exist_ok=True)
Path("out").mkdir(exist_ok=True)
sf.write("public/score.wav",y[:sr*4],sr)
tempo, beats=librosa.beat.beat_track(y=y,sr=sr,start_bpm=120,trim=False)
json.dump({"tempo":float(np.asarray(tempo).flat[0]),"beat_seconds":librosa.frames_to_time(beats,sr=sr).tolist()},open("out/beats.json","w"))
assert len(beats)>0, "No beats detected"
