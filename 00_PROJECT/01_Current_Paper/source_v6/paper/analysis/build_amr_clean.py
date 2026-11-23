import bpy, math, os, sys, random, json
from mathutils import Vector
from math import pi, sin, cos
random.seed(12)
ROOT=os.path.dirname(os.path.abspath(__file__))
OUT=os.path.join(ROOT,'final_png'); os.makedirs(OUT,exist_ok=True)
PREVIEW='--preview' in sys.argv
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
S=bpy.context.scene

def mat(name,color,metal=0,rough=.4):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    m.node_tree.nodes.clear(); p=m.node_tree.nodes.new('ShaderNodeBsdfPrincipled'); out=m.node_tree.nodes.new('ShaderNodeOutputMaterial'); m.node_tree.links.new(p.outputs['BSDF'],out.inputs['Surface']); p.inputs['Base Color'].default_value=(*color,1)
    p.inputs['Metallic'].default_value=metal; p.inputs['Roughness'].default_value=rough
    if metal<.2: p.inputs['Specular IOR Level'].default_value=.12 if max(color)<.1 else .24
    return m
black=mat('Black acrylic edges',(0.004,.006,.009),0,.32)
rubber=mat('Black tire rubber',(.017,.022,.028),0,.65)
treadmat=mat('Tire tread',(.022,.027,.033),0,.64)
steel=mat('Machined steel',(.50,.56,.61),.83,.24)
alum=mat('Aluminium',(.61,.65,.69),.75,.29)
darkmetal=mat('Dark steel',(.13,.16,.18),.8,.32)
blue=mat('Blue chrome rims',(.025,.28,.49),.86,.19)
ivory=mat('Nylon caster',(.76,.77,.70),0,.35)
paper=mat('White fiducial paper',(.94,.94,.92),0,.65)
ink=mat('Black marker ink',(.001,.0015,.002),0,.85)
ink.node_tree.nodes.get('Principled BSDF').inputs['Specular IOR Level'].default_value=0
kraft=mat('Protective film on acrylic',(.50,.47,.36),0,.76)
pcb=mat('PCB solder mask',(.023,.13,.075),.12,.39)
pcbblue=mat('Power PCB blue',(.018,.075,.19),.15,.36)
green=mat('Green terminal blocks',(.065,.38,.10),0,.42)
terminalblue=mat('Blue screw terminals',(.025,.20,.55),0,.4)
chip=mat('Electronic packages',(.013,.017,.021),0,.5)
gold=mat('Gold headers',(.65,.45,.12),.75,.28)
copper=mat('Copper inductor',(.53,.24,.07),.8,.24)
red=mat('Red wire',(.56,.022,.015),0,.4)
yellow=mat('Yellow wire',(.79,.56,.018),0,.42)
wireblue=mat('Blue wire',(.016,.13,.48),0,.42)
wiregreen=mat('Green wire',(.018,.36,.21),0,.44)
white=mat('White wire',(.81,.82,.78),0,.43)
purple=mat('Violet wire',(.23,.058,.43),0,.44)
orange=mat('Orange wire',(.73,.24,.046),0,.44)
xt=mat('Yellow power connector',(.73,.48,.047),0,.4)
carbon=mat('Battery end wrap',(.025,.031,.041),.08,.5)
carbon2=mat('Battery woven highlights',(.065,.075,.09),.12,.47)
def assign(o,m): o.data.materials.append(m); return o
def bevel(o,b=.6,segs=3):
    if b:
        mod=o.modifiers.new('Manufactured edge radius','BEVEL'); mod.width=b; mod.segments=segs
        mod=o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
    return o
def box(n,p,d,m,b=.6):
    dx,dy,dz=[v/2 for v in d]
    vv=[(-dx,-dy,-dz),(-dx,-dy,dz),(-dx,dy,-dz),(-dx,dy,dz),(dx,-dy,-dz),(dx,-dy,dz),(dx,dy,-dz),(dx,dy,dz)]
    ff=[(0,4,6,2),(1,3,7,5),(0,1,5,4),(2,6,7,3),(0,2,3,1),(4,5,7,6)]
    me=bpy.data.meshes.new(n); me.from_pydata(vv,[],ff); me.update()
    o=bpy.data.objects.new(n,me); bpy.context.collection.objects.link(o); o.location=p
    assign(o,m); bevel(o,b); return o
