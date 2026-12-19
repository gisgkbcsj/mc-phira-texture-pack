#!/usr/bin/env python3
"""Generate click/drag/flick ogg files for 3 variants (SPEC 3)."""
import os, shutil, subprocess

ROOT = "/root/workspace/phira-mc-texture-pack"
SRC = ROOT + "/source/mc/26.4.1/assets/minecraft/sounds"
OUT = ROOT + "/build/sfx"

MAP = {
    "a": {"hit": "block/ice/hit1.ogg", "brk": "block/ice/break1.ogg", "drag": "dig/sand1.ogg", "flick": "dig/stone1.ogg"},
    "b": {"hit": "block/blue_ice/hit1.ogg", "brk": "block/blue_ice/break1.ogg", "drag": "dig/stone1.ogg", "flick": "dig/grass1.ogg"},
    "c": {"hit": "block/packed_ice/hit1.ogg", "brk": "block/packed_ice/break1.ogg", "drag": "dig/stone1.ogg", "flick": "block/netherrack/break1.ogg"},
}

def main():
    for var, m in MAP.items():
        od = f"{OUT}/{var}"
        os.makedirs(od, exist_ok=True)
        for k in ("hit", "brk", "drag", "flick"):
            p = f"{SRC}/{m[k]}"
            if not os.path.exists(p):
                raise SystemExit(f"missing source sound {p}")
        flt = ("[0:a]aresample=44100,aformat=channel_layouts=stereo[a0];"
               "[1:a]aresample=44100,aformat=channel_layouts=stereo,adelay=85|85[a1];"
               "[a0][a1]amix=inputs=2:duration=longest:normalize=0,atrim=0:0.45,asetpts=PTS-STARTPTS[a]")
        cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
               "-i", f"{SRC}/{m['hit']}", "-i", f"{SRC}/{m['brk']}",
               "-filter_complex", flt, "-map", "[a]",
               "-c:a", "libvorbis", "-q:a", "5", "-ar", "44100", "-ac", "2",
               f"{od}/click.ogg"]
        subprocess.run(cmd, check=True)
        shutil.copyfile(f"{SRC}/{m['drag']}", f"{od}/drag.ogg")
        shutil.copyfile(f"{SRC}/{m['flick']}", f"{od}/flick.ogg")
        print("wrote", od, "click/drag/flick.ogg")

if __name__ == "__main__":
    main()
