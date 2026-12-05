# WaraqaOffice Asset Library | مكتبة أصول مكتب ورقة
A production asset library, not a mirror of subscription services. Studio is public. Never commit customer documents, tokens, paid raw assets or restricted stock files. 
## Sections
- visuals: SVG icons, illustrations, diagrams, textures and 3D models
- animation: Lottie, ShotCraft, Lemo and PixelFX
- audio/sfx: paper, whoosh, riser, impact, UI, transitions, ambience and foley
- audio/voices: short licensed voice cues; these are not Arabic narration or voice cloning
- audio/music: background music and jingles; generated instrumental tracks and sourced tracks remain distinct
- catalog: searchable per-file provenance, licenses and SHA256.
## Get the actual starter pack
Open [Asset Library workflow](https://github.com/sadiqakram/Studio-/actions/workflows/assets.yml), select a successful run, download the **waraqa-asset-library** artifact. The workflow downloads selected CC0 Kenney packs, clones Lucide icons (retains license), creates original background music, builds per-file manifest and checks all audio with FFmpeg. Asset binaries are generated as a downloadable artifact rather than bloating the repository. Run workflow to rebuild. 
## Use
Extract artifact into a project, select by catalog search: `python asset-library/search.py /path/to/catalog.json paper`. For Remotion copy only selected assets into project's public directory, use staticFile with Audio/Img; convert Lottie with a licensed player, import SVG to Blender or vector editor; keep original attribution notices. Select source assets before drafting a shot; do not use geometric placeholders when a suitable licensed asset exists. No private/raw stock uploads. For commercial music, check Content ID and intended platform. 
## Sources
See sources.json for provider URLs and license guidance. Storyset, LottieFiles, SVG Repo, Poly Haven, Envato, Freesound, Mixkit, Pixabay, Zapsplat, OpenGameArt, YouTube Audio Library and unDraw are discovery references, not authenticated integrations or bulk downloads. Heavenly is an ethereal/angelic sound category until the exact provider is confirmed. No purchase or account connection made.
## Brand
Cream #F6EFE3, sage #A9BBA2, olive #657D63, forest #304D40, muted peach #E6AD88; Noto Sans Arabic / Inter. Use the palette without forcing an illustration style. Recolor only when the asset's license permits.
