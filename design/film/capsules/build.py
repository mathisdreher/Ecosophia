#!/usr/bin/env python3
"""Build one Ecosophia capsule (HyperFrames project) from an episode file.

    python3 build.py episodes/01-elisee-reclus.json

Reads  <project>/assets/voice/timings.json (written by mix.py) when it exists: the
       voice, placed on the music's beats, is the clock. Without it, durations are
       estimated from the text.
Writes <project>/index.html          the 2D layer: text, captions, sound
       <project>/plate/timeline.json  what plate.py (Blender) needs: camera per frame,
                                      roots, sheets, cues
       <project>/plate/face-*.png     the two faces of the sheet (portrait, title page)

The picture is one 3D plate rendered by Blender plus text laid over it. The text lives
in "home pixels": the 1080×1920 frame as the camera sees it at rest in front of the
portrait, 100 px for one Blender unit, ground line at y = 1160. A per-frame transform
on #world keeps that text locked to the plate while the camera moves.
"""
import json, math, random, sys, html, pathlib, subprocess, shutil, glob, os

HERE = pathlib.Path(__file__).parent
ep_path = pathlib.Path(sys.argv[1])
ep = json.loads(ep_path.read_text())
proj = HERE / f"{ep['door']:02d}-{ep['id']}"
plate = proj / "plate"
plate.mkdir(parents=True, exist_ok=True)
esc = html.escape
FPS = 30
COLORS = {"humus": "#cf9a6e", "slate": "#8db7d0", "moss": "#9cc47a"}
NBSP = " "
QX, EX = -1400, 1400  # where the quote and the end card stand, in home pixels
MOVES = ep.get("moves", ["s4", "s5", "s6", "s7"])  # scenes that open with a camera move


def typo(s):
    """French spacing: no line break before : ; ? ! » or after «."""
    for p in [" :", " ;", " ?", " !", " »"]:
        s = s.replace(p, NBSP + p[1])
    return s.replace("« ", "«" + NBSP)


# ---------- assets: taken from the Ecosophia repository when the project folder lacks them ----------
def ensure_assets():
    repo = next((d for d in HERE.parents if (d / "public" / "portraits").is_dir()), None)
    want = {f"assets/portraits/{i}.webp": f"public/portraits/{i}.webp" for i in [ep["id"]] + [lk["id"] for lk in ep["links"]]}
    want["assets/brand/ecosophia-logo-night.svg"] = "public/brand/ecosophia-logo-night.svg"
    fs = "node_modules/@fontsource-variable"
    want.update({
        "assets/fonts/fraunces-latin-opsz-normal.woff2": f"{fs}/fraunces/files/fraunces-latin-opsz-normal.woff2",
        "assets/fonts/fraunces-latin-opsz-italic.woff2": f"{fs}/fraunces/files/fraunces-latin-opsz-italic.woff2",
        "assets/fonts/instrument-sans-latin-wght-normal.woff2": f"{fs}/instrument-sans/files/instrument-sans-latin-wght-normal.woff2",
        "assets/fonts/ibm-plex-mono-latin-400-normal.woff2": "node_modules/@fontsource/ibm-plex-mono/files/ibm-plex-mono-latin-400-normal.woff2",
    })
    for dst, src in want.items():
        if (proj / dst).exists():
            continue
        if not repo or not (repo / src).exists():
            sys.exit(f"Il manque {dst} : lancer `npm install` à la racine du dépôt, ou copier {src} à la main.")
        (proj / dst).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(repo / src, proj / dst)
    for name, body in {
        "hyperframes.json": {"$schema": "https://hyperframes.heygen.com/schema/hyperframes.json", "registry": "https://raw.githubusercontent.com/heygen-com/hyperframes/main/registry", "paths": {"blocks": "compositions", "components": "compositions/components", "assets": "assets"}},
        "meta.json": {"id": proj.name, "name": proj.name},
    }.items():
        if not (proj / name).exists():
            (proj / name).write_text(json.dumps(body, indent=2) + "\n")


ensure_assets()

