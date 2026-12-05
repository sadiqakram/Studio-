"""Original academic asset collection. Shared rig topology; distinct character designs and room layouts.
Use existing verified CC0 prop textures; no stock downloads or private branding.
"""
import bpy, pathlib, sys, math, random, json
from mathutils import Vector, Matrix
root,out,kind,design=sys.argv[sys.argv.index("--")+1:]
root=pathlib.Path(root).resolve();out=pathlib.Path(out).resolve();out.mkdir(parents=True,exist_ok=True)
source=pathlib.Path(__file__).parent.parent/"academic-sets"/"build_sets.py"
base=source.read_text()
preset="prestige"
random.seed(18)
if kind=="environment":
    bpy.ops.wm.open_mainfile(filepath=str(root/"prestige.blend"),use_scripts=False)
    def ancestor(o):
        while o.parent:o=o.parent
        return o
    keep={o for o in bpy.context.scene.objects if ancestor(o).name.startswith("CC0 Poly Haven")}
    assert keep,"Missing verified props"
    for o in list(bpy.data.objects):
        if o not in keep:bpy.data.objects.remove(o,do_unlink=True)
else:bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
exec(base[base.index("def rgb("):base.index("# Small open-sided architectural studio")])
def torus(name,loc,major,minor,material,rotation=(0,0,0)):
    bpy.ops.mesh.primitive_torus_add(major_segments=40,minor_segments=12,location=loc,rotation=rotation,major_radius=major,minor_radius=minor)
    o=bpy.context.object;mesh(o,name,material)
    for f in o.data.polygons:f.use_smooth=True
    return o
def arch(name,x,y,z,width,height,material):
    # Architectural arch made from true mesh segments, not a screen-space graphic.
    radius=width/2;top=z+height-radius
    for side in [-1,1]:cube(name+" pillar",(x+side*radius,y,(z+top)/2),(.085,.12,top-z),material,.012)
    for i in range(16):
        a=math.pi*i/16;b=math.pi*(i+1)/16
        rod(name+" arch",(x+radius*math.cos(a),y,top+radius*math.sin(a)),(x+radius*math.cos(b),y,top+radius*math.sin(b)),.046,material)
def book(name,x,y,z,w=.42,d=.30,h=.055,material=olive):
    cube(name+" pages",(x,y,z),(w,d,h),white,.009)
    for side in [-1,1]:cube(name+" cover",(x,y,z+side*(h/2+.011)),(w+.024,d+.025,.019),material,.008)
def monitor(x,y,z,w=.72,mode="writing"):
    cube("Monitor back",(x,y,z),(w,.065,w*.66),ink,.035)
    cube("Screen",(x,y-.04,z),(w*.90,.014,w*.55),cream,.012)
    if mode=="data":
        for i,h in enumerate([.13,.21,.16,.29]):cube("Illustrative chart",(x-w*.31+i*w*.17,y-.05,z-w*.19+h/2),(w*.11,.012,h),[sage,olive,peach,ink][i],.006)
    else:
        for i in range(4):cube("Document line",(x-.035,y-.05,z+w*.18-i*.075),(w*(.65 if i%2==0 else .47),.012,.012),olive,.003)
    rod("Monitor stand",(x,y,z-w*.33),(x,y,z-w*.48),.033,ink)
    cube("Monitor foot",(x,y,z-w*.48),(.31,.25,.035),ink,.018)
def rug(x,y,w,d):cube("Woven rug",(x,y,.008),(w,d,.016),sage,.008)
def cabinet(x,y,w,h):
    cube("Archive cabinet",(x,y,h/2),(w,.5,h),wood,.035)
    for i in range(3):
        z=h*(i+.5)/3;cube("Drawer",(x,y-.26,z),(w*.9,.035,h*.29),cream,.012);cube("Drawer pull",(x,y-.30,z),(.13,.045,.035),brass,.009)
def window(x,y,z,w,h):
    cube("Glazed opening",(x,y,z),(w,.055,h),glass,.014)
    for a in [-1,1]:
        cube("Window vertical trim",(x+a*w/2,y-.04,z),(.055,.09,h+.07),wood,.006)
        cube("Window horizontal trim",(x,y-.04,z+a*h/2),(w+.07,.09,.055),wood,.006)
    cube("Mullion",(x,y-.04,z),(.055,.08,h),wood,.006)
def shelf(x,y,z,w,n=9):
    cube("Shelf plank",(x,y,z),(w,.32,.065),wood,.012);books(x,y,z+.035,w*.92,n)
