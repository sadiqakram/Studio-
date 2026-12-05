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

## Academic collections / المجموعات الأكاديمية
- **Elegant / Prestige**: Phosphor Light and Duotone, hand-picked reference models/textures (vintage books, cloth and leather), original gentle chimes, low-impact transitions, ambient/classical-inspired music beds.
- **Everyday**: Phosphor Regular, Tabler Outline/Filled, Kitbitz hand-drawn office and interior SVGs, Kenney low-poly furniture if import succeeds, UI sounds and voice prompts, upbeat study/office background tracks.
- Topics: research and citations; schools and universities; literature and reading; language, translation and writing; office and stationery; visual design and data.
- The sound pack includes original synthesized paper-turn, pen-tap, keyboard, whoosh, impact, heavenly chime, riser and room-tone effects; not recordings of physical objects. Four 30-second instrumental music beds plus previous original scores. For genuine library ambience or voices use licensed recordings selected per project.
- Kenney audio: CC0 files imported via the Open Game SFX Index mirror because the direct ZIP URLs returned non-ZIP pages. Original pack provenance retained. Mirror attribution file included.
- "Prestige" is a curated art-direction label, not a premium paid license or guarantee of subjective quality. Inspect assets in the context of the composition.
- Specific Storyset and Poly Haven assets are listed in sources.json for project-specific selection; not bulk-mirrored. Paid stock, Lottie, and real recorded music require asset-level rights checks.

## Phase 1 — photorealistic and literary expansion
[Visual Expansion workflow](https://github.com/sadiqakram/Studio-/actions/workflows/visual-expansion.yml) builds a separate `waraqa-visual-expansion` artifact: four photorealistic Poly Haven model sets (books, binder notebook, stationery), three ambientCG PBR material packs, and six Met Open Access manuscript works. Models use glTF, external geometry and textures checked against actual glTF references; museum files are checked against the item's public-domain flag. See report.json for actual successful imports, failures and catalog.json for per-asset provenance and hashes. Powered by Poly Haven. Original artist metadata remains with historical art; do not misidentify the artwork or its period. The artifact is not a permanent binary mirror. The original 6,250-file starter bundle is unaffected.

### Project-specific sources (not imported)
- [Pexels](https://www.pexels.com/license/) — actual study, library, office and university footage; project use under its license, no raw stock redistribution.
- [Unsplash](https://unsplash.com/license) — photography for editorial compositions; comply with the license and no competing library.
- [3Dicons](https://3dicons.co/) — CC0 visual assets; select relevant editable models, not only rendered icons.
- [Sketchfab](https://sketchfab.com/) — individually licensed models, check rights for commercial use and attribution.
- [Smithsonian Open Access](https://www.si.edu/openaccess) — CC0-marked historical objects; check each record.
- [Rive](https://rive.app/) — animation/rig runtime and community projects; each community asset's permissions must be checked.
