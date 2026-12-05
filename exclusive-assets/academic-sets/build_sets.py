"""Original Waraqa miniatures. Editable joint rigs and two academic sets.
Run: blender -b -t 4 --python-exit-code 1 --python build_sets.py -- <library> <output> <preset>
Only imports already verified CC0 Poly Haven assets. No private brand files.
"""
import bpy, math, pathlib, sys, json, random
from mathutils import Vector
args=sys.argv[sys.argv.index("--")+1:]
library,out,preset=pathlib.Path(args[0]).resolve(),pathlib.Path(args[1]).resolve(),args[2]
out.mkdir(parents=True,exist_ok=True)
assert preset in ("prestige","everyday")
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
random.seed(12)
def rgb(h):
    x=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in x)+(1,)
def mat(name,h,rough=.7,metal=0):
    m=bpy.data.materials.new(name);m.diffuse_color=rgb(h);m.use_nodes=True
    n=m.node_tree.nodes.get("Principled BSDF");n.inputs["Base Color"].default_value=rgb(h);n.inputs["Roughness"].default_value=rough;n.inputs["Metallic"].default_value=metal
    return m
cream=mat("Warm ivory","F6EFE3");sage=mat("Sage","A9BBA2");ink=mat("Forest","304D40");olive=mat("Olive","657D63");peach=mat("Muted terracotta","E6AD88");white=mat("Paper","FFFDF7");wood=mat("Walnut","9D7958",.56);brass=mat("Brushed brass","C39A55",.34,.65);skin=mat("Skin","CE9471",.68);skin2=mat("Skin warm","AC7659",.7);hair=mat("Dark brown hair","3D3027");black=mat("Shoes / pupils","292F29");glass=mat("Window sky","BBD5C4",.35);clay=mat("Ceramic","D3AD82",.56)
def mesh(o,n,m):
    o.name=n;o.data.materials.append(m);return o
def bevel(o,w=.04):
    mod=o.modifiers.new("Rounded edges","BEVEL");mod.width=w;mod.segments=3
    mod=o.modifiers.new("Weighted normals","WEIGHTED_NORMAL")
    return o
def cube(n,loc,dim,m,edge=.035):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.dimensions=dim
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    mesh(o,n,m)
    if edge:bevel(o,edge)
    return o
def ball(n,loc,scale,m):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=16,location=loc)
    o=bpy.context.object;o.scale=scale;mesh(o,n,m)
    for p in o.data.polygons:p.use_smooth=True
    return o
def rod(n,a,b,r,m,r2=None):
    a,b=Vector(a),Vector(b);d=b-a
    bpy.ops.mesh.primitive_cone_add(vertices=24,radius1=r,radius2=r if r2 is None else r2,depth=d.length,location=(a+b)/2)
    o=bpy.context.object;o.rotation_euler=d.to_track_quat("Z","Y").to_euler();mesh(o,n,m)
    for p in o.data.polygons:p.use_smooth=True
    bevel(o,min(.016,r*.22));return o
def desk(n,x,y,w,d,h,topmat):
    cube(n+" top",(x,y,h),(w,d,.105),topmat,.045)
    for a in (-1,1):
        for b in (-1,1):cube(n+" leg",(x+a*(w/2-.12),y+b*(d/2-.12),(h-.055)/2),(.095,.095,h-.055),ink if preset=="prestige" else olive,.018)
def books(x,y,z,w,count):
    cur=x-w/2
    for i in range(count):
        thick=w/count*.86;h=random.uniform(.23,.43)
        cube("Bound volume",(cur+thick/2,y,z+h/2),(thick,.26,h),[sage,peach,olive,cream,ink][i%5],.014)
        cube("Book spine rule",(cur+thick/2,y-.135,z+h*.72),(thick*.72,.012,.014),brass if preset=="prestige" else cream,.003)
        cur+=w/count
def plant(x,y,z):
    bpy.ops.mesh.primitive_cone_add(vertices=32,radius1=.13,radius2=.19,depth=.24,location=(x,y,z+.12));mesh(bpy.context.object,"Ceramic plant pot",clay)
    for i in range(5):
        angle=i*2.4;end=(x+.16*math.cos(angle),y+.16*math.sin(angle),z+.42+i*.045)
        rod("Plant stem",(x,y,z+.23),end,.012,olive)
        o=ball("Leaf",end,(.12,.045,.18),sage if i%2 else olive);o.rotation_euler=(.5*math.sin(angle),.5*math.cos(angle),angle)
