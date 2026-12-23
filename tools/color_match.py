#!/usr/bin/env python3
"""Colour-match a relay frame back to the first segment's reference.

Tail-frame relay accumulates exposure/colour drift: every segment lifts
exposure slightly and its tail becomes the next baseline, clearly visible
after 4-5 segments. Match each tail frame toward segment 1 before feeding
it forward. Reinhard-style mean/std transfer per channel, strength-blended.
"""
import argparse
import sys

try:
    from PIL import Image
except ImportError:
    sys.exit("Pillow required: pip install pillow")


def stats(img):
    px = list(img.getdata())
    n = len(px)
    means, stds = [], []
    for c in range(3):
        m = sum(p[c] for p in px) / n
        var = sum((p[c] - m) ** 2 for p in px) / n
        means.append(m)
        stds.append(var ** 0.5 or 1.0)
    return means, stds


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--ref", required=True, help="reference frame (segment 1)")
    ap.add_argument("--src", required=True, help="frame to correct")
    ap.add_argument("-o", "--output", required=True)
    ap.add_argument("--strength", type=float, default=0.7,
                    help="0..1 blend toward matched result (default 0.7)")
    args = ap.parse_args()
    if not 0.0 <= args.strength <= 1.0:
        sys.exit("--strength must be within 0..1")

    ref = Image.open(args.ref).convert("RGB")
    src = Image.open(args.src).convert("RGB")
    rm, rs = stats(ref)
    sm, ss = stats(src)

    out = Image.new("RGB", src.size)
    opx = []
    for p in src.getdata():
        q = []
        for c in range(3):
            matched = (p[c] - sm[c]) * (rs[c] / ss[c]) + rm[c]
            v = p[c] + (matched - p[c]) * args.strength
            q.append(max(0, min(255, round(v))))
        opx.append(tuple(q))
    out.putdata(opx)
    out.save(args.output)
    print(f"{args.output}  ref_mean={[round(m,1) for m in rm]} "
          f"src_mean={[round(m,1) for m in sm]} strength={args.strength}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
