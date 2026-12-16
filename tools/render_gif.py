"""Render the Syrian emblem animation offscreen into an animated GIF.

Reuses the simulation/render pipeline from ``src/syrian_emblem_ascii.py`` and
rasterizes each ASCII frame with Pillow (no Tk window required).

Usage:  python tools/render_gif.py [--seconds 14] [--fps 15] [--out assets/syrian_emblem.gif]
"""

import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import syrian_emblem_ascii as se  # noqa: E402

FONT_CANDIDATES = (
    "C:/Windows/Fonts/consolab.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
    "/System/Library/Fonts/Menlo.ttc",
)
BG = (7, 5, 3)


def load_font(size):
    for p in FONT_CANDIDATES:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    raise SystemExit("No monospaced font found; edit FONT_CANDIDATES.")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seconds", type=float, default=14.0)
    ap.add_argument("--fps", type=int, default=15)
    ap.add_argument("--rows", type=int, default=40)
    ap.add_argument("--font-size", type=int, default=12)
    ap.add_argument("--colors", type=int, default=48)
    ap.add_argument("--out", default=str(ROOT / "assets" / "syrian_emblem.gif"))
    a = ap.parse_args()

    font = load_font(a.font_size)
    cw = int(round(font.getlength("M")))
    asc, desc = font.getmetrics()
    ch = asc + desc
    se.init(cw, ch, a.rows)
    se.reset()

    sim_fps = 30
    step = sim_fps // a.fps
    n = int(a.seconds * sim_fps)
    frames = []
    for i in range(n):
        t = i / sim_fps
        idx, q = se.render_cells(t, 1.0 / sim_fps)
        if i % step:
            continue
        img = Image.new("RGB", (se.W, se.H), BG)
        d = ImageDraw.Draw(img)
        for r in range(se.ROWS):
            for c in range(se.COLS):
                chr_ = se.RAMP[idx[r, c]]
                if chr_ == " ":
                    continue
                col = tuple(int(v) * 255 // (se.QL - 1) for v in q[r, c])
                d.text((c * cw, r * ch), chr_, font=font, fill=col)
        frames.append(img.quantize(colors=a.colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE))
        if len(frames) % 20 == 0:
            print(f"  {t:5.1f}s / {a.seconds}s", flush=True)

    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    frames[0].save(out, save_all=True, append_images=frames[1:],
                   duration=int(1000 / a.fps), loop=0, optimize=True, disposal=1)
    print(f"wrote {out} ({out.stat().st_size / 1e6:.1f} MB, {len(frames)} frames)")


if __name__ == "__main__":
    main()


