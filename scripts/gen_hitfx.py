#!/usr/bin/env python3
"""Generate hit_fx.png: direct block shatter particles (SPEC 4.3)."""
import os, math, random
from PIL import Image, ImageDraw

ROOT = "/root/workspace/phira-mc-texture-pack"
W = H = 160
COLS = ROWS = 4

def main():
    sheet = Image.new("RGBA", (COLS * W, ROWS * H), (0, 0, 0, 0))
    rng = random.Random(20261219)
    palette = ["#A8E0FF", "#6FA8FF", "#E8D7A8", "#F0DFAF", "#B3261E", "#6E2A2A", "#F2F6FA"]
    parts = []
    for i in range(16):
        ang = 2 * math.pi * i / 16 + rng.uniform(-0.15, 0.15)
        r0 = rng.uniform(6, 16)
        r1 = rng.uniform(46, 70)
        s0 = rng.randint(16, 28)
        col = palette[i % len(palette)]
        parts.append((ang, r0, r1, s0, col))
    for frame in range(16):
        ci, ri = frame % 4, frame // 4
        tile = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(tile, "RGBA")
        t = frame / 15.0
        for ang, r0, r1, s0, col in parts:
            px = 80 + math.cos(ang) * (r0 + (r1 - r0) * t)
            py = 80 + math.sin(ang) * (r0 + (r1 - r0) * t)
            size = max(2, round(s0 * (1 - 0.55 * t)))
            alpha = max(24, round(255 * (1 - 0.85 * t)))
            rgb = tuple(int(col[j:j + 2], 16) for j in (1, 3, 5))
            x0 = round(px - size / 2)
            y0 = round(py - size / 2)
            d.rectangle([x0, y0, x0 + size - 1, y0 + size - 1], fill=rgb + (alpha,))
        sheet.paste(tile, (ci * W, ri * H))
    out_dir = ROOT + "/build/tex"
    os.makedirs(out_dir, exist_ok=True)
    out = out_dir + "/hit_fx.png"
    sheet.save(out, optimize=True)
    print("wrote", out, sheet.size)

if __name__ == "__main__":
    main()
