#!/usr/bin/env python3
"""Extract a segment's tail frame as the next segment's first frame.

Same-file frame chain: for continuous same-camera action, segment N's tail
frame file IS segment N+1's first frame file. Never regenerate a "similar"
first frame. Use --back to step away from a blink/morph frame as anchor.
"""
import argparse
import subprocess
import sys


def probe_duration(path: str) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", path],
        capture_output=True, text=True, check=True)
    return float(out.stdout.strip())


def probe_fps(path: str) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=r_frame_rate", "-of", "csv=p=0", path],
        capture_output=True, text=True, check=True)
    num, _, den = out.stdout.strip().partition("/")
    return float(num) / float(den or 1)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("video")
    ap.add_argument("-o", "--output", required=True)
    ap.add_argument("--back", type=int, default=0,
                    help="frames to step back from the end (anchor safety)")
    args = ap.parse_args()

    duration = probe_duration(args.video)
    fps = probe_fps(args.video)
    # seek to just before the target frame, then take exactly one frame
    t = max(0.0, duration - (args.back + 0.5) / fps)
    cmd = ["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.4f}",
           "-i", args.video, "-frames:v", "1", args.output]
    subprocess.run(cmd, check=True)
    print(f"{args.output}  (t={t:.3f}s of {duration:.3f}s, back={args.back})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
