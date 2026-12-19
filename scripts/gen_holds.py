#!/usr/bin/env python3
"""Generate hold textures for Phira Minecraft resource pack (SPEC 4.2)."""
import os
from PIL import Image, ImageDraw

ROOT = "/root/workspace/phira-mc-texture-pack"
SRC = ROOT + "/source/mc/26.4.1/assets/minecraft/textures/block"
OUT = ROOT + "/build/tex"

ROWS = {
    "a": ["blue_ice", "ice", "packed_ice", "blue_ice", "snow", "blue_ice"],
    "b": ["snow", "blue_ice", "snow", "packed_ice", "ice", "snow"],
    "c": ["ice", "packed_ice", "ice", "snow", "blue_ice", "ice"],
}
STAGES = [3, 5, 5, 5, 5, 8]

def main():
    for var, rows in ROWS.items():
        canvas = Image.new("RGBA", (512, 3072), (0, 0, 0, 0))
        for row, texname in enumerate(rows):
            base = Image.open(f"{SRC}/{texname}.png").convert("RGBA").resize((512, 512), Image.NEAREST)
            crack = Image.open(f"{SRC}/destroy_stage_{STAGES[row]}.png").convert("RGBA").resize((512, 512), Image.NEAREST)
            comp = Image.alpha_composite(base, crack)
            cr, cg, cb, ca = comp.split()
            comp = Image.merge("RGBA", (cr, cg, cb, Image.new("L", comp.size, 255)))
            canvas.paste(comp, (0, row * 512))
        od = f"{OUT}/{var}"
        os.makedirs(od, exist_ok=True)
        canvas.save(f"{od}/hold.png", optimize=True)
        mh = canvas.copy()
        d = ImageDraw.Draw(mh, "RGBA")
        cream = (255, 244, 214, 255)
        d.rectangle([0, 0, 511, 7], fill=cream)
        d.rectangle([0, 3064, 511, 3071], fill=cream)
        d.rectangle([0, 0, 7, 3071], fill=cream)
        d.rectangle([504, 0, 511, 3071], fill=cream)
        mh.save(f"{od}/hold_mh.png", optimize=True)
        print("wrote", f"{od}/hold.png", canvas.size, "and hold_mh.png")

if __name__ == "__main__":
    main()
