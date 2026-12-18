"""Vijayawada clockwork miniature. Run in Blender 4.3+ background mode."""
import bpy
import math
import random
import sys
from pathlib import Path
from mathutils import Vector

out = Path(sys.argv[sys.argv.index('--')+1]).resolve()
out.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
s.name = 'Vijayawada | Krishna River'
s.render.engine = 'BLENDER_WORKBENCH'
s.render.resolution_x, s.render.resolution_y = (640,360)
s.render.resolution_percentage = 100
s.render.fps = 18
s.frame_start, s.frame_end = 1, 570
s.render.image_settings.file_format = 'PNG'
s.render.filepath = str(out/'frame-')
s.view_settings.view_transform = 'Standard'
sh = s.display.shading
sh.light,sh.studiolight_rotate_z = 'STUDIO', .3
sh.studio_light='paint.sl'
sh.color_type='MATERIAL'
sh.background_type,sh.background_color = 'WORLD', (.025,.029,.035)
s.world = bpy.data.worlds.new('Night')
s.world.color=(.018,.022,.027)
sh.show_shadows=True
sh.show_cavity=True
sh.cavity_type='BOTH'
sh.curvature_ridge_factor=1.6
sh.curvature_valley_factor=1.35
s.display.render_aa='FXAA'

def mat(n,c):
    m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);return m
wood=mat('Smoked walnut',(.135,.071,.032))
dark=mat('Blackened steel',(.068,.082,.09))
gold=mat('Aged brass',(.65,.33,.092))
rim=mat('Engraved gold',(.92,.60,.22))
sand=mat('Map vellum',(.62,.443,.25))
slate=mat('Rock stratum',(.28,.205,.14))
jade=mat('Carved river island',(.19,.36,.263))
water=mat('Krishna enamel',(.027,.22,.26))
ripple=mat('River etched line',(.13,.48,.47))
stone=mat('Barrage sandstone',(.74,.52,.28))
black=mat('Deep recesses',(.028,.045,.046))
leaf=mat('Patina foliage',(.105,.23,.16))
cream=mat('Title ivory',(.94,.79,.54))

def finish(o,n,m):
    o.name=n
    o.data.materials.append(m)
    return o
def box(n,xyz,dims,m,b=.035):
    bpy.ops.mesh.primitive_cube_add(size=1, location=xyz)
    o=bpy.context.object;o.dimensions=dims
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if b:
        f=o.modifiers.new('Machined edge','BEVEL');f.width=b;f.segments=2
    return finish(o,n,m)
def disk(n, xyz, radius, depth, m, vertices=64):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices,radius=radius,depth=depth,location=xyz)
    return finish(bpy.context.object,n,m)
def mesh(n,vs,fs,m):
    d=bpy.data.meshes.new(n);d.from_pydata(vs,[],fs);d.update()
    o=bpy.data.objects.new(n,d);s.collection.objects.link(o);return finish(o,n,m)
def strip(n,xy,width,z,m):
    v=[(x,y+sign*width/2,z) for x,y in xy for sign in (-1,1)]
    return mesh(n,v,[(i,i+2,i+3,i+1) for i in range(0,len(v)-2,2)],m)
def key(o,a,f):
    o.location.z=a
    o.keyframe_insert(data_path='location',index=2,frame=f)
def rise(o,start,end,delta):
    z=o.location.z; key(o,z-delta,start); key(o,z,end)
def gear(n,xy,z,rad,teeth,spin):
    # Annular tooth profile adapted from upstream template.py (MIT).
    v=[]; f=[]
    for i in range(teeth):
        for off,de in [(-.5,-.1),(-.31,-.1),(-.18,.08),(.18,.08),(.31,-.1)]:
            a=math.tau*(i+off)/teeth
            for r,h in [(rad*.48,0),(rad+de,0),(rad+de,.21),(rad*.48,.21)]:
                v.append((r*math.cos(a),r*math.sin(a),h))
    for i in range(0,len(v),4):
        j=(i+4)%len(v)
        for k in range(4):
            t=(k+1)%4;f.append((i+k,j+k,j+t,i+t))
    o=mesh(n,v,f,gold);o.data.flip_normals();o.location=(*xy,z)
    b=o.modifiers.new('Tooth bevel','BEVEL');b.width=.024;b.segments=2
    for frame,r in [(1,0),(570,spin*math.tau)]:
        o.rotation_euler.z=r;o.keyframe_insert(data_path='rotation_euler',index=2,frame=frame)
    for fc in o.animation_data.action.fcurves:
        for k in fc.keyframe_points:k.interpolation='LINEAR'
    return o

