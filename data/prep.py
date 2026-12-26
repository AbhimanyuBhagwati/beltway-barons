"""Turns the raw map data into board-space files Blender can read (data/board/*, data/fairfax_town.json).
Board: 12 units wide (1 unit = 10 cm on the table). DC and Fairfax are magnified by a smooth lens."""
import json,math,os,re
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from scipy import ndimage as ni
from shapely.geometry import LineString,Polygon
from shapely.ops import polygonize,unary_union,linemerge
H=os.path.dirname(os.path.abspath(__file__)); O=H+"/board"; os.makedirs(O,exist_ok=True)
L=lambda k:json.load(open(f"{H}/{k}.json"))["elements"]
S,W,N,E=38.74,-77.43,39.06,-76.85
LA0=(S+N)/2; LO0=(W+E)/2; KX=111.32*math.cos(math.radians(LA0)); KY=110.99
KW=(E-W)*KX; BW=12.0; SC=BW/KW; BH=(N-S)*KY*SC
def km(lo,la): return (np.asarray(lo)-LO0)*KX,(np.asarray(la)-LA0)*KY
LENS=[(*km(-77.036,38.893),1.3,9.0),(*km(-77.3063,38.8462),0.7,4.5)]
def warp(x,y):
    dx=dy=0
    for cx,cy,a,R in LENS:
        k=a*np.exp(-((x-cx)**2+(y-cy)**2)/R**2); dx=dx+(x-cx)*k; dy=dy+(y-cy)*k
    return x+dx,y+dy
def board(lo,la):
    x,y=warp(*km(lo,la)); return x*SC,y*SC
TW,TH=6000,int(round(6000*BH/BW))
def px(x,y): return (np.asarray(x)/BW+.5)*TW,(.5-np.asarray(y)/BH)*TH
def geom(g): return board([p["lon"] for p in g if p],[p["lat"] for p in g if p])
def ring(g):
    x,y=px(*geom(g)); return list(zip(x.tolist(),y.tolist()))
def polys(e):
    if e["type"]=="way":
        g=e.get("geometry",[]); return ([ring(g)] if len(g)>3 else []),[]
    out,inn=[],[]
    for role,dst in(("outer",out),("inner",inn)):
        ls=[LineString(ring(m["geometry"])) for m in e.get("members",[]) if m.get("role",role)==role and len(m.get("geometry",[]))>1]
        if ls: dst+= [list(p.exterior.coords) for p in polygonize(unary_union(ls))]
    return out,inn
def mask(els):
    im=Image.new("L",(TW,TH),0); d=ImageDraw.Draw(im)
    for e in els:
        o,i=polys(e)
        for r in o: d.polygon(r,fill=255)
        for r in i: d.polygon(r,fill=0)
    return np.asarray(im)>127
from concurrent.futures import ThreadPoolExecutor
G=L("green")
with ThreadPoolExecutor(4) as ex:   # PIL and scipy release the lock while painting
    river,lakes,wood,park=ex.map(mask,[L("river"),[e for e in L("water") if "Creek" not in e["tags"]["name"] and "Run" not in e["tags"]["name"]],
        [e for e in G if e["tags"].get("natural")=="wood"],[e for e in G if e["tags"].get("natural")!="wood"]])
water=river|lakes
# drop specks that would only read as noise
lab,n=ni.label(water); sz=ni.sum(water,lab,range(1,n+1)); water=np.isin(lab,1+np.where(sz>500)[0])
print("water %.1f%% wood %.1f%% park %.1f%%"%(water.mean()*100,wood.mean()*100,park.mean()*100))
# ---- terrain: sample DEM through the inverse lens
Z=12; X0,Y0,X1,Y1=1167,1564,1173,1569
dem=np.zeros(((Y1-Y0+1)*256,(X1-X0+1)*256))
for x in range(X0,X1+1):
    for y in range(Y0,Y1+1):
        a=np.asarray(Image.open(f"{H}/dem/{Z}_{x}_{y}.png").convert("RGB")).astype(float)
        dem[(y-Y0)*256:(y-Y0+1)*256,(x-X0)*256:(x-X0+1)*256]=a[...,0]*256+a[...,1]+a[...,2]/256-32768
