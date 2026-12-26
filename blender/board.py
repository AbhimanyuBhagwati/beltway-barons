"""Look test 1: the whole board. Usage: blender -b -P blender/board.py -- OUT WIDTH SAMPLES [view]"""
import sys,os,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
A=sys.argv[sys.argv.index("--")+1:]; OUT=os.path.abspath(A[0]); WID=int(A[1]); SMP=int(A[2]); VIEW=A[3] if len(A)>3 else "hero"
reset(); base_materials(); D=ROOT+"/data/board/"; J=json.load(open(D+"sites.json")); BW,BH=J["BW"],J["BH"]; rg=random.Random(4)
Z=np.load(D+"height.npy").astype(np.float64); GY,GX=Z.shape
def hz(x,y):
    a=np.clip((np.asarray(x)/BW+.5)*(GX-1),0,GX-1.001); b=np.clip((.5-np.asarray(y)/BH)*(GY-1),0,GY-1.001); i=a.astype(int); j=b.astype(int); u=a-i; v=b-j
    return (Z[j,i]*(1-u)+Z[j,i+1]*u)*(1-v)+(Z[j+1,i]*(1-u)+Z[j+1,i+1]*u)*v
xs=np.linspace(-BW/2,BW/2,GX); ys=np.linspace(BH/2,-BH/2,GY); X,Y=np.meshgrid(xs,ys)
R=.32
NUDGE={"Lincoln Memorial":(-.07,0),"Union Station":(.27,.27),"Capitol Hill":(.13,-.08),"Rosslyn":(-.12,.02),"Georgetown":(0,.08),"Del Ray":(-.12,.08),"Clarendon":(-.10,-.04),"Southwest Waterfront":(.02,-.05),"Dupont Circle":(.03,.05),"Tysons":(-.06,.02)}
for s in J["sites"]: d_=NUDGE.get(s["name"],(0,0)); s["x"]+=d_[0]; s["y"]+=d_[1]
for s in J["sites"]:                           # level a pad under every place
    r=np.hypot(X-s["x"],Y-s["y"]); s["z"]=float(np.percentile(Z[r<R],75))+.02; w=np.clip((R*1.35-r)/(R*.33),0,1); w=w*w*(3-2*w); Z=Z*(1-w)+(s["z"]-.012)*w
# ---- terrain
idx=np.arange(GX*GY).reshape(GY,GX); q=np.stack([idx[1:,:-1],idx[1:,1:],idx[:-1,1:],idx[:-1,:-1]],-1).reshape(-1,4)
me=bpy.data.meshes.new("land"); me.vertices.add(GX*GY); me.vertices.foreach_set("co",np.stack([X,Y,Z],-1).astype(np.float32).ravel()); me.loops.add(q.size); me.loops.foreach_set("vertex_index",q.ravel().astype(np.int32))
me.polygons.add(len(q)); me.polygons.foreach_set("loop_start",np.arange(0,q.size,4,dtype=np.int32)); me.polygons.foreach_set("use_smooth",np.ones(len(q),bool)); me.update(calc_edges=True)
land=bpy.data.objects.new("land",me); bpy.context.collection.objects.link(land)
m=mat("land",rough=.92); n=m.node_tree.nodes; l=m.node_tree.links; b=n["Principled BSDF"]
c=n.new("ShaderNodeTexCoord"); mp=n.new("ShaderNodeMapping"); mp.inputs["Location"].default_value=(.5,.5,0); mp.inputs["Scale"].default_value=(1/BW,1/BH,0); l.new(c.outputs["Object"],mp.inputs[0])
def img(f,data):
    t=n.new("ShaderNodeTexImage"); t.image=bpy.data.images.load(D+f); t.extension="EXTEND"; l.new(mp.outputs[0],t.inputs[0])
    if data: t.image.colorspace_settings.name="Non-Color"
    return t