# ---------- clock ----------
voice_file = proj / "assets" / "voice" / "timings.json"
voiced = json.loads(voice_file.read_text()) if voice_file.exists() else None
BEAT = voiced["beat"] if voiced else 0.83
t, k = BEAT, 0
for i, sc in enumerate(ep["scenes"]):
    for j, ln in enumerate(sc["lines"]):
        if voiced:
            v = voiced["lines"][k]
            ln["start"], ln["end"], ln["words"] = v["start"], v["end"], v.get("words")
        else:
            if j == 0 and i:
                t += BEAT if sc["id"] in MOVES else 0.2
            ln["start"] = t
            ln["end"] = t + len(ln["say"]) / ln.get("rate", 16) + ln.get("extra", 0)
        t = ln["end"] + ln.get("after", 0.3)
        k += 1
    sc["start"] = 0 if i == 0 else sc["lines"][0]["start"] - 0.25
for a, b in zip(ep["scenes"], ep["scenes"][1:]):
    a["end"] = b["start"]
D = voiced["D"] if voiced else round(t + 1.5, 2)
ep["scenes"][-1]["end"] = D
NF = int(round(D * FPS))
S = {sc["id"]: sc for sc in ep["scenes"]}
L = lambda s, i: S[s]["lines"][i]
r2 = lambda x: round(x, 2)
MV = {sid: [r2(L(sid, 0)["start"] - BEAT), r2(L(sid, 0)["start"])] for sid in MOVES}

# ---------- camera ----------
# x, z: what the camera looks at, in Blender units (z up, 0 = ground line); k: zoom (1 = home);
# yaw, pitch: a few degrees of turn in the middle of a move, none at rest.
POSE = {"H": (0.0, 2.0), "Q": (QX / 100, 2.0), "N": (0.0, -6.0), "E": (EX / 100, 2.0)}
REST = [("H", 0, MV["s4"][0], 1.0, 1.035), ("Q", MV["s4"][1], MV["s5"][0], 1.0, 1.03),
        ("N", MV["s5"][1], MV["s6"][0], 1.0, 1.03), ("H", MV["s6"][1], MV["s7"][0], 1.0, 1.02),
        ("E", MV["s7"][1], D, 1.0, 1.025)]
TURN = {"s4": (4.5, 0), "s5": (-3.0, -4.0), "s6": (0, 4.0), "s7": (-4.5, 0)}
io3 = lambda u: 4 * u ** 3 if u < 0.5 else 1 - (-2 * u + 2) ** 3 / 2


def rest_at(i, t):
    """At rest the camera pushes in slowly. It zooms about the left margin and the ground
    line, so the text column keeps its margin and the line does not move on screen."""
    name, a, b, k0, k1 = REST[i]
    u = (t - a) / (b - a)
    kk = k0 + (k1 - k0) * u
    if i == 0:  # the film opens a little wide and settles in the first beats
        kk -= 0.045 * (1 - min(1, t / 1.6)) ** 3
    return POSE[name][0] - 4.2 * (1 - 1 / kk), POSE[name][1] / kk, kk


def cam_at(t):
    for i, sid in enumerate(MOVES):
        a, b = MV[sid]
        if a <= t < b:
            u = (t - a) / (b - a)
            p, q = rest_at(i, a), rest_at(i + 1, b)
            e, bump = io3(u), math.sin(math.pi * u) ** 2
            return [p[0] + (q[0] - p[0]) * e, p[1] + (q[1] - p[1]) * e, p[2] + (q[2] - p[2]) * e,
                    TURN[sid][0] * bump, TURN[sid][1] * bump]
    for i, (name, a, b, k0, k1) in enumerate(REST):
        if a <= t <= b:
            return [*rest_at(i, t), 0.0, 0.0]
    return [*rest_at(len(REST) - 1, D), 0.0, 0.0]


cam = [cam_at(f / FPS) for f in range(NF + 2)]
# the same camera, as a CSS transform for #world: screen = k * home_px + (tx, ty)
cam_css = []
for x, z, kk, yaw, pitch in cam:
    cam_css += [round(540 - kk * (540 + 100 * x), 2), round(960 - kk * (1160 - 100 * z), 2), round(kk, 5)]