GX,GY=1800,int(round(1800*BH/BW))
bx,by=np.meshgrid(np.linspace(-BW/2,BW/2,GX),np.linspace(BH/2,-BH/2,GY)); tx,ty=bx/SC,by/SC; ux,uy=tx.copy(),ty.copy()
for _ in range(60):
    wx,wy=warp(ux,uy); ux+=(tx-wx)*.6; uy+=(ty-wy)*.6
print("lens inverse error km",np.abs(warp(ux,uy)[0]-tx).max())
lo=ux/KX+LO0; la=uy/KY+LA0; n=2**Z*256
pxx=(lo+180)/360*n-X0*256; pyy=(1-np.arcsinh(np.tan(np.radians(la)))/math.pi)/2*n-Y0*256
elev=ni.map_coordinates(dem,[pyy,pxx],order=1,mode="nearest"); elev=np.clip(ni.gaussian_filter(elev,2.2),0,None)
print("elevation m",elev.min(),elev.max())
wg=np.asarray(Image.fromarray((water*255).astype(np.uint8)).resize((GX,GY),Image.BOX))/255.
ZS=.0042                                   # board units per metre (about 17x real relief)
z=elev*ZS
lvl=ni.minimum_filter(z,9); lvl=ni.gaussian_filter(lvl,5)
w=ni.gaussian_filter(wg,.7); z=z+0.03; z=z*(1-w)+(lvl-.012)*w
np.save(O+"/height.npy",z.astype(np.float32))
def hz(x,y):
    x,y=np.atleast_1d(x),np.atleast_1d(y)
    return ni.map_coordinates(z,[(.5-y/BH)*(GY-1),(x/BW+.5)*(GX-1)],order=1,mode="nearest")
# ---- roads and metro as lines
def lines(gs,tol):
    m=linemerge(unary_union([LineString(list(zip(*geom(g)))) for g in gs if len(g)>1])) ; m=[m] if m.geom_type=="LineString" else list(m.geoms)
    r=[]
    for l in m:
        l=l.simplify(tol)
        if l.length<.04: continue
        k=max(2,int(l.length/.025)); p=np.array([l.interpolate(i/(k-1),normalized=True).coords[0] for i in range(k)])
        ok=(abs(p[:,0])<BW/2-.01)&(abs(p[:,1])<BH/2-.01)
        for s in np.split(np.arange(k),np.where(np.diff(ok.astype(int))!=0)[0]+1):
            if ok[s[0]] and len(s)>2: r.append(p[s].tolist())
    return r
R=L("roads"); T=lambda e,k:e["tags"].get(k) or ""
belt=[e["geometry"] for e in R if T(e,"highway")=="motorway" and re.search(r"\bI 495\b",T(e,"ref")) and "EXPR" not in T(e,"ref").upper()]
moto=[e["geometry"] for e in R if T(e,"highway")=="motorway" and not re.search("I 495|EXPR|Express",T(e,"ref"))]
json.dump({"belt":lines(belt,.004),"moto":lines(moto,.004)},open(O+"/roads.json","w"))
seen={}
for e in L("metro"):
    r=e["tags"]["ref"]; q=sum(len(m.get("geometry",[])) for m in e["members"] if m["type"]=="way" and not m["role"].startswith("platform"))
    if r not in seen or q>seen[r][0]: seen[r]=(q,e)
json.dump({r:{"colour":e["tags"]["colour"],"lines":lines([m["geometry"] for m in e["members"] if m["type"]=="way" and not m["role"].startswith("platform")],.006)} for r,(q,e) in seen.items()},open(O+"/metro.json","w"))
# ---- painted ground
rng=np.random.default_rng(7)
def noise(s): 
    a=ni.zoom(rng.random((int(TH/s)+3,int(TW/s)+3)),s,order=1)[:TH,:TW]; return a-.5