if kind=="environment":
    cube("Platform",(0,0,-.10),(5.0,4.4,.20),wood,.065)
    cube("Rear architectural wall",(0,2.08,1.75),(5,.16,3.5),cream if design in ("translation","digital","workshop") else ink,.025)
    cube("Side architectural wall",(-2.42,.66,1.75),(.16,2.75,3.5),sage if design in ("translation","digital","workshop") else olive,.025)
    # Six scene-specific furniture arrangements, not recolors of the first classroom/library.
    if design=="translation":
        window(1.35,1.96,2.22,1.45,1.65);desk("Bilingual workstation",.15,-.33,2.60,.85,.84,wood)
        monitor(-.47,-.25,1.29,.85);monitor(.53,-.25,1.29,.85)
        chair(.2,-1.02);cabinet(-1.65,1.25,.85,.83);shelf(-1.1,1.82,2.31,1.8,8)
        rug(.18,-.65,3,1.62);plant(1.77,1.52,0)
        book("Dictionary",1.12,-.54,.93,.44,.31,.09,olive)
        prop_locations=[(-.94,-.55,.90),(1.02,-.20,.90)]
    elif design=="lecture":
        # Tiered auditorium with rows of seats and a front lectern.
        for row in range(3):
            y=-1.42+row*.84;z=row*.14
            cube("Auditorium riser",(0,y,z/2+.022),(4.35,.78,z+.044),wood,.015)
            for x in [-1.42,-.47,.47,1.42]:
                cube("Lecture seat",(x,y,z+.37),(.62,.45,.10),sage,.025)
                cube("Lecture back",(x,y-.21,z+.63),(.62,.09,.45),olive,.025)
                rod("Seat support",(x,y,z+.04),(x,y,z+.32),.05,ink)
        cube("Stage",(0,1.52,.10),(4.35,.82,.20),wood,.025)
        cube("Lectern",(-1.26,1.52,.72),(.64,.50,1.05),ink,.045)
        cube("Projection screen",(.56,1.97,2.27),(2.72,.06,1.38),white,.018)
        for i in range(4):cube("Screen title line",(.45,1.925,2.67-i*.22),(1.7-i*.22,.018,.04),olive,.008)
        prop_locations=[(-1.26,1.50,1.26),(-.85,1.50,1.26)]
    elif design=="reading":
        arch("Reading niche",0,1.94,.45,2.6,2.85,brass);window(0,2.00,2.07,2.2,1.73)
        rug(.1,-.5,3.4,2.2)
        cube("Upholstered seat",(-.45,-.20,.52),(1.28,.92,.30),sage,.13);cube("Back cushion",(-.45,.23,1.04),(1.28,.27,.85),sage,.12)
        for x in [-1.10,.20]:cube("Chair arm",(x,-.20,.85),(.24,.90,.38),olive,.10)
        for x in [-.96,.06]:cube("Armchair feet",(x,-.10,.13),(.13,.65,.25),wood,.03)
        desk("Reading side table",.95,-.30,.72,.68,.60,wood)
        for i in range(3):book("Reading stack",.90,-.30,.665+i*.085,.44,.31,.055,[cream,olive,peach][i])
        rod("Floor lamp",(1.65,.65,0),(1.65,.65,2.04),.035,brass);ball("Lamp shade",(1.65,.65,2.04),(.25,.25,.22),cream)
        shelf(-1.35,1.77,1.14,1.25,6);shelf(-1.35,1.77,1.83,1.25,6);plant(1.75,1.39,0)
        prop_locations=[(.91,-.29,.93),(1.30,-.30,.67)]
    elif design=="digital":
        window(-1.15,1.96,2.37,1.50,1.46);desk("Data workstation",0,-.15,2.5,.83,.84,wood)
        monitor(-.53,-.02,1.30,.92,"data");monitor(.54,-.02,1.30,.92,"data")
        chair(0,-.81);cabinet(1.63,1.18,.85,.95);rug(0,-.5,3,1.6)
        cube("Wall analytics board",(1.12,1.92,2.36),(1.55,.06,1.25),white,.018)
        for i,h in enumerate([.3,.52,.41,.68]):cube("Wall chart",(0.57+i*.36,1.88,1.90+h/2),(.20,.02,h),[sage,olive,peach,ink][i],.008)
        plant(-1.82,1.25,0);prop_locations=[(-.95,-.40,.90),(.92,-.40,.90)]
    elif design=="workshop":
        desk("Central collaborative table",0,-.05,2.65,1.43,.83,wood)
        for x in [-.85,.85]:
            chair(x,-1.10);chair(x,.99)
        window(1.10,1.96,2.28,1.70,1.55)
        cube("Pin-up board",(-1.03,1.95,2.2),(2.1,.08,1.38),sage,.025)
        for i in range(6):
            x=-1.76+(i%3)*.68;z=1.92+(i//3)*.52;cube("Pinned sample paper",(x,1.89,z),(.49,.025,.40),cream if i%2 else white,.009);cube("Pin",(x,1.87,z+.15),(.05,.03,.05),peach,.008)
        for i in range(3):book("Workshop sample",-.85+i*.55,-.2,.91,.40,.29,.045,[sage,peach,olive][i])
        plant(-1.82,1.15,0);prop_locations=[(-.75,.35,.90),(.75,.35,.90)]
    elif design=="archive":
        arch("Archive entrance",1.4,1.95,0,1.25,3.15,brass);cabinet(-1.35,1.28,1.30,2.45);cabinet(.05,1.28,1.20,2.45)
        desk("Manuscript examination",.12,-.50,2.12,.95,.85,wood)
        # Separate manuscript pages with visible paper edges and a brass reading lens.
        for x in [-.24,.25]:
            cube("Manuscript leaf",(x,-.53,.92),(.44,.57,.019),cream,.005)
            for i in range(7):cube("Decorative manuscript rule",(x,-.72+i*.055,.933),(.34-(i%3)*.03,.009,.003),olive,.001)
        torus("Reading magnifier",(.62,-.51,1.01),.12,.018,brass)
        rod("Magnifier handle",(.71,-.43,1.01),(.88,-.27,1.01),.025,wood)
        chair(.12,-1.20);plant(1.85,.92,0);prop_locations=[(-.67,-.50,.90),(.83,-.63,.90)]
    else:raise ValueError(design)
    for o,loc in zip(sorted([o for o in keep if not o.parent],key=lambda x:x.name),prop_locations):
        # Transform existing packed model by bounding box, without reimport.
        bpy.context.view_layer.update()
        pts=[c.matrix_world@Vector(v) for c in o.children_recursive if c.type=="MESH" for v in c.bound_box]
        if pts:
            lo=Vector(tuple(min(p[i] for p in pts) for i in range(3)));hi=Vector(tuple(max(p[i] for p in pts) for i in range(3)))
            pivot=(lo+hi)/2;pivot.z=lo.z;o.location+=Vector(loc)-pivot
    target=Vector((0,.0,1.5));camera_pos=(6,-9,6.2)
    label={"translation":"Translation Studio","lecture":"University Lecture Hall","reading":"Literary Reading Nook","digital":"Digital Office","workshop":"Writing Workshop","archive":"Manuscript Archive"}[design]
    rig=None
else:
    # Eight distinct occupational character designs with individually modelled accessories.
    # Shared 17-bone topology enables reuse of actions; not eight new rig systems.
    exec(base[base.index("def character(origin):"):base.index("rig=character((-1.04")])
    rig=character((0,0,0));scene.frame_set(1);bpy.context.view_layer.update()
    rig.name="Waraqa / "+design
    def attach(o,b):
        bpy.context.view_layer.update();mw=o.matrix_world.copy();o.parent=rig;o.parent_type="BONE";o.parent_bone=b;bpy.context.view_layer.update();o.matrix_world=mw;bpy.context.view_layer.update()
    designs={
     "student":("Student",sage,skin,1.00,"swept","backpack"),
     "librarian":("Librarian",ink,skin2,1.05,"bun","glasses"),
     "translator":("Translator",cream,skin,1.02,"bob","headset"),
     "editor":("Editor",olive,skin2,1.07,"short","clipboard"),
     "lecturer":("Lecturer",ink,skin,1.09,"short","tie"),
     "poet":("Poet",peach,skin2,.97,"waves","scarf"),
     "designer":("Digital Designer",sage,skin,1.04,"swept","tablet"),
     "graduate":("Graduate",olive,skin2,1.03,"bun","cap")}
    label,coat,sk,scale,hair_style,accessory=designs[design]
    for o in [o for o in scene.objects if o.parent==rig and o.type=="MESH"]:
        if any(o.name.startswith(k) for k in ["Torso jacket","Sleeve","Shoulder joint","Elbow joint","Forearm sleeve"]):o.data.materials.clear();o.data.materials.append(coat)
        if any(o.name.startswith(k) for k in ["Head","Ear","Neck","Hand","Nose"]):o.data.materials.clear();o.data.materials.append(sk)
        if o.name.startswith("Hair crown"):
            o.hide_render=True;o.hide_viewport=True
        if o.name.startswith("Hair back") and hair_style in ("short","swept"):o.scale.y*=.72
    if hair_style=="bun":
        attach(ball("Smooth crown",(0,.03,1.83),(.241,.206,.14),hair),"head")
        attach(ball("Bun",(0,.18,1.91),(.115,.11,.12),hair),"head")
    elif hair_style=="bob":
        attach(ball("Bob crown",(0,.03,1.83),(.245,.207,.15),hair),"head")
        for side in [-1,1]:attach(ball("Bob side",(side*.195,.02,1.60),(.075,.15,.225),hair),"head")
    elif hair_style=="waves":
        for i in range(6):
            a=i*math.pi/5;attach(ball("Wavy hair",(.19*math.cos(a),-.035,1.77+.12*math.sin(a)),(.085,.155,.09),hair),"head")
    else:
        o=ball("Sculpted swept hair",(0,-.015,1.83),(.239,.209,.13),hair);o.rotation_euler.y=-.15 if hair_style=="swept" else 0;attach(o,"head")
    if accessory=="backpack":
        attach(cube("Canvas backpack",(0,.19,1.14),(.40,.22,.48),peach,.075),"spine")
        for side in [-1,1]:attach(rod("Backpack strap",(side*.18,-.175,1.36),(side*.18,-.175,.99),.025,peach),"spine")
    elif accessory=="glasses":
        for side in [-1,1]:attach(torus("Spectacle rim",(side*.079,-.205,1.70),.057,.008,brass,(math.pi/2,0,0)),"head")
        attach(rod("Spectacle bridge",(-.022,-.21,1.71),(.022,-.21,1.71),.007,brass),"head")
    elif accessory=="headset":
        for side in [-1,1]:attach(ball("Headphone cup",(side*.227,.025,1.69),(.055,.075,.10),ink),"head")
        for i in range(10):
            a=i*math.pi/10;b=(i+1)*math.pi/10;attach(rod("Headset band",(.23*math.cos(a),.025,1.69+.24*math.sin(a)),(.23*math.cos(b),.025,1.69+.24*math.sin(b)),.015,ink),"head")
    elif accessory in ("clipboard","tablet"):
        o=cube("Clipboard" if accessory=="clipboard" else "Tablet",(-.41,-.06,.70),(.24,.045,.33),wood if accessory=="clipboard" else ink,.022);attach(o,"hand.R")
        attach(cube("Paper" if accessory=="clipboard" else "Screen",(-.41,-.09,.70),(.20,.012,.28),white,.009),"hand.R")
    elif accessory=="tie":
        attach(cube("Tie",(0,-.185,1.20),(.052,.025,.24),peach,.012),"spine")
        attach(ball("Tie knot",(0,-.188,1.34),(.042,.022,.036),peach),"spine")
    elif accessory=="scarf":
        attach(torus("Scarf collar",(0,0,1.43),.094,.045,cream),"neck")
        attach(cube("Scarf end",(.08,-.19,1.23),(.105,.045,.34),cream,.028),"spine")
    elif accessory=="cap":
        attach(cube("Mortarboard",(0,0,1.96),(.48,.43,.045),ink,.012),"head")
        attach(rod("Tassel",(.20,-.13,1.98),(.22,-.15,1.77),.014,brass),"head")
        attach(ball("Tassel end",(.22,-.15,1.75),(.032,.025,.05),brass),"head")
    # Distinct garment silhouettes, not just color swaps. Keep limbs on original bones.
    if design=="student":
        attach(torus("Hood collar",(0,.025,1.38),.106,.041,sage),"neck")
    elif design=="librarian":
        for side in [-1,1]:
            attach(cube("Cardigan front panel",(side*.105,-.175,1.14),(.075,.035,.37),ink,.025),"spine")
    elif design=="translator":
        for side in [-1,1]:
            attach(cube("Blazer lapel",(side*.08,-.184,1.26),(.055,.035,.21),olive,.012),"spine")
        attach(rod("Microphone boom",(.24,-.06,1.65),(.11,-.23,1.58),.012,ink),"head")
    elif design=="editor":
        attach(cube("Editor vest",(0,-.173,1.15),(.26,.055,.31),ink,.045),"spine")
    elif design=="lecturer":
        for side in [-1,1]:
            attach(cube("Suit lapel",(side*.09,-.184,1.25),(.064,.032,.23),wood,.010),"spine")
        attach(cube("Pocket square",(.155,-.195,1.24),(.075,.016,.040),cream,.004),"spine")
    elif design=="poet":
        attach(torus("Rolled sweater collar",(0,0,1.38),.10,.035,peach),"neck")
    elif design=="designer":
        for side in [-1,1]:
            attach(rod("Overall strap",(side*.14,-.176,1.35),(side*.12,-.176,1.00),.027,ink),"spine")
        attach(cube("Overall bib",(0,-.18,1.06),(.28,.044,.22),ink,.022),"spine")
    elif design=="graduate":
        attach(cube("Graduation gown",(0,-.02,1.12),(.50,.29,.49),ink,.075),"spine")
        for side in [-1,1]:
            o=cube("Academic stole",(side*.10,-.19,1.20),(.075,.025,.35),peach,.014);o.rotation_euler.y=side*.17;attach(o,"spine")
    rig.scale=(scale,)*3;scene.frame_set(1);bpy.context.view_layer.update()
    cube("Studio plinth",(0,0,-.085),(1.35,1.10,.17),cream,.055)
    target=Vector((0,0,1.02));camera_pos=(1.75,-7,2.30)
    # Rig stays editable and original action is tested on two poses.
    def pose(f):
        scene.frame_set(f);bpy.context.view_layer.update();return tuple(round(v,6) for v in rig.pose.bones["hand.R"].matrix.translation)
    assert pose(1)!=pose(24)
    scene.frame_set(1)
def aim(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat("-Z","Y").to_euler()
bpy.context.view_layer.update()
bpy.ops.object.camera_add(location=camera_pos);cam=bpy.context.object;cam.data.type="ORTHO";aim(cam,target);scene.camera=cam
pts=[o.matrix_world@Vector(v) for o in scene.objects if o.type=="MESH" and not o.hide_render for v in o.bound_box]
rot=cam.rotation_euler.to_matrix();local=[rot.transposed()@(p-cam.location) for p in pts]
minx,maxx=min(p.x for p in local),max(p.x for p in local);miny,maxy=min(p.y for p in local),max(p.y for p in local)
cam.location+=rot@Vector(((minx+maxx)/2,(miny+maxy)/2,0))
cam.data.ortho_scale=max((maxx-minx)/(540/960),maxy-miny)*(1.12 if rig else 1.12)
cam.data.clip_end=500
bpy.ops.mesh.primitive_plane_add(size=70,location=(0,0,-.265));mesh(bpy.context.object,"Studio cyclorama",cream)
for name,offset,power,size,col in [("Key",(-3,-4,5),1100,4,(1,.90,.80)),("Fill",(4,-2,3),550,4,(.86,.95,1)),("Rim",(1,4,5),900,3,(1,.93,.82))]:
    bpy.ops.object.light_add(type="AREA",location=target+Vector(offset));o=bpy.context.object;o.name=name;o.data.energy=power;o.data.size=size;o.data.color=col;aim(o,target)
scene.world=bpy.data.worlds.new("Studio atmosphere");scene.world.use_nodes=True;scene.world.node_tree.nodes["Background"].inputs[0].default_value=(.48,.50,.44,1);scene.world.node_tree.nodes["Background"].inputs[1].default_value=.6
scene.render.engine="CYCLES";scene.cycles.samples=32;scene.cycles.use_denoising=False
scene.render.resolution_x=540;scene.render.resolution_y=960;scene.render.resolution_percentage=100;scene.render.fps=30;scene.render.image_settings.file_format="PNG";scene.view_settings.exposure=-.3
missing=[i.filepath for i in bpy.data.images if i.source=="FILE" and not i.packed_file and not pathlib.Path(bpy.path.abspath(i.filepath)).exists()]
assert not missing,missing
bpy.ops.file.pack_all();scene.frame_set(1);scene.render.filepath="//preview/"
bpy.ops.wm.save_as_mainfile(filepath=str(out/(design+".blend")))
for f in ([1,24] if rig else [1]):
    scene.frame_set(f);scene.render.filepath=str(out/f"pose-{f:02d}.png");bpy.ops.render.render(write_still=True)
report={"id":design,"label":label,"kind":kind,"mesh_count":sum(o.type=="MESH" for o in scene.objects),"bones":len(rig.data.bones) if rig else 0,"pose_change_verified":bool(rig),"missing_textures":missing,"size":[540,960],"style":"stylized academic miniature","license":"Original WaraqaOffice geometry and shared joint rig; existing Poly Haven CC0 props in environments only.","limitations":"Character is rigid jointed, not skin-weighted; pose stills are not final animation. Environment is miniature architecture, not a photorealistic room."}
(out/"report.json").write_text(json.dumps(report,indent=2))
print("PASS",json.dumps(report))