def chair(x,y):
    cube("Chair seat",(x,y,.49),(.48,.48,.07),sage,.035)
    cube("Chair back",(x,y+.22,.83),(.48,.075,.54),sage,.035)
    for a in [-1,1]:
        for b in [-1,1]:rod("Chair leg",(x+a*.19,y+b*.19,.04),(x+a*.19,y+b*.19,.46),.024,ink)
def import_asset(id,loc,maxdim):
    catalog=json.loads((library/"catalog.json").read_text())
    e=next(x for x in catalog if x["id"]==id);p=library/e["entrypoint"]
    assert p.suffix==".gltf",p
    before=set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(p))
    objs=set(bpy.data.objects)-before
    meshes=[o for o in objs if o.type=="MESH"];assert meshes
    bpy.context.view_layer.update()
    pts=[o.matrix_world@Vector(v) for o in meshes for v in o.bound_box]
    lo=Vector(tuple(min(v[i] for v in pts) for i in range(3)));hi=Vector(tuple(max(v[i] for v in pts) for i in range(3)))
    pivot=(lo+hi)/2;pivot.z=lo.z;scale=maxdim/max(hi-lo)
    parent=bpy.data.objects.new("CC0 Poly Haven "+id,None);scene.collection.objects.link(parent)
    for o in objs:
        if o.parent not in objs:
            mw=o.matrix_world.copy();o.parent=parent;o.matrix_world=mw
    parent.scale=(scale,)*3;parent.location=Vector(loc)-pivot*scale
    return {"id":id,"mesh_count":len(meshes),"source":e["source"],"license":e["license"]}
# Small open-sided architectural studio with visible floor and wall planes.
cube("Floor slab",(0,0,-.11),(4.6,4.2,.22),wood if preset=="prestige" else cream,.075)
cube("Back wall",(0,1.94,1.66),(4.6,.16,3.32),ink if preset=="prestige" else cream,.035)
cube("Left return",(-2.23,.78,1.66),(.14,2.45,3.32),olive if preset=="prestige" else sage,.035)
cube("Baseboard back",(0,1.82,.09),(4.45,.05,.15),wood,.012)
cube("Window frame",(1.19,1.83,2.36),(1.36,.09,1.47),wood if preset=="prestige" else white,.035)
cube("Window glass",(1.19,1.775,2.36),(1.17,.025,1.27),glass,.01)
for dx in [-.29,.29]:cube("Window mullion",(1.19+dx,1.74,2.36),(.035,.045,1.27),cream,.008)
cube("Window crossbar",(1.19,1.74,2.36),(1.17,.045,.035),cream,.008)
cube("Window sill",(1.19,1.64,1.67),(1.45,.33,.08),wood,.025)
assets=[]
if preset=="prestige":
    # Library built from separate cabinetry, shelf levels, book meshes and brass accents.
    cube("Library case back",(-1.0,1.64,1.51),(2.0,.13,2.85),wood,.025)
    for x in (-2.0,0):cube("Bookcase upright",(x,1.45,1.51),(.10,.50,2.85),ink,.022)
    for z in (.18,.84,1.51,2.18,2.93):
        cube("Shelf",(-1.0,1.45,z),(2.1,.50,.075),wood,.022)
        if z<2.9:books(-1.0,1.39,z+.037,1.82,12)
    cube("Library crown",(-1.0,1.42,3.0),(2.18,.63,.12),brass,.025)
    desk("Research desk",.48,-.62,1.65,.78,.83,wood)
    chair(.48,.10)
    assets.append(import_asset("binder_notebook",(.24,-.64,.885),.47))
    assets.append(import_asset("stationery_supplies",(.86,-.64,.885),.38))
    plant(1.74,1.50,1.72)
    rod("Lamp stem",(1.04,-.80,.89),(1.04,-.80,1.35),.025,brass)
    ball("Lamp base",(1.04,-.80,.92),(.17,.17,.035),brass)
    bpy.ops.mesh.primitive_cone_add(vertices=32,radius1=.21,radius2=.075,depth=.22,location=(1.04,-.80,1.44));mesh(bpy.context.object,"Lamp shade",cream)
