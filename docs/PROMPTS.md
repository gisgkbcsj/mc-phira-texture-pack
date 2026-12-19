# PROMPTS — 子代理逐步骤提示词（deepseek1214 低思考强度专用）

通用规则：工作目录 `/root/workspace/phira-mc-texture-pack`；先读 `docs/SPEC.md`。只操作自己负责的脚本/输出，不改别的目录，不改参数。运行 Python 用 `run_code` 的 `node:child_process.execSync('python3 scripts/xxx.py')`（工作目录 ROOT），或 tools.bash（需要 sandbox_permissions=danger-full-access）。每条命令必须回读输出；失败最多重试一次，仍失败把原始错误贴出来并停止。完成后用固定清单回报：输出文件数、自检结果、错误（若有）。

## Step 1 — asset-scout（Timeline: tree=tree-ff7425c72a7ee9ca; tasks=assets）
目标：核对 Minecraft Java 26.4.1 原版素材并写 `docs/mc-asset-inventory.md`。
- 读 `source/manifest.json`、`source/audio_events.json`；用 Python(PIL) 检查 `source/mc/26.4.1/assets/minecraft/textures/block/` 下 22 张素材存在且均为 16×16：ice、blue_ice、packed_ice、snow、sand、sandstone、sandstone_top、end_stone、redstone_block、tnt_side、tnt_top、netherrack、destroy_stage_0..9。
- 检查音效存在：`sounds/block/ice/hit1.ogg`、`sounds/block/ice/break1.ogg`、`sounds/block/blue_ice/hit1.ogg`、`sounds/block/blue_ice/break1.ogg`、`sounds/block/packed_ice/hit1.ogg`、`sounds/block/packed_ice/break1.ogg`、`sounds/dig/sand1.ogg`、`sounds/dig/stone1.ogg`、`sounds/dig/grass1.ogg`、`sounds/block/netherrack/break1.ogg`。
- `docs/mc-asset-inventory.md` 必须含：版本 26.4.1、来源（Mojang piston-meta version manifest → client.jar 贴图 / resources.download.minecraft.net 音效）、每个变体每个槽位用的方块文件与音效事件/文件、原版汇总表、sha256 清单引用 `source/manifest.json`。自检完打印 PASS/FAIL。

## Step 2 — tex-notes（Timeline: tree=tree-ff7425c72a7ee9ca; tasks=notes）
目标：执行 `python3 scripts/gen_notes.py`，产出 `build/tex/{a,b,c}/{click,click_mh,drag,drag_mh,flick,flick_mh}.png` 共 18 张。
- 严格尺寸：click 998×100、click_mh 1148×250、drag 948×50、drag_mh 1098×200、flick 998×172、flick_mh 1148×322。
- 用 Python 自检并打印：18 个文件都存在；每张 PNG 模式 RGBA、尺寸正确、alpha 最小 0 且最大 255、不透明像素占比 >0.5；抽查平均 RGB：主包 click 应偏蓝、drag 偏黄、flick 偏红。
- 输出 `PASS notes 18/18` 或具体错误；不要改脚本参数。

## Step 3 — tex-hold（Timeline: tree=tree-ff7425c72a7ee9ca; tasks=holds）
目标：执行 `python3 scripts/gen_holds.py`，产出 `build/tex/{a,b,c}/{hold.png,hold_mh.png}` 共 6 张。
- 自检并打印：6 个文件存在，尺寸 512×3072，模式 RGBA，alpha 最小 0、最大 255；`hold_mh.png` 的 (0,0) 像素为 (255,244,214,255)；holdAtlas 512+512=1024 < 3072；hold.png 六块区域的平均颜色不应全相同（说明是多块堆叠）。
- 输出 `PASS holds 6/6` 或具体错误。

## Step 4 — tex-fx（Timeline: tree=tree-ff7425c72a7ee9ca; tasks=fx）
目标：执行 `python3 scripts/gen_hitfx.py`，产出 `build/tex/hit_fx.png`。
- 自检并打印：文件 640×640 RGBA；alpha 最小 0、最大 255；4×4=16 帧中每一帧 160×160 都有 alpha>0 的像素；第 0 帧与第 15 帧像素不同；帧顺序按 row-major。
- 输出 `PASS hit_fx` 或具体错误。

## Step 5 — sfx（Timeline: tree=tree-ff7425c72a7ee9ca; tasks=sfx）
目标：执行 `python3 scripts/gen_sfx.py`，产出 `build/sfx/{a,b,c}/{click.ogg,drag.ogg,flick.ogg}` 共 9 个 ogg。
- 用 ffprobe 自检：每个文件存在且 >1000 字节；ogg/vorbis 可解码；click.ogg 的 duration ≤0.50 且 ≥0.15；drag/flick duration ≤1.0；click sample_rate 44100、channels 2。打印每个文件的 duration/codec/rate/channels。
- 输出 `PASS sfx 9/9` 或具体错误。

## Step 6 — packager（Timeline: tree=tree-ff7425c72a7ee9ca; tasks=packaging）
前置：Step 2/3/4/5 全部 PASS。执行 `python3 scripts/build_pack.py` 生成 `build/pack/{a,b,c}`（各 13 个文件）、`dist/mc-phira-texture-pack.zip`、`dist/mc-phira-texture-pack-variant-b.zip`、`dist/mc-phira-texture-pack-variant-c.zip`、`dist/preview.png`、`dist/hit_fx.gif`。
- 然后运行 `python3 scripts/validate_pack.py`（三条 zip 必须 PASS），把它的 stdout 写入 `dist/validation-report.md`，并在末尾追加 `dist/preview.png` 与 `dist/hit_fx.gif` 的尺寸/帧数检查结果。
- 自检并打印：3 个 zip 存在；每个 zip 根目录恰好 13 个文件；preview.png 存在且宽 1600；hit_fx.gif 可被 PIL 打开且有 16 帧。输出 `PASS packaging` 或错误。

## Step 7 — reviewer（Timeline: tree=tree-ff7425c72a7ee9ca; tasks=review）
只读审查，不改文件。逐项执行并给出 PASS/FAIL 证据：读 `docs/SPEC.md`；用 Python zipfile 打开每个 zip 列出 13 个文件；yaml.safe_load(info.yml) 核对 name/author/description/hitFx/holdAtlas/holdAtlasMH/holdRepeat/hitFxTinted/hideParticles；PIL 核对 9 张 PNG 尺寸/RGBA/alpha；ffprobe 核对 3 个 ogg；检查 `dist/preview.png`、`dist/hit_fx.gif`；检查 README/NOTICE 是否包含 Mojang 版权声明与 Phira 资源包限制说明（若尚未生成则记 P1 提醒）。输出 P0/P1 问题清单，没有则 `PASS review`。

## Step 8 — publisher（Timeline: tree=tree-ff7425c72a7ee9ca; tasks=publish；由 lead 执行）
用 gh CLI（已登录 gisgkbcsj）在 `mc-phira-texture-pack` 目录 git init、提交、创建公开仓库 `gisgkbcsj/mc-phira-texture-pack` 并推送；打 tag v1.0.0，创建 GitHub Release v1.0.0 上传 3 个 zip、preview.png、hit_fx.gif；用 GitHub API 校验仓库 public 与 release assets。`source/`、`build/` 不提交（.gitignore）。任何一步失败保留本地仓库并贴原始 stderr，不假称已发布。
