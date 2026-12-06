#!/usr/bin/env python3
"""Turn the frames rendered by plate.py into the plate video the capsule plays.

    python3 plate_encode.py 01-elisee-reclus [--from preview --fps 1]

Checks that no frame is missing first. --from preview --fps 1 builds a stand-in plate
from a one-frame-per-second preview (plate.py --step 30 --out preview), good enough to
check the layout before the long render.
"""
import json, pathlib, subprocess, sys

HERE = pathlib.Path(__file__).parent
args = sys.argv[1:]
proj = HERE / args[0]
src = proj / "plate" / (args[args.index("--from") + 1] if "--from" in args else "frames")
fps = args[args.index("--fps") + 1] if "--fps" in args else "30"
n = json.loads((proj / "plate" / "timeline.json").read_text())["frames"]
if fps == "30":
    missing = [f for f in range(1, n + 1) if not (src / f"{f:04d}.png").exists()]
    if missing:
        sys.exit(f"{len(missing)} images manquent, de {missing[0]} à {missing[-1]}")
out = proj / "assets" / "plate"
out.mkdir(parents=True, exist_ok=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", fps, "-pattern_type", "glob", "-i", str(src / "*.png"),
                "-vf", "fps=30,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
                "-c:v", "libx264", "-crf", "13", "-preset", "slow", "-g", "15",
                "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                "-movflags", "+faststart", str(out / "plate.mp4")], check=True)
print("→", out / "plate.mp4")