# ---------- captions ----------
caps = []
flat_lines = [ln for sc in ep["scenes"] for ln in sc["lines"]]
for n, ln in enumerate(flat_lines):
    groups = ln["cap"]
    if not groups:
        continue
    total = sum(len(g) for g in groups)
    a = ln["start"]
    nxt = flat_lines[n + 1]["start"] - 0.08 if n + 1 < len(flat_lines) else D
    for j, g in enumerate(groups):
        b = a + (ln["end"] - ln["start"]) * len(g) / total
        end = b if j < len(groups) - 1 else min(ln["end"] + 0.25, nxt)
        caps.append((r2(a - (0.05 if j == 0 else 0)), r2(end), g))
        a = b
caps_html = "\n".join(
    f'      <p id="cap{i}" class="clip cap" data-start="{a}" data-duration="{r2(b - a)}" data-track-index="6">{esc(typo(g))}</p>'
    for i, (a, b, g) in enumerate(caps)
)

# ---------- quote words ----------
ql = next(ln for ln in S["s4"]["lines"] if ln.get("beat")) if any(ln.get("beat") for ln in S["s4"]["lines"]) else L("s4", 1)
words = [w for line in ep["quote"]["lines"] for w in line.split(" ")]
spoken = [w for w in words if w not in ("«", "»")]
if ql.get("words") and len(ql["words"]) == len(spoken):
    qt = [r2(w["start"]) for w in ql["words"]]
else:
    tot = sum(len(w) for w in spoken)
    qt, acc = [], ql["start"]
    for w in spoken:
        qt.append(r2(acc))
        acc += (ql["end"] - ql["start"]) * len(w) / tot
wi, qhtml = 0, []
for line in ep["quote"]["lines"]:
    spans = []
    for w in line.split(" "):
        if w in ("«", "»"):
            idx = min(wi, len(spoken) - 1) if w == "«" else len(spoken) - 1
            spans.append(f'<span class="qw" data-w="{idx}">{w}</span>')
        else:
            spans.append(f'<span class="qw" data-w="{wi}">{esc(w)}</span>')
            wi += 1
    qhtml.append('<span class="ql">' + NBSP.join(spans) + "</span>")
quote_html = "\n          ".join(qhtml)

# ---------- roots: they grow under the ground line for the whole film ----------
rnd = random.Random(1830 + ep["door"])
roots = []


def grow(x, y, ang, n, step, off, ymax, side, depth, t0, t1, yd):
    pts = [(x, y, yd)]
    for i in range(n):
        ang += rnd.uniform(-0.38, 0.38)
        ang = max(0.25, min(math.pi - 0.25, ang))
        x += math.cos(ang) * step
        y += math.sin(ang) * step
        if y < ymax:  # keep the text and the sheets clear: stay in the margin until below them
            x = min(x, off + 92) if side == "L" else max(x, off + 824)
        x = max(off - 60, min(off + 1140, x))
        yd = max(-0.6, min(-0.06, yd + rnd.uniform(-0.07, 0.07)))
        pts.append((x, y, yd))
        if depth < 2 and i > 1 and rnd.random() < 0.34:
            f = (i + 1) / n
            grow(x, y, ang + rnd.choice([-1, 1]) * rnd.uniform(0.5, 0.9), max(3, int((n - i) * 0.7)), step * 0.82,
                 off, ymax, side, depth + 1, t0 + (t1 - t0) * f, min(1.0, t1 + 0.08), yd)
    roots.append({"pts": [[round((px - 540) / 100, 3), round(pd, 3), round(-py / 100, 3)] for px, py, pd in pts],
                  "depth": depth, "u": [t0, t1]})