else:
    cube("Teaching board frame",(-.94,1.82,2.25),(2.28,.10,1.48),wood,.04)
    cube("Teaching board",(-.94,1.75,2.25),(2.10,.04,1.30),ink,.022)
    for x,h in [(-1.7,.28),(-1.44,.47),(-1.18,.65)]:
        cube("Board bar",(x,1.716,1.89+h/2),(.16,.025,h),sage,.008)
    for i in range(3):cube("Board lesson mark",(-.25,1.715,2.55-i*.22),(.55-i*.08,.02,.035),cream,.006)
    desk("Classroom desk",.65,-.47,1.38,.65,.77,wood)
    chair(.65,.06)
    desk("Side table",-1.44,1.02,.92,.45,.68,cream)
    books(-1.44,1.02,.735,.76,6)
    plant(1.74,1.50,1.72)
    assets.append(import_asset("binder_notebook",(.40,-.50,.825),.40))
    assets.append(import_asset("stationery_supplies",(.94,-.48,.825),.32))
# A rigid-part, jointed miniature character. Each named mesh follows a real pose bone.
# Deliberate stylized design, not a photorealistic human or deforming skin rig.
def character(origin):
    x,y,z=origin
    arm=bpy.data.armatures.new("Waraqa joint skeleton")
    rig=bpy.data.objects.new("Character rig — researcher" if preset=="prestige" else "Character rig — teacher",arm)
    scene.collection.objects.link(rig);bpy.context.view_layer.objects.active=rig;rig.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    defs=[
      ("root",(0,0,0),(0,0,.18),None),
      ("pelvis",(0,0,.82),(0,0,1.02),"root"),
      ("spine",(0,0,1.02),(0,0,1.37),"pelvis"),
      ("neck",(0,0,1.37),(0,0,1.50),"spine"),
      ("head",(0,0,1.50),(0,0,1.90),"neck"),
      ("upper_arm.L",(.25,0,1.32),(.38,0,1.01),"spine"),
      ("forearm.L",(.38,0,1.01),(.40,-.02,.76),"upper_arm.L"),
      ("hand.L",(.40,-.02,.76),(.40,-.04,.66),"forearm.L"),
      ("upper_arm.R",(-.25,0,1.32),(-.38,0,1.01),"spine"),
      ("forearm.R",(-.38,0,1.01),(-.40,-.02,.76),"upper_arm.R"),
      ("hand.R",(-.40,-.02,.76),(-.40,-.04,.66),"forearm.R"),
      ("thigh.L",(.12,0,.82),(.12,0,.47),"pelvis"),
      ("shin.L",(.12,0,.47),(.12,0,.15),"thigh.L"),
      ("foot.L",(.12,0,.15),(.12,-.13,.07),"shin.L"),
      ("thigh.R",(-.12,0,.82),(-.12,0,.47),"pelvis"),
      ("shin.R",(-.12,0,.47),(-.12,0,.15),"thigh.R"),
      ("foot.R",(-.12,0,.15),(-.12,-.13,.07),"shin.R")]
    for n,a,b,parent in defs:
        bone=arm.edit_bones.new(n);bone.head=a;bone.tail=b
        if parent:bone.parent=arm.edit_bones[parent]
    bpy.ops.object.mode_set(mode="OBJECT")
    rig.show_in_front=True;arm.display_type="STICK"
    bpy.context.view_layer.update()
    def attach(o,b):
        bpy.context.view_layer.update();mw=o.matrix_world.copy();o.parent=rig;o.parent_type="BONE";o.parent_bone=b;bpy.context.view_layer.update();o.matrix_world=mw;bpy.context.view_layer.update();return o
    top=olive if preset=="prestige" else peach;sk=skin if preset=="prestige" else skin2
    attach(ball("Torso jacket",(0,0,1.15),(.30,.17,.34),top),"spine")
    attach(ball("Pelvis trousers",(0,0,.85),(.24,.15,.17),ink),"pelvis")
    attach(ball("Neck",(0,0,1.46),(.075,.077,.11),sk),"neck")
    attach(ball("Head",(0,-.015,1.68),(.225,.19,.255),sk),"head")
    attach(ball("Hair crown",(0,.018,1.82),(.238,.206,.15),hair),"head")
    attach(ball("Hair back",(0,.105,1.68),(.224,.115,.23),hair),"head")
    if preset=="everyday":attach(ball("Hair bun",(0,.145,1.91),(.115,.11,.12),hair),"head")
    for side in [-1,1]:
        attach(ball("Ear",(side*.213,-.008,1.65),(.04,.055,.071),sk),"head")
        attach(ball("Eye",(side*.079,-.190,1.70),(.023,.012,.028),black),"head")
        attach(ball("Eye light",(side*.079+.005,-.201,1.708),(.007,.004,.007),white),"head")
        attach(rod("Eyebrow",(side*.079-.035,-.184,1.75),(side*.079+.035,-.184,1.754),.009,hair),"head")
    attach(ball("Nose",(0,-.204,1.65),(.034,.043,.04),sk),"head")
    attach(ball("Mouth",(0,-.187,1.59),(.055,.012,.012),hair),"head")
    # shirt collar, two lapels, buttons
    attach(cube("Shirt front",(0,-.157,1.23),(.13,.025,.28),cream,.02),"spine")
    for zz in [1.09,.99]:attach(ball("Jacket button",(0,-.182,zz),(.018,.013,.018),brass),"spine")
    for side,tag in [(1,"L"),(-1,"R")]:
        a=(side*.25,0,1.32);b=(side*.38,0,1.01);c=(side*.40,-.02,.76)
        attach(ball("Shoulder joint",a,(.102,.105,.105),top),"upper_arm."+tag)
        attach(rod("Sleeve "+tag,a,b,.085,top,.073),"upper_arm."+tag)
        attach(ball("Elbow joint",b,(.071,.071,.071),top),"forearm."+tag)
        attach(rod("Forearm sleeve "+tag,b,c,.070,top,.055),"forearm."+tag)
        attach(ball("Hand "+tag,(side*.40,-.04,.71),(.065,.052,.09),sk),"hand."+tag)
        a=(side*.12,0,.82);b=(side*.12,0,.47);c=(side*.12,0,.15)
        attach(rod("Trouser thigh "+tag,a,b,.105,ink,.083),"thigh."+tag)
        attach(ball("Knee "+tag,b,(.082,.082,.082),ink),"shin."+tag)
        attach(rod("Trouser shin "+tag,b,c,.080,ink,.065),"shin."+tag)
        attach(ball("Shoe "+tag,(side*.12,-.07,.09),(.092,.18,.08),black),"foot."+tag)
    rig.location=(x,y,z)
    for b in rig.pose.bones:b.rotation_mode="XYZ"
    def key(frame,values):
        scene.frame_set(frame)
        for name,rot in values.items():
            bone=rig.pose.bones[name];bone.rotation_euler=tuple(math.radians(a) for a in rot);bone.keyframe_insert(data_path="rotation_euler",frame=frame)
    # Raise the right forearm and upper arm, turn the head and return to neutral.
    key(1,{"head":(0,0,0),"spine":(0,0,0),"upper_arm.R":(0,0,0),"forearm.R":(0,0,0),"upper_arm.L":(0,0,0)})
    key(24,{"head":(0,0,-12),"spine":(0,0,-4),"upper_arm.R":(-42,0,-32),"forearm.R":(-55,0,0),"upper_arm.L":(-8,0,12)})
    key(45,{"head":(0,0,11),"spine":(0,0,3),"upper_arm.R":(-65,0,-20),"forearm.R":(-30,0,0),"upper_arm.L":(-15,0,4)})
    key(72,{"head":(0,0,0),"spine":(0,0,0),"upper_arm.R":(0,0,0),"forearm.R":(0,0,0),"upper_arm.L":(0,0,0)})
    assert len(rig.data.bones)==17
    assert rig.animation_data and rig.animation_data.action
    return rig
