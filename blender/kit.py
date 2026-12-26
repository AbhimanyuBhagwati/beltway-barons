"""Shared pieces for the Beltway Barons scenes: materials, a mesh builder, props, lights, render settings."""
import bpy,math,random,os
import numpy as np
from mathutils import Vector
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLAYERS={"ruby":(.80,.02,.05),"sapphire":(.03,.16,.95),"emerald":(.0,.55,.18),"amber":(1.,.42,.02)}
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); return bpy.context.scene
_m={}
def mat(name,col=(.5,.5,.5),rough=.5,metal=0,emit=0,ecol=None,coat=0,bump=None,vary=0,trans=0):
    """Plain or lightly varied material. bump=(scale,strength), vary=amount of colour noise."""
    if name in _m: return _m[name]
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; b=n["Principled BSDF"]
    b.inputs["Base Color"].default_value=(*col,1); b.inputs["Roughness"].default_value=rough; b.inputs["Metallic"].default_value=metal
    b.inputs["Coat Weight"].default_value=coat; b.inputs["Coat Roughness"].default_value=.08; b.inputs["Transmission Weight"].default_value=trans
    if emit: b.inputs["Emission Color"].default_value=(*(ecol or col),1); b.inputs["Emission Strength"].default_value=emit
    if vary:
        o=n.new("ShaderNodeObjectInfo"); g=n.new("ShaderNodeNewGeometry"); add=n.new("ShaderNodeMath"); l.new(o.outputs["Random"],add.inputs[0]); l.new(g.outputs["Random Per Island"],add.inputs[1])
        fr=n.new("ShaderNodeMath"); fr.operation="FRACT"; l.new(add.outputs[0],fr.inputs[0])
        r=n.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].color=(*[c*(1-vary) for c in col],1); r.color_ramp.elements[1].color=(*[min(1,c*(1+vary)) for c in col],1)
        l.new(fr.outputs[0],r.inputs[0]); l.new(r.outputs[0],b.inputs["Base Color"])
    if bump:
        t=n.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value=bump[0]; t.inputs["Detail"].default_value=6
        c=n.new("ShaderNodeTexCoord"); l.new(c.outputs["Object"],t.inputs["Vector"])
        u=n.new("ShaderNodeBump"); u.inputs["Strength"].default_value=bump[1]; u.inputs["Distance"].default_value=.02; l.new(t.outputs[0],u.inputs["Height"]); l.new(u.outputs[0],b.inputs["Normal"])
    _m[name]=m; return m
def walnut(name="walnut",scale=1.0,dark=1.0):
    if name in _m: return _m[name]
    m=mat(name,rough=.32,coat=.5); n=m.node_tree.nodes; l=m.node_tree.links; b=n["Principled BSDF"]
    c=n.new("ShaderNodeTexCoord"); mp=n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(.35*scale,4*scale,4*scale); l.new(c.outputs["Object"],mp.inputs[0])
    t=n.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value=2.2; t.inputs["Detail"].default_value=9; t.inputs["Distortion"].default_value=1.4; l.new(mp.outputs[0],t.inputs["Vector"])
    r=n.new("ShaderNodeValToRGB"); e=r.color_ramp.elements; e[0].position=.33; e[0].color=(.030*dark,.012*dark,.005*dark,1); e[1].position=.70; e[1].color=(.21*dark,.095*dark,.04*dark,1); l.new(t.outputs[0],r.inputs[0]); l.new(r.outputs[0],b.inputs["Base Color"])
    u=n.new("ShaderNodeBump"); u.inputs["Strength"].default_value=.12; u.inputs["Distance"].default_value=.01; l.new(t.outputs[0],u.inputs["Height"]); l.new(u.outputs[0],b.inputs["Normal"]); return m
def brick(name,a,b_,mortar=(.45,.40,.34),scale=1.0):
    """Real brick courses, driven by wall UVs in metres."""
    if name in _m: return _m[name]
    m=mat(name,rough=.85); n=m.node_tree.nodes; l=m.node_tree.links; b=n["Principled BSDF"]
    uv=n.new("ShaderNodeUVMap"); t=n.new("ShaderNodeTexBrick"); l.new(uv.outputs[0],t.inputs["Vector"])
    for k,v in(("Color1",(*a,1)),("Color2",(*b_,1)),("Mortar",(*mortar,1)),("Scale",scale),("Brick Width",.6),("Row Height",.2),("Mortar Size",.018)): t.inputs[k].default_value=v
    l.new(t.outputs[0],b.inputs["Base Color"]); return m