SEEDS = [  # x at the ground line, first angle, place, depth under which the root may wander, side, window
    (40, 1.25, 0, 640, "L", "H"), (1012, 1.95, 0, 640, "R", "H"), (848, 1.75, 0, 640, "R", "H"),
    (86, 1.1, 0, 640, "L", "H"), (1050, 1.7, 0, 640, "R", "H"),
    (QX + 44, 1.3, QX, 130, "L", "Q"), (QX + 1030, 1.9, QX, 130, "R", "Q"), (QX + 930, 1.6, QX, 130, "R", "Q"),
    (EX + 36, 1.3, EX, 260, "L", "E"), (EX + 905, 1.6, EX, 260, "R", "E"), (EX + 1040, 1.85, EX, 260, "R", "E"),
]
WIN = {"H": (0.6, D - 4), "Q": (MV["s4"][0] - 2, MV["s5"][1]), "E": (MV["s7"][0] - 0.5, D - 0.8)}
for j, (x0, a0, off, ymax, side, place) in enumerate(SEEDS):
    first = len(roots)
    jj = j if place == "H" else (j - 5) % 3
    grow(x0, 0, a0, rnd.randint(10, 14), 54, off, ymax, side, 0, jj * 0.13, min(1.0, 0.55 + jj * 0.11), -0.1 - 0.05 * jj)
    w0, w1 = WIN[place]
    for r in roots[first:]:
        u0, u1 = r.pop("u")
        r["t0"] = r2(w0 + u0 * (w1 - w0))
        r["d"] = r2(max(1.2, (u1 - u0) * (w1 - w0)))

# ---------- the sheet's two faces, drawn by the browser ----------
FACE_CSS = """
@font-face { font-family: "Fraunces"; font-style: normal; font-weight: 100 900; src: url("../assets/fonts/fraunces-latin-opsz-normal.woff2") format("woff2"); }
@font-face { font-family: "IBM Plex Mono"; font-style: normal; font-weight: 400; src: url("../assets/fonts/ibm-plex-mono-latin-400-normal.woff2") format("woff2"); }
* { margin: 0; padding: 0; box-sizing: border-box; }
html, body { width: 768px; height: 512px; overflow: hidden; background: #f3eee3; color: #2a2219; }
.mono { font-family: "IBM Plex Mono", monospace; font-size: 28px; line-height: 36px; color: #6a5e4f; }
#p img { width: 768px; height: 512px; display: block; }
#gen { position: absolute; left: 72px; bottom: 12px; }
#b { width: 768px; height: 512px; display: flex; flex-direction: column; align-items: center; justify-content: center; text-align: center; font-family: "Fraunces", Georgia, serif; }
#a { font: 500 28px/36px "Fraunces"; letter-spacing: 0.14em; text-transform: uppercase; }
#t { font: 500 96px/100px "Fraunces"; letter-spacing: -0.015em; margin-top: 28px; }
#r { width: 96px; height: 2px; background: #2a2219; margin: 32px 0 24px; }
#v { font: 400 30px/40px "Fraunces"; }
#i { margin-top: 12px; }
"""
faces = {
    "portrait": f'<div id="p"><img src="../assets/portraits/{ep["id"]}.webp" alt="" /><p id="gen" class="mono">dessin généré</p></div>',
    "book": f'<div id="b"><p id="a">{esc(ep["book"]["author"])}</p><p id="t">{"<br />".join(esc(x) for x in ep["book"]["titleLines"])}</p>'
            f'<div id="r"></div><p id="v">{esc(ep["book"]["volume"])}</p><p id="i" class="mono">{esc(ep["book"]["imprint"])}</p></div>',
}
chrome = next((c for c in map(shutil.which, ["chrome-headless-shell", "chromium", "chromium-browser", "google-chrome"]) if c), None) \
    or next(iter(sorted(glob.glob(os.path.expanduser("~/.cache/hyperframes/chrome/chrome-headless-shell/*/*/chrome-headless-shell")))), None)
if not chrome and not all((plate / f"face-{n}.png").exists() for n in ("portrait", "book")):
    sys.exit("Pas de Chrome pour dessiner les faces de la feuille : lancer une fois `npx hyperframes check` (il installe le sien).")
