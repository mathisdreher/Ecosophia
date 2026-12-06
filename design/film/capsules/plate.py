"""Render the 3D plate of one capsule with Blender (Cycles, CPU).

    blender -b -P plate.py -- <project dir> --still 12.5 out.png      one frame, at 12.5 s
    blender -b -P plate.py -- <project dir> --frames 1 600            frames 1..600 → plate/frames/
    options: --samples 6  [--noise 0.05 --min 4]   sampling (fixed, or adaptive with --noise)
             --scale 100  --threads 0  --step 1  --out frames  --no-dof

About 2 s per frame on 8 cores without a graphics card, so about one hour for a one-minute
film. The frames are independent: several Blender processes can share the range, e.g.
four of them with --threads 2 on frames 1-465, 466-930, 931-1395 and 1396-1858.

Reads <project>/plate/timeline.json, written by build.py. One Blender unit is 100 "home
pixels"; x to the right, z up, the ground line at z = 0, the camera looking along +y.
Every surface is flat emission in the brand's colours: no lights, no shadows, no glow.
What Blender adds is the camera (moves, parallax, motion blur, depth of field), the
sheet that turns over, and the roots that grow.
"""
import bpy, json, math, pathlib, random, sys

argv = sys.argv[sys.argv.index("--") + 1:]
proj = pathlib.Path(argv[0]).resolve()
opt = lambda name, default: type(default)(argv[argv.index(name) + 1]) if name in argv else default
TL = json.loads((proj / "plate" / "timeline.json").read_text())
FPS, NF = TL["fps"], TL["frames"]
F = lambda t: t * FPS + 1  # seconds → Blender frame (frame 1 = 0 s)

PAPER, EARTH, INK, MYC, MOSS = "#11150f", "#2b2016", "#ece6d8", "#d8cba9", "#9cc47a"