def cyl(n,p,r,depth,m,axis='Z',verts=48,b=.25):
    vv=[(r*cos(2*pi*i/verts),r*sin(2*pi*i/verts),z) for z in [-depth/2,depth/2] for i in range(verts)]
    ff=[tuple(reversed(range(verts))),tuple(range(verts,verts*2))]+[(i,(i+1)%verts,(i+1)%verts+verts,i+verts) for i in range(verts)]
    me=bpy.data.meshes.new(n); me.from_pydata(vv,[],ff); me.update()
    o=bpy.data.objects.new(n,me); bpy.context.collection.objects.link(o); o.location=p
    if axis=='X': o.rotation_euler[1]=pi/2
    if axis=='Y': o.rotation_euler[0]=pi/2
    assign(o,m); bevel(o,b,2)
    for f in o.data.polygons: f.use_smooth=(len(f.vertices)==4)
    return o
def torus(n,p,major,minor,m,axis='Z'):
    vv=[]; ff=[]
    for i in range(64):
        a=2*pi*i/64
        for j in range(10):
            b=2*pi*j/10; vv.append(((major+minor*cos(b))*cos(a),(major+minor*cos(b))*sin(a),minor*sin(b)))
    for i in range(64):
        for j in range(10): ff.append((i*10+j,((i+1)%64)*10+j,((i+1)%64)*10+(j+1)%10,i*10+(j+1)%10))
    me=bpy.data.meshes.new(n); me.from_pydata(vv,[],ff); me.update()
    o=bpy.data.objects.new(n,me); bpy.context.collection.objects.link(o); o.location=p
    if axis=='X': o.rotation_euler[1]=pi/2
    if axis=='Y': o.rotation_euler[0]=pi/2
    assign(o,m)
    for f in o.data.polygons: f.use_smooth=True
    return o
def cable(n,pts,r,m,poly=False):
    cu=bpy.data.curves.new(n,'CURVE'); cu.dimensions='3D'; cu.resolution_u=16; cu.bevel_depth=r; cu.bevel_resolution=3
    sp=cu.splines.new('POLY' if poly else 'BEZIER')
    if poly:
        sp.points.add(len(pts)-1)
        for v,p in zip(sp.points,pts): v.co=(*p,1)
    else:
        sp.bezier_points.add(len(pts)-1)
        for v,p in zip(sp.bezier_points,pts): v.co=p; v.handle_left_type='AUTO'; v.handle_right_type='AUTO'
    ob=bpy.data.objects.new(n,cu); bpy.context.collection.objects.link(ob); assign(ob,m); return ob
def bar(n,a,b,r,m):
    a=Vector(a); b=Vector(b); ob=cyl(n,(a+b)/2,r,(b-a).length,m)
    ob.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler(); return ob
def bolt(x,y,z,m=steel,r=3):
    cyl('Washer',(x,y,z),r*1.3,.8,m,b=.1)
    cyl('Socket cap screw',(x,y,z+2),r,3.4,m,verts=32,b=.35)
    cyl('Hex socket',(x,y,z+3.76),r*.49,.13,chip,verts=6,b=0)
def plate(n,z):
    o=box(n,(0,0,z),(280,420,5),black,3)
    # Accurate rounded outline in XY, retaining a thin acrylic edge.
    o.modifiers[0].width=2.3
    return o

# Three photographed acrylic decks.  Positive Y is the caster end (front).
base=plate('Lower chassis with wheel recesses',82.5)
for x in [-140,140]:
    cut=box('Wheel recess cutter',(x,-133,82),(57,111,25),black,0)
    md=base.modifiers.new('Wheel clearance','BOOLEAN'); md.operation='DIFFERENCE'; md.object=cut
    bpy.context.view_layer.objects.active=base; bpy.ops.object.modifier_apply(modifier=md.name); bpy.data.objects.remove(cut,do_unlink=True)
