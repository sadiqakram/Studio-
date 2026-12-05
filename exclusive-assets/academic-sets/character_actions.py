"""Add contact-aware writing and teaching actions to the already verified native sets.
No new external downloads. Original rig remains available as a separate action.
"""
import bpy, math, json, sys, pathlib
from mathutils import Vector, Matrix
root,out,preset=map(str,sys.argv[sys.argv.index("--")+1:])
root=pathlib.Path(root).resolve();out=pathlib.Path(out).resolve();out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(root/(preset+".blend")),use_scripts=False)
s=bpy.context.scene
rig=next(o for o in s.objects if o.type=="ARMATURE" and o.name.startswith("Character rig"))
if rig.animation_data and rig.animation_data.action:
    rig.animation_data.action.name="Original greeting";rig.animation_data.action.use_fake_user=True
rig.animation_data_clear()
for b in rig.pose.bones:b.matrix_basis=Matrix.Identity(4);b.rotation_mode="QUATERNION"
s.frame_set(1);bpy.context.view_layer.update()
def mat(n,color):
    m=bpy.data.materials.new(n);m.diffuse_color=(*color,1);m.use_nodes=True;m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(*color,1);return m
paper=mat("Writing page ivory",(.92,.86,.75));line=mat("Printed sage ruling",(.30,.43,.30));ink=mat("Forest writing ink",(.045,.085,.058));metal=mat("Pen barrel",(.18,.27,.18));gold=mat("Pen tip",(.52,.32,.12))
def box(n,loc,scale,m,bevel=.006):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=n;o.dimensions=scale;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
    if bevel:
        mod=o.modifiers.new("Soft edge","BEVEL");mod.width=bevel;mod.segments=3
    return o
def rod(n,a,b,r,m):
    a,b=Vector(a),Vector(b);d=b-a;bpy.ops.mesh.primitive_cylinder_add(vertices=20,radius=r,depth=d.length,location=(a+b)/2);o=bpy.context.object;o.name=n;o.rotation_euler=d.to_track_quat("Z","Y").to_euler();o.data.materials.append(m)
    for p in o.data.polygons:p.use_smooth=True
    return o
def aim(o,v):o.rotation_euler=(Vector(v)-o.location).to_track_quat("-Z","Y").to_euler()
def world_bone(name):return rig.matrix_world@rig.pose.bones[name].matrix
def align(name,head,tail):
    # Work in armature-local space; rotate rest direction to required direction,
    # preserve unit scale, then let Blender solve the local bone transform.
    b=rig.pose.bones[name];rest=b.bone.matrix_local.to_3x3();direction=(tail-head).normalized()
    old=rest@Vector((0,1,0));rot=old.rotation_difference(direction).to_matrix()@rest
    m=rot.to_4x4();m.translation=head;b.matrix=m
    bpy.context.view_layer.update()
def solve_arm(side,wrist,pole):
    upper="upper_arm."+side;fore="forearm."+side;hand="hand."+side
    local=rig.matrix_world.inverted()@Vector(wrist)
    a=rig.pose.bones[upper].head.copy();l1=rig.data.bones[upper].length;l2=rig.data.bones[fore].length
    d=local-a;dist=d.length
    assert abs(l1-l2)+.002<dist<l1+l2-.002,("unreachable wrist",side,s.frame_current,dist,l1,l2)
    unit=d.normalized();base=(l1*l1-l2*l2+dist*dist)/(2*dist)
    off=math.sqrt(max(0,l1*l1-base*base))
    v=rig.matrix_world.inverted()@Vector(pole)-a;v=v-unit*v.dot(unit)
    if v.length<.01:v=unit.cross(Vector((0,0,1)))
    elbow=a+unit*base+v.normalized()*off
    align(upper,a,elbow);align(fore,elbow,local)
    # Stable hand orientation, independent of elbow twist.
    align(hand,local,local+Vector((0,-.055,-.10)))
    actual=rig.matrix_world@rig.pose.bones[hand].head
    return (actual-Vector(wrist)).length