def base_materials():
    mat("brass",(.83,.55,.20),.24,1,bump=(60,.05)); mat("steel",(.6,.62,.65),.25,1); mat("ivory",(.86,.80,.66),.3,coat=.4)
    mat("marble",(.80,.78,.72),.42,bump=(9,.06)); mat("cream",(.74,.66,.50),.7,vary=.12); mat("stone",(.42,.39,.34),.8,vary=.15)
    mat("roof_slate",(.075,.085,.10),.6,vary=.35); mat("roof_red",(.26,.085,.045),.7,vary=.3); mat("roof_flat",(.16,.155,.15),.9,vary=.3); mat("copper",(.18,.42,.34),.55,.3)
    mat("glass",(.16,.30,.40),.12,.45,coat=1,vary=.35); mat("white",(.83,.82,.78),.5); mat("black",(.015,.015,.018),.35,coat=.5)
    mat("win_lit",(1,.62,.25),.4,emit=5.5,ecol=(1,.55,.20)); mat("win_soft",(1,.75,.45),.4,emit=1.5,ecol=(1,.62,.30)); mat("win_off",(.02,.03,.045),.08,coat=1)
    mat("lamp",(1,.8,.5),.4,emit=30,ecol=(1,.62,.28)); mat("head",(1,1,1),.4,emit=16,ecol=(1,.88,.66)); mat("tail",(1,0,0),.4,emit=12,ecol=(1,.03,.01))
    mat("asphalt",(.045,.045,.05),.8); mat("paving",(.40,.33,.27),.85,vary=.1); mat("grass",(.10,.17,.045),.95,vary=.2); mat("wood",(.22,.11,.05),.7)
    for k,c in(("leaf_a",(.055,.13,.025)),("leaf_b",(.09,.17,.03)),("leaf_c",(.035,.09,.03)),("blossom",(.88,.42,.52))): mat(k,c,.85,vary=.3)
    brick("brick_red",(.30,.075,.045),(.20,.05,.032)); brick("brick_brown",(.24,.12,.07),(.17,.08,.05)); brick("brick_rose",(.40,.17,.12),(.31,.12,.085)); brick("brick_white",(.70,.67,.60),(.62,.59,.53),(.5,.48,.44))
    for k,c in PLAYERS.items(): mat("own_"+k,c,.3,emit=1.0,ecol=c); mat("gem_"+k,c,.12,coat=1)