basefilm=box('Lower protective paper',(0,0,85.08),(278,418,.16),kraft,.02)
for x in [-140,140]:
    cut=box('Film cutout',(x,-133,85),(58,112,5),black,0)
    md=basefilm.modifiers.new('Wheel clearance','BOOLEAN'); md.operation='DIFFERENCE'; md.object=cut
    bpy.context.view_layer.objects.active=basefilm; bpy.ops.object.modifier_apply(modifier=md.name); bpy.data.objects.remove(cut,do_unlink=True)
plate('Middle shelf',180)
box('Middle protective film',(0,0,182.58),(278,418,.16),kraft,.02)
plate('Top black acrylic fiducial deck',347)
# Printed paper on the middle deck: retain visible red guide lines, simplify vendor print.
printred=mat('Muted red printing',(.32,.09,.072),0,.8)
for y in [-108,115]: box('Protective film printed line',(0,y,182.69),(277,.48,.015),printred,0)
box('Protective film center line',(0,0,182.69),(.48,417,.015),printred,0)
# Four tie rods and cylindrical spacer sleeves.
for x in [-119,119]:
    for y in [-184,184]:
        cyl('Lower black tie rod',(x,y,131.5),2.6,94, darkmetal)
        for z in [87,175.5]: cyl('Lower hex nut',(x,y,z),5,4,black,verts=6,b=.25)
        cyl('Upper threaded stud',(x,y,267),2.8,169,steel)
        cyl('Cylindrical spacer sleeve',(x,y,205),4.8,44,alum)
        # A real helix provides legible threads in the final orthographic images.
        pts=[]
        for i in range(2101):
            z=225+i*126/2100; a=i*2*pi/22
            pts.append((x+2.92*cos(a),y+2.92*sin(a),z))
        cable('Thread ridge',pts,.27,steel,True)
        for z in [340,350.5]: cyl('Upper hex nut',(x,y,z),4.7,3.6,steel,verts=6,b=.2)
        bolt(x,y,353,r=3.5)

# Fiducial artwork transcribed from the near-overhead reference (image 16).
box('Fiducial white paper',(0,0,349.58),(277,304,.18),paper,.05)
box('Fiducial black square',(0,0,349.69),(240,240,.025),ink,0)
bits=[[1,1,0,0,0,0],[0,0,0,0,1,0],[1,1,0,0,1,1],[0,1,1,1,0,0],[1,1,1,0,1,0],[1,0,0,1,0,0]]
for row in range(6):
    for col in range(6):
        if bits[row][col]: box('Fiducial white cell',( (col-2.5)*30,(2.5-row)*30,349.71),(30.01,30.01,.018),paper,0)
box('Small black fastening patch',(0,184,349.62),(53,36,.3),rubber,.4)
for x in [-38,38]: cyl('Top small mounting hole',(x,184,349.6),1.8,.15,chip,b=0)