# Embossed map plate. Geography is diagrammatic, not to scale.
box('Walnut map case',(0,0,-.86),(22,13,1.06),wood,.27)
box('Brass rim',(0,0,-.29),(21.65,12.65,.18),gold,.12)
box('Engraved atlas surface',(0,0,-.135),(21.3,12.3,.2),sand,.10)
for x in (-10.45,10.45):
    for y in (-5.9,5.9): disk('Brass corner pin',(x,y,-.006),.11,.07,rim)
for i in range(-9,10):
    box('Border hatch',(i,-5.86,-.024),(.017,.19,.015),slate,0)
    box('Border hatch',(i,5.86,-.024),(.017,.19,.015),slate,0)
river=lambda x:.45*math.sin(x*.38)+.11*x
xy=[(i*.2,river(i*.2)) for i in range(-53,54)]
strip('Krishna River',xy,3.35,.004,water)
for k in range(-3,4):
    for j in range(6):
        strip('Engraved current',[(x,river(x)+k*.42+.045*math.sin(x*2+j)) for x in [(-9.9+j*3.44+i*.1) for i in range(28)]],.017,.012,ripple)

for x,y,rad,t,sp in [(-7.55,-3.55,1.02,17,1.2),(-5.98,-3.7,.68,12,-1.7),
                       (1.5,-3.25,1.2,20,-1.25),(3.24,-3.65,.69,12,2.08),
                       (7.15,2.25,.94,15,1.1),(8.69,2.15,.69,12,-1.38)]:
    disk('Clockwork well',(x,y,.005),rad+.16,.075,dark)
    gear('Exposed brass drive',(x,y),.05,rad,t,sp)
    disk('Axle',(x,y,.11),rad*.13,.24,black,24)

random.seed(45)
for i in range(105):
    x=random.uniform(-9,9);y=random.uniform(-5.25,5.25)
    if abs(y-river(x))<1.85 or (x>3.4 and y>1.55) or (y<-2.2 and (x<-4.6 or -.1<x<4.6)):continue
    h=random.uniform(.08,.29)
    box('Town block',(x,y,h/2),(random.uniform(.11,.35),random.uniform(.11,.33),h),random.choice([wood,slate,stone]),.012)

# Bhavani Island rises from a ring of enamel inside the river.
ix,iy=-5.4,river(-5.4)
for z,r,d,m in [(.12,1.0,.22,slate),(.24,.96,.18,jade),(.34,.88,.13,jade)]:
    island=disk('Bhavani Island layered bank',(ix,iy,z),r,d,m,48)
    island.scale.x=2.0;island.scale.y=.64;rise(island,17,62,.56)
for i in range(29):
    a=random.random()*math.tau;rho=random.random()**.5
    x=ix+1.60*rho*math.cos(a);y=iy+.47*rho*math.sin(a)
    h=random.uniform(.12,.24)
    trunk=disk('Island trunk',(x,y,.41+h/2),.024,h,wood,8)
    crown=disk('Island tree',(x,y,.45+h),random.uniform(.065,.115),.13,leaf,9)
    rise(trunk,19+i%8,64+i%8,.57);rise(crown,19+i%8,64+i%8,.57)

# Repeated piers and gates identify the barrage; bay count is stylized.
x=1.90; mid=river(x)
deck=box('Prakasam Barrage road deck',(x,mid,.71),(.42,4.3,.17),stone)
rise(deck,106,153,.85)
for i in range(15):
    y=mid-1.98+i*.281
    for name,dx,z,dims,m in [('Pier',0,.31,(.37,.105,.64),stone),
                              ('Gate face',-.15,.36,(.08,.18,.31),gold),
                              ('Parapet cap',.16,.845,(.09,.17,.10),rim)]:
        o=box('Barrage '+name,(x+dx,y,z),dims,m,.013)
        rise(o,94+i,128+i,.81)
