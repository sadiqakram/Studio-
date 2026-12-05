from pathlib import Path
import shutil,json,hashlib,subprocess
ROOT=Path(__file__).resolve().parent
out=ROOT/'assets';out.mkdir(exist_ok=True)
visual=Path('inputs/visual');audio=Path('inputs/audio')
catalog=json.loads((visual/'catalog.json').read_text())
paper=next(x for x in catalog if x['id']=='Paper001')
entry=next(x for x in paper['files'] if x['path'].endswith('_Color.jpg'))
source=visual/entry['path']
assert hashlib.sha256(source.read_bytes()).hexdigest()==entry['sha256']
shutil.copy2(source,out/'paper.jpg')
audio_catalog=json.loads((audio/'catalog.json').read_text())
for item in audio_catalog:
 if item['name'] in ('paper','book','writing','music'):
  source=audio/item['path']
  assert hashlib.sha256(source.read_bytes()).hexdigest()==item['sha256']
  shutil.copy2(source,out/source.name)
for family,target in [('Amiri:style=Regular','Amiri.ttf'),('Noto Sans Arabic:style=Regular','Noto.ttf'),('Inter:style=Regular','Inter.otf')]:
 source=Path(subprocess.check_output(['fc-match','-f','%{file}',family],text=True).strip())
 assert source.exists()
 shutil.copy2(source,out/target)
(out/'provenance.json').write_text(json.dumps({'paper':paper,'audio':[x for x in audio_catalog if x['name'] in ('paper','book','writing','music')],'fonts':'Amiri, Noto Sans Arabic, Inter; installed distribution files; license notices bundled'},indent=2))
shutil.copy2(audio/'CREDITS.md',out/'AUDIO-CREDITS.md')
for package in ['fonts-hosny-amiri','fonts-noto-core','fonts-inter']:
 p=Path('/usr/share/doc')/package/'copyright'
 if p.exists():shutil.copy2(p,out/(package+'-copyright.txt'))