g=img("ground.png",0); wa=img("water.png",1); de=img("depth.png",1)
hs=n.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value=1.05; hs.inputs["Value"].default_value=1.2; l.new(g.outputs[0],hs.inputs["Color"])
rp=n.new("ShaderNodeValToRGB"); rp.color_ramp.elements[0].color=(.10,.42,.42,1); rp.color_ramp.elements[1].color=(.012,.13,.22,1); l.new(de.outputs[0],rp.inputs[0])
mx=n.new("ShaderNodeMix"); mx.data_type="RGBA"; l.new(wa.outputs[0],mx.inputs["Factor"]); l.new(hs.outputs[0],mx.inputs["A"]); l.new(rp.outputs[0],mx.inputs["B"]); l.new(mx.outputs["Result"],b.inputs["Base Color"])
mr=n.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value=.92; mr.inputs["To Max"].default_value=.06; l.new(wa.outputs[0],mr.inputs[0]); l.new(mr.outputs[0],b.inputs["Roughness"]); l.new(wa.outputs[0],b.inputs["Coat Weight"])
nt=n.new("ShaderNodeTexNoise"); nt.inputs["Scale"].default_value=22; nt.inputs["Detail"].default_value=5; l.new(c.outputs["Object"],nt.inputs["Vector"]); bp=n.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=.22; bp.inputs["Distance"].default_value=.02; l.new(nt.outputs[0],bp.inputs["Height"]); l.new(bp.outputs[0],b.inputs["Normal"])
me.materials.append(m)
# ---- cut earth edge, walnut frame, table
k=B(); mat("earth",(.075,.045,.028),.9,bump=(14,.5)); base=-.22
for line,flip in((np.c_[xs,Y[-1],Z[-1]],0),(np.c_[xs,Y[0],Z[0]],1),(np.c_[X[:,0],ys,Z[:,0]],0),(np.c_[X[:,-1],ys,Z[:,-1]],1)):
    for a_,b_ in zip(line[:-3:3],line[3::3]): k.face([(a_[0],a_[1],base),(b_[0],b_[1],base),tuple(b_),tuple(a_)],"earth")
k.obj("edge"); walnut(); walnut("table",.35,.22); F=.42; k=B()
for x,y,a_,b_ in((0,-BH/2-F/2,BW+2*F,F),(0,BH/2+F/2,BW+2*F,F),(-BW/2-F/2,0,F,BH),(BW/2+F/2,0,F,BH)): k.box(x,y,-.32,a_,b_,.34,"walnut")
k.obj("frame",bevel=.035); k=B()
for off,wd in((.10,.022),(.31,.010)):
    a_,b_=BW+2*off,BH+2*off
    for x,y,p,q_ in((0,-b_/2,a_,wd),(0,b_/2,a_,wd),(-a_/2,0,wd,b_),(a_/2,0,wd,b_)): k.box(x,y,.0,p,q_,.026,"brass")
k.obj("inlay"); k=B(); k.box(0,0,-.62,70,50,.3,"table"); k.obj("table")
text("BELTWAY  BARONS",0,-BH/2-.205,.021,.20,"ivory",ext=.008)
# ---- roads: asphalt with brass edges, headlights one way, tail lights the other
RD=json.load(open(D+"roads.json")); lights=B()
def smooth(v,n_): 
    if len(v)<5: return v
    e=np.pad(v,n_,mode="edge"); return np.convolve(e,np.ones(2*n_+1)/(2*n_+1),"valid")
def lift(p,up):
    p=np.array(p); z=hz(p[:,0],p[:,1]); w=8; mxz=np.array([z[max(0,i-w):i+w+1].max() for i in range(len(z))]); return np.c_[p,np.maximum(smooth(mxz*.6+z*.4,5),z)+up]
def ribbon(b_,p,w,m_,dz=0,off=0):
    t=np.gradient(p[:,:2],axis=0); t/=np.linalg.norm(t,axis=1)[:,None]+1e-9; nn=np.c_[-t[:,1],t[:,0]]; L_=np.c_[p[:,:2]+nn*(off+w/2),p[:,2]+dz]; R_=np.c_[p[:,:2]+nn*(off-w/2),p[:,2]+dz]
    for i in range(len(p)-1): b_.face([tuple(R_[i]),tuple(R_[i+1]),tuple(L_[i+1]),tuple(L_[i])],m_,smooth=True)
    return nn
road=B()
for kind,w,gap in(("belt",.075,.17),("moto",.05,.26)):
    for p in RD[kind]:
        p=lift(p,.016); nn=ribbon(road,p,w,"asphalt")
        for sd in(1,-1): ribbon(road,p,.012 if kind=="belt" else .005,"brass",.003,sd*w/2)
        acc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p[:,:2],axis=0),axis=1))]
        for sd,mm in((1,"head"),(-1,"tail")):
            t=rg.uniform(0,gap)
            while t<acc[-1]:
                x,y,z=[np.interp(t,acc,p[:,i]) for i in range(3)]; i=min(int(np.searchsorted(acc,t)),len(p)-1); a_=math.atan2(-nn[i][0],nn[i][1]); lights.box(x+nn[i][0]*sd*w*.23,y+nn[i][1]*sd*w*.23,z+.003,.015,.0055,.005,mm,r=a_); t+=gap*rg.uniform(.35,1.7)
