"""Look test 2: Old Town Fairfax at street level, on its real building footprints and streets (OpenStreetMap).
Heights are estimated unless the map gives floors. Usage: blender -b -P blender/town.py -- OUT WIDTH SAMPLES [view]"""
import sys,os,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
A=sys.argv[sys.argv.index("--")+1:]; OUT=os.path.abspath(A[0]); WID=int(A[1]); SMP=int(A[2]); VIEW=A[3] if len(A)>3 else "hero"
reset(); mat("win_lit",(1,.6,.25),.4,emit=2.1,ecol=(1,.50,.16)); mat("win_soft",(1,.7,.4),.4,emit=.8,ecol=(1,.56,.24)); mat("lamp",(1,.8,.5),.4,emit=14,ecol=(1,.58,.22)); base_materials(); rg=random.Random(11); J=json.load(open(ROOT+"/data/fairfax_town.json")); K=.1     # 1 unit = 10 m
def area(q): return sum(q[i][0]*q[(i+1)%len(q)][1]-q[(i+1)%len(q)][0]*q[i][1] for i in range(len(q)))/2
def obb(q):
    P=np.array(q); best=None
    for i in range(len(P)):
        d=P[(i+1)%len(P)]-P[i]; L=np.hypot(*d)
        if L<1: continue
        a=math.atan2(d[1],d[0]); c,s=math.cos(a),math.sin(a); U=P@np.array([[c,-s],[s,c]]); lo,hi=U.min(0),U.max(0); w,h=hi-lo
        if best is None or w*h<best[0]: m=(lo+hi)/2; best=(w*h,float(m[0]*c-m[1]*s),float(m[0]*s+m[1]*c),float(w),float(h),a)
    _,x,y,w,h,a=best; return (x,y,w,h,a) if w>=h else (x,y,h,w,a+math.pi/2)
for n_,c in(("aw_red",(.42,.03,.03)),("aw_green",(.03,.16,.08)),("aw_navy",(.03,.06,.18)),("aw_cream",(.7,.6,.42))): mat(n_,c,.8)
for i,c in enumerate(((.5,.02,.02),(.03,.09,.3),(.6,.6,.58),(.03,.03,.035),(.25,.27,.29),(.05,.2,.16))): mat(f"car{i}",c,.2,.3,coat=1)
mat("yellow",(.7,.42,.04),.7); mat("line",(.65,.64,.6),.7); mat("park",(.075,.072,.072),.9)
b=B().at(0,0,0,0,K); boxes=[]; polys=[]
def cornice(q,h,m_="cream"):
    n=len(q)
    for i in range(n):
        p0,p1=q[i],q[(i+1)%n]; L=math.dist(p0,p1)
        if L<.5: continue
        nx,ny=(p1[1]-p0[1])/L*.35,-(p1[0]-p0[0])/L*.35; o0,o1=(p0[0]+nx,p0[1]+ny),(p1[0]+nx,p1[1]+ny)
        b.face([(*o0,h-.7),(*o1,h-.7),(*o1,h),(*o0,h)],m_); b.face([(*o0,h),(*o1,h),(*p1,h),(*p0,h)],m_); b.face([(*p0,h-.7),(*p1,h-.7),(*o1,h-.7),(*o0,h-.7)],m_)
