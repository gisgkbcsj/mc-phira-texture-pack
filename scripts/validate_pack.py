#!/usr/bin/env python3
"""Validate Phira resource pack zips against SPEC.md and Phira's import rules."""
import sys, os, json, zipfile, subprocess, tempfile, io
import yaml
from PIL import Image

EXPECTED = ["info.yml","click.png","click_mh.png","drag.png","drag_mh.png","flick.png","flick_mh.png","hold.png","hold_mh.png","hit_fx.png","click.ogg","drag.ogg","flick.ogg"]
DIMS = {"click.png":(998,100),"click_mh.png":(1148,250),"drag.png":(948,50),"drag_mh.png":(1098,200),"flick.png":(998,172),"flick_mh.png":(1148,322),"hold.png":(512,3072),"hold_mh.png":(512,3072),"hit_fx.png":(640,640)}

def validate(path):
    errs = []
    with zipfile.ZipFile(path) as z:
        if z.testzip() is not None:
            errs.append("zip CRC failure")
        names = [n for n in z.namelist() if not n.endswith("/")]
        if sorted(names) != sorted(EXPECTED):
            extra = sorted(set(names) - set(EXPECTED)); missing = sorted(set(EXPECTED) - set(names))
            errs.append(f"zip entries mismatch extra={extra} missing={missing}")
        for n in names:
            if "/" in n:
                errs.append(f"nested path not allowed: {n}")
        try:
            info = yaml.safe_load(z.read("info.yml").decode("utf-8"))
        except Exception as e:
            return [f"info.yml parse error: {e}"]
        if not isinstance(info, dict): return ["info.yml is not a mapping"]
        for k in ("name","author","hitFx","holdAtlas","holdAtlasMH"):
            if k not in info: errs.append(f"info.yml missing {k}")
        if isinstance(info.get("name"), str) and not (1 <= len(info["name"]) <= 100): errs.append("name length invalid")
        if not isinstance(info.get("name"), str): errs.append("name must be string")
        if not isinstance(info.get("author"), str) or not info.get("author"): errs.append("author invalid")
        desc = info.get("description", "")
        if not isinstance(desc, str) or len(desc) > 1000: errs.append("description invalid")
        hf = info.get("hitFx")
        if not (isinstance(hf, list) and len(hf) == 2 and all(isinstance(x,int) for x in hf) and 1 <= hf[0]*hf[1] <= 10240):
            errs.append(f"hitFx invalid: {hf}")
        if hf != [4,4]: errs.append(f"hitFx must be [4,4], got {hf}")
        if info.get("holdAtlas") != [512,512]: errs.append(f"holdAtlas must be [512,512], got {info.get('holdAtlas')}")
        if info.get("holdAtlasMH") != [512,512]: errs.append(f"holdAtlasMH must be [512,512], got {info.get('holdAtlasMH')}")
        if info.get("holdRepeat") is not True: errs.append("holdRepeat must be true")
        if info.get("hideParticles") is not True: errs.append("hideParticles must be true")
        if info.get("hitFxTinted") is not False: errs.append("hitFxTinted must be false")
        if abs(float(info.get("hitFxDuration",0)) - 0.45) > 1e-6: errs.append("hitFxDuration must be 0.45")
        if abs(float(info.get("hitFxScale",0)) - 1.0) > 1e-6: errs.append("hitFxScale must be 1.0")
        if info.get("hitFxRotate") is not False: errs.append("hitFxRotate must be false")
        for n, dim in DIMS.items():
            try:
                im = Image.open(io.BytesIO(z.read(n)))
                if im.format != "PNG": errs.append(f"{n}: not PNG")
                if im.mode != "RGBA": errs.append(f"{n}: mode {im.mode} != RGBA")
                if im.size != dim: errs.append(f"{n}: size {im.size} != {dim}")
                im.load()
                a = im.getchannel("A"); lo, hi = a.getextrema()
                if lo != 0 and n not in ("hold.png", "hold_mh.png"): errs.append(f"{n}: alpha min {lo} != 0 (needs transparent pixels)")
                if hi != 255: errs.append(f"{n}: alpha max {hi} != 255")
                # opaque coverage > 5%
                hist = a.histogram(); opaque = sum(hist[128:]) / (im.size[0]*im.size[1])
                if opaque < 0.05: errs.append(f"{n}: nearly empty (opaque ratio {opaque:.3f})")
            except KeyError:
                pass
            except Exception as e:
                errs.append(f"{n}: decode error {e}")
        for hold, atlas in (("hold.png", info.get("holdAtlas")), ("hold_mh.png", info.get("holdAtlasMH"))):
            if isinstance(atlas, list) and len(atlas)==2:
                try:
                    h = Image.open(io.BytesIO(z.read(hold))).size[1]
                    if not (atlas[0] + atlas[1] < h): errs.append(f"{hold}: holdAtlas sum {sum(atlas)} >= height {h}")
                except Exception: pass
        for name, maxdur in (("click.ogg",0.50),("drag.ogg",1.0),("flick.ogg",1.0)):
            if name in names:
                try:
                    with tempfile.NamedTemporaryFile(suffix=".ogg") as f:
                        f.write(z.read(name)); f.flush()
                        p = subprocess.run(["ffprobe","-v","error","-show_entries","format=duration,format_name","-of","json",f.name], capture_output=True, text=True)
                        if p.returncode != 0: errs.append(f"{name}: ffprobe failed: {p.stderr[:120]}")
                        else:
                            data = json.loads(p.stdout); dur = float(data["format"]["duration"]); fmt = data["format"]["format_name"]
                            if dur > maxdur: errs.append(f"{name}: duration {dur:.3f} > {maxdur}")
                            if "ogg" not in fmt: errs.append(f"{name}: not ogg ({fmt})")
                except Exception as e:
                    errs.append(f"{name}: error {e}")
    return errs

if __name__ == "__main__":
    paths = sys.argv[1:]
    if not paths:
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        paths = [os.path.join(base, "dist", f) for f in ("mc-phira-texture-pack.zip","mc-phira-texture-pack-variant-b.zip","mc-phira-texture-pack-variant-c.zip")]
    results = {}
    ok = True
    for p in paths:
        errs = validate(p) if os.path.exists(p) else [f"file missing: {p}"]
        results[os.path.basename(p)] = {"ok": not errs, "errors": errs}
        print(("PASS " if not errs else "FAIL ") + os.path.basename(p))
        for e in errs: print("  - " + e)
        ok = ok and not errs
    out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dist", "validation.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f: json.dump(results, f, ensure_ascii=False, indent=2)
    sys.exit(0 if ok else 1)