rig=character((-1.04,-.63,0))
scene.frame_set(1);bpy.context.view_layer.update()
char_meshes=[o for o in scene.objects if o.type=="MESH" and o.parent==rig]
char_pts=[o.matrix_world@Vector(v) for o in char_meshes for v in o.bound_box]
char_height=max(p.z for p in char_pts)-min(p.z for p in char_pts)
assert 1.7<char_height<2.25,("character dimensions",char_height)
assert max(max(p[i] for p in char_pts)-min(p[i] for p in char_pts) for i in (0,1))<1.3
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat("-Z","Y").to_euler()
bpy.ops.object.camera_add(location=(5.4,-9.2,5.0));cam=bpy.context.object;cam.name="Portrait camera";cam.data.type="ORTHO";cam.data.ortho_scale=10.8;aim(cam,(0,.10,1.30));scene.camera=cam
# Camera glides gently during the gesture.
for f,loc in [(1,(5.4,-9.2,5.0)),(36,(4.8,-9.5,4.8)),(72,(4.5,-9.7,4.7))]:
    scene.frame_set(f);cam.location=loc;aim(cam,(0,.10,1.30));bpy.context.view_layer.update()
    pts=[o.matrix_world@Vector(v) for o in scene.objects if o.type=="MESH" for v in o.bound_box]
    rot=cam.rotation_euler.to_matrix(); local=[rot.transposed()@(p-cam.location) for p in pts]
    minx,maxx=min(p.x for p in local),max(p.x for p in local);miny,maxy=min(p.y for p in local),max(p.y for p in local)
    cam.location+=rot@Vector(((minx+maxx)/2,(miny+maxy)/2,0))
    cam.data.ortho_scale=max((maxx-minx)/(540/960),maxy-miny)*1.12
    cam.keyframe_insert("location",frame=f);cam.keyframe_insert("rotation_euler",frame=f);cam.data.keyframe_insert("ortho_scale",frame=f)
