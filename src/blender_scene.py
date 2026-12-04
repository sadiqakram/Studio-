import bpy, math
from mathutils import Quaternion
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.engine='CYCLES'
s.cycles.device='CPU'
s.cycles.samples=16
s.cycles.use_denoising=False
s.render.resolution_x=540
s.render.resolution_y=960
s.render.resolution_percentage=100
s.render.fps=30
s.frame_start=1
s.frame_end=30
s.render.image_settings.file_format='PNG'
s.render.filepath='//out/frame-'
bpy.ops.mesh.primitive_cube_add()
o=bpy.context.object
o.scale=(1.3, .22, 1.7)
bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
bevel=o.modifiers.new('Soft edges','BEVEL'); bevel.width=.14; bevel.segments=6

m=bpy.data.materials.new('Sage'); m.diffuse_color=(.40,.51,.37,1); o.data.materials.append(m)
for f,a in [(1,-.35),(30,.35)]:
    o.rotation_euler=(.1,0,a)
    o.keyframe_insert(data_path='rotation_euler',frame=f)
bpy.ops.object.camera_add(location=(4,-8,4))
c=bpy.context.object
c.rotation_euler=(-c.location).to_track_quat('-Z','Y').to_euler()
c.data.type='ORTHO'; c.data.ortho_scale=6; s.camera=c
bpy.ops.object.light_add(type='AREA', location=(1,-4,5))
l=bpy.context.object; l.data.energy=1000; l.data.shape='DISK'; l.data.size=5
l.rotation_euler=(-l.location).to_track_quat('-Z','Y').to_euler()
s.world=bpy.data.worlds.new('Cream'); s.world.color=(.32,.29,.24)
import os
s.render.filepath=os.path.abspath('out/frame-')
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('out/waraqa.blend'))
bpy.ops.render.render(animation=True)