# Two rear drive wheels, transverse shafts and DC geared motors.
for sign in [-1,1]:
    x=sign*127; y=-133; z=50
    cyl('Drive tire',(x,y,z),49.5,31,rubber,'X',96,3)
    # Individual tread blocks arranged as a fine chevron pattern.
    for j in range(48):
        a=2*pi*j/48
        for k in [-1,0,1]:
            aa=a+abs(k)*.026
            ob=box('Chevron tire tread',(x+k*9.1,y+49.35*sin(aa),z+49.35*cos(aa)),(8.2,4.6,1.4),treadmat,.55)
            ob.rotation_euler=( -aa,0, k*.30)
    for side in [-1,1]:
        fx=x+side*15.1
        cyl('Recessed black wheel face',(fx,y,z),39,1.6,chip,'X',64,.3)
        torus('Blue rim lip',(fx+side*.9,y,z),39,1.6,blue,'X')
        torus('Polished rim highlight',(fx+side*1.2,y,z),37.1,.55,steel,'X')
        for j in range(10):
            a=j*2*pi/10
            for offset in [-.055,.055]:
                bar('Split alloy spoke',(fx+side*1.2,y+9*sin(a),z+9*cos(a)),(fx+side*1.2,y+36*sin(a+offset),z+36*cos(a+offset)),1.05,blue)
                bar('Spoke polished edge',(fx+side*1.9,y+11*sin(a),z+11*cos(a)),(fx+side*1.9,y+35*sin(a+offset),z+35*cos(a+offset)),.36,steel)
        cyl('Blue hub',(fx+side*2,y,z),8.5,3,blue,'X',48,.6)
        cyl('Axle cap',(fx+side*4,y,z),4.2,1.2,darkmetal,'X',32,.4)
        for j in range(5):
            a=j*2*pi/5; cyl('Wheel lug',(fx+side*4,y+6*cos(a),z+6*sin(a)),.8,1,steel,'X',16,.1)
    cyl('Motor gearhead',(sign*98,y,z),18,28,darkmetal,'X')
    cyl('DC motor body',(sign*63,y,z),17,42,alum,'X',48,1)
    cyl('Encoder rear cover',(sign*39,y,z),16,9,chip,'X',48,.8)
    box('Motor saddle bracket',(sign*85,y,74),(38,38,5),steel,1)
    for yy in [y-15,y+15]: bolt(sign*85,yy,85.4,r=2.3)
    for k in range(6):
        color=[red,chip,wireblue,wiregreen,yellow,white][k]
        cable('Motor encoder harness',[(sign*35,y+k*.8,50),(sign*23,y-8,46),(sign*40,-195,45+k*1.1),(sign*93,-221,53+k),(sign*108,-170,104),(sign*77,-74,113+k)],.65,color)

# Exactly two front swivel casters, confirmed by the underside photographs.
for x in [-83,83]:
    y=140
    box('Caster black support block',(x,y,67),(65,70,26),black,1.3)
    box('Caster zinc mounting plate',(x,y,52.2),(43,47,3),steel,3)
    for dx in [-15,15]:
        for dy in [-17,17]: bolt(x+dx,y+dy,53.9,r=2)
    cyl('Caster swivel bearing',(x,y,47),16,7,steel)
    torus('Caster swivel ring',(x,y,44),12,1.5,darkmetal)
    # Trailing wheel offset and two sheet metal fork cheeks.
    for dx in [-10.7,10.7]:
        bar('Caster fork',(x+dx,y,44),(x+dx,y+12,17),3.2,steel)
        cyl('Caster axle head',(x+dx,y+12,17),4,2.4,steel,'X')
    cyl('Caster nylon wheel',(x,y+12,17),16,17,ivory,'X',64,2.1)
    for dx in [-8.7,8.7]: cyl('Caster wheel hub',(x+dx,y+12,17),6.5,1.3,alum,'X',32,.2)

# Lower front tray and visible tilted module carriers.
for x in [-107,107]: box('Front tray side rail',(x,113,92),(7,128,10),black,1)
for y in [56,173]: box('Front tray cross rail',(0,y,92),(216,7,10),black,1)
box('Front electronics carrier',(0,116,90),(197,112,5),black,1)
for x in [-66,66]:
    ob=box('Tilted black module',(x,102,112),(44,57,2),pcbblue,.7); ob.rotation_euler[0]=math.radians(48)
    ob=box('Module package',(x,100,116),(22,20,5),chip,.8); ob.rotation_euler[0]=math.radians(48)
    for xx in [-18,18]:
        for j in range(8): cyl('Module header pin',(x+xx,84+j*3,108+(j-4)*2),.5,5,gold,verts=8,b=0)
bar('Short black antenna',(-70,76,111),(-70,55,154),3.1,chip)
box('Central front module',(0,120,103),(24,52,5),pcb,.6)
cyl('Visible brass connector',(-37,139,104),5,9,gold,'Y',32,.4)

# Central controller, daughter board and two green terminal tiers along each side.
controller_before=set(bpy.context.scene.objects)
box('Controller support',(0,13,97),(179,162,13),chip,1)
box('Main controller PCB',(0,13,106),(183,165,1.8),pcb,.5)
box('Controller daughter PCB',(0,12,122),(70,142,1.6),pcb,.4)
box('Main MCU',(0,7,125),(19,19,2.5),chip,.5)
for x in [-28,28]:
    box('Daughter board header',(x,12,119),(3.5,130,5),chip,.3)
    for j in range(32): cyl('Gold pin',(x,-48+j*3.9,124),.45,4,gold,verts=8,b=0)
