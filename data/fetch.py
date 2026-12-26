"""Downloads the open map data the board is built from.
OpenStreetMap (ODbL, credit required) via Overpass; elevation from AWS Terrain Tiles."""
import urllib.request, urllib.parse, math, os, time, json
H=os.path.dirname(os.path.abspath(__file__)); BB="38.74,-77.43,39.06,-76.85"; FF="38.8415,-77.3140,38.8510,-77.2990"
UA={"User-Agent":"board-map-builder/1.0"}
Q={
"water":f'(way["natural"="water"]["name"]({BB});relation["natural"="water"]["name"]({BB}););out geom;',
"river":f'(way["natural"="water"]["water"="river"]({BB});relation["natural"="water"]["water"="river"]({BB});way["natural"="coastline"]({BB});way["waterway"="riverbank"]({BB}););out geom;',
"roads":f'way["highway"~"^(motorway|trunk|primary)$"]({BB});out geom;',
"metro":f'relation["route"="subway"]({BB});out geom;',
"green":f'(way["natural"="wood"]({BB})(if:length()>1500);way["leisure"~"^(park|nature_reserve)$"]({BB})(if:length()>1500);relation["leisure"~"^(park|nature_reserve)$"]({BB});relation["natural"="wood"]({BB}););out geom;',
"places":f'(node["place"~"^(city|town|village|suburb|neighbourhood|quarter|hamlet)$"]["name"]({BB});nwr["railway"="station"]["station"="subway"]({BB}););out center;',
"fairfax":f'(way["building"]({FF});way["highway"]({FF});way["leisure"]({FF});way["landuse"]({FF});way["amenity"]({FF});relation["building"]({FF});node["natural"="tree"]({FF}););out geom;',
}
EPS=["https://overpass-api.de/api/interpreter","https://overpass.kumi.systems/api/interpreter"]
for k,q in Q.items():
    p=f"{H}/{k}.json"
    if os.path.exists(p): continue
    for a in range(6):
        try:
            r=urllib.request.Request(EPS[a%2],urllib.parse.urlencode({"data":"[out:json][timeout:170];"+q}).encode(),UA)
            b=urllib.request.urlopen(r,timeout=180).read(); j=json.loads(b)
            if not j["elements"]: raise RuntimeError("empty: "+str(j.get("remark")))
            open(p,"wb").write(b); print(k,len(b)//1024,"KB",len(j["elements"]),"items",flush=True); break
        except Exception as e: print(k,"retry",a,repr(e)[:150],flush=True); time.sleep(8)
    else: print("FAILED",k,flush=True)
Z=12; S,W,N,E=map(float,BB.split(","))
def t(la,lo): n=2**Z; return int((lo+180)/360*n),int((1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*n)
x0,y0=t(N,W); x1,y1=t(S,E); os.makedirs(H+"/dem",exist_ok=True); c=0
for x in range(x0,x1+1):
    for y in range(y0,y1+1):
        p=f"{H}/dem/{Z}_{x}_{y}.png"
        if not os.path.exists(p):
            open(p,"wb").write(urllib.request.urlopen(urllib.request.Request(f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{x}/{y}.png",headers=UA),timeout=60).read())
        c+=1
print("dem tiles",c,(x0,y0,x1,y1))
