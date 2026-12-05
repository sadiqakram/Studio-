# The shape of an idea / للفكرة شكل

One continuous 23-second WaraqaOffice editorial motion film. Reuses the recovered paper material and licensed recordings. See BRIEF.md for the visual story, REVIEW.md for internal refinements, and CREDITS.md for attribution.

## Editable project
Keep this directory inside productions/shape-of-an-idea and retain ../../studio-runtime/runtime.mjs. The bundled assets folder includes the selected paper texture, exact font files and recordings with provenance/notices.

Node 22, FFmpeg and Python 3 are required. Run npm ci, npx playwright install chromium, then npm run render. settings.json selects keyframes or film. The film uses a shared integer frame clock; no realtime capture or external CDN. To mix audio, create a Python environment with librosa 0.10.2.post1, numpy 1.26.4, soundfile 0.12.1, then run analyze_audio.py followed by mix.py and qa.py (Pillow required for review frames).

To recover inputs on a new machine, the GitHub workflow retrieves the two original verified artifact collections before prepare.py checks their source hashes. Existing production sources are untouched.

The paper deformation is an art-directed 3D surface, not a physical paper simulation. Fictional page copy is composed for this benchmark; it is not a client document or a Word before/after. Human listening and owner artistic approval are still required for publication.

The CI-only reuseVisualRun setting reuses the completed picture while finishing audio. Remove that setting for a new visual revision. The workflow rejects reuse when scene.mjs or index.html differs from the preserved render. Local npm run render always renders the current sources.
