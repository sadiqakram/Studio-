from pathlib import Path
import subprocess as sp, json
import numpy as np
import librosa
ROOT=Path(__file__).resolve().parent;A=ROOT/'assets';O=ROOT/'out';O.mkdir(exist_ok=True)
def decode(name,start=0,duration=None):
 args=['ffmpeg','-v','error','-ss',str(start),'-i',str(A/name)]
 if duration:args+=['-t',str(duration)]
 args+=['-f','f32le','-ar','22050','-ac','1','-']
 return np.frombuffer(sp.check_output(args),dtype='<f4').copy()
def rms_db(y):return float(20*np.log10(max(1e-9,np.sqrt(np.mean(y*y)))))
music=decode('life-is.mp3',8,23)
onset_env=librosa.onset.onset_strength(y=music,sr=22050)
onsets=librosa.onset.onset_detect(onset_envelope=onset_env,sr=22050,units='time')
tempo,beats=librosa.beat.beat_track(onset_envelope=onset_env,sr=22050,units='time')
sources={}
for name,target,duration in [('life-is.mp3',-24,23),('paper.mp3',-31,1.5),('writing.mp3',-36,3),('book.mp3',-32,1.2)]:
 y=decode(name,8 if name=='life-is.mp3' else 0,duration)
 level=rms_db(y);gain=float(np.clip(target-level,-18,12))
 sources[name]={'rms_dbfs':level,'peak_dbfs':float(20*np.log10(max(1e-9,np.max(np.abs(y))))),'gain_db':gain,'gain':float(10**(gain/20))}
report={'music_excerpt_start':8,'duration':23,'estimated_tempo_bpm':float(np.asarray(tempo).ravel()[0]),'onsets_seconds':onsets.tolist(),'beat_estimates_seconds':beats.tolist(),'music_rms_half_seconds':[rms_db(music[int(t*22050):int(min(t+.5,23)*22050)]) for t in np.arange(0,23,.5)],'sources':sources,'limitations':'Machine onset and level analysis, not human listening; sparse music need not follow every estimated beat.'}
(O/'audio-analysis.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
