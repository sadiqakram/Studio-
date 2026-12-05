from pathlib import Path
import subprocess as sp,json,re
ROOT=Path(__file__).resolve().parent;A=ROOT/'assets';O=ROOT/'out'
def run(args):
 result=sp.run(args,stdout=sp.PIPE,stderr=sp.PIPE,text=True)
 if result.returncode:
  print(result.stderr)
  result.check_returncode()
 return result
# Continuous licensed music, then restrained physical cues; all source files recovered from prior CI.
args=['ffmpeg','-y','-v','warning','-ss','8','-i',str(A/'life-is.mp3'),'-i',str(A/'paper.mp3'),'-i',str(A/'writing.mp3'),'-i',str(A/'book.mp3')]
analysis=json.loads((O/'audio-analysis.json').read_text())
gain=lambda name: str(analysis['sources'][name]['gain'])
filters=[
 f"[0:a]atrim=duration=23,asetpts=PTS-STARTPTS,volume={gain('life-is.mp3')},afade=t=in:d=1.8,afade=t=out:st=20:d=3[bed]",
 '[1:a]asplit=2[p1][p2]',
 f"[p1]atrim=duration=1.2,asetpts=PTS-STARTPTS,highpass=f=160,lowpass=f=7000,volume={gain('paper.mp3')},afade=t=in:d=0.1,afade=t=out:st=0.7:d=0.5,adelay=550|550[a]",
 f"[p2]atrim=duration=1.5,asetpts=PTS-STARTPTS,highpass=f=160,lowpass=f=7000,volume={gain('paper.mp3')},afade=t=in:d=0.12,afade=t=out:st=1:d=0.5,adelay=14400|14400[b]",
 f"[2:a]atrim=duration=3,asetpts=PTS-STARTPTS,highpass=f=200,lowpass=f=5500,volume={gain('writing.mp3')},afade=t=in:d=0.3,afade=t=out:st=2.4:d=0.6,adelay=4800|4800[c]",
 f"[3:a]atrim=duration=1.2,asetpts=PTS-STARTPTS,highpass=f=120,lowpass=f=6000,volume={gain('book.mp3')},afade=t=in:d=0.08,afade=t=out:st=0.7:d=0.5,adelay=16300|16300[d]",
 '[bed][a][b][c][d]amix=inputs=5:duration=first:normalize=0,aresample=48000[mix]']
run(args+['-filter_complex',';'.join(filters),'-map','[mix]','-ac','2',str(O/'mix.wav')])
measure=run(['ffmpeg','-hide_banner','-i',str(O/'mix.wav'),'-af','loudnorm=I=-16:TP=-2:LRA=7:print_format=json','-f','null','-'])
m=json.loads(re.findall(r'\{[\s\S]*?\}',measure.stderr)[-1])
normal=f"loudnorm=I=-16:TP=-2:LRA=7:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true"
run(['ffmpeg','-y','-v','error','-i',str(O/'silent.mp4'),'-i',str(O/'mix.wav'),'-af',normal,'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','256k','-ar','48000','-movflags','+faststart','-shortest',str(O/'Waraqa-The-Shape-of-an-Idea.mp4')])
final=run(['ffmpeg','-hide_banner','-i',str(O/'Waraqa-The-Shape-of-an-Idea.mp4'),'-af','loudnorm=I=-16:TP=-2:LRA=7:print_format=json','-f','null','-'])
(O/'audio-measurements.txt').write_text(final.stderr)
(O/'cue-sheet.json').write_text(json.dumps({'music':{'title':'Life Is','author':'Scott Buckley','license':'CC BY 4.0','source_in':8,'duration':23},'cues':[{'at':.55,'source':'paper.mp3'},{'at':4.8,'source':'writing.mp3'},{'at':14.4,'source':'paper.mp3'},{'at':16.3,'source':'book.mp3'}],'human_listening':'not performed by automated render'},indent=2))