for e in J["b"]:
    q=[tuple(v) for v in e["p"]]
    if len(q)<3: continue
    ar=area(q)
    if ar<0: q=q[::-1]; ar=-ar
    if ar<14: continue
    x,y,w,d,a=obb(q); nm=e["name"] or ""; kd=e["kind"]; lv=e["lv"]; polys.append(np.array(q)); core=-150<x<330 and -130<y<150; rect=ar/(w*d)
    c_,s_=math.cos(a),math.sin(a)
    if nm=="Old Town Hall":                    # white hall with a columned porch and a cupola
        H=9; b.prism(q,0,H,"white","roof_slate"); b.gable(x,y,H,w,d,4.6,"roof_slate","white",a,over=.05); cornice(q,H,"white")
        for i in range(len(q)): b.windows(q[i],q[(i+1)%len(q)],.6,H-1,2,3.0,1.3,2.6,lit=.95,rng=rg,sill="cream",off=.06)
        # the porch goes on the short end that looks at Main Street
        ms=min((math.dist((x+t*w/2*c_,y+t*w/2*s_),v),t) for r_ in J["r"] if r_["name"]=="Main Street" for v in r_["p"] for t in(-1,1))[1]
        px_,py_=x+ms*(w/2+2)*c_,y+ms*(w/2+2)*s_
        for i in range(6): u=(i-2.5)*(d-1.6)/5; b.cyl(px_+ms*1.5*c_-u*s_,py_+ms*1.5*s_+u*c_,.5,.42,H-1.3,"white",.36,16)
        b.box(px_,py_,0,4.4,d+.6,.5,"stone",r=a); b.box(px_,py_,H-.8,4.4,d+.4,1,"white",r=a); b.gable(px_,py_,H+.2,4.6,d+.4,4.2,"roof_slate","white",a,over=.03)
        b.box(x+ms*w*.28*c_,y+ms*w*.28*s_,H+3,3,3,3.4,"white",r=a); b.bwin(x+ms*w*.28*c_,y+ms*w*.28*s_,H+3.8,3,3,2.4,1,2.4,1.3,2,a,lit=1,rng=rg,off=.05); b.dome(x+ms*w*.28*c_,y+ms*w*.28*s_,H+6.4,1.7,2.2,"copper",16,5); b.cyl(x+ms*w*.28*c_,y+ms*w*.28*s_,H+8.5,.12,3,"brass",.03,6); HALL=(x,y); continue
    if "Historic Courthouse" in nm:
        H=9.5; b.prism(q,0,H,"brick_red","roof_slate"); b.hip(x,y,H,w,d,5,"roof_slate",a); cornice(q,H,"white"); b.cyl(x,y,H+3.6,2,3.6,"white",n=8); b.cyl(x,y,H+4.4,2.04,1.8,"win_lit",n=8); b.dome(x,y,H+7.2,2.2,2.2,"copper",16,5); b.cyl(x,y,H+9.2,.12,2.5,"brass",.03,6)
        for i in range(len(q)): b.windows(q[i],q[(i+1)%len(q)],.5,H-1,2,3.4,1.3,2.4,lit=.8,rng=rg,sill="white",off=.06)
        continue
    house=kd in("house","detached","residential","shed","garage","semidetached_house","terrace") or(ar<230 and not core)
    if lv: H=float(str(lv).split(";")[0])*3.4
    elif "Judicial" in nm or "Courthouse" in nm or "Detention" in nm: H=19
    elif house: H=3.2 if ar<45 else rg.choice([5.6,6,6.4])
    elif core: H=rg.choice([7.2,7.8,8.6,10.8]) if ar<1800 else rg.choice([8,11.5])
    else: H=rg.choice([5,7.5,11]) if ar<2500 else 13
    if "Ratcliffe" in nm: house=True
    wall=rg.choice(["white","cream","brick_rose","brick_red","brick_white"]) if house else rg.choice(["brick_red","brick_red","brick_brown","brick_rose","brick_white","cream"]) if ar<3500 else rg.choice(["brick_brown","brick_rose","stone"])
    if "Ratcliffe" in nm: wall="brick_red"
    pitched=(house or(core and ar<330 and rg.random()<.45)) and rect>.62
    if pitched:
        b.prism(q,0,H,wall,"roof_flat")
        rf=rg.choice(["roof_slate","roof_slate","roof_red"])
        if rg.random()<.75: b.gable(x,y,H,w,d,min(d*.42,4.6),rf,wall,a)
        else: b.hip(x,y,H,w,d,min(d*.42,4.6),rf,a)
        if ar>70: b.box(x+w*.33*c_,y+w*.33*s_,H,.9,.9,min(d*.42,4.6)+1.2,"brick_red",r=a)
    else:
        b.prism(q,0,H,wall,cap=False); b.face([(*v,H-.9) for v in q],"roof_flat"); cornice(q,H,rg.choice(["cream","white","stone"]))
        for _ in range(int(min(7,ar/160))):
            u,v=rg.uniform(-.32,.32)*w,rg.uniform(-.32,.32)*d; b.box(x+u*c_-v*s_,y+u*s_+v*c_,H-.9,rg.uniform(1.2,2.6),rg.uniform(1.2,2.2),rg.uniform(.9,1.7),"steel" if rg.random()<.3 else "stone",r=a)
    fl=max(1,round(H/3.4)); shop=core and not house and ar>70
    for i in range(len(q)):
        p0,p1=q[i],q[(i+1)%len(q)]; L=math.dist(p0,p1)
        if L<2.2: continue
        if shop:
            b.windows(p0,p1,.25,3.1,1,3.6,2.9,2.45,lit=.86,rng=rg,sill="black",off=.06)
            if fl>1: b.windows(p0,p1,3.5,H-4.5,max(1,fl-1),2.7,1.15,1.75,lit=.5,rng=rg,sill="cream",off=.06)
            if L>5 and rg.random()<.62:
                m_=rg.choice(["aw_red","aw_green","aw_navy","aw_cream"]); nx,ny=(p1[1]-p0[1])/L,-(p1[0]-p0[0])/L; n_=max(1,int(L/3.6)); ux,uy=(p1[0]-p0[0])/L,(p1[1]-p0[1])/L
                for j in range(n_):
                    s0,s1=(j+.08)*L/n_,(j+.92)*L/n_; f=lambda t,o,z:(p0[0]+ux*t+nx*o,p0[1]+uy*t+ny*o,z); b.face([f(s0,1.5,2.65),f(s1,1.5,2.65),f(s1,.08,3.45),f(s0,.08,3.45)],m_); b.face([f(s0,1.5,2.35),f(s1,1.5,2.35),f(s1,1.5,2.65),f(s0,1.5,2.65)],m_)
        else: b.windows(p0,p1,.5,H-.9,fl,2.9 if house else 2.8,1.1,1.5,lit=.42,rng=rg,sill="white" if house else "cream",off=.06)
