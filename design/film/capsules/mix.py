#!/usr/bin/env python3
"""Place the spoken lines of one episode on the beat grid of the music bed.

    python3 mix.py episodes/01-elisee-reclus.json [--voice kokoro|<tag>]

Voice sources, in <project>/assets/voice/:
  kokoro   lines/kokoro-NN.wav, one file per line (local stand-in voice)
  <tag>    raw-<tag>.mp3 + raw-<tag>.json written by voice.py (ElevenLabs, one take)

Writes, in <project>/assets/:
  voice/timings.json   the clock of the film: one start/end per line, the beat, the length
  audio/voice.wav      the lines at their place, levelled
  audio/music.wav      the bed, looped on the bar, lowered under the voice, held back for the quote

Rules: a scene opens on a beat; inside a scene a line starts on a half beat;
a camera move lasts one beat and lands as the voice starts; the film ends on a bar.
"""
import json, math, pathlib, subprocess, sys
import numpy as np
import soundfile as sf

HERE = pathlib.Path(__file__).parent
args = sys.argv[1:]
ep = json.loads(pathlib.Path(args[0]).read_text())
tag = args[args.index("--voice") + 1] if "--voice" in args else "kokoro"
proj = HERE / f"{ep['door']:02d}-{ep['id']}"
vdir, adir = proj / "assets" / "voice", proj / "assets" / "audio"
adir.mkdir(parents=True, exist_ok=True)
bed = json.loads((HERE / "music" / "bed.json").read_text())
SR = 48000
BEAT, DOWN = bed["beat"], bed["first_downbeat"]
G0 = DOWN - math.floor(DOWN / BEAT) * BEAT  # first beat of the grid


def decode(path, ss=None, to=None):
    cmd = ["ffmpeg", "-v", "error"]
    if ss is not None:
        cmd += ["-ss", f"{ss:.3f}", "-to", f"{to:.3f}"]
    cmd += ["-i", str(path), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, dtype=np.float32).copy()


def trim(x, thr=0.012, pad=0.02):
    idx = np.flatnonzero(np.abs(x) > thr)
    a, b = max(0, idx[0] - int(pad * SR)), min(len(x), idx[-1] + int(pad * SR))
    y = x[a:b]
    n = int(0.008 * SR)
    y[:n] *= np.linspace(0, 1, n)
    y[-n:] *= np.linspace(1, 0, n)
    return y


