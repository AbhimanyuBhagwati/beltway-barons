"""Finds the real driving route for every road on the game map (shortest path over OpenStreetMap motorways, trunk and primary
roads) and writes everything the browser needs into game/assets."""
import json,re,heapq,math,os,sys
import numpy as np
from PIL import Image
sys.argv=["x"]; H=os.path.dirname(os.path.abspath(__file__)); A=os.path.dirname(H)+"/game/assets"; os.makedirs(A+"/board",exist_ok=True)
src=open(H+"/prep.py").read(); exec(src[:src.index("TW,TH=")].replace("__file__","H+'/prep.py'"))     # the same lens as the board
J=json.load(open(H+"/board/sites.json")); js=open(os.path.dirname(H)+"/game/js/rules.js").read()
ids=dict((b,a) for a,b in re.findall(r"P\('(\w+)', '([^']+)'",js)); E_=[e.split() for e in re.findall(r"'(\w+ \w+)'",js[js.index("export const EDGES"):js.index("export const NEAR")])]
NUDGE={"Lincoln Memorial":(-.07,0),"Union Station":(.27,.27),"Capitol Hill":(.13,-.08),"Rosslyn":(-.12,.02),"Georgetown":(0,.08),"Del Ray":(-.12,.08),"Clarendon":(-.10,-.04),"Southwest Waterfront":(.02,-.05),"Dupont Circle":(.03,.05),"Tysons":(-.06,.02)}
site={}
for s in J["sites"]: d=NUDGE.get(s["name"],(0,0)); site[ids[s["name"]]]=(s["x"]+d[0],s["y"]+d[1])
G={}; pos={}
def key(p): return (round(p["lon"],5),round(p["lat"],5))
for e in L("roads"):
    g=e["geometry"]; x,y=board([p["lon"] for p in g],[p["lat"] for p in g]); f=.62 if e["tags"]["highway"]=="motorway" else .85 if e["tags"]["highway"]=="trunk" else 1
    for i,p in enumerate(g): pos[key(p)]=(float(x[i]),float(y[i]))
    for i in range(len(g)-1):
        a,b=key(g[i]),key(g[i+1]); w=math.dist(pos[a],pos[b])*f; G.setdefault(a,{})[b]=w; G.setdefault(b,{})[a]=w
# ramps are not in the data: join roads that come within about 100 m of each other
from scipy.spatial import cKDTree
nk=list(pos); tr0=cKDTree(np.array([pos[k] for k in nk]))
for i,j in tr0.query_pairs(.03):
    a,b=nk[i],nk[j]
    if b not in G[a]: w=math.dist(pos[a],pos[b])*2+.02; G[a][b]=w; G[b][a]=w
# only the connected part of the network counts
seen=set(); best=set()
for n in G:
    if n in seen: continue
    st=[n]; comp=set()
    while st:
        q=st.pop()
        if q in comp: continue
        comp.add(q); st+=[k for k in G[q] if k not in comp]
    seen|=comp
    if len(comp)>len(best): best=comp
keys=list(best); KP=np.array([pos[k] for k in keys]); near={k:keys[int(np.hypot(*(KP-np.array(v)).T).argmin())] for k,v in site.items()}
def path(a,b,block):
    D={a:0};P={};h=[(0,a)]
    while h:
        d,n=heapq.heappop(h)
        if n==b: break
        if d>D[n]: continue
        for m,w in G[n].items():
            x,y=pos[m]; w=w*(2.5 if any(math.dist((x,y),c)<.33 for c in block) else 1)
            if d+w<D.get(m,1e9): D[m]=d+w;P[m]=n;heapq.heappush(h,(d+w,m))
    r=[b]
    while r[-1]!=a: r.append(P[r[-1]])
    return [pos[k] for k in r[::-1]]
def clean(p,a,b,step=.05):
    p=np.array(p); keep=[q for q in p if math.dist(q,a)>.36 and math.dist(q,b)>.36]     # start and end at the rim of the pad
    p=np.array([a]+[tuple(q) for q in keep]+[b]); d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; n=max(8,int(d[-1]/step)); t=np.linspace(0,d[-1],n); q=np.c_[np.interp(t,d,p[:,0]),np.interp(t,d,p[:,1])]
    for _ in range(6): q[1:-1]=(q[:-2]+2*q[1:-1]+q[2:])/4
    return q.round(3).tolist(),float(d[-1]/math.dist(a,b))
routes=[]
for a,b in E_:
    q,k=clean(path(near[a],near[b],[v for i,v in site.items() if i not in(a,b)]),site[a],site[b]); routes.append(q)
    if k>1.7: print("long way round",a,b,round(k,2))
R=json.load(open(H+"/board/roads.json")); M=json.load(open(H+"/board/metro.json")); thin=lambda l,n:[[round(v,3) for v in p] for p in (l[::n]+[l[-1]])]
json.dump({"W":BW,"H":BH,"sites":{k:[round(v[0],3),round(v[1],3)] for k,v in site.items()},"routes":routes,"belt":[thin(l,2) for l in R["belt"]],"moto":[thin(l,2) for l in R["moto"] if len(l)>8],"metro":{k:{"c":v["colour"],"p":thin(v["lines"][0],2)} for k,v in M.items()}},open(A+"/board/map.json","w"),separators=(",",":"))
Z=np.load(H+"/board/height.npy"); gx=600; gy=round(gx*BH/BW); z=np.asarray(Image.fromarray(Z).resize((gx,gy),Image.BILINEAR)); q=np.clip((z+.2)/1.2*65535,0,65535).astype("<u2"); open(A+"/board/height.bin","wb").write(q.tobytes()); print("grid",gx,gy,z.min(),z.max())
Image.open(H+"/board/ground.png").resize((4096,round(4096*BH/BW)),Image.LANCZOS).save(A+"/board/ground.jpg",quality=88)
w=Image.open(H+"/board/water.png").resize((3000,round(3000*BH/BW)),Image.LANCZOS); d=Image.open(H+"/board/depth.png").resize(w.size,Image.LANCZOS); Image.merge("RGB",(w,d,Image.new("L",w.size))).save(A+"/board/water.png",optimize=True)
rng=np.random.default_rng(3); S=np.array(list(site.values()))
def far(P,r): return P[(np.hypot(P[:,None,0]-S[None,:,0],P[:,None,1]-S[None,:,1])>r).all(1)]
rt=np.concatenate([np.array(r) for r in routes]); tr=cKDTree(rt)
T=far(np.load(H+"/board/trees.npy")[:,:2],.36); T=T[tr.query(T)[0]>.035]; T=T[rng.permutation(len(T))[:30000]]
Hs=np.load(H+"/board/houses.npy"); Hs=far(Hs[:,[0,1,3]],.37); Hs=Hs[tr.query(Hs[:,:2])[0]>.045]; B=np.load(H+"/board/blossom.npy")[:,:2]
open(A+"/board/trees.bin","wb").write(T.astype("<f4").tobytes()); open(A+"/board/houses.bin","wb").write(Hs.astype("<f4").tobytes()); open(A+"/board/blossom.bin","wb").write(B.astype("<f4").tobytes()); print("trees",len(T),"houses",len(Hs))
