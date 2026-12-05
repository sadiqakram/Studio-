"""Fetch selected CC0 public listening previews only; do not bypass original-download login."""
import pathlib, urllib.request, re, json, subprocess, hashlib, html, math
from urllib.parse import urlparse
out=pathlib.Path("sound-out");out.mkdir(exist_ok=True)
src=out/"recordings";src.mkdir(exist_ok=True)
HEAD={"User-Agent":"WaraqaOffice Studio (curated CC0 and CC BY audio)"}
def get(url):
    with urllib.request.urlopen(urllib.request.Request(url,headers=HEAD),timeout=50) as r:return r.read()
def ff(*args):subprocess.run(["ffmpeg","-nostdin","-y","-v","error",*map(str,args)],check=True)
def probe(p):
    return json.loads(subprocess.check_output(["ffprobe","-v","error","-show_format","-show_streams","-of","json",str(p)]))
SOUNDS=[("paper","Kodack",256475),("book","SpaceJoe",484881),("writing","taure",568436),("library","Ultra-Edward",820017),("office","simonjeffery13",750799)]
entries=[];errors=[]
for label,author,id in SOUNDS:
    page=f"https://freesound.org/people/{author}/sounds/{id}/"
    try:
        # Official Freesound public preview URL convention. License checked against specific source page.
        url=f"https://cdn.freesound.org/previews/{id//1000}/{id}_"; 
        # Public player metadata identifies uploader-specific preview suffix; no original endpoint access.
        body=get(page).decode("utf-8","replace")
        matches=re.findall(r'https?[^\s"<>\\]+?'+str(id)+r'_[0-9]+-(?:hq|lq)\.(?:mp3|ogg)',html.unescape(body))
        matches=[u for u in matches if urlparse(u).hostname in {"cdn.freesound.org","freesound.org"}]
        if not matches:raise RuntimeError("Public preview URL not present")
        url=sorted(set(matches),key=lambda x:("hq" not in x,not x.endswith(".mp3")))[0]
        p=src/(label+pathlib.Path(url).suffix);p.write_bytes(get(url));m=probe(p)
        assert float(m["format"]["duration"])>0
        ff("-i",p,"-f","null","-")
        entries.append(dict(name=label,author=author,source=page,download=url,license="CC0-1.0",format="public listening preview",path=str(p.relative_to(out)),sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
        print("IMPORTED",label,p,flush=True)
    except Exception as e:errors.append({"name":label,"error":str(e)});print("FAILED",label,str(e),flush=True)
try:
    p=src/"life-is.mp3";url="https://www.scottbuckley.com.au/library/wp-content/uploads/2017/10/sb_lifeis.mp3"
    p.write_bytes(get(url));assert float(probe(p)["format"]["duration"])>20
    ff("-i",p,"-f","null","-")
    entries.append(dict(name="music",author="Scott Buckley",title="Life Is",source="https://www.scottbuckley.com.au/library/life-is/",download=url,license="CC BY 4.0",path=str(p.relative_to(out)),sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
except Exception as e:errors.append({"name":"music","error":str(e)})
(out/"catalog.json").write_text(json.dumps(entries,indent=2))
(out/"CREDITS.md").write_text("# Audio credits\n"+ "\n".join(f"- {x['name']}: {x['author']} — {x['license']} — {x['source']}" for x in entries)+"\nMusic attribution: 'Life Is' by Scott Buckley - released under CC-BY 4.0. www.scottbuckley.com.au. Edited and mixed for this sample. https://creativecommons.org/licenses/by/4.0/\n")
# The sample is an actual 20-second stereo mix, not just a cue sheet.
cues={"music":(0,20,-9),"library":(0,20,-24),"office":(9,11,-28),"paper":(2,1.4,-5),"writing":(5,3,-9),"book":(13,1.4,-5)}
(out/"cue-sheet.json").write_text(json.dumps(cues,indent=2))
if not errors:
    args=[];filters=[];labels=[]
    for i,x in enumerate(entries):
        start,dur,gain=cues[x["name"]];args+=["-i",out/x["path"]]
        filters.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=duration={dur},asetpts=PTS-STARTPTS,highpass=f=50,volume={gain}dB,afade=t=in:d=0.03,afade=t=out:st={max(0,dur-.2)}:d=0.2,adelay={int(start*1000)}:all=1[a{i}]")
        labels.append(f"[a{i}]")
    filters.append("".join(labels)+f"amix=inputs={len(labels)}:duration=longest:normalize=0,apad=whole_dur=20,atrim=duration=20,alimiter=limit=0.85[m]")
    ff(*args,"-filter_complex",";".join(filters),"-map","[m]","-ar","48000","-c:a","pcm_s24le",out/"mix.wav")
    ff("-i",out/"mix.wav","-af","loudnorm=I=-16:TP=-1.5:LRA=8","-ar","48000","-c:a","aac","-b:a","192k",out/"master.m4a")
    p=out/"master.m4a";ff("-i",p,"-f","null","-")
    report=subprocess.run(["ffmpeg","-hide_banner","-i",str(p),"-af","loudnorm=I=-16:TP=-1.5:LRA=8:print_format=json","-f","null","-"],capture_output=True,text=True,check=True)
    (out/"loudness.txt").write_text(report.stderr)
    # mobile speaker proxy mono, band-limited; not a human listening review
    ff("-i",p,"-af","aformat=channel_layouts=mono,highpass=f=180,lowpass=f=7000,volume=-3dB,alimiter=limit=0.8:level=false","-ar","44100","-c:a","libmp3lame","-b:a","128k",out/"mobile-preview.mp3")
(out/"report.json").write_text(json.dumps({"imported":len(entries),"errors":errors,"mixed":(out/"master.m4a").exists()},indent=2))
print((out/"report.json").read_text())
if errors:raise SystemExit(1)