for sign in [-1,1]:
    for z in [103,117]:
        box('Terminal strip',(sign*87,14,z),(16,148,12),green,.7)
        for j in range(22):
            y=-56+j*6.5
            box('Terminal wire opening',(sign*95.1,y,z-.8),(.25,3.9,3.7),chip,.15)
            cyl('Terminal screw',(sign*88,y,z+6.1),1.6,.3,steel,verts=20,b=.1)
            box('Screw slot',(sign*88,y,z+6.31),(.5,2.5,.1),darkmetal,0)
    for y in [-43,28,59]:
        box('Controller IC',(sign*54,y,110),(17,17,3),chip,.4)
        for k in range(6):
            for xx in [-10,10]: box('IC leads',(sign*54+xx,y-6+k*2.3,109),(3,.65,.5),steel,.05)
for x in [-59,-32,35,62]:
    cyl('Electrolytic capacitor',(x,-53,115),3.7,12,chip,verts=32,b=.3)
    cyl('Capacitor metal top',(x,-53,121.1),3.2,.2,alum,verts=32,b=0)
box('USB connector',(3,82,126),(13,14,7),steel,.6)
box('USB opening',(3,89.1,126),(9,.2,4),chip,.2)
for x in [-43,44]:
    for y in [-12,38]:
        box('PCB small passive',(x,y,108.5),(4.5,2,1.1),ivory,.2)
        for xx in [-2.1,2.1]: box('Solder joint',(x+xx,y,108.5),(.6,2.2,1.2),steel,.05)

for ob in set(bpy.context.scene.objects)-controller_before: ob.location.z+=25
bpy.data.objects['Controller support'].location.z=126.5
bpy.data.objects['Controller support'].dimensions.z=3
for x in [-73,73]:
    for y in [-53,79]: cyl('Controller mounting spacer',(x,y,106),3,39,black,verts=24,b=.3)

# Rear rectangular battery / power enclosure with ribbed aluminium cover and wrapped ends.
box('Rear power enclosure',(0,-159,116),(177,65,58),carbon,2)
box('Ribbed metal front face',(0,-192,116),(159,2.5,53),alum,.8)
for z in [94,104,114,124,134]: box('Enclosure horizontal rib',(0,-194,z),(160,3.5,3.1),steel,.6)
box('Power case top',(0,-158,145),(163,64,1.4),alum,.8)
for sign in [-1,1]:
    for j in range(11):
        for k in range(8):
            ob=box('Woven end wrap',(sign*89,-187+j*5.3,92+k*6),( .45,4.3,4.8),carbon2 if (j+k)%2==0 else carbon,.15)
box('White securing tape',(65,-194.3,116),(15,1.2,57),white,.3)
box('White tape upper return',(65,-163,146.4),(15,63,.5),white,.1)
# DC converter board seen above the rear pack.
box('DC converter PCB',(0,-157,151),(123,58,1.8),pcbblue,.6)
for x in [-52,52]:
    for y in [-179,-137]:
        cyl('Converter mounting washer',(x,y,152.1),2.7,.6,steel,verts=24,b=.1)
for x in [-44,43]:
    box('Converter blue terminal',(x,-174,158),(18,11,12),terminalblue,.6)
    for xx in [-4,4]: cyl('Converter screw',(x+xx,-174,164.2),2,.5,steel,verts=20,b=.1)
for x in [-36,35]:
    box('Power transistor',(x,-142,164),(14,5,21),chip,.6)
    cyl('Transistor screw',(x,-145,169),2.6,1,steel,'Y',24,.2)
torus('Toroidal inductor core',(0,-146,159),9,3,chip,'Y')
for j in range(22):
    a=j*2*pi/22
    pts=[]
    for k in range(13):
        b=k*2*pi/12
        pts.append(((9+3.4*cos(b))*cos(a),-146+3.4*sin(b),159+(9+3.4*cos(b))*sin(a)))
    cable('Copper inductor winding',pts,.5,copper,True)
