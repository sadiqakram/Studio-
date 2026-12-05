"""Download a small, curated, commercially reusable visual library. No stock-site mirroring."""
import concurrent.futures as cf, hashlib, json, pathlib, urllib.request, urllib.parse, zipfile, io, time
from PIL import Image
ROOT=pathlib.Path("visual-out")
ROOT.mkdir(exist_ok=True)
HEADERS={"User-Agent":"WaraqaOffice-Studio/1.0 (curated visual assets; github.com/sadiqakram/Studio-)"}
MODELS={"book_encyclopedia_set_01":"prestige","decorative_book_set_01":"prestige","binder_notebook":"prestige","stationery_supplies":"everyday"}
MATERIALS={"Paper001":"paper","Wood001":"wood","Wood094":"wood-smooth"}
MET=[455040,479383,345657,453213,467527,453167]
def get(url):
    for i in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url,headers=HEADERS),timeout=45) as r:
                data=r.read()
                if not data:raise ValueError("empty download")
                return data
        except Exception:
            if i==2:raise
            time.sleep(2**i)
def js(url):return json.loads(get(url))
def save(p,data,md5=None):
    if md5 and hashlib.md5(data).hexdigest()!=md5:raise ValueError("MD5 mismatch "+str(p))
    p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
def safe(root,name):
    p=pathlib.PurePosixPath(name)
    if p.is_absolute() or ".." in p.parts or not p.parts:raise ValueError("unsafe path "+name)
    return root.joinpath(*p.parts)
def records(folder):
    return [{"path":p.relative_to(ROOT).as_posix(),"bytes":p.stat().st_size,"sha256":hashlib.sha256(p.read_bytes()).hexdigest()} for p in sorted(folder.rglob("*")) if p.is_file()]
def model(id,level):
    data=js("https://api.polyhaven.com/files/"+id)
    # API returns gltf > resolution > gltf > file descriptor; included texture/mesh files are siblings under include.
    format="gltf" if "gltf" in data else "blend" if "blend" in data else None
    if not format:raise ValueError("No glTF or Blender format: "+str(list(data)))
    resolutions=data[format]
    key=next((k for k in ["2k","1k","4k"] if k in resolutions),None)
    if not key:raise ValueError("no supported glTF resolution")
    node=resolutions[key]
    main=node.get(format) or next((v for v in node.values() if isinstance(v,dict) and v.get("url","").endswith("."+format)),None)
    if not main:raise ValueError("missing glTF descriptor")
    folder=ROOT/"models"/level/id
    filename=pathlib.PurePosixPath(urllib.parse.urlparse(main["url"]).path).name
    p=folder/filename
    save(p,get(main["url"]),main.get("md5"))
    gltf=json.loads(p.read_text()) if format=="gltf" else {}
    includes=main.get("include") or {}
    # Some API versions place include next to the file descriptor.
    if not includes:includes=node.get("include") or {}
    for relative,desc in includes.items():
        if not isinstance(desc,dict) or not desc.get("url"):continue
        save(safe(folder,relative),get(desc["url"]),desc.get("md5"))
    # Ensure all non-embedded resources in the actual glTF are present.
    for desc in gltf.get("buffers",[])+gltf.get("images",[]):
        uri=desc.get("uri")
        if uri and not uri.startswith("data:"):
            file=safe(folder,urllib.parse.unquote(uri))
            if not file.exists():
                raise ValueError("missing glTF dependency "+uri)
            if file.suffix.lower() in {".png",".jpg",".jpeg",".webp"}:
                with Image.open(file) as im:im.verify()
    return {"id":id,"kind":"3d-model","collection":level,"source":"https://polyhaven.com/a/"+id,"license":"CC0-1.0","resolution":key,"format":format,"entrypoint":p.relative_to(ROOT).as_posix(),"files":records(folder)}
def material(id,tag):
    folder=ROOT/"materials"/id
    raw=get("https://ambientcg.com/get?file="+id+"_1K-JPG.zip")
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        for info in z.infolist():
            if info.is_dir():continue
            if pathlib.PurePosixPath(info.filename).suffix.lower() not in {".jpg",".jpeg",".png",".txt",".pdf"}:continue
            p=safe(folder,info.filename);save(p,z.read(info))
            if p.suffix.lower() in {".jpg",".jpeg",".png"}:
                with Image.open(p) as im:im.verify()
    files=records(folder)
    if not any("color" in f["path"].lower() for f in files):raise ValueError("missing color map")
    return {"id":id,"kind":"PBR-material","topic":tag,"source":"https://ambientcg.com/view?id="+id,"license":"CC0-1.0","files":files}
def met(id):
    m=js("https://collectionapi.metmuseum.org/public/collection/v1/objects/"+str(id))
    if not m.get("isPublicDomain") or not m.get("primaryImage"):raise ValueError("not confirmed public domain with image")
    folder=ROOT/"literary-archive"/str(id)
    p=folder/"artwork.jpg"
    save(p,get(m["primaryImage"]))
    with Image.open(p) as im:im.verify()
    save(folder/"metadata.json",json.dumps({k:m.get(k) for k in ["objectID","title","artistDisplayName","objectDate","culture","medium","creditLine","objectURL","isPublicDomain","primaryImage"]},ensure_ascii=False,indent=2).encode())
    return {"id":str(id),"kind":"archival-art","title":m["title"],"source":m.get("objectURL"),"license":"Public domain (Met Open Access)","files":records(folder)}
tasks=[(model,(k,v)) for k,v in MODELS.items()]+[(material,(k,v)) for k,v in MATERIALS.items()]+[(met,(k,)) for k in MET]
items=[];fail=[]
with cf.ThreadPoolExecutor(max_workers=3) as pool:
    futures={pool.submit(fn,*args):(fn.__name__,args) for fn,args in tasks}
    for f in cf.as_completed(futures):
        name,args=futures[f]
        try:
            item=f.result();items.append(item);print("IMPORTED",item["id"],item["kind"],len(item["files"]),flush=True)
        except Exception as e:
            fail.append({"type":name,"id":str(args[0]),"error":str(e)});print("FAILED",name,args[0],str(e),flush=True)
items.sort(key=lambda x:(x["kind"],x["id"]))
report={"successful_assets":len(items),"counts":{k:sum(x["kind"]==k for x in items) for k in ["3d-model","PBR-material","archival-art"]},"failures":fail}
(ROOT/"catalog.json").write_text(json.dumps(items,ensure_ascii=False,indent=2))
(ROOT/"report.json").write_text(json.dumps(report,indent=2))
(ROOT/"CREDITS.md").write_text("# Sources\nPowered by Poly Haven (https://polyhaven.com/). Poly Haven and ambientCG assets are CC0. Metropolitan Museum of Art: Open Access public domain artwork; individual object metadata included.\n")
print(json.dumps(report,indent=2))
if not items:raise SystemExit("No assets imported")
