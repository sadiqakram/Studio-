# WaraqaOffice Motion Studio

Continue the existing Studio through the [handoff](handoff/START-HERE.md), [working map](handoff/STUDIO-MAP.md), and [verified development ledger](ROADMAP-STATUS.md). The [collection index](asset-library/collections.json) connects reusable sources to recoverable native assets, proofs and runtime evidence. Previous technical demos are preserved; they are not approved artistic benchmarks.

Editable Arabic/English creative production for WaraqaOffice, with **Elegant & Prestige** and **Everyday & Educational** directions. Use this repository for synthetic examples and non-sensitive brand assets only: it is public.

## Render or verify from GitHub

1. Open [Actions](https://github.com/sadiqakram/Studio-/actions).
2. Choose **WaraqaOffice Studio** to install the dependencies and run the tool checks, or **WaraqaOffice ShotCraft Film** to render the full brand sample. Select **Run workflow** on `main` if you need a fresh run.
3. Open the run and scroll to **Artifacts**. A downloadable file alone does not prove a check passed; confirm the job has a green check first.

| Artifact | What it tests |
|---|---|
| `waraqa-remotion` | Two Arabic/English 1080×1920 MP4s at 30 and 60 fps, a separate Three.js / React Three Rapier physics render, Librosa beat detection and FFmpeg decoding |
| `skill-lemo` | Lemo Opuscar installation and rendering of the Studio's vertical HTML scene |
| `skill-shotcraft` | Video ShotCraft template discovery and rendering of 60 frames from the original template |
| `skill-pixelfx` | PixelFX sprite-sheet generation |
| `waraqa-manim` | A vertical Manim scene rendered to MP4 and decoded |
| `waraqa-blender` | Blender render, MP4 and editable `.blend` |
| `blender-mcp-check` | MCP initialization, tool discovery and a real `get_scene_info` response from Blender containing `WaraqaMCPProbe` |
| `WaraqaReel`, `WaraqaYouTube` | The complete 18-second film in both aspect ratios, with audio, editable source and review frames |

The film uses an illustrative placeholder mark. See [the editable film project](promo/README.md) before replacing it with an official logo.

## Blender MCP: cloud versus desktop

The Actions test starts Blender and the MCP server on the **same runner** over loopback. It verifies the connection there, not in a particular Windows or ChatGPT session. The installation ends with that run. Never expose the add-on socket to the internet.

For a separate local Codex setup, use the [upstream install guide](https://github.com/ahujasid/mcp-for-blender#quick-start) on the computer running Blender. With Blender, Codex and `uv` installed, the documented commands are:

```shell
uvx mcp-for-blender install-addon
codex mcp add blender -- uvx mcp-for-blender
```

Enable **Interface: MCP for Blender** in Blender, check that the server is running, then ask Codex to read the name of the active scene. `codex mcp list` verifies registration only; a returned scene verifies the live connection. Do not install a second entry if an existing Blender entry works.

## Upstream projects

[Lemo Opuscar](https://github.com/lemomo-ai/lemo-opuscar) · [Video ShotCraft](https://github.com/Vincentwei1021/video-shotcraft) · [PixelFX](https://github.com/patch-gg/pixelfx) · [Blender MCP](https://github.com/ahujasid/mcp-for-blender) · [Remotion](https://www.remotion.dev/docs) · [Manim](https://docs.manim.community) · [Three.js](https://threejs.org) · [React Three Rapier](https://pmndrs.github.io/react-three-rapier) · [Librosa](https://librosa.org) · [FFmpeg](https://ffmpeg.org)
