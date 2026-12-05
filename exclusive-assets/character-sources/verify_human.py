import bpy, pathlib, sys, json, math
from mathutils import Vector
root=pathlib.Path(sys.argv[sys.argv.index("--")+1]).resolve()
files=sorted((root/"original").rglob("*.blend"),key=lambda p:("work" not in p.name.lower(),len(p.name)))
if files:
    bpy.ops.wm.open_mainfile(filepath=str(files[0]),use_scripts=False)
else:
    files=sorted((root/"original").rglob("*.fbx"),key=lambda p:("work" not in p.name.lower(),len(p.name)))
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=str(files[0]))
s=bpy.context.scene
rigs=[o for o in s.objects if o.type=="ARMATURE"];assert rigs,"No armature"
rig=max(rigs,key=lambda o:len(o.data.bones))
meshes=[o for o in s.objects if o.type=="MESH" and any(m.type=="ARMATURE" and m.object==rig for m in o.modifiers)]
assert meshes,"No deforming meshes"
actions=list(bpy.data.actions)
assert actions,"No actions"
action=next((a for a in actions if "work" in a.name.lower()),None) or next((a for a in actions if "walk" in a.name.lower()),None) or (rig.animation_data.action if rig.animation_data else None) or actions[0]
rig.animation_data_create();rig.animation_data.action=action
start,end=map(int,action.frame_range);assert end>start
frames=[start,(start+end)//2,end]
def pose(f):
    s.frame_set(f);bpy.context.view_layer.update()
    return [[round(v,4) for row in b.matrix for v in row] for b in rig.pose.bones]
poses=[pose(f) for f in frames];assert poses[0]!=poses[1] or poses[1]!=poses[2],"Pose static"
s.frame_set(start)
pts=[o.matrix_world@Vector(v) for o in meshes for v in o.bound_box]
lo=Vector(tuple(min(p[i] for p in pts) for i in range(3)));hi=Vector(tuple(max(p[i] for p in pts) for i in range(3)))
center=(lo+hi)/2;extent=max(hi-lo);assert extent>0
for o in list(s.objects):
    if o.type in {"CAMERA","LIGHT"}:bpy.data.objects.remove(o,do_unlink=True)
def aim(o,p):o.rotation_euler=(p-o.location).to_track_quat("-Z","Y").to_euler()
bpy.ops.object.camera_add(location=center+Vector((1.9,-3,1.0))*extent)
cam=bpy.context.object;cam.data.type="ORTHO";cam.data.ortho_scale=extent*1.9;aim(cam,center);s.camera=cam
for pos,power in [((2,-3,3),900),((-3,-1,3),500),((1,3,2),600)]:
    bpy.ops.object.light_add(type="AREA",location=center+Vector(pos)*extent);o=bpy.context.object;o.data.energy=power*extent*extent;o.data.size=3*extent;aim(o,center)
s.world=bpy.data.worlds.new("Studio");s.world.use_nodes=True;s.world.node_tree.nodes["Background"].inputs[0].default_value=(.5,.56,.48,1);s.world.node_tree.nodes["Background"].inputs[1].default_value=.5
s.render.engine="CYCLES";s.cycles.samples=16;s.cycles.use_denoising=False;s.render.resolution_x=540;s.render.resolution_y=960;s.render.resolution_percentage=100;s.render.image_settings.file_format="PNG"
for i in bpy.data.images:
    if i.source=="FILE" and not i.packed_file and not pathlib.Path(bpy.path.abspath(i.filepath)).exists():
        matches=list((root/"original").rglob(pathlib.Path(i.filepath).name))
        if len(matches)==1:
            i.filepath=str(matches[0].resolve());i.reload()
missing=[i.filepath for i in bpy.data.images if i.source=="FILE" and not i.packed_file and not pathlib.Path(bpy.path.abspath(i.filepath)).exists()]
assert not missing,missing
bpy.ops.file.pack_all();s.frame_set(start);bpy.ops.wm.save_as_mainfile(filepath=str(root/"Quaternius-verified.blend"))
for i,f in enumerate(frames):
    s.frame_set(f);s.render.filepath=str(root/f"pose-{i+1}.png");bpy.ops.render.render(write_still=True)
(root/"rig-report.json").write_text(json.dumps({"source_file":str(files[0].relative_to(root)),"bones":len(rig.data.bones),"skinned_meshes":len(meshes),"actions":[a.name for a in actions],"tested_action":action.name,"frames":frames,"pose_changes":True,"missing_textures":missing},indent=2))