for name,loc,power,size,color in [("Key",(0,-4,6),1200,5,(1,.87,.73)),("Fill",(5,-1,4),850,4,(.85,.95,1)),("Rim",(0,4,5),1100,3,(1,.91,.75))]:
    bpy.ops.object.light_add(type="AREA",location=loc);o=bpy.context.object;o.name=name;o.data.energy=power;o.data.shape="DISK";o.data.size=size;o.data.color=color;aim(o,(0,0,1.5))
cube("Seamless cream studio backdrop",(0,0,-.26),(200,200,.07),cream,0)
scene.world=bpy.data.worlds.new("Soft studio atmosphere");scene.world.use_nodes=True;scene.world.node_tree.nodes.get("Background").inputs[0].default_value=(.44,.46,.41,1);scene.world.node_tree.nodes.get("Background").inputs[1].default_value=.5
scene.render.engine="CYCLES";scene.cycles.samples=48;scene.cycles.use_denoising=False
scene.render.resolution_x=540;scene.render.resolution_y=960;scene.render.resolution_percentage=100;scene.render.fps=30;scene.frame_start=1;scene.frame_end=72
scene.render.image_settings.file_format="PNG";scene.view_settings.exposure=-.25
# Pose validation and pack imported images into native editable file.
def pose(frame):
    scene.frame_set(frame);bpy.context.view_layer.update()
    return [round(v,5) for v in rig.pose.bones["hand.R"].matrix.translation]
poses=[pose(f) for f in [1,24,45,72]]
assert poses[0]!=poses[1] and poses[1]!=poses[2],poses
missing=[]
for im in bpy.data.images:
    if im.source=="FILE" and not im.packed_file and not pathlib.Path(bpy.path.abspath(im.filepath)).exists():missing.append(im.filepath)
assert not missing,missing
bpy.ops.file.pack_all()
scene.frame_set(1);scene.render.filepath="//preview/"
bpy.ops.wm.save_as_mainfile(filepath=str(out/(preset+".blend")))
for f in [1,24,45,72]:
    scene.frame_set(f);scene.render.filepath=str(out/("frame-%03d.png"%f));bpy.ops.render.render(write_still=True)
# Actual time-sampled motion proof (mobile proxy; deliberately lower resolution for CPU CI).
scene.cycles.samples=10;scene.render.resolution_x=270;scene.render.resolution_y=480
scene.render.filepath=str(out/"motion"/"frame-");bpy.ops.render.render(animation=True)
report={"preset":preset,"original_rigs":1,"bones":len(rig.data.bones),"character_height":char_height,"rig_type":"rigid segmented bone parenting (not skin-weighted)","pose_samples":poses,"mesh_objects":sum(o.type=="MESH" for o in scene.objects),"packed_images":sum(bool(i.packed_file) for i in bpy.data.images),"missing_textures":missing,"reused_models":assets,"frames":72,"fps":30,"motion_proxy":[270,480],"still_preview":[540,960]}
(out/"report.json").write_text(json.dumps(report,indent=2))
print("PASS",json.dumps(report),flush=True)
