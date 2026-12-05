# Studio motion runtime
Separate pinned browser-animation integration: GSAP timeline and Lottie SVG player under a common integer-frame clock. It does not replace existing Remotion, Blender, or Python pipelines. Any original or properly licensed animation JSON can be loaded with lottieTrack; existing GSAP timeline code can be wrapped in gsapTrack. All frame times are explicit, no realtime autoplay, no external CDN. Lottie frame rates are mapped from the production clock to source frames. Prefer whole Arabic words as native text layers; this runtime has no text shaping guarantees for text embedded in third-party Lottie JSON.

Install Node 22, npm ci, npx playwright install chromium, FFmpeg. Run npm test then npm run render. The proof is a transparent original vector layer for importing into Remotion via PNG sequence or VP9 alpha WebM. It is a technical fixture, not a commercial Reel or new visual identity. Dependencies pinned; CI uses the recovered lockfile and exports installed package metadata, shipped notices, and a SHA-256 notice manifest. GSAP 3.13.0 has no root LICENSE file; its unmodified README, package license reference and distribution header are retained. This is notice preservation, not a replacement license grant. Missing notices or version drift fail the build. Run `node --test package-notices.test.mjs` and `node package-notices.mjs` to check packaging. GSAP license terms apply; Lottie-web is MIT. No private branding, client data or paid stock.
Official references:
- https://gsap.com/docs/v3/GSAP/Timeline/totalTime/
- https://github.com/airbnb/lottie-web/wiki/Usage
- https://playwright.dev/docs/screenshots
Rive deliberately not marked operational: it needs a legitimate .riv asset and a separate deterministic state-machine/render test.
