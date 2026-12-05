"""Scene-specific music and Foley mix. Uses licensed recordings in assets/; see credits."""
from pathlib import Path
import subprocess as sp,json,hashlib
R=Path(__file__).parent
A=R/'assets'; out=R/'master.m4a'
# short tactile accents on the three conceptual transitions and logo arrival
cmd=['ffmpeg','-y','-v','error','-ss','36','-i',str(A/'life-is.mp3'),'-i',str(A/'paper.mp3'),'-i',str(A/'book.mp3'),'-i',str(A/'writing.mp3'),'-filter_complex',"[0:a]atrim=duration=16,asetpts=PTS-STARTPTS,volume=-8dB,afade=t=in:d=0.25,afade=t=out:st=14.4:d=1.6[a];[1:a]atrim=duration=0.65,asetpts=PTS-STARTPTS,volume=-9dB,afade=t=out:st=0.45:d=0.2,adelay=2480:all=1[b];[1:a]atrim=start=0.3:duration=0.65,asetpts=PTS-STARTPTS,volume=-9dB,afade=t=out:st=0.45:d=0.2,adelay=6170:all=1[c];[3:a]atrim=duration=0.7,asetpts=PTS-STARTPTS,volume=-15dB,afade=t=out:st=0.5:d=0.2,adelay=10160:all=1[d];[2:a]atrim=duration=0.65,asetpts=PTS-STARTPTS,volume=-14dB,afade=t=out:st=0.45:d=0.2,adelay=13000:all=1[e];[a][b][c][d][e]amix=inputs=5:normalize=0,apad=whole_dur=16,atrim=duration=16,loudnorm=I=-16:TP=-2:LRA=8,alimiter=limit=0.85:level=false",'-ar','48000','-ac','2','-c:a','aac','-b:a','192k',str(out)]
sp.run(cmd,check=True)
sp.run(['ffmpeg','-y','-v','error','-i',str(R/'silent.mp4'),'-i',str(out),'-map','0:v:0','-map','1:a:0','-c','copy','-movflags','+faststart',str(R/'Waraqa-Time-in-Type.mp4')],check=True)
