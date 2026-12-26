"""Models everything that drives: the four player pieces, the tour bus and a Metro car.
blender -b -P blender/export_vehicles.py   ->  game/assets/vehicles.glb  (add "-- shot" for a check picture)
The nose points along +x. "body" takes the player's colour in the game; every other material keeps its own."""
import bpy, math, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.read_factory_settings(use_empty=True)
COL = {"body": (.75, .03, .04), "glass": (.015, .025, .04), "tyre": (.012, .012, .014), "trim": (.05, .05, .06), "chrome": (.62, .64, .68), "cream": (.86, .80, .66),
       "lampW": (1, .86, .55), "lampR": (1, .03, .02), "beacon": (1, .42, .02), "winlit": (1, .72, .36), "steel": (.50, .54, .60), "yellow": (.95, .60, .03),
       "coffee": (.10, .04, .02), "alu": (.60, .63, .67), "stripe": (1, 1, 1), "busred": (.62, .02, .03), "skin": (.55, .33, .22), "shirt": (.05, .22, .5)}
MAT = {}
for n, c in COL.items():
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*c, 1)
    b.inputs["Roughness"].default_value = {"body": .22, "glass": .08, "chrome": .2, "steel": .32, "tyre": .9, "alu": .35}.get(n, .5)
    b.inputs["Metallic"].default_value = {"chrome": 1, "steel": .8, "alu": .5}.get(n, 0); MAT[n] = m
parts = []


def solid(v, f, mat, bevel=.03, seg=3):
    me = bpy.data.meshes.new("p"); me.from_pydata(v, [], f); me.materials.append(MAT[mat]); o = bpy.data.objects.new("p", me); bpy.context.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o; bpy.ops.object.select_all(action="DESELECT"); o.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode="OBJECT")
    if bevel:
        q = o.modifiers.new("b", "BEVEL"); q.width = bevel; q.segments = seg; q.limit_method = "ANGLE"; q.angle_limit = math.radians(28); q.harden_normals = False
        bpy.ops.object.modifier_apply(modifier="b")
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(38)); parts.append(o); return o


def side(profile, w, mat, y=0, bevel=.03, seg=3, top=1):      # a side view (x,z) pulled out to width w; top<1 leans the upper points inwards
    n = len(profile); z0 = min(p[1] for p in profile); z1 = max(p[1] for p in profile); k = lambda z: 1 + (top - 1) * (z - z0) / (z1 - z0 or 1)
    v = [(x, y - w / 2 * k(z), z) for x, z in profile] + [(x, y + w / 2 * k(z), z) for x, z in profile]
    return solid(v, [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], mat, bevel, seg)


def box(x, y, z, l, w, h, mat, bevel=.015, seg=2): return side([(x - l / 2, z), (x - l / 2, z + h), (x + l / 2, z + h), (x + l / 2, z)], w, mat, y, bevel, seg)


def turn(ring, mat, x=0, y=0, z=0, n=28, axis="z", bevel=0):  # lathe: ring is (radius, height)
    v = []; f = []
    for r, h in ring:
        for i in range(n):
            a = i * 2 * math.pi / n; c, s = r * math.cos(a), r * math.sin(a); v.append((x + c, y + s, z + h) if axis == "z" else (x + c, y + h, z + s))
    for j in range(len(ring) - 1): f += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    f += [tuple(range(n)), tuple(range((len(ring) - 1) * n, len(ring) * n))]; return solid(v, f, mat, bevel)


def wheels(xs, w, r=.2, t=.17):
    for x in xs:
        for s in (-1, 1):
            y = s * (w / 2 - t / 2 + .035); turn([(r * .86, -t / 2), (r, -t / 2 + .03), (r, t / 2 - .03), (r * .86, t / 2)], "tyre", x, y, r, 22, "y"); turn([(r * .56, -.01), (r * .5, .012 * s)], "chrome", x, y + s * (t / 2 + .006), r, 14, "y")


def done(name):
    bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in parts]; bpy.context.view_layer.objects.active = parts[0]; bpy.ops.object.join(); o = bpy.context.object; o.name = o.data.name = name; parts.clear(); return o


def lamps(x0, x1, w, z, s=.13):
    for y in (-1, 1): box(x1, y * (w / 2 - .15), z, .05, .19, s, "lampW", .012); box(x0, y * (w / 2 - .14), z, .05, .17, s * .9, "lampR", .012)