for dx in (-.17,.17):
    o=box('Barrage parapet',(x+dx,mid,.84),(.047,4.26,.11),stone,.012)
    rise(o,106,153,.85)

# Indrakeeladri: faceted hill, processional steps, tiered gopuram and finials.
hx,hy=5.3,3.13
for i in range(8):
    z=.08+i*.12
    o=disk('Indrakeeladri carved contour',(hx+i*.035,hy+i*.028,z),1.9-i*.153,.29,jade if i%2 else slate,14)
    o.scale.y=.77
    o.rotation_euler.z=.15
for i in range(17):
    o=box('Hill approach step',(hx-.04,1.60+i*.071,.055+i*.052),(.47,.084,.12),stone,.012)
base=box('Temple terrace',(hx+.20,hy+.18,1.10),(2.27,1.48,.23),stone,.06)
rise(base,185,228,.74)
for dx in (-.82,.86):
    wall=box('Temple courtyard wall',(hx+.21+dx,hy+.26,1.33),(.15,1.20,.38),stone)
    rise(wall,191,229,.75)
front=hy-.15
for i in range(7):
    w=1.31-i*.141; z=1.39+i*.215; y=front+i*.046
    a=box('Gopuram tier '+str(i+1),(hx,y,z),(w,.69-i*.052,.22),stone,.043)
    c=box('Gopuram cornice',(hx,y,z+.092),(w+.14,.75-i*.052,.055),rim,.017)
    rise(a,187+i*3,223+i*3,.76);rise(c,187+i*3,223+i*3,.76)
    if i:
        for dx in [-w*.27,0,w*.27]:
            o=box('Gopuram pilaster',(hx+dx,y-.31+i*.026,z),(.06,.07,.15),gold,.012)
            rise(o,187+i*3,223+i*3,.76)
d=box('Temple entrance',(hx,front-.351,1.40),(.33,.03,.34),black,.008)
rise(d,192,229,.76)
for dx in (-.22,0,.22):
    o=disk('Temple finial',(hx+dx,front+.28,2.88),.062,.25,rim,14)
    rise(o,205,251,.75)
for xyz,dims in [((hx+.62,hy+.62,1.58),(.78,.64,.75)),((hx+.62,hy+.62,2.00),(.86,.70,.12))]:
    o=box('Temple sanctuary',xyz,dims,stone,.07);rise(o,198,239,.76)

# Durgamma Varadhi: streamlined double roadway and independently lifted spans.
vx=7.55
for i in range(7):
    y=-.98+i*.57
    xx=vx+(y-.8)*.30
    for z,dims,m in [(.22,(.53,.22,.49),slate),(.54,(.73,.29,.15),stone),(.65,(.84,.59,.17),dark)]:
        o=box('Varadhi span or pier',(xx,y,z),dims,m,.045)
        o.rotation_euler.z=-.29
        rise(o,276+i*5,306+i*5,.65)
    for off in (-.34,.34):
        o=box('Varadhi brass guardrail',(xx+off,y,.77),(.05,.59,.12),rim,.014)
        o.rotation_euler.z=-.29
        rise(o,276+i*5,306+i*5,.65)
    o=box('Varadhi lane divider',(xx,y,.744),(.032,.41,.012),cream,0)
    o.rotation_euler.z=-.29
    rise(o,276+i*5,306+i*5,.65)

