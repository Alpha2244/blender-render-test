"""Jaguar chases a rabbit, can't catch it. Night clay-diorama look, Blender Cycles. 10 s, 24 fps."""
import argparse, math, random, sys
from pathlib import Path
import bpy
from mathutils import Vector

ap = argparse.ArgumentParser()
ap.add_argument("--out", default="render/final"); ap.add_argument("--samples", type=int, default=32)
ap.add_argument("--percent", type=int, default=100); ap.add_argument("--stills", action="store_true")
ap.add_argument("--chunk", type=int, default=0); ap.add_argument("--chunks", type=int, default=1)
args, _ = ap.parse_known_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
rng = random.Random(7)
END = 240
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene

def mat(name, col, rough=0.75, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*col, 1); p.inputs["Roughness"].default_value = rough
    if emit:
        p.inputs["Emission Color"].default_value = (*col, 1); p.inputs["Emission Strength"].default_value = emit
    return m

ORANGE = mat("orange", (0.75, 0.27, 0.03)); DARK = mat("dark", (0.02, 0.012, 0.008))
CREAM = mat("cream", (0.8, 0.65, 0.42)); WHITE = mat("white", (0.8, 0.78, 0.74)); PINK = mat("pink", (0.75, 0.25, 0.25))
EYE = mat("eye", (0.005, 0.005, 0.005), 0.08); IRIS = mat("iris", (0.75, 0.6, 0.05), 0.2, 0.6)
CAP = mat("cap", (0.45, 0.015, 0.01), 0.45); STEM = mat("stem", (0.6, 0.45, 0.28))
WIN = mat("win", (1.0, 0.48, 0.1), 0.5, 5); GROUND = mat("ground", (0.025, 0.05, 0.02), 1)
GRASS = [mat(f"g{i}", c, 0.8) for i, c in enumerate([(0.03, 0.13, 0.035), (0.055, 0.17, 0.04), (0.02, 0.09, 0.05)])]

def obj(name, mesh, parent=None, loc=(0, 0, 0), scale=(1, 1, 1), rot=(0, 0, 0)):
    o = bpy.data.objects.new(name, mesh); S.collection.objects.link(o)
    o.parent, o.location, o.scale, o.rotation_euler = parent, loc, scale, rot
    return o

_cache = {}
def ball(m, loc, scale, parent=None, rot=(0, 0, 0)):
    if m.name not in _cache:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, radius=1)
        o = bpy.context.object; me = o.data; bpy.data.objects.remove(o)
        for p in me.polygons: p.use_smooth = True
        me.materials.append(m); _cache[m.name] = me
    return obj("b", _cache[m.name], parent, loc, scale, rot)

def empty(parent=None, loc=(0, 0, 0)):
    return obj("e", None, parent, loc)

# ---- characters face +X ----
def jaguar():
    root = empty(); body = empty(root)
    ball(ORANGE, (0, 0, .95), (.95, .42, .45), body); ball(ORANGE, (.55, 0, 1.02), (.5, .43, .5), body)
    ball(CREAM, (.1, 0, .72), (.7, .32, .22), body)
    for _ in range(46):  # rosettes on the body surface
        a, u = rng.uniform(-1.3, 1.3), rng.uniform(-.85, .75)
        side = rng.choice((-1, 1)); r = math.sqrt(1 - u * u)
        ball(DARK, (u * .95, side * .42 * r * math.cos(a), .95 + .45 * r * math.sin(a)), (.065, .035, .055), body)
    head = empty(body, (1.12, 0, 1.38))
    ball(ORANGE, (0, 0, 0), (.4, .42, .38), head); ball(CREAM, (.3, 0, -.12), (.22, .27, .17), head)
    ball(DARK, (.51, 0, -.06), (.06, .1, .055), head)
    for s in (-1, 1):
        ball(ORANGE, (-.08, s * .3, .34), (.08, .15, .17), head); ball(DARK, (-.02, s * .3, .34), (.05, .08, .1), head)
        ball(IRIS, (.33, s * .17, .09), (.07, .085, .095), head); ball(EYE, (.395, s * .165, .09), (.025, .045, .06), head)
        ball(WHITE, (.42, s * .15, .13), (.012, .016, .016), head)
        for k in range(3): ball(DARK, (.05 - .1 * k, s * (.3 + .03 * k), .24 - .04 * k), (.035, .035, .035), head)
    legs = []
    for x in (.62, -.62):
        for s in (-1, 1):
            hip = empty(body, (x, s * .27, .85)); legs.append((hip, x > 0, s))
            ball(ORANGE, (0, 0, -.3), (.17, .15, .42), hip); ball(ORANGE, (.08, 0, -.69), (.23, .17, .13), hip)
            ball(DARK, (0, s * .14, -.25), (.06, .025, .07), hip)
    tail, p = [], empty(body, (-.9, 0, 1.08))
    for i in range(9):
        ball(DARK if i > 6 or i % 3 == 2 else ORANGE, (-.08, 0, 0), (.14, .09, .09), p)
        tail.append(p); p = empty(p, (-.16, 0, 0))
    return dict(root=root, body=body, head=head, legs=legs, tail=tail)

