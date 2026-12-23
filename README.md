# AI Video Continuity Kit

Small, sharp tools for multi-segment AI video generation (Wan2.2 / ComfyUI and friends), born from a simple observation: **the stitched-together feeling is a production-order problem, not a seam problem.** These tools support the workflow that fixes it — beat breakdown first, coverage editing, tail-frame relay with colour reset.

Companion notes: [wan22-video-playbook](https://github.com/jason-1991/wan22-video-playbook).

## Tools

### `tools/extract_tail_frame.py`
Extract the last frame of a segment to use as the next segment's first frame (same-file frame chain). Optionally step back N frames to avoid a blink/morph frame as anchor.

```bash
python3 tools/extract_tail_frame.py segment1.mp4 -o segment2_first.png
python3 tools/extract_tail_frame.py segment1.mp4 -o anchor.png --back 8
```

Requires `ffmpeg` on PATH.

### `tools/color_match.py`
Relay generation accumulates exposure drift (each segment's tail becomes the next baseline; visible after 4–5 segments). Match a frame's colour statistics back to the first segment's reference frame before feeding it forward.

```bash
python3 tools/color_match.py --ref seg1_first.png --src seg2_tail.png -o seg2_tail_matched.png --strength 0.7
```

Requires Pillow (`pip install pillow`). Mean/std transfer per channel (Reinhard-style), strength-blended.

### `templates/storyboard.md`
Storyboard table with the fields that prevent continuity bugs: beat, start/end state, join type (relay vs cut), axis fields (screen position / eyeline / key-light side), camera direction & speed, end shot size, generated frames vs edited seconds.

## Roadmap

- [ ] Seam QC: frame-difference and colour-drift report across a segment chain
- [ ] Batch relay driver: extract → colour-match → rename for the next ComfyUI run
- [ ] Animatic assembler: keyframes + temp voice track → timing preview

## License

MIT