for name, body in faces.items():
    src = plate / f"face-{name}.html"
    src.write_text(f'<!doctype html><html lang="fr"><head><meta charset="UTF-8" /><style>{FACE_CSS}</style></head><body>{body}</body></html>')
    out = plate / f"face-{name}.png"
    if chrome and (not out.exists() or "--faces" in sys.argv):
        subprocess.run([chrome, "--no-sandbox", "--headless", "--hide-scrollbars", "--force-device-scale-factor=2",
                        "--window-size=768,512", "--virtual-time-budget=3000", f"--screenshot={out}", src.as_uri()],
                       check=True, capture_output=True)

# ---------- links: the mycelium under the portrait ----------
N0 = (120, 32)  # the author's own small sheet, in pixels under the ground line
NPOS = [(120, 320), (492, 320)]
labels = [f'''<div id="lab0" class="lab h" style="left:{N0[0] + 296}px; top:{1160 + N0[1] + 30}px">
              <p class="nname big">{esc(ep["name"])}</p>
              <p class="mono nmeta">{esc(ep["dates"])} · <span style="color:{COLORS[ep["layerColor"]]}">{esc(ep["layer"])}</span></p>
            </div>''']
nodes3d = [{"id": ep["id"], "x": N0[0], "y": N0[1], "t": None}]
for i, lk in enumerate(ep["links"]):
    x, y = NPOS[i]
    cue = L("s5", i + 1)["start"] + (0.7 if i == 0 else 1.45)
    nodes3d.append({"id": lk["id"], "x": x, "y": y, "t": r2(cue - 0.35)})
    labels.append(f'''<div id="lab{i + 1}" class="lab h" style="left:{x}px; top:{1160 + y + 176 + 14}px">
              <p class="nname">{esc(lk["name"])}</p>
              <p class="mono nmeta">{esc(lk["type"])}</p>
              <p class="mono nmeta" style="color:{COLORS[lk["color"]]}">{esc(lk["layer"])}</p>
            </div>''')

ev = lambda i, lines, a, b, off=0: (
    f'<p id="{i}" class="clip mono ev" style="left:{120 + off}px" data-start="{r2(a)}" data-duration="{r2(b - a)}" data-track-index="4">'
    + "<br />".join(esc(x) for x in lines) + "</p>"
)
evidence = "\n        ".join([
    ev("ev2", ep["evidence"]["s2"], L("s2", 2)["start"], S["s3"]["start"]),
    ev("ev3", ep["evidence"]["s3"], L("s3", 1)["start"], MV["s4"][0] - 0.1),
    ev("ev4", ep["quote"]["cite"], ql["start"], MV["s5"][0] - 0.1, QX),
    ev("ev6", ep["quote"]["cite"], L("s6", 0)["start"] + 0.5, MV["s7"][0] - 0.1),
])

# words of the book line that land on screen as they are said
bl = S["s3"]["lines"][2]
bw = [r2(bl["start"] + (bl["end"] - bl["start"]) * bl["say"].index(w) / len(bl["say"])) for w in ep["book"]["words"]]

T = {
    "D": D, "fps": FPS, "frames": NF, "beat": BEAT,
    "s": {k: [r2(v["start"]), r2(v["end"])] for k, v in S.items()},
    "l": {k: [[r2(l["start"]), r2(l["end"])] for l in v["lines"]] for k, v in S.items()},
    "m": MV, "q": qt, "bw": bw,
}

# ---------- what Blender needs ----------
flip_at = L("s3", 0)["start"]
(plate / "timeline.json").write_text(json.dumps({
    **T,
    "cam": [[round(v, 4) for v in c] for c in cam],
    "roots": roots,
    "sheet": {"x": 120, "y": 360, "w": 768, "h": 512, "r": 56,
              "flip": [r2(flip_at - 0.5), r2(flip_at - 0.12), r2(flip_at + 0.3)], "back": MV["s5"][0]},
    "nodes": nodes3d,
    "hyphae": {"dots": r2(L("s5", 1)["start"] + 0.3), "curve": r2(L("s5", 2)["start"] + 0.9)},
    "faces": {"portrait": "face-portrait.png", "book": "face-book.png"},
    "portraits": "../assets/portraits",
}))