nz=noise(160)*.5+noise(40)*.3+noise(9)*.2
small=lambda m,s:ni.gaussian_filter(np.asarray(m,np.float32),s)
city=np.zeros((TH,TW),np.float32); d0=Image.new("L",(TW,TH),0); d=ImageDraw.Draw(d0)
for e in R: 
    d.line(ring(e["geometry"]),fill=255,width=16)
city=np.clip(small(np.asarray(d0)>0,38)*2.1,0,1)
c=lambda *v:np.array(v,np.float32)
g=c(.30,.36,.16)[None,None]*(1+nz[...,None]*.7); tan=c(.52,.46,.36)*(1+nz[...,None]*.35)
col=g*(1-city[...,None])+tan*city[...,None]
wd=small(wood,3)[...,None]; pk=small(park,3)[...,None]
col=col*(1-pk*.85)+c(.27,.38,.14)*(1+nz[...,None]*.5)*pk*.85
col=col*(1-wd*.85)+c(.15,.23,.09)*(1+nz[...,None]*.6)*wd*.85
dist=ni.distance_transform_edt(~water); shore=np.clip(1-dist/9,0,1)[...,None]; col=col*(1-shore*.7)+c(.62,.54,.38)*shore*.7
im=Image.fromarray((np.clip(col,0,1)*255).astype(np.uint8)); d=ImageDraw.Draw(im)
for hw,wd_,cc in(("primary",5,(196,182,150)),("trunk",7,(214,198,162))):
    for e in R:
        if T(e,"highway")==hw: d.line(ring(e["geometry"]),fill=cc,width=wd_,joint="curve")
im.save(O+"/ground.png")
dep=np.clip(ni.distance_transform_edt(water)/70,0,1); Image.fromarray((dep*255).astype(np.uint8)).save(O+"/depth.png")
Image.fromarray((water*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2)).save(O+"/water.png")
# ---- places on the board (OSM coordinates; [dx,dy] nudges in board units keep neighbours apart)
P={"Old Town Fairfax":(38.8462,-77.3064,"FX",0,0),"Burke":(38.7771,-77.2755,"FX",0,.1),"Merrifield":(38.8741,-77.2275,"FX",.05,-.12),"Vienna":(38.9014,-77.2652,"FX",-.05,0),
"Tysons":(38.9186,-77.2315,"TC",.05,.03),"Reston":(38.9588,-77.3586,"TC",0,0),"McLean":(38.9343,-77.1776,"TC",0,.05),"Great Falls":(38.9982,-77.2883,"TC",0,0),
"Rosslyn":(38.8968,-77.0725,"RV",-.08,.0),"Clarendon":(38.8858,-77.0970,"RV",-.12,-.08),"Del Ray":(38.8254,-77.0585,"RV",-.1,.05),"Old Town Alexandria":(38.8051,-77.0470,"RV",-.05,-.12),
"Georgetown":(38.9052,-77.0628,"DC",0,.12),"Dupont Circle":(38.9109,-77.0427,"DC",.12,.12),"Capitol Hill":(38.8890,-77.0003,"DC",.22,-.12),"Southwest Waterfront":(38.8777,-77.0208,"DC",.03,-.03),
"Bethesda":(38.9847,-77.0942,"MD",0,0),"Silver Spring":(38.9959,-77.0276,"MD",0,0),"College Park":(38.9807,-76.9369,"MD",0,0),"Oxon Hill":(38.8034,-76.9897,"MD",.05,.05),
"U.S. Capitol":(38.8899,-77.0091,"LM",0,0),"Washington Monument":(38.8895,-77.0353,"LM",0,0),"Lincoln Memorial":(38.8893,-77.0502,"LM",.02,0),"Union Station":(38.8973,-77.0063,"LM",.02,.14)}
sites=[]
for k,(la_,lo_,g_,dx,dy) in P.items():
    x,y=board(lo_,la_); x=float(x)+dx; y=float(y)+dy; sites.append(dict(name=k,group=g_,x=x,y=y,z=float(hz(x,y)[0]),wet=bool(water[int(px(x,y)[1]),int(px(x,y)[0])])))
