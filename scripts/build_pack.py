#!/usr/bin/env python3
"""Stage, zip and preview the Phira Minecraft resource packs (SPEC 1, 4.4, 5)."""
import os, shutil, zipfile
from PIL import Image, ImageDraw, ImageFont

ROOT = "/root/workspace/phira-mc-texture-pack"
TEX = ROOT + "/build/tex"
SFX = ROOT + "/build/sfx"
PACK = ROOT + "/build/pack"
DIST = ROOT + "/dist"
DOCS = ROOT + "/docs"

VARIANTS = [
    ("a", "mc-phira-texture-pack", "mc-phira-texture-pack.zip", "Ice / Sand / Redstone"),
    ("b", "mc-phira-texture-pack (B)", "mc-phira-texture-pack-variant-b.zip", "Blue Ice / Sandstone / TNT"),
    ("c", "mc-phira-texture-pack (C)", "mc-phira-texture-pack-variant-c.zip", "Packed Ice / End Stone / Netherrack"),
]
NOTES = ["click.png", "click_mh.png", "drag.png", "drag_mh.png", "flick.png", "flick_mh.png"]

def info_text(name):
    return ('name: "' + name + '"\n'
            'author: "gisgkbcsj"\n'
            'description: "我的世界风格材质包"\n'
            'hitFx: [4, 4]\n'
            'hitFxDuration: 0.45\n'
            'hitFxScale: 1.0\n'
            'hitFxRotate: false\n'
            'hideParticles: true\n'
            'hitFxTinted: false\n'
            'holdAtlas: [512, 512]\n'
            'holdAtlasMH: [512, 512]\n'
            'holdRepeat: true\n')

def stage_and_zip():
    os.makedirs(PACK, exist_ok=True)
    os.makedirs(DIST, exist_ok=True)
    zips = []
    for var, name, zname, _ in VARIANTS:
        st = f"{PACK}/{var}"
        if os.path.isdir(st):
            shutil.rmtree(st)
        os.makedirs(st)
        for n in NOTES + ["hold.png", "hold_mh.png"]:
            shutil.copyfile(f"{TEX}/{var}/{n}", f"{st}/{n}")
        shutil.copyfile(f"{TEX}/hit_fx.png", f"{st}/hit_fx.png")
        for n in ["click.ogg", "drag.ogg", "flick.ogg"]:
            shutil.copyfile(f"{SFX}/{var}/{n}", f"{st}/{n}")
        with open(f"{st}/info.yml", "w", encoding="utf-8") as f:
            f.write(info_text(name))
        zpath = f"{DIST}/{zname}"
        with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
            for fn in sorted(os.listdir(st)):
                z.write(f"{st}/{fn}", arcname=fn)
        zips.append(zpath)
        print("zipped", zpath, os.path.getsize(zpath), "bytes")
    return zips

def get_font(size):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()

def fit(im, max_w, max_h):
    im = im.convert("RGBA")
    r = min(max_w / im.width, max_h / im.height)
    return im.resize((max(1, int(im.width * r)), max(1, int(im.height * r))), Image.LANCZOS)

def make_preview():
    W = 1600
    step = 690
    H = 80 + 3 * step + 10
    canvas = Image.new("RGBA", (W, H), (14, 18, 24, 255))
    d = ImageDraw.Draw(canvas)
    d.text((48, 24), "Phira x Minecraft resource pack preview", font=get_font(34), fill=(235, 244, 252, 255))
    for i, (var, name, _, flavor) in enumerate(VARIANTS):
        y = 80 + i * step
        d.rounded_rectangle([30, y, W - 30, y + 660], radius=18, fill=(24, 31, 40, 255), outline=(50, 66, 84, 255), width=2)
        d.text((56, y + 18), f"Variant {var.upper()} - {name}", font=get_font(26), fill=(232, 242, 252, 255))
        d.text((56, y + 54), flavor + "  |  click / drag / flick / hold / hit_fx", font=get_font(17), fill=(150, 172, 194, 255))
        ty = y + 92
        for slot in ["click", "click_mh", "drag", "drag_mh", "flick", "flick_mh"]:
            im = Image.open(f"{TEX}/{var}/{slot}.png").convert("RGBA")
            im = fit(im, 500, 120)
            canvas.alpha_composite(im, (56, ty))
            d.text((580, ty + max(0, im.height // 2 - 10)), slot, font=get_font(18), fill=(190, 208, 224, 255))
            ty += im.height + 12
        holds = []
        for hn in ["hold.png", "hold_mh.png"]:
            him = Image.open(f"{TEX}/{var}/{hn}").convert("RGBA")
            holds.append(him.resize((int(him.width * 540 / him.height), 540), Image.LANCZOS))
        canvas.alpha_composite(holds[0], (800, y + 105))
        canvas.alpha_composite(holds[1], (800 + holds[0].width + 26, y + 105))
        d.text((800, y + 76), "hold", font=get_font(18), fill=(190, 208, 224, 255))
        d.text((800 + holds[0].width + 26, y + 76), "hold_mh", font=get_font(18), fill=(190, 208, 224, 255))
        fx = Image.open(f"{TEX}/hit_fx.png").convert("RGBA")
        fx = fx.resize((300, 300), Image.LANCZOS)
        canvas.alpha_composite(fx, (1130, y + 170))
        d.text((1130, y + 135), "hit_fx (4x4 frames)", font=get_font(18), fill=(190, 208, 224, 255))
    out = DIST + "/preview.png"
    canvas.convert("RGB").save(out, optimize=True)
    print("wrote", out, canvas.size)

def make_gif():
    sheet = Image.open(f"{TEX}/hit_fx.png").convert("RGBA")
    bg = Image.new("RGBA", (160, 160), (14, 18, 24, 255))
    frames = []
    for i in range(16):
        c, r = i % 4, i // 4
        fr = sheet.crop((c * 160, r * 160, c * 160 + 160, r * 160 + 160))
        comp = Image.alpha_composite(bg, fr).convert("RGB")
        frames.append(comp)
    out = DIST + "/hit_fx.gif"
    frames[0].save(out, save_all=True, append_images=frames[1:], duration=30, loop=0, optimize=False)
    print("wrote", out)

if __name__ == "__main__":
    stage_and_zip()
    make_preview()
    make_gif()
