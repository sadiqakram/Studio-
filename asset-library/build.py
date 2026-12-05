import json, pathlib, hashlib, urllib.request, zipfile, io, subprocess, shutil, os, sys
root=pathlib.Path("asset-library")
out=pathlib.Path("asset-out")
out.mkdir(exist_ok=True)
config=json.loads((root/"sources.json").read_text())
items=[]
def entry(p,source,license,author,tags):
    items.append(dict(path=p.relative_to(out).as_posix(),source=source,license=license,author=author,tags=tags,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),bytes=p.stat().st_size))
def get(url):
    req=urllib.request.Request(url,headers={"User-Agent":"WaraqaOffice-AssetLibrary/1.0"})
    with urllib.request.urlopen(req,timeout=90) as f:return f.read()
fail=[]
for pack in config["packs"]:
    try:
        data=get(pack["url"])
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            count=0
            for info in z.infolist():
                name=pathlib.PurePosixPath(info.filename)
                if info.is_dir() or "__MACOSX" in name.parts or name.name.startswith("."):continue
                if name.suffix.lower() not in {".ogg",".wav",".mp3",".flac"}:continue
                p=out/"audio"/pack["type"]/pack["id"]/name.name
                p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(z.read(info))
                entry(p,pack["source"],pack["license"],pack["author"],pack["id"]+" "+name.stem.replace("_"," "))
                count+=1
            if not count:raise ValueError("No audio files")
        print("Imported",pack["id"],count,flush=True)
    except Exception as e:
        fail.append({"pack":pack["id"],"error":str(e)})
        print("FAILED",pack["id"],str(e),flush=True)
icons=pathlib.Path("lucide-upstream/icons")
if icons.exists():
    dest=out/"visuals"/"lucide";dest.mkdir(parents=True,exist_ok=True)
    shutil.copy2("lucide-upstream/LICENSE",dest/"LICENSE")
    for p in sorted(icons.glob("*.svg")):
        target=dest/p.name;shutil.copy2(p,target)
        entry(target,"https://github.com/lucide-icons/lucide","ISC/MIT (see LICENSE)","Lucide contributors",p.stem.replace("-"," ")+" icon vector")
    print("Imported Lucide",len(list(dest.glob("*.svg"))),flush=True)
else:fail.append({"pack":"lucide","error":"missing clone"})
music=out/"audio"/"music"/"original"
music.mkdir(parents=True,exist_ok=True)
for name,script in [("soft-academic","score.py"),("editorial-pulse","trend_score.py")]:
    subprocess.run([sys.executable,script],cwd="promo",check=True)
    f=pathlib.Path("promo/public")/("waraqa-score.wav" if script=="score.py" else "trend-score.wav")
    target=music/(name+".wav");shutil.copy2(f,target)
    entry(target,"WaraqaOffice Studio / "+script,"Original synthesized studio audio","WaraqaOffice project","background music instrumental "+name)
for x in items:
    p=out/x["path"]
    if p.suffix.lower() in {".ogg",".wav",".mp3",".flac"}:
        subprocess.run(["ffmpeg","-v","error","-i",str(p),"-f","null","-"],check=True,stdout=subprocess.DEVNULL)
(out/"catalog.json").write_text(json.dumps(items,indent=2,ensure_ascii=False))
(out/"report.json").write_text(json.dumps({"total":len(items),"counts":{k:sum(x["path"].startswith(k) for x in items) for k in ["visuals/","audio/sfx/","audio/voices/","audio/music/"]},"failures":fail},indent=2))
shutil.copy2(root/"sources.json",out/"sources.json")
shutil.copy2(root/"README.md",out/"README.md")
print((out/"report.json").read_text())
if fail:sys.exit(1)