def lufs(path):
    out = subprocess.run(["ffmpeg", "-v", "info", "-i", str(path), "-af", "loudnorm=print_format=json", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    j = json.loads(out[out.rindex("{"):out.rindex("}") + 1])
    return float(j["input_i"]), float(j["input_tp"])


# ---------- the lines ----------
flat = [(sc["id"], ln) for sc in ep["scenes"] for ln in sc["lines"]]
if tag == "kokoro":
    clips = [trim(decode(vdir / "lines" / f"kokoro-{i:02d}.wav")) for i in range(len(flat))]
    words = [None] * len(flat)
else:
    raw = json.loads((vdir / f"raw-{tag}.json").read_text())["lines"]
    clips = [trim(decode(vdir / f"raw-{tag}.mp3", max(0, r["start"] - 0.06), r["end"] + 0.12), pad=0.01) for r in raw]
    words = [[{"w": w["w"], "start": w["start"] - r["start"], "end": w["end"] - r["start"]} for w in r["words"]] for r in raw]

# ---------- the schedule ----------
up = lambda t, step: G0 + math.ceil((t - G0) / step - 1e-6) * step
MOVES = set(ep.get("moves", ["s4", "s5", "s6", "s7"]))  # scenes that open with a camera move
lines, t_end, prev_scene = [], 0.0, None
for i, ((sid, ln), clip) in enumerate(zip(flat, clips)):
    dur = len(clip) / SR
    if i == 0:
        start = G0 + BEAT
    elif sid != prev_scene:
        start = up(t_end + flat[i - 1][1].get("hold", 0) + (0.1 + BEAT if sid in MOVES else 0.4), BEAT)
    elif ln.get("beat"):  # a line that wants its own beat and a breath before it (the quote)
        start = up(t_end + ln.get("breath", 0.6), BEAT)
    else:
        start = up(t_end + 0.22, BEAT / 2)
    lines.append({"start": round(start, 3), "end": round(start + dur, 3), "scene": sid})
    if words[i]:
        lines[-1]["words"] = [{"w": w["w"], "start": round(start + w["start"], 3), "end": round(start + w["end"], 3)} for w in words[i]]
    t_end, prev_scene = start + dur, sid
bar = 4 * BEAT
D = DOWN + math.ceil((t_end + 2.0 - DOWN) / bar) * bar  # the film ends on a bar line
D = round(D, 2)
N = int(D * SR)

# ---------- voice track ----------
voice = np.zeros(N, dtype=np.float32)
for ln, clip in zip(lines, clips):
    a = int(ln["start"] * SR)
    voice[a:a + len(clip)] += clip[: N - a]
sf.write(adir / "_voice.wav", voice, SR)
# Even out the voice (gentle compression, then a limiter) so it can sit at -16 LUFS without clipping.
comp = subprocess.run(["ffmpeg", "-v", "error", "-i", str(adir / "_voice.wav"), "-af",
                       "highpass=f=70,acompressor=threshold=0.08:ratio=3:attack=5:release=120:makeup=2,alimiter=limit=0.5:attack=3:release=40:level=disabled",
                       "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
voice = np.frombuffer(comp, dtype=np.float32).copy()[:N]
sf.write(adir / "_voice.wav", voice, SR)
i_v, tp_v = lufs(adir / "_voice.wav")
(adir / "_voice.wav").unlink()
g = min(10 ** ((-16.0 - i_v) / 20), 10 ** ((-1.5 - tp_v) / 20))
voice *= g
sf.write(adir / "voice.wav", voice, SR)

# ---------- music bed ----------
seed = decode(HERE / "music" / bed["file"])
# high-pass: the generated seed carries a lot of rumble under 45 Hz
tmp = adir / "_seed.wav"
sf.write(tmp, seed, SR)
seed = decode(tmp)
hp = subprocess.run(["ffmpeg", "-v", "error", "-i", str(tmp), "-af", "highpass=f=45,highpass=f=45", "-f", "f32le", "-"],
                    capture_output=True, check=True).stdout
seed = np.frombuffer(hp, dtype=np.float32).copy()
tmp.unlink()
la, lb = int(bed["loop"][0] * SR), int(bed["loop"][1] * SR)
xf = int(0.12 * SR)
music = np.zeros(N + SR, dtype=np.float32)
first = seed[:lb].copy()
first[-xf:] *= np.cos(np.linspace(0, np.pi / 2, xf))
music[:lb] = first
pos = lb
while pos < N:
    seg = seed[la - xf:lb].copy()
    seg[:xf] *= np.sin(np.linspace(0, np.pi / 2, xf))
    seg[-xf:] *= np.cos(np.linspace(0, np.pi / 2, xf))
    n = min(len(seg), len(music) - (pos - xf))
    music[pos - xf:pos - xf + n] += seg[:n]
    pos += lb - la
music = music[:N]
sf.write(adir / "music.wav", music, SR)
i_m, _ = lufs(adir / "music.wav")

# gain envelope in dB, relative to the level under the voice
UNDER, OPEN, QUOTE, END = bed.get("under", -33.0), 5.0, -14.0, 7.0
pts = [(0.0, OPEN)]
quote = [k for k, (sid, ln) in enumerate(flat) if ln.get("beat")]
first_of = {}
for k, ln in enumerate(lines):
    first_of.setdefault(ln["scene"], k)
for k, ln in enumerate(lines):
    prev_end = lines[k - 1]["end"] if k else 0.0
    if k in quote:
        continue
    if k and k - 1 in quote:  # the music comes back with the camera move that follows the quote
        pts += [(ln["start"] - BEAT, QUOTE), (ln["start"] - 0.1, 0.0)]
        continue
    if ln["start"] - prev_end > 0.9:  # room to breathe between scenes: let the bed up, then back under
        pts += [(prev_end + 0.15, 0.0), (prev_end + 0.45, OPEN * 0.6), (ln["start"] - 0.3, OPEN * 0.6), (ln["start"], 0.0)] if k else [(ln["start"] - 0.3, OPEN), (ln["start"], 0.0)]
    if k + 1 in quote:  # the sentence that announces the quote: the bed leaves under it
        pts += [(ln["start"], 0.0), (ln["end"] + 0.2, QUOTE)]
last = lines[-1]["end"]
pts += [(last + 0.1, 0.0), (last + 0.8, END), (D - 1.3, END), (D - 0.05, -60.0), (D, -60.0)]
pts.sort()
tt = np.arange(N) / SR
env_db = np.interp(tt, [p[0] for p in pts], [p[1] for p in pts])
music *= 10 ** ((UNDER - i_m + env_db) / 20)
sf.write(adir / "music.wav", music, SR)

# ---------- report ----------
mix = adir / "_mix.wav"
sf.write(mix, voice + music, SR)
i_x, tp_x = lufs(mix)
mix.unlink()
(vdir / "timings.json").write_text(json.dumps(
    {"voice": tag, "beat": BEAT, "first_downbeat": DOWN, "D": D, "lines": lines}, ensure_ascii=False, indent=1))
print(f"{proj.name}: voix {tag}, {D} s, battement {BEAT:.3f} s")
print(f"  voix {i_v + 20 * math.log10(g):.1f} LUFS · musique sous la voix {UNDER} LUFS · mélange {i_x:.1f} LUFS, crête {tp_x:.1f} dBTP")
for ln, (sid, src) in zip(lines, flat):
    b = (ln["start"] - G0) / BEAT
    print(f"  {sid} {ln['start']:6.2f} → {ln['end']:6.2f}  temps {b:5.1f}  {src['say'][:50]}")
