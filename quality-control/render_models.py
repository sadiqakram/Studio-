import bpy, sys, json, pathlib, math
from mathutils import Vector
root=pathlib.Path(sys.argv[sys.argv.index("--")+1]).resolve()
entry=json.loads(sys.argv[sys.argv.index("--")+2])
dest=pathlib.Path(sys.argv[sys.argv.index("--")+3]).resolve()
dest.mkdir(parents=True,exist_ok=True)
p=root/entry["entrypoint"]
if p.suffix==".blend":
    bpy.ops.wm.open_mainfile(filepath=str(p))
else:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(p))
s=bpy.context.scene
meshes=[o for o in s.objects if o.type=="MESH" and not o.hide_render]
if not meshes:raise RuntimeError("No renderable mesh")
bpy.context.view_layer.update()
pts=[o.matrix_world@Vector(v) for o in meshes for v in o.bound_box]
lo=Vector(tuple(min(v[i] for v in pts) for i in range(3)))
hi=Vector(tuple(max(v[i] for v in pts) for i in range(3)))
center=(lo+hi)/2; extent=max(hi-lo)
assert extent>1e-6
materials={m.name:m for o in meshes for m in o.data.materials if m}
assert materials, "No materials"
images=[]
for m in materials.values():
    if m.use_nodes:
        for n in m.node_tree.nodes:
            if n.type=="TEX_IMAGE" and n.image:
                im=n.image
                if not im.packed_file:
                    path=pathlib.Path(bpy.path.abspath(im.filepath,library=im.library))
                    assert path.exists(), "Missing texture "+str(path)
                images.append(im.name)
assert images, "No image textures"
for o in list(s.objects):
    if o.type in {"CAMERA","LIGHT"}:bpy.data.objects.remove(o,do_unlink=True)
def aim(o,p):o.rotation_euler=(p-o.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add(location=center+Vector((1.7,-2.4,1.7))*extent)
cam=bpy.context.object;aim(cam,center);cam.data.type='ORTHO';cam.data.ortho_scale=extent*1.55;cam.data.clip_end=extent*100+100;s.camera=cam
for pos,power,size in [((1,-2,3),1000,3),((-3,-1,2),550,4),((0,3,2),650,3)]:
    bpy.ops.object.light_add(type="AREA",location=center+Vector(pos)*extent)
    light=bpy.context.object;light.data.energy=power*extent**2;light.data.shape='DISK';light.data.size=size*extent;aim(light,center)
s.world=bpy.data.worlds.new("Waraqa warm studio");s.world.use_nodes=True
s.world.node_tree.nodes.get("Background").inputs[0].default_value=(.6,.64,.56,1)
s.world.node_tree.nodes.get("Background").inputs[1].default_value=.45
s.render.engine='CYCLES';s.cycles.samples=48;s.cycles.use_denoising=False
s.render.resolution_x=540;s.render.resolution_y=960;s.render.resolution_percentage=100
local=[cam.rotation_euler.to_matrix().transposed()@(p-center) for p in pts]
w=max(p.x for p in local)-min(p.x for p in local)
h=max(p.y for p in local)-min(p.y for p in local)
cam.data.ortho_scale=max(w/(540/960),h)*1.22
s.view_settings.exposure=-0.5
s.render.image_settings.file_format='PNG';s.render.filepath=str(dest/(entry["id"]+".png"))
s.render.film_transparent=False
bpy.ops.render.render(write_still=True)
(dest/(entry["id"]+".json")).write_text(json.dumps({"id":entry["id"],"meshes":len(meshes),"vertices":sum(len(o.data.vertices) for o in meshes),"materials":sorted(materials),"textures":sorted(set(images))},indent=2))