def key_pose(frame):
    for b in rig.pose.bones:
        b.keyframe_insert("rotation_quaternion",frame=frame);b.keyframe_insert("location",frame=frame);b.keyframe_insert("scale",frame=frame)
def pose_head(x,z):
    rig.pose.bones["head"].rotation_quaternion=__import__("mathutils").Euler((math.radians(x),0,math.radians(z)),"XYZ").to_quaternion()
    bpy.context.view_layer.update()
def curve_stroke(n,points):
    c=bpy.data.curves.new(n,"CURVE");c.dimensions="3D";c.resolution_u=12;c.bevel_depth=.0018;c.bevel_resolution=2
    sp=c.splines.new("POLY");sp.points.add(len(points)-1)
    for p,co in zip(sp.points,points):p.co=(*co,1)
    o=bpy.data.objects.new(n,c);s.collection.objects.link(o);o.data.materials.append(ink);return c
frames=90;s.frame_start=1;s.frame_end=frames;s.render.fps=30
errors=[];tips=[];marks=[]
if preset=="prestige":
    # Real contact with the page; use an original paper surface next to the licensed props.
    rig.location=(.40,-.16,0)
    for o in s.objects:
        if o.name.startswith("Chair"):o.location.x+=1.45
        if o.name.startswith("CC0 Poly Haven binder_notebook"):o.location.x-=.43
        if o.name.startswith("CC0 Poly Haven stationery_supplies"):o.location.x+=.12
    page_z=.899
    box("Open practice notebook",(.34,-.45,.889),(.49,.34,.022),paper)
    for i in range(5):box("Notebook ruling",(.34,-.57+i*.052,page_z+.0005),(.43,.0018,.001),line,0)
    # Pen is a separate reusable prop with a precise world-space tip.
    pen=rod("Animated pen barrel",(0,0,0),(0,0,.16),.009,metal)
    tip_obj=rod("Animated pen nib",(0,0,0),(0,0,.025),.004,gold)
    # A three-stroke abstract handwriting practice, not fake Arabic text.
    paths=[]
    for row in range(3):
        pts=[]
        for i in range(25):
            t=i/24
            pts.append(Vector((.18+.25*t,-.51+row*.052+.011*math.sin(t*math.pi*8),page_z+.004)))
        paths.append(pts)
        cv=curve_stroke("Ink stroke "+str(row+1),pts);cv.bevel_factor_end=0
        start=7+row*25;end=start+21
        cv.keyframe_insert("bevel_factor_end",frame=start)
        cv.bevel_factor_end=1;cv.keyframe_insert("bevel_factor_end",frame=end)
        for fc in cv.animation_data.action.fcurves:
            for kp in fc.keyframe_points:kp.interpolation="LINEAR"
        marks.append(cv.name)
    for f in range(1,frames+1):
        s.frame_set(f);bpy.context.view_layer.update()
        row=min(2,max(0,(f-7)//25));start=7+row*25;u=max(0,min(1,(f-start)/21))
        tip=Vector((.18+.25*u,-.65+row*.052+.011*math.sin(u*math.pi*8),page_z+.004))
        lift=.024 if f<7 or f>start+21 else 0
        if row<2 and f>start+21:
            blend=(f-start-21)/4
            tip=paths[row][-1].lerp(paths[row+1][0],blend)
            lift=.038*math.sin(math.pi*blend)
        tip.z+=lift
        axis=Vector((-.025,.035,.153)).normalized()
        grip=tip+axis*.10
        wrist=grip+Vector((-.022,.036,.052))
        pose_head(-14,0)
        errors.append(solve_arm("R",wrist,(-.28,-.02,1.03)))
        # Other hand holds the open page near the right edge.
        errors.append(solve_arm("L",(.51,-.37,1.02),(.84,.04,1.03)))
        key_pose(f)
        pen.location=tip+axis*.098;pen.rotation_euler=axis.to_track_quat("Z","Y").to_euler()
        tip_obj.location=tip+axis*.0125;tip_obj.rotation_euler=pen.rotation_euler
        for o in (pen,tip_obj):o.keyframe_insert("location",frame=f);o.keyframe_insert("rotation_euler",frame=f)
        tips.append([round(v,5) for v in tip])
    shot_specs=[(1,(3.0,-5,3.1),(.25,-.20,1.06),3.3),(31,(1.45,-2.5,2.65),(.33,-.45,.97),1.45),(61,(2.8,-4.5,2.5),(.24,-.20,1.10),2.9)]
    label="Writing practice"
else:
    # Teaching beside the board, pointing towards its chart rather than through the wall.
    rig.location=(-.68,.86,0)
    for f in range(1,frames+1):
        s.frame_set(f);bpy.context.view_layer.update()
        k=math.sin(math.pi*min(1,(f-1)/55))**2 if f<=56 else .35*math.sin(math.pi*(f-56)/34)**2
        wrist=(-.99-.33*k,.72+.18*k,1.04+.54*k)
        pose_head(0,-9*k)
        errors.append(solve_arm("R",wrist,(-1.42,.50,1.11)))
        # Left hand makes a compact accompanying explanatory gesture.
        errors.append(solve_arm("L",(-.34,.55,1.03+.18*k),(-.02,.40,1.10)))
        key_pose(f)
    shot_specs=[(1,(2.5,-5,2.9),(-.65,.92,1.40),3.8),(31,(.5,-4,2.45),(-.93,1.02,1.55),2.6),(61,(2.0,-4.5,2.6),(-.64,.99,1.40),3.4)]
    label="Teaching explanation"
assert max(errors)<.004,("IK mismatch",max(errors))
assert rig.animation_data and rig.animation_data.action
rig.animation_data.action.name=label;rig.animation_data.action.use_fake_user=True
# Three actual camera shots, independent of pose action. Markers survive in the editable scene.
for marker in list(s.timeline_markers):s.timeline_markers.remove(marker)
for f,loc,target,scale in shot_specs:
    bpy.ops.object.camera_add(location=loc);cam=bpy.context.object;cam.name=f"{label} camera {f:03d}";cam.data.type="ORTHO";cam.data.ortho_scale=scale;aim(cam,target)
    marker=s.timeline_markers.new(cam.name,frame=f);marker.camera=cam
s.camera=s.timeline_markers[0].camera
s.render.engine="CYCLES";s.cycles.samples=28;s.cycles.use_denoising=False
s.render.resolution_x=540;s.render.resolution_y=960;s.render.resolution_percentage=100;s.render.image_settings.file_format="PNG"
bpy.ops.file.pack_all()
s.frame_set(1);s.render.filepath="//preview/"
bpy.ops.wm.save_as_mainfile(filepath=str(out/(preset+"-actions.blend")))
for f in [15,42,72]:
    s.frame_set(f);s.render.filepath=str(out/f"shot-{f:03d}.png");bpy.ops.render.render(write_still=True)
s.cycles.samples=8;s.render.resolution_x=360;s.render.resolution_y=640;s.render.filepath=str(out/"motion"/"frame-");bpy.ops.render.render(animation=True)
(out/"report.json").write_text(json.dumps({"preset":preset,"action":label,"bones":len(rig.data.bones),"stored_actions":[a.name for a in bpy.data.actions],"max_wrist_error_m":max(errors),"pen_tip_samples":tips[::10],"stroke_curves":marks,"camera_shots":[x[0] for x in shot_specs],"frames":frames,"fps":30,"preview":[360,640],"limitations":"Rigid-part character; no fingers, lips, or skin deformation. Practice marks are abstract strokes; not Arabic handwriting."},indent=2))