# commuter car
side([(-1.0, .2), (-1.02, .46), (-.94, .57), (.42, .6), (.9, .5), (1.0, .4), (1.0, .2)], .92, "body", bevel=.05, seg=4)
side([(-.82, .55), (-.55, .9), (.12, .9), (.5, .56)], .82, "glass", bevel=.04, top=.84); side([(-.58, .87), (-.52, .935), (.09, .935), (.16, .87)], .70, "body", bevel=.03)
for s in (-1, 1): side([(-.24, .56), (-.22, .9), (-.15, .9), (-.13, .56)], .05, "body", s * .365, .01, 1); box(.36, s * .5, .58, .1, .1, .07, "body", .02); box(-.05, s * .462, .5, .16, .02, .03, "chrome", .005)
box(1.0, 0, .2, .08, .86, .1, "trim"); box(-1.0, 0, .2, .08, .86, .1, "trim"); box(1.005, 0, .36, .03, .36, .08, "trim", .01); lamps(-1.015, .985, .92, .37); wheels((-.6, .6), .92); done("tok_car")
# snowplow
box(-.42, 0, .28, 1.3, .8, .16, "trim"); side([(-1.05, .42), (-1.12, .86), (-.02, .86), (-.02, .42)], .9, "body", bevel=.04); box(-.56, 0, .84, .92, .74, .09, "cream", .04)
side([(.02, .3), (.02, 1.14), (.56, 1.14), (.68, .76), (.98, .7), (1.0, .3)], .86, "body", bevel=.05, seg=4); side([(.545, 1.06), (.6, 1.06), (.70, .79), (.645, .79)], .7, "glass", bevel=.01)
for s in (-1, 1): side([(.12, .78), (.12, 1.05), (.5, 1.05), (.58, .78)], .02, "glass", s * .432, .006, 1); box(.98, s * .3, .5, .06, .17, .13, "lampW", .012); box(-1.1, s * .32, .5, .04, .14, .12, "lampR", .012); box(1.1, s * .24, .22, .3, .06, .08, "trim")
box(.3, 0, 1.14, .1, .56, .04, "trim"); [turn([(.07, 0), (.065, .1), (.03, .13)], "beacon", .3, y, 1.17, 16) for y in (-.2, .2)]
side([(1.24, .04), (1.17, .2), (1.18, .42), (1.27, .58), (1.33, .58), (1.25, .42), (1.24, .2), (1.32, .04)], 1.34, "steel", bevel=.012); box(1.3, 0, .56, .07, 1.36, .05, "yellow", .01); wheels((-.68, .6), .92, .24, .19); done("tok_plow")
# food truck
side([(-1.08, .24), (-1.08, 1.16), (-.98, 1.24), (.5, 1.24), (.58, 1.14), (.58, .24)], .96, "body", bevel=.05, seg=4); side([(.52, .24), (.52, 1.0), (.68, 1.0), (.88, .66), (1.06, .58), (1.06, .24)], .9, "body", bevel=.05, seg=4)
side([(.70, .97), (.75, .97), (.92, .67), (.87, .67)], .74, "glass", bevel=.008); box(-.25, 0, .4, 1.62, .985, .09, "cream", .01)
for s in (-1, 1):
    box(-.3, s * .475, .62, .92, .03, .36, "winlit", .01); box(-.3, s * .56, .57, 1.0, .2, .04, "chrome", .01)
    for i in range(6): x = -.3 - .5 + (i + .5) / 6; solid([(x - 1 / 12, s * .47, 1.08), (x + 1 / 12, s * .47, 1.08), (x + 1 / 12, s * .80, .94), (x - 1 / 12, s * .80, .94), (x - 1 / 12, s * .47, 1.05), (x + 1 / 12, s * .47, 1.05), (x + 1 / 12, s * .80, .91), (x - 1 / 12, s * .80, .91)], [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], ("body", "cream")[i % 2], 0)
