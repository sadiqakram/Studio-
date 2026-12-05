from pathlib import Path
import json,subprocess as sp,re
from PIL import Image,ImageDraw
P=Path(__file__).resolve().parent;O=P/'out';movie=O/'Waraqa-The-Shape-of-an-Idea.mp4'
def run(args):return sp.run(args,check=True,stdout=sp.PIPE,stderr=sp.PIPE,text=True)
m=json.loads(run(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(movie)]).stdout)
v=next(s for s in m['streams'] if s['codec_type']=='video');a=next(s for s in m['streams'] if s['codec_type']=='audio')
assert v['codec_name']=='h264' and (v['width'],v['height'])==(1080,1920) and v['r_frame_rate']=='30/1'
assert int(v['nb_frames'])==690 and abs(float(m['format']['duration'])-23)<.08
assert a['codec_name']=='aac' and int(a['sample_rate'])==48000
run(['ffmpeg','-v','error','-i',str(movie),'-f','null','-'])
measurement=json.loads(re.findall(r'\{[\s\S]*?\}',(O/'audio-measurements.txt').read_text())[-1])
assert -17<=float(measurement['input_i'])<=-15,measurement
assert float(measurement['input_tp'])<=-1.5,measurement
q=O/'decoded-phone';q.mkdir(exist_ok=True)
times=[0,.6,1.4,2.6,3.6,4.1,4.8,5.6,6.4,7.2,8.0,8.8,10.5,12.2,13.5,14.2,14.8,15.4,16.2,16.8,17.4,18.4,21.8,22.9]
for t in times:
 run(['ffmpeg','-y','-v','error','-ss',str(t),'-i',str(movie),'-frames:v','1','-vf','scale=360:640',str(q/(str(t)+'.png'))])
# A compact motion contact sheet is supporting evidence; full phone frames remain separate.
for j in range(0,len(times),6):
 sheet=Image.new('RGB',(1080,1280),'#F6EFE3')
 for i,t in enumerate(times[j:j+6]):
  im=Image.open(q/(str(t)+'.png'));sheet.paste(im,(i%3*360,i//3*640))
 sheet.save(O/('motion-contact-'+str(j//6)+'.jpg'),quality=94)
(O/'qa.json').write_text(json.dumps({'dimensions':[1080,1920],'fps':30,'frames':690,'duration':float(m['format']['duration']),'full_decode':True,'loudness':measurement,'decoded_phone_samples':times,'artistic_status':'Internal review required; not owner approval','human_listening':False},indent=2))
print((O/'qa.json').read_text())