b.obj("buildings")
# ---- streets
W={"primary":13,"secondary":12,"tertiary":11,"primary_link":7,"secondary_link":7,"unclassified":8.5,"residential":8,"service":5,"footway":1.9,"path":1.6,"pedestrian":5,"steps":1.8,"cycleway":2.4}
g=B().at(0,0,0,0,K); segs=[]; MAIN=("primary","secondary","tertiary"); layer={"footway":.05,"path":.05,"steps":.05,"cycleway":.05,"pedestrian":.055,"service":.07,"residential":.09,"unclassified":.09}
def strip(P,w,z,m_,off=0):
    P=np.array(P); d=np.diff(P,axis=0); L=np.hypot(*d.T)+1e-9; n=np.c_[-d[:,1]/L,d[:,0]/L]; v=np.vstack([n[:1],(n[1:]+n[:-1])/np.maximum(.5,(1+(n[1:]*n[:-1]).sum(1))/1)[:,None],n[-1:]]) if len(n)>1 else np.vstack([n,n]); l_,r_=P+v*(off+w/2),P+v*(off-w/2)
    for i in range(len(P)-1): g.face([(*r_[i],z),(*r_[i+1],z),(*l_[i+1],z),(*l_[i],z)],m_)
for q in J["p"]: g.face([(*v,.03) for v in (q[:-1] if area(q)>0 else q[:-1][::-1])],"park")
for e in J["r"]:
    k_=e["kind"]; w=W.get(k_); 
    if not w or len(e["p"])<2: continue
    z=layer.get(k_,.12); P=e["p"]; veh=k_ in MAIN or k_ in("residential","unclassified","service")
    if k_ in MAIN or k_ in("residential","unclassified"): strip(P,w+6 if k_ in MAIN else w+4,z-.045,"paving")
    strip(P,w,z,"asphalt" if veh else "paving")
    if veh:
        for v in P: g.cyl(*v,z-.012,w/2,.01,"asphalt",n=16)
    if veh: segs+= [(P[i],P[i+1],w) for i in range(len(P)-1)]
    if k_ in MAIN: strip(P,.16,z+.02,"yellow",.18); strip(P,.16,z+.02,"yellow",-.18); [strip(P,.13,z+.02,"line",t*(w/2-.5)) for t in(-1,1)]
