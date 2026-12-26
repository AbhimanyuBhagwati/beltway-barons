"""Exports the board's places (five growth stages each), tokens and die for the browser game.
blender -b -P blender/export_game.py   ->  game/assets/places.glb, game/assets/pieces.glb"""
import sys,os,re; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
import kit
reset(); base_materials(); rg=random.Random(4); src=open(ROOT+"/blender/board.py").read()
class S(B):
    stage=0
    def __init__(s): super().__init__(); s.st=[]; s.isl=[]; s.n=0
    def face(s,*a,**k): super().face(*a,**k); s.st.append(s.stage); s.isl.append(s.n)
    def box(s,*a,**k): s.n+=1; super().box(*a,**k)
i=src.index("b=B()\ndef house("); j=src.index("OWN={"); B=S; exec(src[i:j]); ids=dict((n,a) for a,n in re.findall(r"P\('(\w+)', '([^']+)'",open(ROOT+"/game/js/rules.js").read()))
raw={k:globals()[k] for k in("house","block","tower","row","spire")}; cnt=[0]; total=[0]; sig=[False]
def wrap(k):
    def f(*a,**q):
        n=cnt[0]; cnt[0]+=1; N=total[0]
        if N: b.stage=1+n*4//N if sig[0] else (0 if n==0 else 1+(n-1)*4//max(1,N-1))
        elif not N: b.stage=9
        raw[k](*a,**q); b.stage=0
    return f
for k in raw: globals()[k]=wrap(k)
HOMES={"Burke","Vienna","McLean","Great Falls"}; base=dict((n,m.diffuse_color) for n,m in ())
def cls(m): return "glow" if m in("win_lit","win_soft","lamp") or m.startswith("own_") else "metal" if m in("brass","steel","glass","win_off","copper","black") else "gem" if m.startswith("gem_T") else "solid"
COL={}
for n,m in kit._m.items(): COL[n]=tuple(m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value)[:3]
VARY={"cream","stone","roof_slate","roof_red","roof_flat","glass","paving","grass","leaf_a","leaf_b","leaf_c"}
RB={"brick_red":(.30,.085,.05),"brick_brown":(.24,.125,.075),"brick_rose":(.42,.19,.13),"brick_white":(.68,.65,.58)}
CM={}
for n in("solid","metal","glow","gem"):
    m=bpy.data.materials.new(n); CM[n]=m
def mesh(name,v,f,ms,isl,ao=True):
    me=bpy.data.meshes.new(name); me.from_pydata(v,[],f); us=sorted({cls(m) for m in ms})
    for u in us: me.materials.append(CM[u])
    me.polygons.foreach_set("material_index",[us.index(cls(m)) for m in ms]); c=me.color_attributes.new("Color","FLOAT_COLOR","CORNER"); C=[]
    for fi,q in enumerate(f):
        m=ms[fi]; col=RB.get(m) or (COL.get(m) or tuple(kit._m[m].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value)[:3]); r=random.Random(isl[fi]*7+hash(m)%97); k=1+(r.uniform(-.22,.22) if m in VARY or m in RB else 0)
        if m=="win_lit": col=(1,.50,.17)
        if m=="win_soft": col=(.62,.36,.15)
        if m=="lamp": col=(1,.62,.28)
        for vi in q: a=(.62+.38*min(1,max(0,v[vi][2])/.42)) if ao and cls(m)!="glow" else 1; C+= [col[0]*k*a,col[1]*k*a,col[2]*k*a,1]
    c.data.foreach_set("color",np.array(C,np.float32)); me.color_attributes.active_color=c; o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); return o
def compact(b,sel):
    v=[];f=[];ms=[];isl=[]
    for i in sel: q=b.f[i]; k=len(v); v+=[b.v[t] for t in q]; f.append(tuple(range(k,k+len(q)))); ms.append(b.names[b.m[i]]); isl.append(b.isl[i])
    return v,f,ms,isl