def rabbit():
    root = empty(); body = empty(root)
    ball(WHITE, (0, 0, .42), (.42, .3, .34), body); ball(WHITE, (-.42, 0, .5), (.15, .15, .15), body)
    head = empty(body, (.36, 0, .76))
    ball(WHITE, (0, 0, 0), (.27, .27, .26), head); ball(PINK, (.27, 0, -.02), (.035, .055, .035), head)
    ears = []
    for s in (-1, 1):
        ball(EYE, (.21, s * .14, .06), (.05, .055, .07), head); ball(WHITE, (.255, s * .13, .1), (.012, .014, .014), head)
        e = empty(head, (-.05, s * .11, .2)); ears.append(e)
        ball(WHITE, (0, 0, .3), (.07, .1, .34), e); ball(PINK, (.045, 0, .3), (.035, .06, .26), e)
        ball(WHITE, (-.16, s * .22, .11), (.27, .11, .12), body); ball(WHITE, (.28, s * .15, .12), (.11, .08, .13), body)
    return dict(root=root, body=body, head=head, ears=ears)

# ---- world: path runs along x, mushroom house at x=14 ----
def house(x, y):
    h = empty(None, (x, y, 0))
    ball(STEM, (0, 0, 1.0), (1.25, 1.25, 1.7), h); ball(CAP, (0, 0, 2.75), (2.35, 2.35, 1.15), h)
    for _ in range(26):
        a, e = rng.uniform(0, math.tau), rng.uniform(.15, 1.3)
        ball(CREAM, (2.33 * math.cos(e) * math.cos(a), 2.33 * math.cos(e) * math.sin(a), 2.75 + 1.14 * math.sin(e)), (.17, .17, .09), h)
    ball(DARK, (0, -1.22, .45), (.42, .12, .62), h)  # door
    for s in (-1, 1): ball(WIN, (s * .68, -1.1, 1.35), (.22, .12, .26), h)
    l = obj("glow", bpy.data.lights.new("glow", "POINT"), h, (0, -1.9, 1.2)); l.data.energy, l.data.color = 90, (1, .5, .15)

def blade(m, h, bend):
    v, f = [], []
    for i in range(6):
        t = i / 5; w = .035 * (1 - t) + .002
        v += [(bend * t * t - w, 0, h * t), (bend * t * t + w, 0, h * t)]
        if i: f.append((2*i-2, 2*i-1, 2*i+1, 2*i))
    me = bpy.data.meshes.new("blade"); me.from_pydata(v, [], f); me.materials.append(m); return me

def world():
    bpy.ops.mesh.primitive_plane_add(size=200); bpy.context.object.data.materials.append(GROUND)
    protos = [blade(rng.choice(GRASS), rng.uniform(.35, .85), rng.uniform(-.3, .3)) for _ in range(12)]
    for _ in range(14000):
        x, y = rng.uniform(-22, 24), rng.uniform(-10, 14)
        if abs(y) < .9 or (x - 14) ** 2 + (y - 2) ** 2 < 4: continue
        k = .45 if -9 < y < 0 else 1.0  # short in front so the runners stay visible
        obj("gr", rng.choice(protos), None, (x, y, 0), (1, 1, k * rng.uniform(.7, 1.3)), (0, 0, rng.uniform(0, math.tau)))
    house(14, 2)
    for x, y, s in [(-9, 4, .35), (-2, 5, .5), (6, 3.5, .28), (10, -2.5, .2), (19, 5, .45)]:
        ball(STEM, (x, y, s), (s*.4, s*.4, s*1.3)); ball(CAP, (x, y, s*2.3), (s*1.2, s*1.2, s*.65))
    for _ in range(220):
        ball(mat_star, (rng.uniform(-90, 90), 70, rng.uniform(5, 50)), (.07,) * 3)

mat_star = mat("star", (.8, .85, 1.0), 1, 4)
world()
J, R = jaguar(), rabbit()
ball(mat("moon", (.75, .82, 1), 1, 2.5), (-12, 45, 17), (2.2,) * 3)
fly = empty(); ball(mat("fly", (1, .8, .2), .5, 30), (0, 0, 0), (.06,) * 3, fly)
fl = obj("fl", bpy.data.lights.new("fl", "POINT"), fly); fl.data.energy, fl.data.color = 60, (1, .75, .25)
w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True
bg = w.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = (.012, .022, .06, 1)
for n, e, col, rot in [("moonkey", 2.2, (.45, .6, 1), (50, 0, -30)), ("warmfill", .7, (1, .7, .45), (65, 0, 35)), ("rim", 1.5, (.4, .55, 1), (-50, 0, 20))]:
    l = obj(n, bpy.data.lights.new(n, "SUN")); l.data.energy, l.data.color = e, col
    l.rotation_euler = [math.radians(a) for a in rot]
