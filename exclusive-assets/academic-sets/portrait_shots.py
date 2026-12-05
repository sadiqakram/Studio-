"""Build reusable portrait shots from previously validated Blender scenes.
This does not modify original files. Shots are motion assets, not publication reels."""
import bpy, pathlib, sys, math, json
from mathutils import Vector
src,out,shot=sys.argv[sys.argv.index("--")+1:]
out=pathlib.Path(out).resolve();out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(pathlib.Path(src).resolve()),use_scripts=False)
s=bpy.context.scene
rig=next(o for o in s.objects if o.type=="ARMATURE" and o.name.startswith("Character rig"))
for marker in list(s.timeline_markers):s.timeline_markers.remove(marker)
for o in list(s.objects):
    if o.type in {"CAMERA","LIGHT"}:bpy.data.objects.remove(o,do_unlink=True)
def aim(o,v):o.rotation_euler=(Vector(v)-o.location).to_track_quat("-Z","Y").to_euler()
def ancestor(o):
    while o.parent:
        o=o.parent
    return o
alpha=shot=="teacher-cutout"
if alpha:
    for o in s.objects:
        if o.type in {"MESH","CURVE","FONT"} and ancestor(o)!=rig:o.hide_render=True
    # The character alone can be composited into a 2D Remotion scene.
    target=tuple(rig.location+Vector((0,0,1.03)))
    positions=[(1,Vector(target)+Vector((1.3,-5,1.05)),target,2.46),(45,Vector(target)+Vector((.90,-5,1.0)),target,2.34)]
elif shot=="teacher-close":
    target=tuple(rig.location+Vector((0,0,1.40)))
    positions=[(1,Vector(target)+Vector((1.1,-5,1.0)),target,2.4),(45,Vector(target)+Vector((.70,-5,.9)),target,2.16)]
elif shot=="research-desk":
    # A detail shot of the real CC0 notebook/stationery at the work surface.
    target=(.60,-.64,.91)
    positions=[(1,(2.1,-3.5,2.8),target,1.36),(45,(1.65,-3.1,2.55),(.55,-.64,.95),1.20)]
    for o in s.objects:
        if ancestor(o)==rig and o.type in {"MESH","CURVE"}:o.hide_render=True
else:raise ValueError(shot)
bpy.ops.object.camera_add();cam=bpy.context.object;cam.name=shot+" / portrait glide";cam.data.type="ORTHO";s.camera=cam
for frame,loc,tgt,scale in positions:
    s.frame_set(frame);cam.location=loc;aim(cam,tgt);cam.data.ortho_scale=scale
    cam.keyframe_insert("location",frame=frame);cam.keyframe_insert("rotation_euler",frame=frame);cam.data.keyframe_insert("ortho_scale",frame=frame)
# Softer contrast and more directional light than the earlier diorama test.
center=Vector(target)
for name,offset,power,size,color in [("Warm key",(-2,-3,4),850,3.6,(1,.88,.77)),("Soft fill",(3,-1,2.5),410,4.0,(.86,.95,1)),("Edge light",(1,3,3),750,2.2,(1,.91,.79))]:
    bpy.ops.object.light_add(type="AREA",location=center+Vector(offset));o=bpy.context.object;o.name=name;o.data.energy=power;o.data.shape="DISK";o.data.size=size;o.data.color=color;aim(o,center)
s.world=bpy.data.worlds.new("Portrait studio environment");s.world.use_nodes=True;s.world.node_tree.nodes["Background"].inputs[0].default_value=(.42,.44,.39,1);s.world.node_tree.nodes["Background"].inputs[1].default_value=.42
s.render.engine="CYCLES";s.cycles.samples=48;s.cycles.use_denoising=False
s.view_settings.exposure=-.4
s.render.film_transparent=alpha;s.render.image_settings.file_format="PNG";s.render.image_settings.color_mode="RGBA" if alpha else "RGB"
s.render.resolution_x=1080;s.render.resolution_y=1920;s.render.resolution_percentage=100;s.render.fps=30;s.frame_start=1;s.frame_end=45
bpy.ops.file.pack_all();s.frame_set(23);s.render.filepath="//preview/"
bpy.ops.wm.save_as_mainfile(filepath=str(out/(shot+".blend")))
# Native full-size still and actual 45-frame motion at half resolution.
s.render.filepath=str(out/"hero.png");bpy.ops.render.render(write_still=True)
s.cycles.samples=16;s.render.resolution_x=540;s.render.resolution_y=960;s.render.filepath=str(out/"motion"/"frame-");bpy.ops.render.render(animation=True)
(out/"shot.json").write_text(json.dumps({"id":shot,"frames":45,"fps":30,"motion_size":[540,960],"hero_size":[1080,1920],"alpha":alpha,"camera_type":"animated orthographic portrait glide","native_blend":shot+".blend","source_scene":pathlib.Path(src).name,"credits":["Original WaraqaOffice character and set","Poly Haven CC0 binder notebook / stationery supplies, https://polyhaven.com/"],"limitations":"Silent reusable shot, not a final reel; original rigid-part character."},indent=2))