tpl = (HERE / "template.html").read_text()
has_audio = (proj / "assets" / "audio" / "voice.wav").exists()
audio = (f'<audio id="voice" class="clip" src="assets/audio/voice.wav" data-start="0" data-duration="{D}" data-track-index="8" data-volume="1"></audio>\n'
         f'      <audio id="music" class="clip" src="assets/audio/music.wav" data-start="0" data-duration="{D}" data-track-index="9" data-volume="1"></audio>') if has_audio else ""
rep = {
    "D": D,
    "T": json.dumps(T),
    "CAM": json.dumps(cam_css, separators=(",", ":")),
    "QX": QX, "EX": EX,
    "QX_BLK": 120 + QX, "EX_BLK": 120 + EX, "EX_LOGO": 84 + EX,
    "AUDIO": audio,
    "ID": ep["id"],
    "NAME": esc(ep["name"]),
    "NAME_META": f'{esc(ep["dates"])} · <span style="color:{COLORS[ep["layerColor"]]}">{esc(ep["layer"])}</span>',
    "HOOK": esc(ep["hookMeta"]),
    "HOOK_TITLE": esc(ep["hookTitle"]),
    "BK_BEFORE_META": esc(ep["book"]["before"]["meta"]),
    "BK_BEFORE": esc(ep["book"]["before"]["title"]),
    "BK_IT_META": esc(ep["book"]["it"]["meta"]),
    "BK_IT": esc(ep["book"]["it"]["title"]),
    "BK_WORDS": "".join(f'<span id="bw{i}">{" · " if i else ""}{esc(w)}</span>' for i, w in enumerate(ep["book"]["words"])),
    "QUOTE": quote_html,
    "QUOTE_INLINE": typo(ep["quote"]["inline"]),
    "LABELS": "\n            ".join(labels),
    "EVIDENCE": evidence,
    "CAPS": caps_html,
    "END_LINE": esc(ep["endLine"]),
    "END_META": f'mathisdreher.github.io/Ecosophia<br />Wikidata {ep["qid"]}',
    "S2": r2(S["s2"]["start"]), "S2D": r2(S["s3"]["start"] - S["s2"]["start"]),
    "S3": r2(S["s3"]["start"]), "S3D": r2(MV["s4"][0] - S["s3"]["start"]),
    "S4": r2(MV["s4"][1] - 0.1), "S4D": r2(MV["s5"][0] - MV["s4"][1] + 0.1),
    "S5": r2(MV["s5"][1] - 0.1), "S5D": r2(MV["s6"][0] - MV["s5"][1] + 0.1),
    "S6": r2(MV["s6"][1] - 0.1), "S6D": r2(MV["s7"][0] - MV["s6"][1] + 0.1),
    "S7": r2(MV["s7"][1] - 0.1), "S7D": r2(D - MV["s7"][1] + 0.1),
}
for key, val in sorted(rep.items(), key=lambda kv: -len(kv[0])):
    tpl = tpl.replace(f"@@{key}@@", str(val))
assert "@@" not in tpl, tpl[tpl.index("@@"):][:40]
(proj / "index.html").write_text(tpl)

# narration text for the voice, one line per spoken line
(proj / "assets" / "voice").mkdir(parents=True, exist_ok=True)
(proj / "assets" / "voice" / "narration.txt").write_text(
    "\n".join(typo(l["say"]) for sc in ep["scenes"] for l in sc["lines"]) + "\n")
n_words = sum(len(l["say"].split()) for sc in ep["scenes"] for l in sc["lines"])
print(f"{proj.name}: {D} s, {NF} images, {n_words} mots, {len(caps)} sous-titres, {len(roots)} racines, "
      f"{'voix ' + voiced['voice'] if voiced else 'durées estimées'}")
for sc in ep["scenes"]:
    mv = f"  caméra {MV[sc['id']][0]:5.2f} → {MV[sc['id']][1]:5.2f}" if sc["id"] in MV else ""
    print(f"  {sc['id']}  {sc['start']:5.2f} → {sc['end']:5.2f}{mv}")