cam = obj("cam", bpy.data.cameras.new("cam")); S.camera = cam

def lerp(a, b, t): return a + (b - a) * min(1, max(0, t))
def smooth(t): t = min(1, max(0, t)); return t * t * (3 - 2 * t)

def pose(f):
    t = (f - 1) / 24
    # ground positions: rabbit always ahead, then slips into the door
    if f <= 180:
        rx = lerp(-12, 13.2, (f - 1) / 179); ry = 0.0
        jx = rx - (3.6 - 1.5 * math.sin(math.pi * min(1, f / 180)) ** 6)
    else:
        rx = lerp(13.2, 14, (f - 180) / 18); ry = lerp(0, .9, (f - 180) / 18)
        jx = lerp(9.6, 12.6, smooth((f - 180) / 24))
    tired = smooth((f - 196) / 20)
    run = 1 - smooth((f - 188) / 16)
    ph = t * math.tau * 2.4
    J["root"].location = (jx, 0, abs(math.sin(ph)) * .28 * run)
    J["root"].rotation_euler = (0, 0, 0)
    J["body"].rotation_euler = (0, math.sin(ph) * .09 * run, 0)
    J["body"].location = (0, 0, -.3 * tired + .03 * math.sin(t * 9) * tired)
    for hip, front, s in J["legs"]:
        swing = math.sin(ph + (0 if front else math.pi) + s * .25) * .85 * run
        hip.rotation_euler = (0, -swing - (1.1 if front else -1.1) * tired, 0)
    J["head"].rotation_euler = (0, .42 * tired, -.25 * tired)  # droops and looks to camera
    for i, p in enumerate(J["tail"]):
        p.rotation_euler = (0, lerp(.16 - i * .04, -.1, tired) + math.sin(ph - i * .5) * .08 * run, math.sin(t * 3 - i * .4) * .08)
    hop = ph * 1.25
    gone = f > 198
    for o in R["root"].children_recursive: o.hide_render = gone
    peek = f > 214
    if peek:
        for o in R["root"].children_recursive: o.hide_render = False
        rx, ry = 13.6, 1.0  # safe on the roof
    R["root"].location = (rx, ry, lerp(3.0, 3.72, smooth((f - 214) / 8)) if peek else abs(math.sin(hop)) * .75)
    R["root"].rotation_euler = (0, 0, -math.pi / 2 if peek else (.9 if 180 < f else 0))
    R["body"].rotation_euler = (0, 0 if peek else -math.cos(hop) * .22, 0)
    for i, e in enumerate(R["ears"]):
        e.rotation_euler = ((i * 2 - 1) * -.15, -.2 if peek else -.75 - math.sin(hop) * .25, 0)
    fly.location = (rx - 1.0 + math.sin(t * 2.3) * .7, -.4 + math.cos(t * 3.1) * .4, 2.4 + math.sin(t * 4) * .2)
    # four shots
    if f <= 60:      c, a, lens = (lerp(-9, -5, f / 60), -13, 3.4), (jx + 2, 0, 1.2), 38
    elif f <= 120:   c, a, lens = (jx + 1.6, -8.5, 1.5), (jx + 1.8, 0, 1.0), 40
    elif f <= 180:   c, a, lens = (rx + 6, -5.5, 1.3), (rx - 1.6, 0, .9), 38
    else:            c, a, lens = (lerp(11.5, 12.6, (f - 180) / 60), lerp(-12, -9.5, (f - 180) / 60), 2.1), (12.7, .5, 2.45), 38
    cam.location = c; cam.data.lens = lens
    cam.rotation_euler = (Vector(a) - Vector(c)).to_track_quat("-Z", "Y").to_euler()
    cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 1.4
    cam.data.dof.focus_distance = (Vector(a) - Vector(c)).length

r = S.render
r.engine = "CYCLES"; S.cycles.samples = args.samples; S.cycles.use_denoising = True; S.cycles.max_bounces = 4
r.resolution_x, r.resolution_y, r.resolution_percentage = 1920, 1080, args.percent
r.image_settings.file_format = "PNG"; r.use_persistent_data = True
S.view_settings.view_transform = "AgX"; S.view_settings.exposure = .25
out = Path(args.out).absolute(); out.mkdir(parents=True, exist_ok=True)
frames = [30, 90, 160, 234] if args.stills else range(1 + args.chunk, END + 1, args.chunks)
for f in frames:
    pose(f); bpy.context.view_layer.update()
    r.filepath = str(out / f"frame_{f:04d}.png"); bpy.ops.render.render(write_still=True)