XY=np.array([(s["x"],s["y"]) for s in sites])
from scipy.spatial.distance import pdist,squareform
D=squareform(pdist(XY))+np.eye(len(XY))*9
for i in np.argsort(D.min(1))[:8]: print("closest",sites[i]["name"],"->",sites[int(D[i].argmin())]["name"],round(float(D[i].min()),2),"wet" if sites[i]["wet"] else "")
json.dump({"BW":BW,"BH":BH,"sites":sites},open(O+"/sites.json","w"),indent=1)
# ---- scatter
roadpx=Image.new("L",(TW,TH),0); d=ImageDraw.Draw(roadpx)
for e in R: d.line(ring(e["geometry"]),fill=255,width=24 if T(e,"highway")=="motorway" else 12)
block=(np.asarray(roadpx)>0)|ni.binary_dilation(water,iterations=5)
for s in sites:
    a,b=px(s["x"],s["y"]); yy,xx=np.ogrid[:TH,:TW]; r=(.30 if s["group"]=="LM" else .27)*TW/BW; block|=((xx-a)**2+(yy-b)**2<r*r)
def scatter(n,prob):
    x=rng.uniform(-BW/2+.03,BW/2-.03,n); y=rng.uniform(-BH/2+.03,BH/2-.03,n); a,b=px(x,y); a=a.astype(int); b=b.astype(int)
    k=(~block[b,a])&(rng.random(n)<prob[b,a]); x,y=x[k],y[k]; return np.stack([x,y,hz(x,y)],1).astype(np.float32)
wsoft=small(wood,2); np.save(O+"/trees.npy",scatter(330000,np.clip(wsoft*.95+small(park,2)*.16+.09*(1-city),0,1)))
h=scatter(150000,np.clip(city*.42*(1-np.clip(wsoft+small(park,2),0,1)),0,1))
x,y=board(-77.036,38.90); dd=np.hypot(h[:,0]-x,h[:,1]-y); np.save(O+"/houses.npy",np.c_[h,np.exp(-(dd/1.3)**2)].astype(np.float32))
tb=board(-77.0385,38.8845); a=rng.uniform(0,6.283,900); r=rng.uniform(.10,.22,900); bx_,by_=tb[0]+np.cos(a)*r,tb[1]+np.sin(a)*r; p=px(bx_,by_); k=~water[p[1].astype(int),p[0].astype(int)]
np.save(O+"/blossom.npy",np.stack([bx_,by_,hz(bx_,by_)],1)[k].astype(np.float32))
print("trees",len(np.load(O+"/trees.npy")),"houses",len(h),"blossom",int(k.sum()))
# ---- Old Town Fairfax at street scale, metres from the town centre
c0=(38.8462,-77.3064); m=lambda g:[[round((p["lon"]-c0[1])*111320*math.cos(math.radians(c0[0])),2),round((p["lat"]-c0[0])*110990,2)] for p in g]
F=L("fairfax"); out={"b":[],"r":[],"g":[],"p":[]}
for e in F:
    t=e.get("tags",{})
    if "building" in t:
        gs=[e["geometry"]] if e["type"]=="way" else [q["geometry"] for q in e["members"] if q["role"]=="outer" and "geometry" in q]
        for g in gs: out["b"].append(dict(p=m(g)[:-1],name=t.get("name"),kind=t["building"],lv=t.get("building:levels"),street=t.get("addr:street"),id=e["id"]))
    elif "highway" in t and e["type"]=="way": out["r"].append(dict(p=m(e["geometry"]),kind=t["highway"],name=t.get("name"),service=t.get("service")))
    elif t.get("leisure") or t.get("landuse") in("grass","cemetery","recreation_ground","village_green"): out["g"].append(m(e["geometry"])) if "geometry" in e else 0
    elif t.get("amenity")=="parking" and "geometry" in e: out["p"].append(m(e["geometry"]))
json.dump(out,open(H+"/fairfax_town.json","w")); print({k:len(v) for k,v in out.items()})
for b in out["b"]:
    if b["name"] and re.search("Town Hall|Courthouse|Ratcliffe|Library|Fire Station|Mosby|Hamrock|Judicial",b["name"]): print(b["name"],np.mean(b["p"],0).round())
