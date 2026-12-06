#!/usr/bin/env python3
"""Generate the narration of one episode.

    python3 voice.py episodes/01-elisee-reclus.json --voice <voice_id> [--tag mathis]   ElevenLabs
    python3 voice.py episodes/01-elisee-reclus.json --kokoro                            local stand-in

--kokoro writes one file per line (assets/voice/lines/kokoro-NN.wav) with the free local
voice that ships with HyperFrames (Kokoro, French voice ff_siwis). It holds the place
until the real take exists.

Reads ELEVENLABS_API_KEY from the environment, or from a .env file next to this script
or in ~/videos (both outside version control). The key never goes in the repository.
Writes <project>/assets/voice/raw-<tag>.mp3 and raw-<tag>.json (one start/end per line
and per word, in seconds of the raw take). mix.py then places the lines on the music.
"""
import base64, json, os, pathlib, subprocess, sys, urllib.request

HERE = pathlib.Path(__file__).parent
args = sys.argv[1:]
ep = json.loads(pathlib.Path(args[0]).read_text())
voice = args[args.index("--voice") + 1] if "--voice" in args else None
tag = args[args.index("--tag") + 1] if "--tag" in args else (voice or "kokoro")[:6]
proj = HERE / f"{ep['door']:02d}-{ep['id']}"
out = proj / "assets" / "voice"
out.mkdir(parents=True, exist_ok=True)

key = os.environ.get("ELEVENLABS_API_KEY")
if not key:
    for env in (HERE / ".env", pathlib.Path.home() / "videos" / ".env"):
        if env.exists():
            for line in env.read_text().splitlines():
                if line.startswith("ELEVENLABS_API_KEY="):
                    key = line.split("=", 1)[1].strip()

lines = [l.get("tts", l["say"]) for sc in ep["scenes"] for l in sc["lines"]]
text = "\n".join(lines)
if "--dry-run" in args:
    print(len(text), "caractères")
    sys.exit()
if "--kokoro" in args:
    (out / "lines").mkdir(exist_ok=True)
    for i, ln in enumerate(lines):
        subprocess.run(["npx", "hyperframes", "tts", ln, "-o", str(out / "lines" / f"kokoro-{i:02d}.wav"),
                        "--voice", "ff_siwis", "--speed", "0.95"], check=True, capture_output=True)
    print(len(lines), "lignes →", out / "lines")
    sys.exit()

body = {
    "text": text,
    "model_id": "eleven_multilingual_v2",
    "voice_settings": {"stability": 0.55, "similarity_boost": 0.8, "style": 0.1, "use_speaker_boost": True, "speed": 0.96},
}
req = urllib.request.Request(
    f"https://api.elevenlabs.io/v1/text-to-speech/{voice}/with-timestamps?output_format=mp3_44100_128",
    data=json.dumps(body).encode(), headers={"xi-api-key": key, "Content-Type": "application/json"})
try:
    res = json.loads(urllib.request.urlopen(req, timeout=180).read())
except urllib.error.HTTPError as e:
    sys.exit(f"ElevenLabs {e.code}: {e.read().decode()[:400]}")

(out / f"raw-{tag}.mp3").write_bytes(base64.b64decode(res["audio_base64"]))
al = res["alignment"]
chars, st, en = al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]
assert "".join(chars) == text, "alignment text differs from the request"

timed, pos = [], 0
for ln in lines:
    a, b = pos, pos + len(ln)
    words, w0 = [], None
    for i in range(a, b + 1):
        if i < b and not chars[i].isspace():
            if w0 is None:
                w0 = i
        elif w0 is not None:
            words.append({"w": text[w0:i], "start": round(st[w0], 3), "end": round(en[i - 1], 3)})
            w0 = None
    timed.append({"text": ln, "start": round(st[a], 3), "end": round(en[b - 1], 3), "words": words})
    pos = b + 1
(out / f"raw-{tag}.json").write_text(json.dumps({"voice": voice, "chars": len(text), "lines": timed}, ensure_ascii=False, indent=1))
print(f"{len(text)} caractères, {timed[-1]['end']:.1f} s →", out / f"raw-{tag}.mp3")