g.obj("streets")
S0=np.array([s[0] for s in segs]);S1=np.array([s[1] for s in segs]);SW=np.array([s[2] for s in segs])
def clear(x,y,road=1.5,bld=1.5):
    p=np.array([x,y]); d=S1-S0; t=np.clip(((p-S0)*d).sum(1)/np.maximum((d*d).sum(1),1e-6),0,1); 
    if (np.hypot(*(S0+d*t[:,None]-p).T)<SW/2+road).any(): return False
    for q in polys:
        lo,hi=q.min(0)-bld,q.max(0)+bld
        if lo[0]<x<hi[0] and lo[1]<y<hi[1]:
            a,c=q,np.roll(q,-1,0); cr=((a[:,1]>y)!=(c[:,1]>y))&(x<(c[:,0]-a[:,0])*(y-a[:,1])/(c[:,1]-a[:,1]+1e-12)+a[:,0])
            if cr.sum()%2: return False
            d=c-a; t=np.clip(((p-a)*d).sum(1)/np.maximum((d*d).sum(1),1e-9),0,1)
            if (np.hypot(*(a+d*t[:,None]-p).T)<bld).any(): return False
    return True
def walk(P,step,start=0):
    P=np.array(P); d=np.diff(P,axis=0); L=np.hypot(*d.T); ac=np.r_[0,np.cumsum(L)]; t=start
    while t<ac[-1]: i=min(int(np.searchsorted(ac,t,"right"))-1,len(L)-1); u=d[i]/max(L[i],1e-9); yield P[i]+u*(t-ac[i]),u; t+=step
o=B().at(0,0,0,0,K); trees=[]; cars=B()
def car(x,y,a,z=.13,on=True):
    m_=f"car{rg.randrange(6)}"; cars.at(x*K,y*K,z*K,a,K); cars.box(0,0,.35,4.4,1.8,.65,m_); cars.box(-.25,0,1.,2.4,1.6,.55,"win_off",m_)
    for u in(-1.4,1.4): cars.box(u,0,.02,.66,1.86,.62,"black")
    for v in(-.6,.6): cars.box(2.21,v,.6,.05,.36,.2,"head" if on else "steel"); cars.box(-2.21,v,.6,.05,.36,.2,"tail" if on else "aw_red")
for e in J["r"]:
    k_=e["kind"]
    if k_ in MAIN:
        w=W[k_]
        for n_,(p,u) in enumerate(walk(e["p"],17,rg.uniform(0,14))):
            for sd in(1,-1):
                x,y=p+np.array([-u[1],u[0]])*sd*(w/2+1.3)
                if not clear(x,y,.6,.8): continue
                if (n_+(sd>0))%2: o.cyl(x,y,.1,.09,4.3,"black",.06,6); o.cyl(x,y,4.4,.30,.5,"lamp",.22,8); o.cyl(x,y,4.9,.34,.22,"black",.05,8); o.cyl(x,y,.1,.2,.5,"black",n=8)
                else: trees.append((x,y,0))
        for p,u in walk(e["p"],15,rg.uniform(4,15)):
            if rg.random()<.42: sd=rg.choice((1,-1)); x,y=p+np.array([-u[1],u[0]])*sd*-2.7; car(x,y,math.atan2(u[1],u[0])+(0 if sd>0 else math.pi))
    elif k_=="service" and e["service"]=="parking_aisle":
        for p,u in walk(e["p"],2.9,2):
            for sd in(1,-1):
                x,y=p+np.array([-u[1],u[0]])*sd*5.4
                if rg.random()<.42 and clear(x,y,1.0,2.4): car(x,y,math.atan2(u[1],u[0])+math.pi/2,.04,False)