def lin(hexa):
    c = [int(hexa[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c] + [1.0]


def mixhex(a, b, f):
    pa, pb = [int(a[i:i + 2], 16) for i in (1, 3, 5)], [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * f):02x}" for x, y in zip(pa, pb))


# ---------- scene ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
# Flat emission needs few samples: 6 give clean edges and a clean drawing. Ask for more
# (--samples 24) if the motion blur of a fast move looks grainy; --noise turns on adaptive
# sampling, which only pays above about 16 samples.
sc.cycles.samples = opt("--samples", 6)
sc.cycles.use_adaptive_sampling = "--noise" in argv
sc.cycles.adaptive_threshold = opt("--noise", 0.05)
sc.cycles.adaptive_min_samples = opt("--min", 4)
sc.cycles.use_denoising = False
sc.cycles.max_bounces = 0
sc.cycles.transparent_max_bounces = 4
sc.cycles.pixel_filter_type = "BLACKMAN_HARRIS"
sc.cycles.filter_width = 1.5
sc.render.threads_mode = "FIXED" if opt("--threads", 0) else "AUTO"
if opt("--threads", 0):
    sc.render.threads = opt("--threads", 0)
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
sc.render.resolution_percentage = opt("--scale", 100)
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 1, NF
sc.view_settings.view_transform = "Standard"
sc.view_settings.look = "None"
sc.render.use_motion_blur = True
sc.render.motion_blur_shutter = 0.5
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGB"
sc.render.image_settings.compression = 5
sc.render.use_persistent_data = True
world = bpy.data.worlds.new("void")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = lin(PAPER)
sc.world = world
col = sc.collection


def flat(name, hexa):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    e, o = nt.nodes.new("ShaderNodeEmission"), nt.nodes.new("ShaderNodeOutputMaterial")
    e.inputs[0].default_value = lin(hexa)
    nt.links.new(e.outputs[0], o.inputs[0])
    return m


def textured(name, path):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    tex, e, o = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeEmission"), nt.nodes.new("ShaderNodeOutputMaterial")
    tex.image = bpy.data.images.load(str(path))
    tex.extension = "EXTEND"
    nt.links.new(tex.outputs[0], e.inputs[0])
    nt.links.new(e.outputs[0], o.inputs[0])
    return m


def mesh_obj(name, verts, faces, mat, uvs=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    if uvs:
        layer = me.uv_layers.new()
        for poly in me.polygons:
            for li in poly.loop_indices:
                layer.data[li].uv = uvs[me.loops[li].vertex_index]
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    col.objects.link(ob)
    return ob


def rect(name, x0, x1, z0, z1, y, mat):
    return mesh_obj(name, [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], [(0, 1, 2, 3)], mat)


def leaf(name, w, h, r, mat):
    """The brand's leaf cut: top-right and bottom-left corners rounded. Origin at the centre."""
    pts, n = [], 10
    pts += [(-w / 2 + r, -h / 2), (w / 2, -h / 2), (w / 2, h / 2 - r)]
    pts += [(w / 2 - r + r * math.cos(a), h / 2 - r + r * math.sin(a)) for a in [math.pi / 2 * i / n for i in range(1, n + 1)]]
    pts += [(-w / 2, h / 2), (-w / 2, -h / 2 + r)]
    pts += [(-w / 2 + r + r * math.cos(a), -h / 2 + r + r * math.sin(a)) for a in [math.pi + math.pi / 2 * i / n for i in range(1, n)]]
    return mesh_obj(name, [(x, 0, z) for x, z in pts], [tuple(range(len(pts)))], mat,
                    [((x + w / 2) / w, (z + h / 2) / h) for x, z in pts])


def keys(idblock, path, pairs, index=-1, interp="LINEAR"):
    """pairs: [(seconds, value)]"""
    for t, v in pairs:
        if index >= 0:
            getattr(idblock, path)[index] = v
        else:
            setattr(idblock, path, v)
        idblock.keyframe_insert(path, index=index, frame=F(t))
    for fc in idblock.animation_data.action.fcurves:
        if fc.data_path == path and (index < 0 or fc.array_index == index):
            for kp in fc.keyframe_points:
                kp.interpolation = interp


def sampled(idblock, path, index, fn, t0, t1):
    """One key per frame between t0 and t1: exact easing, exact motion blur."""
    f0, f1 = int(math.floor(F(t0))), int(math.ceil(F(t1)))
    keys(idblock, path, [((f - 1) / FPS, fn(min(1, max(0, ((f - 1) / FPS - t0) / (t1 - t0))))) for f in range(f0, f1 + 1)], index)


px = lambda x: (x - 540) / 100  # home pixels → units
pz = lambda y: (1160 - y) / 100

# ---------- the ground: a section through the soil, and its line ----------
rect("earth", -90, 90, -90, 0, 0.03, flat("earth", EARTH))
ink = flat("ink", INK)
rect("groundline", -90, 90, -0.02, 0.01, 0.0, ink)
# the line is drawn from the left in the first 0.7 s: a cover in the colours behind it slides away
cov_a, cov_b = rect("cover-void", -5.9, 90, 0, 0.02, -0.01, flat("void", PAPER)), rect("cover-earth", -5.9, 90, -0.03, 0, -0.01, flat("earth2", EARTH))
for cov in (cov_a, cov_b):
    sampled(cov, "location", 0, lambda u: 12.5 * (1 - (1 - u) ** 3), 0.0, 0.7)
    keys(cov, "hide_render", [(0, False), (0.75, True)], interp="CONSTANT")

# ---------- far trunks: the night forest, barely lighter than the night ----------
rnd = random.Random(7)
for i in range(26):
    y = rnd.uniform(10, 46)
    x = rnd.uniform(-70, 70) * (1 + y / 40)
    w = rnd.uniform(0.3, 0.9) * (1 + y / 30)
    rect(f"trunk{i}", x, x + w, -90, 120, y, flat(f"trunk{i}", mixhex(PAPER, "#2a3325", rnd.uniform(0.08, 0.2) * (1 - y / 70))))

# ---------- dust between the lens and the ground: depth when the camera travels ----------
D0 = 9.6 / (18 / 35)  # distance at which the 19.2-unit-tall home frame fills the picture
S = TL["sheet"]


def on_a_sheet(x, y, z):
    """Would this speck sit in front of a portrait when the camera rests? (a speck on a face reads as dirt)"""
    f = D0 / (y + D0)
    for camz, (x0, x1, z0, z1) in ((2.0, (px(S["x"]) - 0.5, px(S["x"] + S["w"]) + 0.5, pz(S["y"] + S["h"]) - 0.5, pz(S["y"]) + 0.5)),
                                   (-6.0, (-4.7, 3.8, -6.3, -0.1))):
        wx, wz = x * f, camz + (z - camz) * f
        if x0 < wx < x1 and z0 < wz < z1:
            return True
    return False


verts, faces = [], []
for i in range(340):
    y = rnd.uniform(-13, -1.5)
    x, z, r = rnd.uniform(-30, 30), rnd.uniform(-20, 14), rnd.uniform(0.012, 0.035)
    if on_a_sheet(x, y, z):
        continue
    b = len(verts)
    verts += [(x + r * math.cos(a), y, z + r * math.sin(a)) for a in [math.tau * k / 8 for k in range(8)]]
    faces.append(tuple(range(b, b + 8)))
dust = mesh_obj("dust", verts, faces, flat("dust", "#6f7a5c"))
keys(dust, "location", [(0, 0.0), (TL["D"], 0.5)], index=0)
keys(dust, "location", [(0, 0.0), (TL["D"], 0.35)], index=2)

# ---------- the sheet: portrait on one face, title page on the other ----------
cx, cz = px(S["x"] + S["w"] / 2), pz(S["y"] + S["h"] / 2)
front = leaf("sheet-portrait", S["w"] / 100, S["h"] / 100, S["r"] / 100, textured("portrait", proj / "plate" / TL["faces"]["portrait"]))
back = leaf("sheet-book", S["w"] / 100, S["h"] / 100, S["r"] / 100, textured("book", proj / "plate" / TL["faces"]["book"]))
for ob in (front, back):
    ob.location = (cx, 0, cz)
a, mid, b = S["flip"]
H = math.pi / 2
keys(front, "rotation_euler", [(0, 0.0)], index=2)
sampled(front, "rotation_euler", 2, lambda u: H * u * u, a, mid)  # turns away, accelerating
keys(back, "rotation_euler", [(0, -H)], index=2)
sampled(back, "rotation_euler", 2, lambda u: -H * (1 - u) ** 3, mid, b)  # the other face arrives and settles
# while the camera is away at the quote, the sheet goes back to the portrait
keys(front, "rotation_euler", [(S["back"] - 0.04, H), (S["back"], 0.0)], index=2, interp="CONSTANT")
keys(back, "rotation_euler", [(S["back"] - 0.04, 0.0), (S["back"], -H)], index=2, interp="CONSTANT")
keys(front, "hide_render", [(0, False), (mid + 0.02, True), (S["back"], False)], interp="CONSTANT")
keys(back, "hide_render", [(0, True), (mid - 0.02, False), (S["back"], True)], interp="CONSTANT")

# ---------- roots ----------
root_mat = [flat(f"root{d}", mixhex(EARTH, MYC, f)) for d, f in enumerate([0.34, 0.3, 0.26])]
spore = flat("spore", mixhex(EARTH, MOSS, 0.55))


def tube(name, pts, radius, mat, t0, dur, until=None):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    sp = cu.splines.new("NURBS")
    sp.points.add(len(pts) - 1)
    for p, co in zip(sp.points, pts):
        p.co = (*co, 1.0)
    sp.order_u = 3
    sp.use_endpoint_u = True
    cu.resolution_u = 6
    cu.bevel_depth = radius
    cu.bevel_resolution = 2
    cu.use_fill_caps = True
    cu.materials.append(mat)
    ob = bpy.data.objects.new(name, cu)
    col.objects.link(ob)
    keys(cu, "bevel_factor_end", [(0, 0.0), (t0, 0.0), (t0 + dur, 1.0)])
    if until:
        keys(ob, "hide_render", [(0, False), (until, True)], interp="CONSTANT")
    return ob


def dot(name, co, radius, mat, t, grow=0.3, until=None):
    verts = [(radius * math.cos(a), 0, radius * math.sin(a)) for a in [math.tau * k / 16 for k in range(16)]]
    ob = mesh_obj(name, verts, [tuple(range(16))], mat)
    ob.location = co
    for i in range(3):
        keys(ob, "scale", [(0, 0.0), (t, 0.0), (t + grow, 1.0)], index=i)
    if until:
        keys(ob, "hide_render", [(0, False), (until, True)], interp="CONSTANT")
    return ob


for i, r in enumerate(TL["roots"]):
    tube(f"root{i}", r["pts"], [0.016, 0.012, 0.009][r["depth"]], root_mat[r["depth"]], r["t0"], r["d"])
    if r["depth"] == 0:
        x, y, z = r["pts"][-1]
        dot(f"spore{i}", (x, y - 0.01, z), 0.06, spore, r["t0"] + r["d"])

# ---------- the mycelium under the portrait: small sheets, and the hyphae between them ----------
myc = flat("mycelium", MYC)
NW, NH = 2.64, 1.76
GONE = TL["m"]["s6"][1]  # the mycelium is only there while the camera is under the ground
pdir = (proj / "plate" / TL["portraits"]).resolve()
npos = []
for i, n in enumerate(TL["nodes"]):
    ob = leaf(f"node{i}", NW, NH, 0.2, textured(f"node{i}", pdir / f"{n['id']}.webp"))
    x, z = px(n["x"]) + NW / 2, -n["y"] / 100 - NH / 2
    ob.location = (x, -0.02, z)
    npos.append((x, z))
    show, hide = TL["m"]["s5"][0], GONE
    if n["t"] is not None:  # it turns in, like the sheet
        keys(ob, "rotation_euler", [(0, -H)], index=2)
        sampled(ob, "rotation_euler", 2, lambda u: -H * (1 - u) ** 3, n["t"], n["t"] + 0.45)
        show = n["t"]
    keys(ob, "hide_render", [(0, True), (show, False), (hide, True)], interp="CONSTANT")
if len(npos) > 1:  # a dialogue: dots, an arrow at each end
    (x0, z0), (x1, z1) = npos[0], npos[1]
    top, bot, t = z0 - NH / 2 - 0.2, z1 + NH / 2 + 0.22, TL["hyphae"]["dots"]
    for k in range(6):
        dot(f"h1dot{k}", (x0, -0.03, top - 0.07 - (top - bot - 0.14) * k / 5), 0.026, myc, t + 0.08 * k, 0.15, GONE)
    for name, zz, s, tt in (("h1up", top + 0.08, 1, t), ("h1down", bot - 0.08, -1, t + 0.5)):
        ob = mesh_obj(name, [(-0.1, 0, -0.16 * s), (0.1, 0, -0.16 * s), (0, 0, 0)], [(0, 1, 2)], myc)
        ob.location = (x0, -0.03, zz)
        for i in range(3):
            keys(ob, "scale", [(0, 0.0), (tt, 0.0), (tt + 0.15, 1.0)], index=i)
        keys(ob, "hide_render", [(0, False), (GONE, True)], interp="CONSTANT")
if len(npos) > 2:  # an influence: one line from the author to the one who received, one arrow
    (x0, z0), (x2, z2) = npos[0], npos[2]
    p0, p3 = (x0 + 0.78, z0 - NH / 2 - 0.06), (x2, z2 + NH / 2 + 0.24)
    p1, p2 = (p0[0], p0[1] - 0.68), (p3[0], p3[1] + 0.56)
    bez = lambda u: tuple((1 - u) ** 3 * a + 3 * (1 - u) ** 2 * u * b + 3 * (1 - u) * u * u * c + u ** 3 * d for a, b, c, d in zip(p0, p1, p2, p3))
    t = TL["hyphae"]["curve"]
    tube("h2", [(x, -0.03, z) for x, z in [bez(k / 24) for k in range(25)]], 0.016, myc, t, 0.6, GONE)
    ob = mesh_obj("h2head", [(-0.1, 0, 0.16), (0.1, 0, 0.16), (0, 0, 0)], [(0, 1, 2)], myc)
    ob.location = (p3[0], -0.03, p3[1] - 0.08)
    for i in range(3):
        keys(ob, "scale", [(0, 0.0), (t + 0.5, 0.0), (t + 0.65, 1.0)], index=i)
    keys(ob, "hide_render", [(0, False), (GONE, True)], interp="CONSTANT")

# ---------- camera ----------
cd = bpy.data.cameras.new("cam")
cd.lens, cd.sensor_fit, cd.sensor_height = 35, "VERTICAL", 36
cd.dof.use_dof = "--no-dof" not in argv
cd.dof.aperture_fstop = 0.16
cd.clip_end = 400
camo = bpy.data.objects.new("cam", cd)
col.objects.link(camo)
sc.camera = camo
camo.rotation_mode = "XYZ"
tracks = {("location", 0): [], ("location", 1): [], ("location", 2): [], ("rotation_euler", 0): [], ("rotation_euler", 2): []}
focus = []
for f, (x, z, k, yaw, pitch) in enumerate(TL["cam"]):
    t = f / FPS
    d = D0 / k
    # a turn pivots around the point looked at, so the subject stays in frame
    yw, pt = math.radians(yaw), math.radians(pitch)
    tracks[("location", 0)].append((t, x + d * math.sin(yw) * math.cos(pt)))
    tracks[("location", 1)].append((t, -d * math.cos(yw) * math.cos(pt)))
    tracks[("location", 2)].append((t, z - d * math.sin(pt)))
    tracks[("rotation_euler", 0)].append((t, H + pt))
    tracks[("rotation_euler", 2)].append((t, yw))
    focus.append((t, d))
camo.rotation_euler = (H, 0, 0)
for (path, idx), pairs in tracks.items():
    keys(camo, path, pairs, index=idx)
cd.dof.focus_distance = D0
cd.animation_data_create()
for t, d in focus[::3]:
    cd.dof.focus_distance = d
    cd.keyframe_insert("dof.focus_distance", frame=F(t))

# ---------- render ----------
if "--still" in argv:
    i = argv.index("--still")
    sc.render.use_persistent_data = False
    sc.frame_set(int(round(F(float(argv[i + 1])))))
    sc.render.filepath = str(pathlib.Path(argv[i + 2]).resolve())
    bpy.ops.render.render(write_still=True)
elif "--frames" in argv:
    i = argv.index("--frames")
    sc.frame_start, sc.frame_end = int(argv[i + 1]), int(argv[i + 2])
    sc.frame_step = opt("--step", 1)
    out = proj / "plate" / opt("--out", "frames")
    out.mkdir(exist_ok=True)
    sc.render.filepath = str(out) + "/"
    sc.render.use_overwrite = False
    bpy.ops.render.render(animation=True)
if "--save" in argv:
    bpy.ops.wm.save_as_mainfile(filepath=str(proj / "plate" / "scene.blend"))