class B:
    """Collects boxes, roofs, columns and windows into one mesh. Local frame: move/turn/scale."""
    def __init__(s): s.v=[];s.f=[];s.m=[];s.uv=[];s.names=[];s.smooth=[];s.at(0,0,0)
    def at(s,x,y,z,rot=0,k=1): s.o=(x,y,z);s.c=math.cos(rot);s.s=math.sin(rot);s.k=k;return s
    def p(s,x,y,z): x*=s.k;y*=s.k;z*=s.k; return(s.o[0]+x*s.c-y*s.s,s.o[1]+x*s.s+y*s.c,s.o[2]+z)
    def face(s,pts,m,uv=None,smooth=False):
        i=len(s.v); s.v+= [s.p(*q) for q in pts]; s.f.append(tuple(range(i,i+len(pts))))
        if m not in s.names: s.names.append(m)
        s.m.append(s.names.index(m)); s.uv+= uv or [(q[0]+q[1],q[2]) for q in pts]; s.smooth.append(smooth)
    def box(s,x,y,z,a,b,h,m,top=None,r=0):
        c,d=math.cos(r),math.sin(r); q=[(x+u*a/2*c-w*b/2*d,y+u*a/2*d+w*b/2*c) for u,w in((-1,-1),(1,-1),(1,1),(-1,1))]; s.prism(q,z,h,m,top or m)
    def prism(s,q,z,h,m,top=None,cap=True):
        run=0
        for i in range(len(q)):
            a,b=q[i],q[(i+1)%len(q)]; L=math.dist(a,b); s.face([(*a,z),(*b,z),(*b,z+h),(*a,z+h)],m,[(run,0),(run+L,0),(run+L,h),(run,h)]); run+=L
        if cap: s.face([(*a,z+h) for a in q],top or m)
    def cyl(s,x,y,z,r,h,m,r2=None,n=16,cap=True):
        r2=r if r2 is None else r2; A=[(math.cos(6.28319*i/n),math.sin(6.28319*i/n)) for i in range(n)]
        for i in range(n):
            a,b=A[i],A[(i+1)%n]; q=[(x+a[0]*r,y+a[1]*r,z),(x+b[0]*r,y+b[1]*r,z)]+([(x+b[0]*r2,y+b[1]*r2,z+h),(x+a[0]*r2,y+a[1]*r2,z+h)] if r2>1e-4 else [(x,y,z+h)]); s.face(q,m,smooth=n>10)
        if cap and r2>1e-4: s.face([(x+a[0]*r2,y+a[1]*r2,z+h) for a in A],m)
    def dome(s,x,y,z,r,h,m,n=20,k=6):
        for j in range(k):
            a,b=math.pi/2*j/k,math.pi/2*(j+1)/k; s.cyl(x,y,z+h*math.sin(a),r*math.cos(a),h*(math.sin(b)-math.sin(a)),m,r*math.cos(b),n,False)
    def gable(s,x,y,z,a,b,h,m,wall,r=0,over=.06):
        """Ridge runs along a."""
        c,d=math.cos(r),math.sin(r); t=lambda u,w,q:(x+u*c-w*d,y+u*d+w*c,z+q); A=a/2+over*b;D=b/2+over*b; e=-over*h*2
        s.face([t(-A,-D,e),t(A,-D,e),t(A,0,h),t(-A,0,h)],m); s.face([t(A,D,e),t(-A,D,e),t(-A,0,h),t(A,0,h)],m)
        for u in(-a/2,a/2): s.face([t(u,-b/2,0),t(u,b/2,0),t(u,0,h*.94)],wall)
    def hip(s,x,y,z,a,b,h,m,r=0):
        c,d=math.cos(r),math.sin(r); t=lambda u,w,q:(x+u*c-w*d,y+u*d+w*c,z+q); A,D=a/2*1.06,b/2*1.06; g=max(0,A-D)
        s.face([t(-A,-D,0),t(A,-D,0),t(g,0,h),t(-g,0,h)],m); s.face([t(A,D,0),t(-A,D,0),t(-g,0,h),t(g,0,h)],m)
        s.face([t(A,-D,0),t(A,D,0),t(g,0,h)],m); s.face([t(-A,D,0),t(-A,-D,0),t(-g,0,h)],m)
    def windows(s,a,b,z,h,rows,step,w,wh,lit=.55,rng=random,sill=None,off=.02,skip0=False):
        """Rows of windows on the wall from a to b (outside is on the right of a->b)."""
        L=math.dist(a,b); n=int((L-step*.4)/step)
        if n<1: return
        ux,uy=(b[0]-a[0])/L,(b[1]-a[1])/L; nx,ny=uy*off,-ux*off; st=L/n; rh=h/rows
        for j in range(1 if skip0 else 0,rows):
            for i in range(n):
                c=(i+.5)*st; zz=z+rh*j+(rh-wh)*.5; x0,y0=a[0]+ux*(c-w/2)+nx,a[1]+uy*(c-w/2)+ny; x1,y1=x0+ux*w,y0+uy*w; q=rng.random()
                s.face([(x0,y0,zz),(x1,y1,zz),(x1,y1,zz+wh),(x0,y0,zz+wh)],"win_lit" if q<lit*.55 else "win_soft" if q<lit else "win_off")
                if sill: 
                    for zq,hq in((zz-wh*.09,wh*.09),(zz+wh,wh*.12)):
                        e=w*.12; s.face([(x0-ux*e+nx,y0-uy*e+ny,zq),(x1+ux*e+nx,y1+uy*e+ny,zq),(x1+ux*e+nx,y1+uy*e+ny,zq+hq),(x0-ux*e+nx,y0-uy*e+ny,zq+hq)],sill)
    def bwin(s,x,y,z,a,b,h,rows,step,w,wh,r=0,**k):
        c,d=math.cos(r),math.sin(r); q=[(x+u*a/2*c-v*b/2*d,y+u*a/2*d+v*b/2*c) for u,v in((-1,-1),(1,-1),(1,1),(-1,1))]
        for i in range(4): s.windows(q[i],q[(i+1)%4],z,h,rows,step,w,wh,**k)
    def obj(s,name,bevel=0,link=True):
        me=bpy.data.meshes.new(name); me.from_pydata(s.v,[],s.f)
        for n in s.names: me.materials.append(_m[n])
        me.polygons.foreach_set("material_index",s.m); me.polygons.foreach_set("use_smooth",s.smooth)
        me.uv_layers.new(name="UVMap").data.foreach_set("uv",np.array(s.uv,np.float32).ravel()); me.update()
        o=bpy.data.objects.new(name,me)
        if link: bpy.context.collection.objects.link(o)
        if bevel:
            d=o.modifiers.new("w","WELD"); d.merge_threshold=1e-5; d=o.modifiers.new("b","BEVEL"); d.width=bevel; d.segments=3; d.limit_method="ANGLE"
        return o
