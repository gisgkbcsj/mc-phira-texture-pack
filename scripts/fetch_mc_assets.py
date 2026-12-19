#!/usr/bin/env python3
"""Download the vanilla Minecraft Java assets required by this pack (latest release)."""
import hashlib, json, os, shutil, subprocess, sys, urllib.request, zipfile

ROOT = "/root/workspace/phira-mc-texture-pack"
TEX = ["ice","blue_ice","packed_ice","snow","sand","sandstone","sandstone_top","end_stone","redstone_block","tnt_side","tnt_top","netherrack"] + [f"destroy_stage_{i}" for i in range(10)]
SOUND_EVENTS = ["block.ice.hit","block.ice.break","block.blue_ice.hit","block.blue_ice.break","block.packed_ice.hit","block.packed_ice.break","block.sand.break","block.stone.break","block.grass.break","block.metal.break","block.netherrack.break"]

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "phira-mc-pack-builder"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()

def main():
    vm = json.loads(get("https://piston-meta.mojang.com/mc/game/version_manifest_v2.json"))
    rel = vm["latest"]["release"]
    v = json.loads(get(next(x["url"] for x in vm["versions"] if x["id"] == rel)))
    src = f"{ROOT}/source/mc/{rel}/assets/minecraft"
    os.makedirs(src + "/textures/block", exist_ok=True)
    os.makedirs(src + "/sounds", exist_ok=True)
    jar = "/tmp/mc_client.jar"
    subprocess.run(["curl", "-sS", "-L", "--max-time", "180", "-o", jar, v["downloads"]["client"]["url"]], check=True)
    with zipfile.ZipFile(jar) as z:
        for t in TEX:
            name = f"assets/minecraft/textures/block/{t}.png"
            with z.open(name) as f, open(f"{src}/textures/block/{t}.png", "wb") as o:
                shutil.copyfileobj(f, o)
    ai = json.loads(get(v["assetIndex"]["url"]))
    objs = ai["objects"]
    skey = [k for k in objs if k.endswith("sounds.json")][0]
    sh = objs[skey]["hash"]
    snd = json.loads(get(f"https://resources.download.minecraft.net/{sh[:2]}/{sh}"))
    with open(src + "/sounds.json", "w", encoding="utf-8") as f:
        json.dump(snd, f, indent=2)
    def resolve(ev, depth=0):
        if depth > 5 or ev not in snd: return []
        out = []
        for s in snd[ev].get("sounds", []):
            o = {"name": s} if isinstance(s, str) else s
            out += resolve(o["name"], depth + 1) if o.get("type") == "event" else [o["name"]]
        return out
    files = []
    for ev in SOUND_EVENTS:
        files += resolve(ev)
    for fn in sorted(set(files)):
        key = f"minecraft/sounds/{fn}.ogg"
        if key not in objs: continue
        dest = f"{src}/sounds/{fn}.ogg"
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        if os.path.exists(dest): continue
        o = objs[key]
        with open(dest, "wb") as f:
            f.write(get(f"https://resources.download.minecraft.net/{o['hash'][:2]}/{o['hash']}"))
    print("downloaded Minecraft", rel, "into", src)

if __name__ == "__main__":
    main()