# Campus vignettes are symbolic miniatures, not surveyed facade replicas.
def campus(label,x,y,start,clinical):
    def piece(name,dx,dy,z,dim,material,offset=0):
        o=box(label+' | '+name,(x+dx,y+dy,z),dim,material,.022)
        rise(o,start+offset,start+35+offset,.67)
        return o
    piece('Site plate',0,0,.16,(2.65,1.63,.24),dark)
    piece('Forecourt',0,-.21,.28,(2.52,1.45,.10),jade)
    piece('Entrance avenue',0,-.62,.34,(.37,.55,.035),stone,4)
    if clinical:
        piece('Academic wings',0,.21,.62,(2.11,.73,.64),stone,7)
        piece('Central tower',0,.18,.88,(.69,.83,1.13),stone,11)
        piece('Cornice',0,.18,1.46,(.80,.96,.10),rim,11)
        piece('Entrance portal',0,-.262,.53,(.36,.027,.33),black,11)
        for side in (-1,1):
            for k in range(4):
                for z in (.55,.77):
                    piece('Recessed window',side*(.42+.17*k),-.164,z,(.097,.023,.105),water,8)
        piece('Entrance canopy',0,-.37,.76,(.72,.35,.105),gold,11)
    else:
        for side in (-1,1):
            piece('Engineering wing',side*.84,.05,.66,(.54,1.05,.68),stone,8)
            piece('Wing fascia',side*.84,.05,1.02,(.63,1.13,.11),gold,8)
            for k in range(5):
                piece('Wing glass bay',side*.84,-.49,.45+.10*k,(.39,.02,.047),water,8)
        piece('Rear cross wing',0,.51,.68,(1.62,.38,.72),stone,12)
        piece('Courtyard pool',0,.03,.35,(.48,.63,.04),water,10)
        piece('Entry beam',0,-.57,.73,(.97,.14,.15),gold,13)
        for dx in (-.43,.43):
            piece('Entry column',dx,-.57,.53,(.12,.13,.40),stone,13)
    for side in (-1,1):
        for k in range(3):
            xx=x+side*(.39+k*.19)
            tree=disk(label+' | Tree',(xx,y-.65,.42),.08,.14,leaf,10)
            rise(tree,start+13,start+50,.62)

campus('Dr. NTR University of Health Sciences',8.45,4.52,352,True)
campus('V.R. Siddhartha Engineering College',8.25,-3.79,432,False)

# Camera cuts, with editable Blender timeline markers.
def shot(name, start, end, eye0, eye1, look0, look1, lens):
    data=bpy.data.cameras.new(name);cam=bpy.data.objects.new(name,data);s.collection.objects.link(cam)
    data.lens=lens
    for f,eye,focus in [(start,eye0,look0),(end,eye1,look1)]:
        cam.location=eye;cam.rotation_euler=(Vector(focus)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
        cam.keyframe_insert(data_path='location',frame=f);cam.keyframe_insert(data_path='rotation_euler',frame=f)
    mark=s.timeline_markers.new(name,frame=start);mark.camera=cam
    return cam
a=shot('I. Bhavani Island',1,89,(-10.8,-11.4,9.2),(-7.8,-7.1,6.2),(-5.1,-.7,.0),(-5.45,-.6,.31),45)
shot('II. Prakasam Barrage',90,179,(-2.3,-7.0,6.6),(5.9,-6.7,5.0),(1.5,.3,.21),(1.9,.7,.48),48)
shot('III. Indrakeeladri',180,269,(1,-4.0,5.8),(8.45,-2.9,4.9),(5.38,2.85,1.25),(5.55,3.0,1.71),50)
shot('IV. Kanaka Durga Varadhi',270,349,(4.4,-5.8,5.8),(10.7,-4.5,4.6),(7.65,.53,.2),(7.6,.95,.61),50)
shot('V. Dr. NTR University',350,429,(5.9,-.95,5.15),(10.0,-.31,4.18),(8.45,4.45,.52),(8.45,4.51,.73),49)
shot('VI. V.R. Siddhartha',430,509,(5.2,-8.51,5.1),(10.8,-8,4.41),(8.23,-3.73,.42),(8.24,-3.72,.52),49)
shot('VII. Vijayawada',510,570,(.25,-22.5,24.5),(1.4,-24.1,25.9),(0,-.7,.2),(0,-.7,.2),47)
s.camera=a
s.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Vijayawada.blend'))
if '--render' in sys.argv:
    bpy.ops.render.render(animation=True)
elif '--test' in sys.argv:
    for f in [65,145,248,326,405,485,544]:
        s.frame_set(f);s.render.filepath=str(out/('test-%03d.png'%f));bpy.ops.render.render(write_still=True)