def scatter(name,pts,child):
    """One copy of child on every point (cheap: Blender shares the mesh)."""
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(map(float,p[:3])) for p in pts],[],[]); o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o)
    child.parent=o; o.instance_type="VERTS"; o.show_instancer_for_render=False; return o
def tree(name,leaf,r,h,seed,trunk=True,sub=2):
    import bmesh; rg=random.Random(seed); bm=bmesh.new(); blobs=[(0,0,h*.62,r)]+[(rg.uniform(-.5,.5)*r,rg.uniform(-.5,.5)*r,h*rg.uniform(.45,.85),r*rg.uniform(.45,.7)) for _ in range(2 if sub<2 else 0)]
    if sub>1:
        blobs=[(0,0,h*.6,r*.72)]
        for i in range(34):
            t=i*2.39996; c=1-2*(i+.5)/34; e=math.sqrt(1-c*c); q=r*rg.uniform(.62,.86); blobs.append((q*e*math.cos(t),q*e*math.sin(t),h*.6+q*c*1.05,r*rg.uniform(.24,.38)))
    for x,y,z,q in blobs:
        g=bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=q)
        for v in g["verts"]: v.co=v.co*(1+rg.uniform(-.2,.2) if sub>1 else 1+rg.uniform(-.16,.16)); v.co.z*=1.12; v.co+=Vector((x,y,z))
    for f in bm.faces: f.smooth=False
    if trunk:
        g=bmesh.ops.create_cone(bm,segments=6,radius1=r*.13,radius2=r*.08,depth=h*.5)
        for v in g["verts"]: v.co.z+=h*.25
        for f in {f for v in g["verts"] for f in v.link_faces}: f.material_index=1
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(_m[leaf]); me.materials.append(_m["wood"]); o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); return o
FONT="/System/Library/Fonts/Supplemental/Futura.ttc"
def text(s,x,y,z,size,m,rx=0,rz=0,ext=.002,align="CENTER"):
    c=bpy.data.curves.new("t_"+s,"FONT"); c.body=s; c.size=size; c.extrude=ext; c.align_x=align; c.align_y="CENTER"
    if os.path.exists(FONT): c.font=bpy.data.fonts.load(FONT,check_existing=True)
    c.materials.append(_m[m]); o=bpy.data.objects.new("t_"+s,c); o.location=(x,y,z); o.rotation_euler=(rx,0,rz); bpy.context.collection.objects.link(o); return o
def tube(name,paths,r,m,res=2):
    c=bpy.data.curves.new(name,"CURVE"); c.dimensions="3D"; c.bevel_depth=r; c.bevel_resolution=res
    for p in paths:
        s=c.splines.new("POLY"); s.points.add(len(p)-1); s.points.foreach_set("co",np.c_[np.array(p,np.float32),np.ones(len(p),np.float32)].ravel())
    c.materials.append(_m[m]); o=bpy.data.objects.new(name,c); bpy.context.collection.objects.link(o); return o
def die(x,y,z,s,rz,m,pip,face=(5,3,6)):
    """Rounded die; face = values on top, front and right."""
    b=B(); b.box(0,0,-s/2,s,s,s,m); b.face([(-s/2,-s/2,-s/2),(-s/2,s/2,-s/2),(s/2,s/2,-s/2),(s/2,-s/2,-s/2)],m); o=b.obj("die",bevel=s*.13); o.location=(x,y,z+s/2); o.rotation_euler=(0,0,rz)
    P={1:[(0,0)],2:[(-1,-1),(1,1)],3:[(-1,-1),(0,0),(1,1)],4:[(-1,-1),(1,1),(-1,1),(1,-1)],5:[(-1,-1),(1,1),(-1,1),(1,-1),(0,0)],6:[(-1,-1),(1,1),(-1,1),(1,-1),(-1,0),(1,0)]}
    for v,ax in zip(face,"zyx"):
        for u,w in P[v]:
            u*=s*.26;w*=s*.26; e=s*.5; bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=10,radius=s*.085); q=bpy.context.object; q.data.materials.append(_m[pip]); q.parent=o
            q.location={"z":(u,w,e),"y":(u,-e,w),"x":(e,u,w)}[ax]; q.scale={"z":(1,1,.25),"y":(1,.25,1),"x":(.25,1,1)}[ax]; bpy.ops.object.shade_smooth()
    return o