K=.124; tri=0; report=[]
for name,fn in FN.items():
    lm=ids[name] in("capitol","monument","lincoln","union"); state=rg.getstate()
    b=S().at(0,0,0,0,1); cnt[0]=0; total[0]=0; fn(); N=cnt[0]; sig[0]=any(s==0 and b.names[m] not in("wood","leaf_a","leaf_b","leaf_c","glass","stone") for s,m in zip(b.st,b.m))
    rg.setstate(state); k=K*(1.13 if lm else 1.0); b=S().at(0,0,0,0,k); cnt[0]=0; total[0]=max(1,N); fn(); total[0]=0
    if not lm:                                   # fill free ground with extra buildings so that every level adds something you can see
        occ=[np.array([p[:2] for p in b.v])/k]; r2=random.Random(name)
        for st in(1,2,3,4,4):
            for t in range(900):
                R_=r2.uniform(4,18.5); a=r2.uniform(0,6.283); x,y=R_*math.cos(a),R_*math.sin(a); s=1 if t<500 else .72; w,d=(7.4*s,6*s) if name in HOMES else (6.4*s,6*s); P=np.concatenate(occ)
                if ((abs(P[:,0]-x)<w/2+1)&(abs(P[:,1]-y)<d/2+1)).any() or math.hypot(abs(x)+w/2,abs(y)+d/2)>23: continue
                b.stage=st; n0=len(b.v)
                if name in HOMES: raw["house"](x,y,r2.choice((0,1.5708)),5.6*s,4.4*s,3.6+st*.5,r2.choice(("cream","white","brick_red","brick_rose")))
                else: raw["block"](x,y,w-1,d-1,5+st*3.1+r2.uniform(0,2),r2.choice(("brick_brown","cream","brick_rose","brick_red","stone")))
                b.stage=0; g=np.array([p[:2] for p in b.v[n0:]])/k; occ.append(np.concatenate([g,[[x,y]]])); break
    cn=[]
    for st in range(5):
        sel=[i for i,s in enumerate(b.st) if s==st]; cn.append(len(sel))
        if sel: q=compact(b,sel); mesh(f"{ids[name]}_{st}",*q); tri+=sum(len(f)-2 for f in q[1])
    report.append(f"{ids[name]}:{'/'.join(map(str,cn))}")
def out(f): 
    bpy.ops.export_scene.gltf(filepath=f,export_format="GLB",export_yup=True,export_apply=True,export_vertex_color="ACTIVE",export_normals=True,export_texcoords=False,export_animations=False); print("WROTE",f,os.path.getsize(f)//1024,"KB")
os.makedirs(ROOT+"/game/assets",exist_ok=True); out(ROOT+"/game/assets/places.glb"); print("triangles",tri); print(" ".join(report))
# ---- pieces
bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete()
for n in("gem_T",): mat(n,(1,1,1))
COL["gem_T"]=(1,1,1); tk=open(ROOT+"/blender/kit.py").read(); tk=tk[tk.index("def token("):]; tk=tk.replace('"gem_"+gem','"gem_T"').replace("t=B()","t=S()").replace("o=t.obj(","T_.append(t);return\n    o=t.obj("); T_=[]; exec(tk)
for kind in("car","plow","truck","cup"): token(kind,0,0,0,"x"); t=T_[-1]; t.v=[tuple(c*.1 for c in p) for p in t.v]; q=compact(t,range(len(t.f))); mesh("tok_"+kind,*q,ao=False)
t=S().at(0,0,0,0,.1); t.box(0,0,2.2,26,8.6,5,"gem_ruby"); t.box(0,0,7.2,26,8.6,3.4,"white"); t.bwin(0,0,3.4,26,8.6,3.2,1,3.4,2.7,2.4,lit=.9,rng=rg,off=.08); t.bwin(0,0,7.2,26,8.6,3.2,1,3.4,2.7,2.2,lit=.9,rng=rg,off=.08); t.box(0,0,10.6,26,8.6,.5,"gem_ruby"); t.box(0,0,11.1,24,.4,1.2,"brass")
for y in(-3,0,3): 
    for x in(-9,-5,-1,3,7): t.box(x,y,11.1,1.6,1.6,1.8,("cream","own_amber","own_sapphire")[(x+y)%3])
for x in(-8,8):
    for y in(-4.1,4.1): t.box(x,y,0,4,1.2,4,"black")
mesh("bus",*compact(t,range(len(t.f))),ao=False)
d=die(0,0,-.5,1,0,"ivory","black",(1,2,3)); bpy.context.view_layer.update()
# die(): three faces have pips already; add the opposite ones (sum seven): bottom 6, back 5, left 4
Pp={6:[(-1,-1),(1,1),(-1,1),(1,-1),(-1,0),(1,0)],5:[(-1,-1),(1,1),(-1,1),(1,-1),(0,0)],4:[(-1,-1),(1,1),(-1,1),(1,-1)]}
for v,ax in((6,"z"),(5,"y"),(4,"x")):
    for u,w in Pp[v]:
        u*=.26;w*=.26;bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,radius=.085); q=bpy.context.object; q.data.materials.append(kit._m["black"]); q.parent=d; q.location={"z":(u,w,-.5),"y":(u,.5,w),"x":(-.5,u,w)}[ax]; q.scale={"z":(1,1,.25),"y":(1,.25,1),"x":(.25,1,1)}[ax]; bpy.ops.object.shade_smooth()
d.name="die"; out(ROOT+"/game/assets/pieces.glb")
