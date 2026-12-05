"""Curated academic and office assets. Preserve original licenses and paths."""
import pathlib, subprocess, shutil, zipfile, io, re, json, urllib.request
TOPICS={
 "research":r"research|magnif|search|microscop|flask|test-tube|file-text|clipboard|notebook|chart|graph|database|article|citation|report|document|checklist|file-search|analysis",
 "school-university":r"school|student|graduat|chalkboard|blackboard|teacher|backpack|ruler|calculator|pencil|lecture|building|certificate|diploma|classroom|books",
 "literature-reading":r"book|library|bookmark|quill|feather|scroll|poem|quote|pen-nib|fountain-pen|typewriter|ink|spectacles|reading",
 "language-translation":r"translate|language|text-aa|text-a|letter|alphabet|dictionary|speech|chat|message|globe|quotes|microphone|headphones|spell|writing|text-align",
 "office-stationery":r"desk|office|briefcase|folder|file|paper|stapler|printer|laptop|computer|monitor|keyboard|mouse|calendar|clock|scissor|pen|pencil|lamp|chair|envelope|paperclip|clipboard|shelf|cabinet",
 "design-data":r"presentation|projector|slideshow|chart|table|spreadsheet|layout|palette|paint|image|grid|dashboard|video|design|infographic"
}
def category(name):
    s=name.casefold().replace("_"," ").replace(" ","-")
    return [k for k,v in TOPICS.items() if re.search(v,s)]
def import_academic(out, entry, get):
    warnings=[]
    def clone(url,dest,paths=None):
        dest=pathlib.Path(dest)
        if not dest.exists():
            cmd=["git","clone","--depth","1"]
            if paths:cmd+=["--filter=blob:none","--sparse"]
            subprocess.run(cmd+[url,str(dest)],check=True)
            if paths:subprocess.run(["git","-C",str(dest),"sparse-checkout","set",*paths],check=True)
        return dest
    def copy(p,d,source,license,author,tags):
        d.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(p,d)
        entry(d,source,license,author,tags)
    def icons(repo,folder,source,author,variants):
        p=clone(repo,folder)
        for sub,level,variant in variants:
            dest=out/"collections"/level/"icons"/folder/variant
            dest.mkdir(parents=True,exist_ok=True)
            shutil.copy2(p/"LICENSE",dest/"LICENSE")
            n=0
            for f in sorted((p/sub).glob("*.svg")):
                cats=category(f.stem)
                if not cats:continue
                copy(f,dest/f.name,source,"MIT",author," ".join(cats+[level,variant,f.stem]))
                n+=1
            if not n:raise RuntimeError("No topic icons: "+sub)
            print("Curated",level,folder,variant,n,flush=True)
    icons("https://github.com/phosphor-icons/core.git","phosphor-upstream","https://github.com/phosphor-icons/core","Phosphor Icons",[("assets/light","elegant-prestige","light"),("assets/duotone","elegant-prestige","duotone"),("assets/regular","everyday","regular")])
    icons("https://github.com/tabler/tabler-icons.git","tabler-upstream","https://github.com/tabler/tabler-icons","Paweł Kuna",[("icons/outline","everyday","outline"),("icons/filled","everyday","filled")])
    kit=clone("https://github.com/CaptExcellent/kits-library-assets.git","kitbitz-upstream",["kits/interior-kit","kits/city-kit"])
    dest=out/"collections"/"everyday"/"illustrations"/"kitbitz"
    dest.mkdir(parents=True,exist_ok=True)
    shutil.copy2(kit/"LICENSE.md",dest/"LICENSE.md")
    count=0
    for f in sorted((kit/"kits").rglob("*.svg")):
        cats=category(f.stem)
        if not cats:continue
        copy(f,dest/f.relative_to(kit/"kits"),"https://github.com/CaptExcellent/kits-library-assets","CC0-1.0","Kitbitz"," ".join(cats+["everyday","hand-drawn",f.stem]))
        count+=1
    if not count:raise RuntimeError("No curated Kitbitz illustrations")
    print("Curated everyday illustrations",count,flush=True)
    # CC0 furniture pack from the original artist's OpenGameArt upload. Preserve material paths.
    try:
        source="https://opengameart.org/content/furniture-kit"
        raw=get("https://opengameart.org/sites/default/files/kenney_furniturePack.zip")
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            count=0
            for item in z.infolist():
                rel=pathlib.PurePosixPath(item.filename)
                if item.is_dir() or rel.is_absolute() or ".." in rel.parts or "__MACOSX" in rel.parts:continue
                if rel.suffix.lower() not in {".obj",".mtl",".png",".jpg",".txt",".fbx",".dae",".glb",".gltf",".bin"}:continue
                dest=out/"collections"/"everyday"/"3d"/"kenney-furniture"/rel
                dest.parent.mkdir(parents=True,exist_ok=True)
                dest.write_bytes(z.read(item));entry(dest,source,"CC0-1.0","Kenney","office-stationery school-university low-poly furniture "+rel.stem)
                count+=1
            if not count:raise RuntimeError("No furniture assets")
            print("Imported furniture pack files",count,flush=True)
    except Exception as e:
        warnings.append({"source":"Kenney furniture / OpenGameArt","error":str(e)})
    return warnings
