#!/usr/bin/env python3
"""Generate hit_fx.png: Minecraft-style block-texture fragment particles (SPEC 4.3)."""
import os, math, random
from PIL import Image

ROOT = "/root/workspace/phira-mc-texture-pack"
SRC = ROOT + "/source/mc/26.4.1/assets/minecraft/textures/block"
W = H = 160
COLS = ROWS = 4
FRAMES = 16
DURATION = 0.45
TEXTURES = ["ice", "blue_ice", "packed_ice", "snow", "sand", "sandstone", "end_stone", "redstone_block", "netherrack"]

def main():
    sheet = Image.new("RGBA", (COLS * W, ROWS * H), (0, 0, 0, 0))
    rng = random.Random(20261219)
    parts = []
    for i in range(16):
        tex = Image.open(f"{SRC}/{TEXTURES[i % len(TEXTURES)]}.png").convert("RGBA")
        cx = rng.randint(0, 12)
        cy = rng.randint(0, 12)
        frag = tex.crop((cx, cy, cx + 4, cy + 4))
        ang = 2 * math.pi * i / 16 + rng.uniform(-0.25, 0.25)
        speed = rng.uniform(40, 95)
        vx = math.cos(ang) * speed
        vy = math.sin(ang) * speed - rng.uniform(10, 40)
        x0 = 80 + math.cos(ang) * rng.uniform(2, 10)
        y0 = 80 + math.sin(ang) * rng.uniform(2, 10)
        size0 = rng.randint(20, 30)
        rot = rng.choice([-30, -15, 0, 15, 30, 45])
        parts.append((frag, vx, vy, x0, y0, size0, rot))
    for frame in range(FRAMES):
        ci, ri = frame % 4, frame // 4
        tile = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        t = frame / (FRAMES - 1) * DURATION
        p = t / DURATION
        for frag, vx, vy, x0, y0, size0, rot in parts:
            x = x0 + vx * t
            y = y0 + vy * t + 0.5 * 320.0 * t * t
            size = max(8, round(size0 * (1 - 0.35 * p)))
            spr = frag.resize((size, size), Image.NEAREST)
            if rot:
                spr = spr.rotate(rot, resample=Image.NEAREST, expand=True, fillcolor=(0, 0, 0, 0))
            alpha = 255 if p < 0.6 else max(24, round(255 * (1 - (p - 0.6) / 0.4)))
            if alpha < 255:
                r, g, b, a = spr.split()
                a = a.point(lambda v: v * alpha // 255)
                spr = Image.merge("RGBA", (r, g, b, a))
            px = round(x - spr.width / 2)
            py = round(y - spr.height / 2)
            tile.paste(spr, (px, py), spr)
        sheet.paste(tile, (ci * W, ri * H))
    out = ROOT + "/build/tex/hit_fx.png"
    os.makedirs(os.path.dirname(out), exist_ok=True)
    sheet.save(out, optimize=True)
    print("wrote", out, sheet.size)

if __name__ == "__main__":
    main()