box('White ceramic resistor',(0,-178,159),(32,8,9),ivory,.8)
box('Converter display housing',(-17,-161,156),(31,14,5),chip,.5)
for dig in range(3):
    x=-27+dig*10
    for dx,dy,ww,hh in [(0,-4,5,.6),(0,0,5,.6),(0,4,5,.6),(-2.5,-2,.6,3),(-2.5,2,.6,3),(2.5,-2,.6,3),(2.5,2,.6,3)]:
        box('Unlit seven segment',(x+dx,-161+dy,158.6),(ww,hh,.1),alum,0)

# Multicolour signal harnesses: simplified routes matching the photographs.
colors=[white,purple,yellow,orange,red,chip,wiregreen,wireblue,white,wiregreen]
for sign in [-1,1]:
    for j,m in enumerate(colors):
        y=-45+j*12
        endy=100+j*4 if j<5 else -136+(j-5)*6
        low=77 if j<3 else 100+j%3*3
        pts=[(sign*96,y,133+(j%2)*12),(sign*(112+j%3*4),y+12,117),(sign*(128+(j%4)*5),35+(j-4)*16,low),(sign*119,endy,107),(sign*(68+(j%3)*8),endy-10,113)]
        cable('Loose signal jumper',pts,.82,m)
        box('Jumper connector',(sign*97,y,133+(j%2)*12),(8,3,3),chip,.35)
# Thick red/black power pair and a yellow connector, visible at the drive end.
for k,m in enumerate([red,chip]):
    cable('Battery power lead',[(83,-169,132-k*6),(113,-184,114-k*6),(150,-217,89-k*5),(170,-226,88-k*5)],2.7,m)
box('XT style power plug',(171,-226,84),(20,15,15),xt,2)
for x in [167,175]:
    cyl('Power plug contact',(x,-233.6,84),2.2,.4,gold,'Y',24,.1)
    cyl('Power plug aperture',(x,-233.9,84),1.4,.2,chip,'Y',24,0)
for k,m in enumerate([red,chip]):
    cable('Converter supply lead',[(44+k*7,-174,160),(78,-178,151-k*5),(113,-153,120-k*5),(111,-103,91),(90,-91,107)],2.1,m)

# Small visible fixing points, holes and standoffs.
for x in [-18,18]: cyl('Front deck mounting hole',(x,195,85.2),2,.2,chip,b=0)
for x in [-100,100]:
    for y in [65,166]: bolt(x,y,97,r=2.3)

# Publication model: omit external wiring and its loose cable-end connectors.
# Keep plates, wheels, casters, battery enclosure, PCBs, terminals, motor bodies,
# threaded supports and the inductor component unchanged.
removed=[]
prefixes=('Motor encoder harness','Loose signal jumper','Battery power lead',
          'Converter supply lead','XT style power plug','Power plug contact',
          'Power plug aperture','Jumper connector')
for ob in list(bpy.context.scene.objects):
    if ob.name.startswith(prefixes):
        removed.append(ob.name)
        bpy.data.objects.remove(ob,do_unlink=True)
with open(os.path.join(ROOT,'removed_objects.json'),'w',encoding='utf-8') as audit:
    json.dump({'source':'amr_render/build_amr.py','removed_objects':removed,
               'purpose':'Simplified publication rendering without external wiring'},audit,indent=2)
assert not any(ob.name.startswith(prefixes) for ob in bpy.context.scene.objects)
print('REMOVED_EXTERNAL_WIRING_OBJECTS',len(removed),flush=True)

# Scale all model geometry from millimetres to metres for physically based rendering.
model=list(bpy.context.scene.objects)
for ob in model: ob.location*=.001; ob.scale*=.001
S.unit_settings.system='METRIC'; S.unit_settings.length_unit='MILLIMETERS'
S.render.engine='CYCLES'
S.cycles.samples=32 if PREVIEW else 144
S.cycles.use_denoising=True
S.cycles.adaptive_threshold=.04 if PREVIEW else .012
S.cycles.max_bounces=8
try:
    pref=bpy.context.preferences.addons['cycles'].preferences
    pref.compute_device_type='CUDA'; pref.get_devices()
    for dev in pref.devices: dev.use=dev.type=='CUDA'
    S.cycles.device='GPU'
    print('CYCLES_DEVICES',[(d.name,d.type,d.use) for d in pref.devices],flush=True)
