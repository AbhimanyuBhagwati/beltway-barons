"""Flat picture of the prepared board data, to check positions before any 3D work."""
from PIL import Image,ImageDraw
import json
im=Image.open("data/board/ground.png").convert("RGB"); w=Image.open("data/board/water.png"); im.paste((30,80,100),mask=w); d=ImageDraw.Draw(im); j=json.load(open("data/board/sites.json"));W,H=im.size
P=lambda x,y:((x/j["BW"]+.5)*W,(.5-y/j["BH"])*H)
for r in json.load(open("data/board/roads.json")).values():
    for l in r: d.line([P(*q) for q in l],fill=(255,200,60),width=14)
for m in json.load(open("data/board/metro.json")).values():
    for l in m["lines"]: d.line([P(*q) for q in l],fill=m["colour"],width=9)
for s in j["sites"]:
    x,y=P(s["x"],s["y"]); d.ellipse((x-120,y-120,x+120,y+120),outline="white",width=8); d.text((x-100,y-20),s["name"],fill="white",font_size=60)
im.resize((1800,int(1800*H/W))).save("renders/_map_check.png")