turn([(.13, 0), (.13, .08), (.17, .1), (.14, .16)], "chrome", -.7, .1, 1.23, 18); box(-.1, 0, 1.23, .4, .34, .08, "cream", .02); lamps(-1.09, 1.045, .92, .42); box(1.06, 0, .22, .07, .86, .1, "trim"); wheels((-.66, .68), .96, .21); done("tok_truck")
# coffee cup on a delivery cart
side([(-.92, .24), (-.95, .42), (-.86, .5), (.7, .5), (.94, .42), (.96, .24)], .94, "body", bevel=.05, seg=4); box(0, 0, .48, 1.5, .8, .05, "cream", .02)
turn([(.36, 0), (.47, .86)], "cream", -.05, 0, .52, 36); turn([(.402, .22), (.462, .62)], "body", -.05, 0, .52, 36); turn([(.5, 0), (.5, .07), (.44, .09), (.42, .16), (.38, .17)], "trim", -.05, 0, 1.37, 36); box(.2, 0, 1.53, .09, .05, .02, "coffee", .004)
lamps(-.945, .95, .92, .33, .11); wheels((-.56, .56), .94); done("tok_cup")
# open-top tour bus
side([(-1.4, .26), (-1.42, .98), (-1.36, 1.02), (1.3, 1.02), (1.4, .94), (1.42, .26)], .96, "busred", bevel=.05, seg=4); box(0, 0, .99, 2.76, .98, .07, "cream", .02)
side([(-1.4, 1.04), (-1.4, 1.36), (-1.34, 1.36), (-1.34, 1.04)], .94, "busred", bevel=.01); side([(1.3, 1.04), (1.24, 1.46), (1.28, 1.46), (1.36, 1.04)], .9, "glass", bevel=.008)
for s in (-1, 1):
    box(0, s * .462, 1.04, 2.7, .035, .22, "busred", .01); box(0, s * .462, 1.27, 2.7, .03, .03, "chrome", .006); box(-.02, s * .474, .3, 2.5, .02, .1, "cream", .005)
    for i in range(6): box(-1.08 + i * .43, s * .474, .56, .36, .02, .3, "winlit" if i % 3 else "glass", .01)
box(1.405, 0, .56, .03, .76, .34, "glass", .01)
for i in range(6):
    for y in (-.24, .24):
        x = -1.08 + i * .4; box(x, y, 1.04, .09, .34, .24, "trim", .02)
        if (i * 5 + (y > 0) * 3) % 4: turn([(.09, 0), (.08, .2)], ("shirt", "yellow", "cream")[(i + (y > 0)) % 3], x + .12, y, 1.1, 12); turn([(.05, 0), (.075, .05), (.05, .13)], "skin", x + .12, y, 1.31, 12)
lamps(-1.42, 1.405, .92, .36); wheels((-.86, .9), .96, .22); done("bus")
# Metro car: rounded metal body with a dark window band and a stripe in the colour of its line
L, Wd = 1.16, .36; sec = [(-.15, .03), (-.18, .08), (-.18, .28), (-.13, .37), (.13, .37), (.18, .28), (.18, .08), (.15, .03)]; n = len(sec)
solid([(-L / 2, y, z) for y, z in sec] + [(L / 2, y, z) for y, z in sec], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], "alu", .018, 2)
for s in (-1, 1):
    box(0, s * .1815, .185, L * .93, .008, .095, "glass", 0); box(0, s * .1815, .115, L * .97, .01, .035, "stripe", 0)
    for i in range(7): x = -.45 + i * .15; (box(x, s * .186, .2, .1, .006, .065, "winlit", 0) if i not in (1, 5) else box(x, s * .1845, .06, .1, .012, .24, "chrome", 0))
for e in (-1, 1): box(e * L / 2, 0, .2, .014, .22, .1, "glass", 0); [box(e * (L / 2 + .004), y, .1, .014, .05, .035, "lampW" if e > 0 else "lampR", 0) for y in (-.11, .11)]
box(0, 0, .365, .7, .16, .02, "trim", .005); done("metro")
tri = sum(len(p.vertices) - 2 for o in bpy.data.objects if o.type == "MESH" for p in o.data.polygons); print("triangles", tri)
bpy.ops.export_scene.gltf(filepath=ROOT + "/game/assets/vehicles.glb", export_format="GLB", export_yup=True, export_apply=True, export_normals=True, export_texcoords=False, export_animations=False)
if "shot" in sys.argv:
    for i, o in enumerate(sorted((o for o in bpy.data.objects if o.type == "MESH"), key=lambda o: o.name)): o.location = ((i % 3) * 3.3 - 3.3, -(i // 3) * 2.6, 0); o.rotation_euler = (0, 0, -.6)
    bpy.data.objects["metro"].scale = (2, 2, 2)
    S = bpy.context.scene; w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.5, .6, .75, 1)
    bpy.ops.mesh.primitive_plane_add(size=60); bpy.ops.object.light_add(type="SUN", rotation=(.7, .3, .4)); bpy.context.object.data.energy = 3.5
    bpy.ops.object.camera_add(location=(0, -11.5, 8), rotation=(math.radians(50), 0, 0)); S.camera = bpy.context.object; S.camera.data.lens = 38; S.render.engine = "CYCLES"; S.cycles.samples = 24; S.cycles.use_denoising = True
    S.render.resolution_x, S.render.resolution_y = 1500, 900; S.render.filepath = ROOT + "/renders/motion/vehicles.png"; bpy.ops.render.render(write_still=True)
