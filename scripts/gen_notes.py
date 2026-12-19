#!/usr/bin/env python3
"""Generate note-bar textures for Phira Minecraft resource pack (SPEC 4.1)."""
import os
from PIL import Image, ImageDraw

ROOT = "/root/workspace/phira-mc-texture-pack"
SRC = ROOT + "/source/mc/26.4.1/assets/minecraft/textures/block"
OUT = ROOT + "/build/tex"

VARIANTS = {
    "a": {"click": "ice", "click_mh": "blue_ice", "drag": "sand", "drag_mh": "sandstone", "flick": "redstone_block", "flick_mh": "tnt_side"},
    "b": {"click": "blue_ice", "click_mh": "packed_ice", "drag": "sandstone", "drag_mh": "sand", "flick": "tnt_side", "flick_mh": "redstone_block"},
    "c": {"click": "packed_ice", "click_mh": "ice", "drag": "end_stone", "drag_mh": "sandstone", "flick": "netherrack", "flick_mh": "redstone_block"},
}
DIMS = {"click": (998, 100), "click_mh": (1148, 250), "drag": (948, 50), "drag_mh": (1098, 200), "flick": (998, 172), "flick_mh": (1148, 322)}
CRACK = Image.open(SRC + "/destroy_stage_4.png").convert("RGBA")

def load_block(name):
    img = Image.open(f"{SRC}/{name}.png").convert("RGBA")
    assert img.size == (16, 16), f"{name}: expected 16x16 got {img.size}"
    cracked = Image.alpha_composite(img, CRACK)
    r, g, b, a = cracked.split()
    return Image.merge("RGBA", (r, g, b, Image.new("L", cracked.size, 255)))

def main():
    for var, mapping in VARIANTS.items():
        od = f"{OUT}/{var}"
        os.makedirs(od, exist_ok=True)
        for slot, texname in mapping.items():
            W, H = DIMS[slot]
            canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            m = max(2, min(W, H) // 50)
            x0, y0, x1, y1 = m, m, W - m, H - m
            rw, rh = x1 - x0, y1 - y0
            tex = load_block(texname)
            tile = tex.resize((rh, rh), Image.NEAREST)
            bar = Image.new("RGBA", (rw, rh), (0, 0, 0, 0))
            for tx in range(0, rw, rh):
                bar.paste(tile, (tx, 0))
            canvas.paste(bar.crop((0, 0, rw, rh)), (x0, y0))
            d = ImageDraw.Draw(canvas, "RGBA")
            ow = max(2, round(rh / 32))
            dark = (26, 26, 26, 255)
            d.rectangle([x0, y0, x1 - 1, y0 + ow - 1], fill=dark)
            d.rectangle([x0, y1 - ow, x1 - 1, y1 - 1], fill=dark)
            d.rectangle([x0, y0, x0 + ow - 1, y1 - 1], fill=dark)
            d.rectangle([x1 - ow, y0, x1 - 1, y1 - 1], fill=dark)
            hl = max(1, ow // 2)
            d.rectangle([x0 + ow, y0 + ow, x1 - ow - 1, y0 + ow + hl - 1], fill=(255, 255, 255, 80))
            d.rectangle([x0 + ow, y1 - ow - hl, x1 - ow - 1, y1 - ow - 1], fill=(0, 0, 0, 70))
            if slot.endswith("_mh"):
                cream = (255, 244, 214, 255)
                a0, b0, a1, b1 = x0 + ow, y0 + ow, x1 - ow - 1, y1 - ow - 1
                d.rectangle([a0, b0, a1, b0 + ow - 1], fill=cream)
                d.rectangle([a0, b1 - ow + 1, a1, b1], fill=cream)
                d.rectangle([a0, b0, a0 + ow - 1, b1], fill=cream)
                d.rectangle([a1 - ow + 1, b0, a1, b1], fill=cream)
            out = f"{od}/{slot}.png"
            canvas.save(out, optimize=True)
            print("wrote", out, canvas.size)

if __name__ == "__main__":
    main()
