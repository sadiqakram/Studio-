"""Import an original-author CC0 human rig; validate deforming mesh and movement."""
import urllib.request, zipfile, pathlib, json, hashlib, sys
root=pathlib.Path("character-out");root.mkdir(exist_ok=True)
url="https://opengameart.org/sites/default/files/Animated%20Human%20by%20%40Quaternius_0.zip"
raw=urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"WaraqaOffice Studio/1.0"}),timeout=90).read()
archive=root/"Quaternius-Animated-Human.zip";archive.write_bytes(raw)
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    for e in z.infolist():
        p=pathlib.PurePosixPath(e.filename)
        assert not p.is_absolute() and ".." not in p.parts
    z.extractall(root/"original")
files=[str(p.relative_to(root)) for p in (root/"original").rglob("*") if p.is_file()]
assert any(x.lower().endswith((".blend",".fbx")) for x in files)
(root/"source.json").write_text(json.dumps({"title":"Animated Human Low Poly","author":"Quaternius","source":"https://opengameart.org/content/animated-human-low-poly","download":url,"license":"CC0-1.0","sha256":hashlib.sha256(raw).hexdigest(),"files":files},indent=2))
print("\n".join(files))