except Exception as e: print('GPU fallback',e,flush=True)
S.world.use_nodes=True; S.world.node_tree.nodes.clear(); bg=S.world.node_tree.nodes.new('ShaderNodeBackground'); wo=S.world.node_tree.nodes.new('ShaderNodeOutputWorld'); S.world.node_tree.links.new(bg.outputs[0],wo.inputs[0]); bg.inputs[0].default_value=(1,1,1,1); bg.inputs[1].default_value=.3
S.render.film_transparent=True
S.render.use_compositing=False
# Composite the transparent world onto pure white, avoiding grey backgrounds.
tree=bpy.data.node_groups.new('White background compositing','CompositorNodeTree'); S.compositing_node_group=tree
rl=tree.nodes.new('CompositorNodeRLayers'); over=tree.nodes.new('CompositorNodeAlphaOver'); over.inputs[1].default_value=(1,1,1,1)
tree.links.new(rl.outputs['Image'],over.inputs[2]); tree.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor'); comp=tree.nodes.new('NodeGroupOutput'); tree.links.new(over.outputs[0],comp.inputs[0])
def area(n,loc,power,size):
    bpy.ops.object.light_add(type='AREA',location=loc); ob=bpy.context.object; ob.name=n; ob.data.energy=power; ob.data.shape='DISK'; ob.data.size=size
    ob.rotation_euler=(Vector((0,0,.16))-ob.location).to_track_quat('-Z','Y').to_euler()
area('Large soft key',(.55,.65,.9),25,.7)
area('Fill softbox',(-.65,.1,.55),15,.6)
area('Rear metal rim light',(.1,-.7,.85),28,.55)
S.view_settings.view_transform='AgX'
S.render.resolution_x=S.render.resolution_y=1000 if PREVIEW else 3200
S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG'; S.render.image_settings.color_mode='RGBA'; S.render.image_settings.color_depth='8'
S.render.image_settings.compression=25
S.render.threads_mode='AUTO'
bpy.ops.object.camera_add(); camera=bpy.context.object; camera.name='Orthographic technical camera'; camera.data.type='ORTHO'; camera.data.lens=50; S.camera=camera
views={
 '01_isometric':((.8,.8,.977),(0,0,.177),.70),
 '02_top':((0,0,1.2),(0,0,0),.55),
 '03_front':((0,1.1,.178),(0,0,.178),.49),
 '04_side':((1.1,0,.178),(0,0,.178),.55),
 '05_rear_isometric':((.7,-.85,.61),(0,-.01,.175),.65),
}
selected=['01_isometric','04_side'] if PREVIEW else list(views)
if '--only' in sys.argv: selected=sys.argv[sys.argv.index('--only')+1].split(',')
for name in selected:
    loc,target,scale=views[name]; camera.location=loc; camera.rotation_euler=(Vector(target)-camera.location).to_track_quat('-Z','Y').to_euler(); camera.data.ortho_scale=scale
    S.render.filepath=os.path.join(ROOT if PREVIEW else OUT,('preview_' if PREVIEW else 'AMR_')+name+'.png')
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT,'AMR_clean_no_wires.blend'))
    print('RENDER_START',name,flush=True); bpy.ops.render.render(write_still=True); print('RENDER_DONE',name,flush=True)
with open(os.path.join(ROOT,'render_manifest.json'),'w',encoding='utf-8') as f:
    json.dump({'dimensions_mm_estimated':{'deck':[280,420,5],'deck_centers_z':[82.5,180,347],'drive_wheel_diameter':100},'drive_wheels':2,'casters':2,'reference_photos':18,'front_convention':'caster end','resolution':[S.render.resolution_x,S.render.resolution_y],'views':selected},f,indent=2)