# strings of bulbs across Main Street in the old centre
for e in J["r"]:
    if e["name"]=="Main Street" and e["kind"] in MAIN:
        for p,u in walk(e["p"],11,3):
            if 20<p[0]<235:
                n=np.array([-u[1],u[0]]); 
                for i in range(15): t=i/14*2-1; x,y=p+n*t*8.2+u*1.2*math.sin(i*2.1); o.box(x,y,6.6+1.5*t*t,.17,.17,.17,"lamp")
                for sd in(-1,1): o.cyl(*(p+n*8.2*sd),.05,.07,8.1,"black",n=5)
o.obj("street_things"); cars.obj("cars")
n0=0
while n0<2600:
    x,y=rg.uniform(-640,640),rg.uniform(-520,520); n0+=1
    if clear(x,y,2.2,3.2) and rg.random()<(.45 if -120<x<300 and -100<y<120 else 1): trees.append((x,y,0))
rn=np.random.default_rng(5)
for i in range(240):                            # woods closing off the far side
    for _ in range(9): a=rg.uniform(0,6.283); r_=rg.uniform(700,1500); trees.append((r_*math.cos(a),r_*math.sin(a)*.85,0))
T=np.array(trees)*K; pk=rn.integers(0,8,len(T)); print("trees",len(T))
for i in range(8): scatter(f"t{i}",T[pk==i],tree(f"tr{i}","blossom" if i==3 else ("leaf_a","leaf_b","leaf_c")[i%3],(.24+.035*i),(.72+.09*i),i,sub=2))
# ---- ground
m=mat("ground",rough=.95); n=m.node_tree.nodes; l=m.node_tree.links; t=n.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value=.35; t.inputs["Detail"].default_value=8; c=n.new("ShaderNodeTexCoord"); l.new(c.outputs["Object"],t.inputs["Vector"]); r_=n.new("ShaderNodeValToRGB"); e=r_.color_ramp.elements; e[0].position=.36; e[0].color=(.055,.10,.022,1); e[1].position=.68; e[1].color=(.15,.19,.06,1); l.new(t.outputs[0],r_.inputs[0]); l.new(r_.outputs[0],n["Principled BSDF"].inputs["Base Color"])
g=B(); g.face([(-400,-400,0),(400,-400,0),(400,400,0),(-400,400,0)],"ground"); g.obj("ground")
# ---- the ruby commuter car parked on Main Street, and the street's nameplate
best=min(((abs(p[0]-(HALL[0]-25)),tuple(p),tuple(u)) for e in J["r"] if e["name"]=="Main Street" and e["kind"] in MAIN for p,u in walk(e["p"],1)),key=lambda q:q[0]); p,u=best[1],best[2]; u=u if u[0]>0 else (-u[0],-u[1]); TK=(p[0]*K,p[1]*K); print("hall",HALL,"token",p)
token("car",TK[0],TK[1],math.atan2(u[1],u[0]),"ruby",k_=.044,z=.02)
world((.10,.15,.30),.55); light("SUN",(-9,-4.5,4.2),(0,0,0),3.6,(1,.55,.28),angle=.03)
hx,hy=HALL[0]*K,HALL[1]*K
V={"hero":((hx-10.5,hy-14.5,8.2),(hx-2.2,hy+1.6,.3),42,.24,(hx-2.2,hy-.6,.4)),"street":((TK[0]-u[0]*3.6+u[1]*.45,TK[1]-u[1]*3.6-u[0]*.45,.85),(TK[0]+u[0]*1.5-u[1]*.25,TK[1]+u[1]*1.5+u[0]*.25,.62),30,.35,(TK[0],TK[1],.5)),"map":((6,-1,95),(6,0,0),40,0,None)}[VIEW]
camera(*V); render(OUT,WID,round(WID*9/16),SMP,exposure=.55)