def light(kind,loc,target,power,col,size=1,angle=None):
    d=bpy.data.lights.new("L",kind); d.energy=power; d.color=col
    if kind=="AREA": d.size=size
    if kind=="SUN": d.angle=angle or .03
    o=bpy.data.objects.new("L",d); o.location=loc; o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat("-Z","Y").to_euler(); bpy.context.collection.objects.link(o); return o
def camera(loc,target,lens,fstop,focus=None):
    c=bpy.data.cameras.new("cam"); c.lens=lens; c.clip_end=5000; c.dof.use_dof=fstop>0; c.dof.aperture_fstop=fstop or 8; c.dof.focus_distance=(Vector(focus or target)-Vector(loc)).length
    o=bpy.data.objects.new("cam",c); o.location=loc; o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat("-Z","Y").to_euler(); bpy.context.collection.objects.link(o); bpy.context.scene.camera=o; return o
def world(col,strength):
    w=bpy.data.worlds.new("w"); bpy.context.scene.world=w; w.use_nodes=True; b=w.node_tree.nodes["Background"]; b.inputs[0].default_value=(*col,1); b.inputs[1].default_value=strength
def render(path,w,h,samples,exposure=0,glow=.35):
    s=bpy.context.scene; s.render.engine="CYCLES"; p=bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type="METAL"; p.get_devices()
    for d in p.devices: d.use=d.type=="METAL"
    s.cycles.device="GPU"; s.cycles.samples=samples; s.cycles.use_adaptive_sampling=True; s.cycles.adaptive_threshold=.015; s.cycles.use_denoising=True; s.cycles.denoiser="OPENIMAGEDENOISE"
    s.cycles.max_bounces=6; s.cycles.sample_clamp_indirect=4; s.cycles.caustics_reflective=False; s.cycles.caustics_refractive=False
    s.render.resolution_x=w; s.render.resolution_y=h; s.view_settings.view_transform="AgX"; s.view_settings.look="AgX - Medium High Contrast"; s.view_settings.exposure=exposure
    s.render.image_settings.file_format="PNG"; s.render.filepath=path; bpy.ops.render.render(write_still=True); print("SAVED",path,flush=True)
def token(kind,x,y,rot,gem,k_=.0165,z=0):
    t=B(); t.cyl(0,0,0,13,2.4,"gem_"+gem,n=40); t.cyl(0,0,2.4,12,1,"brass",n=40); e=3.4
    if kind=="car": t.box(0,0,e+1.6,20,9,4,"brass"); t.box(-1,0,e+5.6,11,8,3.8,"brass"); t.bwin(-1,0,e+5.8,11,8,3.2,1,4.5,3.6,2.2,lit=0,off=.06); wh=[(-6,2.2),(6,2.2)]
    if kind=="plow": t.box(-3,0,e+2,16,9,5,"brass"); t.box(2,0,e+7,6,8.4,5,"brass"); t.bwin(2,0,e+7.4,6,8.4,4,1,4,3.4,2.6,lit=0,off=.06); t.box(9.6,0,e+.4,1.2,14,6.4,"steel",r=.18); t.box(-6,0,e+7,8,8,2,"steel"); t.cyl(2,0,e+12,.8,1.4,"own_amber",n=10); wh=[(-7,2.4),(3,2.4)]
    if kind=="truck": t.box(-2,0,e+2,17,9.6,10,"brass"); t.box(8.4,0,e+2,4.4,9,6,"brass"); t.box(-3,-4.9,e+6,9,.3,4,"win_lit"); t.box(-3,-6.4,e+10,10,3.4,.5,"gem_"+gem); wh=[(-7,2.2),(6,2.2)]
    if kind=="cup": t.cyl(0,0,e,5.2,15,"brass",7,32); t.cyl(0,0,e+4,6,6.6,"gem_"+gem,6.9,32); t.cyl(0,0,e+15,7.5,1.4,"brass",7.2,32); t.cyl(0,0,e+16.4,6.4,1.2,"brass",6,32); wh=[]
    for u,r_ in wh:
        for yy in(-4.6,4.6):
            P=[(u+r_*math.cos(j*.3927),yy,e+1.8+r_*math.sin(j*.3927)) for j in range(16)]; Q=[(p[0],p[1]+(-.8 if yy<0 else .8),p[2]) for p in P]; t.face(Q if yy<0 else Q[::-1],"black"); [t.face([P[j],P[(j+1)%16],Q[(j+1)%16],Q[j]],"black") for j in range(16)]
    o=t.obj("tok_"+kind,bevel=.22); o.scale=(k_,)*3; o.location=(x,y,z); o.rotation_euler=(0,0,rot)