road.obj("roads"); lights.obj("traffic")
for r_,v in json.load(open(D+"metro.json")).items():
    c_=v["colour"]; rgb=[(int(c_[i:i+2],16)/255)**2.2 for i in(1,3,5)]; mat("metro_"+r_,rgb,.25,emit=.35,ecol=rgb,coat=1); off={"R":0,"O":.0,"S":.03,"B":-.03,"Y":.015,"G":-.015}[r_]
    P=[]
    for p in v["lines"]:
        p=lift(p,.045); t=np.gradient(p[:,:2],axis=0); t/=np.linalg.norm(t,axis=1)[:,None]+1e-9; p[:,0]-=t[:,1]*off; p[:,1]+=t[:,0]*off; P.append(p)
    tube("metro_"+r_,P,.0115,"metro_"+r_)
# ---- trees and ordinary houses
T=np.load(D+"trees.npy"); rn=np.random.default_rng(3); T=T[rn.random(len(T))<.85]
for s in J["sites"]: T=T[np.hypot(T[:,0]-s["x"],T[:,1]-s["y"])>R*1.14]; T=T[(abs(T[:,0]-s["x"])>len(s["name"])*.0255+.06)|(abs(T[:,1]-s["y"]+.42)>.13)]
pick=rn.integers(0,9,len(T)); T[:,2]=hz(T[:,0],T[:,1])
for i in range(9): scatter(f"trees{i}",T[pick==i],tree(f"tree{i}",("leaf_a","leaf_b","leaf_c")[i%3],.0115+.0028*(i//3),.029+.007*(i//3),i,trunk=False,sub=1))
BL=np.load(D+"blossom.npy"); BL[:,2]=hz(BL[:,0],BL[:,1])
for i in range(2): scatter(f"blos{i}",BL[i::2],tree(f"bl{i}","blossom",.024+.004*i,.055,20+i,sub=1))
Hs=np.load(D+"houses.npy")
for s in J["sites"]: Hs=Hs[np.hypot(Hs[:,0]-s["x"],Hs[:,1]-s["y"])>R*1.14]; Hs=Hs[(abs(Hs[:,0]-s["x"])>len(s["name"])*.0255+.06)|(abs(Hs[:,1]-s["y"]+.42)>.13)]
Hs[:,2]=hz(Hs[:,0],Hs[:,1])-.004; urban=rn.random(len(Hs))<np.clip(Hs[:,3]*1.6,0,.9); pick=rn.integers(0,10,len(Hs))
for i in range(10):
    b=B().at(0,0,0,rg.uniform(0,3.14),.01); a_,d_,h_=rg.uniform(3.4,4.8),rg.uniform(2.5,3.1),rg.uniform(2,2.8); b.box(0,0,0,a_,d_,h_,("cream","brick_red","white","brick_rose","brick_brown")[i%5]); b.gable(0,0,h_,a_,d_,1.5,("roof_slate","roof_red")[i%3==1],("cream","brick_red","white","brick_rose","brick_brown")[i%5]); b.bwin(0,0,0,a_,d_,h_,1,1.3,.6,.9,lit=.6,rng=rg); scatter(f"h{i}",Hs[(pick==i)&~urban],b.obj(f"house{i}"))
    b=B().at(0,0,0,rg.choice([0,0,1.5708,.38]),.01); a_,d_,h_=rg.uniform(4,7),rg.uniform(4,6),rg.uniform(4,9.5); b.box(0,0,0,a_,d_,h_,("cream","stone","brick_brown","brick_rose","marble")[i%5],"roof_flat"); b.bwin(0,0,0,a_,d_,h_,int(h_/1.7),1.25,.6,.85,lit=.5,rng=rg); scatter(f"u{i}",Hs[(pick==i)&urban],b.obj(f"block{i}"))
# ---- the places. 1 local unit = 1 mm on the table; a pad is 25 across the radius
b=B()
def house(x,y,r,a=6,d=4.6,h=4,w="cream",rf="roof_slate"): b.box(x,y,0,a,d,h,w,r=r); b.gable(x,y,h,a,d,2.6,rf,w,r); b.bwin(x,y,0,a,d,h,2,1.6,.7,1.,r,lit=.65,rng=rg); b.box(x+a*.28*math.cos(r),y+a*.28*math.sin(r),h,.7,.7,3.2,"brick_red")
def block(x,y,a,d,h,w="cream",r=0,step=1.7): b.box(x,y,0,a,d,h,w,"roof_flat",r=r); b.box(x,y,h,a*1.03,d*1.03,.45,"stone","roof_flat",r=r); b.bwin(x,y,0,a,d,h,max(1,int(h/2.3)),step,.85,1.35,r,lit=.6,rng=rg,off=.05); b.box(x+a*.1,y,h+.4,a*.3,d*.3,1.2,"stone",r=r)
def tower(x,y,a,d,h,r=0,crown=True):
    b.box(x,y,0,a,d,h,"glass",r=r); b.bwin(x,y,0,a,d,h,int(h/1.7),1.15,.85,1.1,r,lit=.42,rng=rg,off=.05)
    if crown: b.box(x,y,h,a*.7,d*.7,1.6,"glass",r=r); b.box(x,y,h+1.6,a*.72,d*.72,.3,"brass",r=r); b.cyl(x,y,h+1.9,.18,5,"steel",.05,6)
def row(x,y,n_,r,ws=("brick_red","brick_brown","brick_rose","cream"),h=6,step=3.5,flat=False):
    c_,s_=math.cos(r),math.sin(r)
    for i in range(n_):
        u=(i-(n_-1)/2)*step; X_,Y_=x+u*c_,y+u*s_; hh=h+rg.uniform(-.7,.9); w=ws[(i*2+rg.randint(0,1))%len(ws)]; b.box(X_,Y_,0,step*.97,5,hh,w,"roof_flat",r=r); b.bwin(X_,Y_,0,step*.97,5,hh,3,1.35,.65,1.15,r,lit=.65,rng=rg,off=.05)
        if flat: b.box(X_,Y_,hh,step,5.2,.5,"cream","roof_flat",r=r)
        else: b.gable(X_,Y_,hh,step*.97,5,2,"roof_slate",w,r,over=.02)
def columns(x,y,z,n_,span,rad,h,m_="marble",r=0):
    for i in range(n_): u=(i-(n_-1)/2)*span/(n_-1); b.cyl(x+u*math.cos(r),y+u*math.sin(r),z,rad,h,m_,rad*.85,10)
def spire(x,y,a,h,s_,w="brick_red",m_="roof_slate"): b.box(x,y,0,a,a,h,w); b.bwin(x,y,h*.6,a,a,h*.4,1,a*.9,a*.4,h*.22,lit=1,rng=rg,off=.05); b.cyl(x,y,h,a*.72,s_,m_,.02,4)
def trees(n_,r0,r1,leaf="leaf_b"):
    for _ in range(n_): a_=rg.uniform(0,6.28); r_=rg.uniform(r0,r1); x,y=r_*math.cos(a_),r_*math.sin(a_); b.cyl(x,y,0,.25,1.6,"wood",n=5); b.dome(x,y,1.3,1.5,2.7,leaf,7,3)
def lamps(n_,r_):
    for i in range(n_): a_=6.28*i/n_; x,y=r_*math.cos(a_),r_*math.sin(a_); b.cyl(x,y,0,.12,2.6,"black",n=5); b.box(x,y,2.6,.5,.5,.5,"lamp")
def fairfax():
    row(-9,9,4,0,flat=True); row(9,10,4,0,flat=True); row(-14,-6,3,1.57,flat=True); b.box(4,-4,0,11,8,6,"white"); b.gable(4,-4,6,8,11,3.6,"roof_slate","white",1.5708); b.bwin(4,-4,0,11,8,6,2,2,.9,1.7,lit=.9,rng=rg,off=.05); columns(4,-9.6,0,4,8.4,.5,6); b.box(4,-9.2,6,10,2.2,.8,"white"); b.box(4,-3,8.4,2.6,2.6,3,"white"); b.dome(4,-3,11.4,1.5,1.8,"copper",10,4); b.cyl(4,-3,13,.12,2.5,"brass",.02,5); trees(9,15,22)
def burke():
    for i in range(7): a_=.5+i*.72; house(14*math.cos(a_),14*math.sin(a_),a_+1.57,w=("cream","white","brick_rose")[i%3],rf=("roof_slate","roof_red")[i%2])
    b.cyl(0,0,.05,7,.12,"glass",n=28); trees(16,8,22)
def merrifield(): block(-9,9,12,8,14,"brick_brown"); block(9,10,10,8,18,"cream"); block(14,-5,7,11,11,"brick_rose"); block(-14,-5,7,10,10,"stone"); b.box(0,3,2,9,.5,5.5,"black"); b.box(0,2.6,2.4,8.2,.2,4.7,"win_soft"); trees(6,4,8,"leaf_a")
def vienna():
    for x,y,r in((-13,7,.2),(-4,13,0),(7,12,-.2),(15,3,1.4),(12,-9,.4)): house(x,y,r,w=("white","cream","brick_red")[rg.randint(0,2)])
    b.box(-6,-6,1,11,3.4,3.6,"gem_ruby"); b.box(-6,-6,4.6,11.6,3.8,.5,"black"); b.box(-6,-6,5.1,3.5,2.6,1.7,"gem_ruby"); b.bwin(-6,-6,1.2,11,3.4,3,1,1.8,.9,1.3,lit=1,rng=rg,off=.05); trees(12,9,22)
def tysons(): tower(-9,8,8,8,34,.2); tower(4,11,7,9,43,-.1); tower(14,1,8,7,29,.3); tower(-14,-6,7,7,23,0); tower(2,-4,7,7,37,.5); block(12,-12,9,5,6); trees(6,16,22)
def reston(): 
    tower(-10,9,9,7,27); tower(8,11,9,7,31); block(16,-3,6,10,11,"brick_brown"); block(-16,-4,6,9,11,"brick_rose"); b.box(0,-1,5,11,7,.5,"glass"); columns(0,-4,0,5,10,.25,5,"steel"); columns(0,2,0,5,10,.25,5,"steel"); trees(10,14,22)
def mclean():
    for x,y,r in((-10,8,.3),(11,8,-.3),(0,-7,0)): house(x,y,r,11,7,6,"brick_red" if x else "white"); house(x+5,y-3,r+1.57,6,5,5,"brick_red" if x else "white")
    trees(26,6,23,"leaf_a")
def greatfalls():
    house(-8,8,.2,12,7,6,"stone"); house(9,11,-.2,8,6,5,"wood")
    for i in range(34): a_=rg.uniform(0,2*math.pi); b.box(rg.gauss(6,6),rg.gauss(-8,3.5),-.5,rg.uniform(1.5,4),rg.uniform(1.5,3.5),rg.uniform(1,5),"stone",r=a_)
    trees(24,9,23,"leaf_c")
def rosslyn(): tower(-10,7,8,8,31,.1); tower(1,10,7,7,39,.1); tower(12,6,8,7,33,.1); tower(-5,-6,7,6,24,.1); block(9,-8,9,7,13); trees(5,17,22)
def clarendon(): block(-10,9,10,8,16,"brick_brown"); block(3,11,9,7,12,"cream"); block(14,3,8,9,18,"brick_red"); block(-14,-5,7,9,10,"brick_rose"); row(3,-8,5,0,flat=True,h=5); trees(7,14,22)
def delray(): 
    mat("teal",(.05,.28,.30),.6); mat("mustard",(.60,.33,.06),.6); mat("coral",(.60,.17,.10),.6); row(0,8,7,0,("teal","mustard","coral","white"),5,4.6,True)
    for x in(-13,-4,5,14): house(x,-7,1.57,w=("white","mustard","teal","coral")[(x+13)//9])
    trees(10,15,22)
def oldtown(): row(-3,13,7,0); row(-15,-1,4,1.57); row(15,1,5,1.57); b.box(0,-1,0,9,9,5,"cream"); b.box(0,-1,5,6,6,9,"cream"); b.bwin(0,-1,5,6,6,9,3,2,.8,1.8,lit=.9,rng=rg,off=.05); columns(0,-6.2,0,6,8,.4,5); b.box(0,-1,14,4,4,5,"cream"); b.cyl(0,-1,19,2.6,5,"copper",.02,4); trees(8,16,22)
def georgetown(): row(-5,13,6,0); row(14,4,5,1.2); row(-15,1,4,1.75); spire(0,2,4,17,9,"stone"); spire(6,2,4,13,7,"stone"); b.box(3,5,0,14,6,9,"stone"); b.gable(3,5,9,14,6,3,"roof_slate","stone"); b.bwin(3,5,0,14,6,9,3,1.8,.8,1.7,lit=.8,rng=rg,off=.05); b.box(0,-11,.05,34,3,.15,"glass"); trees(6,17,22)
def dupont():
    for i in range(9): a_=.35+i*.66; row(17*math.cos(a_),17*math.sin(a_),2,a_+1.57,("brick_brown","cream","stone"),8,4,True)
    b.cyl(0,0,0,8,.3,"grass",n=30); b.cyl(0,0,.3,3.6,.9,"marble",n=24); b.cyl(0,0,1.2,.6,3,"marble",n=12); b.cyl(0,0,4.2,2.2,.4,"marble",2.5,20); trees(8,5.5,7.5); lamps(8,10)
def caphill():
    row(-2,12,7,0); row(-15,-2,4,1.57); row(15,-1,5,1.57); b.box(0,-4,0,14,7,4.4,"brick_red"); b.gable(0,-4,4.4,14,7,2.6,"roof_red","brick_red"); b.bwin(0,-4,0,14,7,4.4,1,2.2,1.3,2.6,lit=1,rng=rg,off=.05); b.cyl(-9,-6,0,1.8,8,"brick_red",n=12); b.cyl(-9,-6,8,2.3,4,"roof_slate",.02,12); trees(8,16,22)
def southwest(): block(-10,8,9,8,14,"stone"); block(3,11,10,7,17,"cream"); block(14,3,7,9,13,"brick_brown"); b.box(0,-10,.2,30,2,.5,"wood"); [b.box(x,-14,.2,1.2,7,.5,"wood") for x in(-12,-4,4,12)]; [(b.box(x,-14,.4,1.8,5,1,"white"),b.cyl(x,-14,1,.1,8,"steel",n=5),b.face([(x,-14,2),(x,-11.4,2),(x,-14,8.6)],"white")) for x in(-8,0,8)]; lamps(6,8)
def bethesda(): tower(-10,8,8,7,27,.0); block(2,11,9,8,21,"cream"); tower(13,5,7,8,31,.1); block(-13,-6,8,8,12,"brick_rose"); row(5,-8,4,0,flat=True,h=5); trees(7,15,22)
def silver(): block(-11,9,9,8,19,"cream"); block(12,9,9,8,23,"brick_brown"); b.box(0,-2,0,13,10,8,"cream"); b.box(0,-7.3,4.2,12,2,.7,"brass"); b.box(0,-8.35,4.3,11.5,.1,.5,"win_lit"); b.box(0,-6.8,0,2.2,1.6,17,"gem_ruby"); b.box(0,-7.7,6,1.1,.2,10,"win_lit"); block(-14,-6,6,8,9,"brick_red"); trees(7,16,22)
def college(): 
    b.box(0,9,0,22,8,7,"brick_red"); b.gable(0,9,7,22,8,3,"roof_slate","brick_red"); b.bwin(0,9,0,22,8,7,2,2,.9,1.9,lit=.8,rng=rg,off=.05); columns(0,3.6,0,6,9,.55,7,"white"); b.box(0,4.2,7,11,2.2,.9,"white"); b.box(0,9,9,3,3,5,"white"); b.cyl(0,9,14,1.8,7,"white",.02,8); b.box(0,-7,.0,16,14,.12,"grass"); house(-17,-4,1.57,10,6,6,"brick_red"); house(17,-4,1.57,10,6,6,"brick_red"); trees(12,11,22)
def oxon():
    block(-13,8,8,8,12,"cream"); block(13,9,8,8,10,"brick_rose"); cx,cz,r_=0,15,12.5
    for i in range(24): 
        a_,a2=6.28319*i/24,6.28319*(i+1)/24; p1,p2=(cx+r_*math.cos(a_),cz+r_*math.sin(a_)),(cx+r_*math.cos(a2),cz+r_*math.sin(a2))
        for yy in(-1.,1.): b.face([(p1[0],yy,p1[1]),(p2[0],yy,p2[1]),(p2[0]*.94,yy,(p2[1]-cz)*.94+cz),(p1[0]*.94,yy,(p1[1]-cz)*.94+cz)],("own_sapphire","win_soft")[i%2])
        b.box(p1[0],0,p1[1]-.9,1.3,1.3,1.5,"white"); q_=.12; b.face([(cx-q_*math.sin(a_),0,cz+q_*math.cos(a_)),(cx+q_*math.sin(a_),0,cz-q_*math.cos(a_)),(p1[0]+q_*math.sin(a_),0,p1[1]-q_*math.cos(a_)),(p1[0]-q_*math.sin(a_),0,p1[1]+q_*math.cos(a_))],"steel")
    for sx in(-1,1):
        for yy in(-2,2): b.face([(sx*7-.35,yy,0),(sx*7+.35,yy,0),(.35,yy,cz),(-.35,yy,cz)],"white")
    trees(7,17,22)
def capitol():
    b.box(0,0,0,40,18,2,"marble"); b.box(0,0,2,16,12,8,"marble"); 
    for sx in(-1,1): b.box(sx*14.5,0,2,11,13,7.4,"marble"); b.bwin(sx*14.5,0,2.4,11,13,6.6,2,1.6,.7,1.7,lit=.8,rng=rg,off=.05); columns(sx*14.5,-7.6,2,7,9.5,.36,6.4); b.box(sx*14.5,-7.2,8.4,10.6,2,1,"marble"); b.box(sx*8,0,2,4,9,6.4,"marble")
    b.bwin(0,0,2.4,16,12,7,2,1.7,.7,1.8,lit=.8,rng=rg,off=.05); columns(0,-7.4,2,8,14,.4,7); b.box(0,-7,9,15.4,2.4,1,"marble"); b.gable(0,-7,10,2.4,15,2.2,"marble","marble",1.5708)
    b.cyl(0,0,10,6.4,2.2,"marble",n=32); 
    for i in range(24): a_=6.28319*i/24; b.cyl(5.7*math.cos(a_),5.7*math.sin(a_),12.2,.3,5,"marble",n=6)
    b.cyl(0,0,12.2,4.8,5,"win_soft",n=32); b.cyl(0,0,17.2,6.2,.8,"marble",n=32); b.cyl(0,0,18,5.1,2.2,"marble",n=32); b.dome(0,0,20.2,5.1,7,"marble",32,9); b.cyl(0,0,27,1.3,2.6,"marble",n=12); b.cyl(0,0,27.4,1.34,1.5,"win_lit",n=12); b.dome(0,0,29.6,1.3,1.3,"marble",12,3); b.cyl(0,0,30.7,.4,2.6,"brass",.1,8)
    for i in range(6): b.box(0,-9.6-i*.6,0,15,.62,2-i*.33,"marble")
def monument(): b.cyl(0,0,0,13,.4,"grass",n=36); b.cyl(0,0,.4,6,.4,"marble",n=30); b.cyl(0,0,.8,2.9,50,"marble",1.95,4); b.cyl(0,0,50.8,1.95,3.6,"marble",.01,4); [ (b.cyl(8*math.cos(a_*.785),8*math.sin(a_*.785),.4,.09,3,"steel",n=5),b.box(8*math.cos(a_*.785)+.6,8*math.sin(a_*.785),2.6,1.2,.08,.8,"gem_ruby")) for a_ in range(8)]
def lincoln():
    b.box(0,0,0,30,23,1.2,"marble"); b.box(0,0,1.2,27,20,1.2,"marble"); b.box(0,0,2.4,18,11,8.6,"win_soft"); b.box(0,.6,2.4,18.4,11,8.6,"marble")
    for yy in(-7.6,7.6): columns(0,yy,2.4,12,22,.62,8)
    for xx in(-11,11): columns(xx,0,2.4,8,15.2,.62,8,r=1.5708)
    b.box(0,0,10.4,24,17,1.8,"marble"); b.box(0,0,12.2,19,12,2.6,"marble"); b.box(0,-5.6,2.4,4.5,.2,6.5,"win_lit")
    for i in range(6): b.box(0,-11.5-i*.8,0,14,.82,2.4-i*.4,"marble")
def station():
    b.box(0,2,0,40,12,8,"marble"); b.box(0,0,0,18,14,13,"marble"); b.box(0,0,13,19,15,1,"marble"); b.gable(0,1,14,17,12,3.6,"copper","marble"); b.bwin(0,2,1,40,12,7,1,3,1.7,4.6,lit=.9,rng=rg,off=.05)
    for x in(-5.6,0,5.6): b.box(x,-7.06,0,3.4,.12,7.4,"win_lit"); b.face([(x+1.7*math.cos(t*.3142),-7.12,7.4+1.7*math.sin(t*.3142)) for t in range(11)],"win_lit"); 
    columns(0,-7.8,0,4,17,.6,11); b.box(0,-7.6,11,18.5,1.6,1.6,"marble")
FN={"Old Town Fairfax":fairfax,"Burke":burke,"Merrifield":merrifield,"Vienna":vienna,"Tysons":tysons,"Reston":reston,"McLean":mclean,"Great Falls":greatfalls,"Rosslyn":rosslyn,"Clarendon":clarendon,"Del Ray":delray,"Old Town Alexandria":oldtown,"Georgetown":georgetown,"Dupont Circle":dupont,"Capitol Hill":caphill,"Southwest Waterfront":southwest,"Bethesda":bethesda,"Silver Spring":silver,"College Park":college,"Oxon Hill":oxon,"U.S. Capitol":capitol,"Washington Monument":monument,"Lincoln Memorial":lincoln,"Union Station":station}
OWN={"Old Town Fairfax":"ruby","Burke":"ruby","Vienna":"ruby","Tysons":"sapphire","Reston":"sapphire","Rosslyn":"sapphire","Georgetown":"emerald","Dupont Circle":"emerald","Bethesda":"emerald","Old Town Alexandria":"amber","Oxon Hill":"amber","Capitol Hill":"amber"}
mat("plate",(.012,.022,.035),.3,coat=1)
for s in J["sites"]:
    n_=s["name"]; lm=s["group"]=="LM"; b.at(s["x"],s["y"],s["z"]-.03,0,.0125); b.cyl(0,0,-4,25,7,"paving" if not lm else "grass",n=64); rim="own_"+OWN[n_] if n_ in OWN else "brass"
    for i in range(64):                       # ring round the pad: owner's colour, or brass if nobody owns it
        a_,a2=6.28319*i/64,6.28319*(i+1)/64; f=lambda r_,t,z_:(r_*math.cos(t),r_*math.sin(t),z_); b.face([f(24,a_,3.5),f(25.6,a_,3.5),f(25.6,a2,3.5),f(24,a2,3.5)],rim); b.face([f(25.6,a_,-2),f(25.6,a2,-2),f(25.6,a2,3.5),f(25.6,a_,3.5)],rim); b.face([f(24,a2,2),f(24,a_,2),f(24,a_,3.5),f(24,a2,3.5)],rim)
    b.at(s["x"],s["y"],s["z"],0,.0124 if not lm else .0140); FN[n_]()
    sz=.078 if not lm else .060; w=len(n_)*sz*.62+.07; y=s["y"]-.385; z=float(max(hz(np.linspace(s["x"]-w/2,s["x"]+w/2,15),np.full(15,y-.05)).max(),s["z"]-.03))+.075; a_=math.radians(48); pl=B(); pl.box(0,0,-.008,w,.115,.014,"plate"); pl.box(0,0,-.013,w+.018,.133,.014,"brass"); o=pl.obj("plate_"+n_); o.location=(s["x"],y,z); o.rotation_euler=(a_,0,0)
    text(n_.upper(),s["x"],y-.0085*math.sin(a_),z+.0085*math.cos(a_),sz,"ivory",rx=a_,ext=.001)
b.obj("places")
# ---- tokens: heavy polished metal, one per player, on their way round the board
for a_ in(("car",-3.15,-.62,.35,"ruby"),("plow",-1.70,-1.95,1.5,"sapphire"),("truck",.75,-1.74,.3,"emerald"),("cup",3.33,-2.2,.2,"amber")): token(*a_,z=float(hz(a_[1],a_[2]))+.03)
fy=-BH/2-F; T0=-.32
die(-2.15,fy-.42,T0,.42,.45,"ivory","black",(5,3,6)); die(-1.42,fy-.55,T0,.42,-.35,"gem_ruby","ivory",(4,2,1))
k=B()
for x,y,n_ in((2.2,fy-.50,9),(2.62,fy-.62,5),(2.5,fy-.25,13),(-4.0,fy-.5,6)):
    for i in range(n_): k.cyl(x+rg.uniform(-.012,.012),y+rg.uniform(-.012,.012),T0+i*.036,.17,.032,"brass",n=36)
k.obj("coins",bevel=.005)
k=B()                                            # boats on the Potomac
for x,y,r_ in((2.12,-1.35,1.2),(2.35,-2.6,1.7),(-2.05,2.1,.2)): k.at(x,y,float(hz(x,y))+.004,r_,.009); k.box(0,0,0,13,4,1.6,"white"); k.box(-1,0,1.6,7,3,1.8,"white"); k.bwin(-1,0,1.6,7,3,1.8,1,1.2,.9,1,lit=1,rng=rg,off=.05)
k.obj("boats")
# ---- light: last sun from the west, blue sky above, warm room behind
world((.07,.12,.24),.35); light("SUN",(-9,-5,5.2),(0,0,0),4.3,(1,.58,.30),angle=.05); light("AREA",(2,3,10),(0,0,0),520,(.42,.60,1),9); light("AREA",(7,-9,5),(0,-3,0),110,(1,.75,.5),3)
k=B(); mat("bokeh",(1,.6,.25),.5,emit=14,ecol=(1,.5,.18)); mat("room",(.05,.035,.03),.9); k.box(0,24,-1,90,.5,30,"room")
for i in range(26): k.box(rg.uniform(-24,24),rg.uniform(17,22),rg.uniform(1,9),.22,.22,.22,"bokeh")
k.obj("room")
V={"hero":((.55,-11.6,6.5),(.12,-1.0,0),37,5.6,(0,-1.4,.2)),"dc":((2.4,-4.4,2.7),(1.55,.35,.12),42,2.8,(1.6,0,.2)),"fairfax":((-4.6,-4.6,2.5),(-2.6,.2,.2),42,2.8,(-3.2,-.9,.2)),"top":((0,-.01,17),(0,0,0),45,0,None)}[VIEW]
camera(*V); render(OUT,WID,round(WID*9/16),SMP,exposure=.6)
