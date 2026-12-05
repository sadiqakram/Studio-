# Contact-aware academic actions

This extension reopens the two validated WaraqaOffice native scenes, preserving their original greeting actions and packed textures. It adds two distinct 90-frame actions at 30 fps:

- Prestige: a researcher writes three practice marks with a movable pen. The analytic two-link arm solver targets the wrist and keeps the pen path at the paper surface during each stroke. The strokes are abstract practice marks, not Arabic text.
- Everyday: a teacher gestures toward a board. Both arms and head are posed, with a separate three-shot camera timeline.

Both retain editable skeletons, camera markers and individual props. These are rigid-part miniature characters: no articulated fingers, facial rig, lip sync or skin deformation. The hand-target test measures wrist position, not physical grasp or collision simulation.

## Reproduce
Use the previously validated packed .blend artifacts from run 47507470785, extract the relevant set, then:
```sh
blender -b -t 4 --python-exit-code 1 --python exclusive-assets/academic-sets/character_actions.py -- prior action-out prestige
```
Replace prestige with everyday for the second set. The generated action .blend stores the original greeting as a fake-user action and the newly authored action as the active action. Camera switches are timeline markers. The pipeline renders 90 frames, three stills and a 360×640 mobile motion preview. These are silent action assets, not final Instagram Reels; retain the existing approved V2 films unchanged.

CC0 prop provenance: Poly Haven binder notebook and stationery supplies, reused from the existing verified sets. All newly authored motion, paper practice marks and cameras are original Studio source. No private logo or customer materials.
