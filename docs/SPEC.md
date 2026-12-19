# SPEC — Phira × Minecraft 材质包（v1）

## 0. 基本事实
- Minecraft Java Edition 26.4.1（2026-12-17 发布）原版素材，来源：Mojang 官方 version manifest / client.jar / resources.download.minecraft.net。
- 源文件在 `/root/workspace/phira-mc-texture-pack/source/mc/26.4.1/assets/minecraft/`，清单在 `source/manifest.json`，音效事件映射在 `source/audio_events.json`。
- Phira 资源包格式（TeamFlos/phira main）：zip 根目录必须有 `info.yml` + 9 张 PNG（click, click_mh, drag, drag_mh, flick, flick_mh, hold, hold_mh, hit_fx）；可选 click/drag/flick/ending 的 ogg/wav/mp3。
- 限制：每类音符只有 1 张固定贴图（`_mh` 仅多押提示时替换），不能运行时随机；Hold 与 Click 共用 click.ogg，且只播一次，不循环。

## 1. 包与元数据
| 变体 | zip 文件名 | info.yml name |
|---|---|---|
| A（主包） | mc-phira-texture-pack.zip | mc-phira-texture-pack |
| B | mc-phira-texture-pack-variant-b.zip | mc-phira-texture-pack (B) |
| C | mc-phira-texture-pack-variant-c.zip | mc-phira-texture-pack (C) |

- author: `gisgkbcsj`；description: `我的世界风格材质包`。
- 每个 zip 根目录**只**含这 13 个文件：`info.yml`, `click.png`, `click_mh.png`, `drag.png`, `drag_mh.png`, `flick.png`, `flick_mh.png`, `hold.png`, `hold_mh.png`, `hit_fx.png`, `click.ogg`, `drag.ogg`, `flick.ogg`。

## 2. 方块映射表
| 槽位 | A | B | C |
|---|---|---|---|
| click | 冰 `ice.png` | 蓝冰 `blue_ice.png` | 浮冰 `packed_ice.png` |
| click_mh | 蓝冰 `blue_ice.png` | 浮冰 `packed_ice.png` | 冰 `ice.png` |
| drag | 沙子 `sand.png` | 沙石 `sandstone.png` | 末地石 `end_stone.png` |
| drag_mh | 沙石 `sandstone.png` | 沙子 `sand.png` | 沙石 `sandstone.png` |
| flick | 红石块 `redstone_block.png` | TNT `tnt_side.png` | 下界岩 `netherrack.png` |
| flick_mh | TNT `tnt_side.png` | 红石块 `redstone_block.png` | 红石块 `redstone_block.png` |

hold 每块为 16×16 原版方块纹理放大 32× 到 512×512；hold 图 512×3072，共 6 块（从上到下）：
| 变体 | row0 tail | row1..4 body（循环） | row5 head |
|---|---|---|---|
| A | blue_ice | ice, packed_ice, blue_ice, snow | blue_ice |
| B | snow | blue_ice, snow, packed_ice, ice | snow |
| C | ice | packed_ice, ice, snow, blue_ice | ice |

hold_mh：与同变体 hold 完全相同的内容，再在四周画 8px 米白 `#FFF4D6` 实线边框。

## 3. 音效映射（均为原版 ogg，相对 `assets/minecraft/sounds/`）
| 变体 | click hit（t=0） | click break（+85ms） | drag.ogg（直接复制 break） | flick.ogg（直接复制 break） |
|---|---|---|---|---|
| A | block/ice/hit1.ogg | block/ice/break1.ogg | dig/sand1.ogg | dig/stone1.ogg（红石块=metal 音效族） |
| B | block/blue_ice/hit1.ogg | block/blue_ice/break1.ogg | dig/stone1.ogg（沙石=stone） | dig/grass1.ogg（TNT=grass） |
| C | block/packed_ice/hit1.ogg | block/packed_ice/break1.ogg | dig/stone1.ogg（末地石=stone） | block/netherrack/break1.ogg |

- click.ogg：原版 hit 与 break 混合，hit 从 0ms 起音，break 延迟 85ms 叠加，总长 ≤0.45s，44.1kHz，立体声，Vorbis quality 5。
- drag.ogg / flick.ogg：直接把对应 break ogg 复制为 `build/sfx/<variant>/drag.ogg`、`flick.ogg`。
- 不做 ending.ogg。

## 4. 贴图几何与视觉规则
### 4.1 音符条（6 张/变体）
尺寸必须与官方默认一致（RGBA，8-bit PNG）：
| 文件 | 宽×高 |
|---|---|
| click.png | 998×100 |
| click_mh.png | 1148×250 |
| drag.png | 948×50 |
| drag_mh.png | 1098×200 |
| flick.png | 998×172 |
| flick_mh.png | 1148×322 |

算法（每个文件）：
1. 建透明 RGBA 画布 (W,H)。
2. 边距 m = max(2, min(W,H)//50)；音符矩形 rect=(m, m, W-m, H-m)，宽 rw=W-2m，高 rh=H-2m。
3. 取该槽位方块 16×16 原版 PNG，用 Image.NEAREST 放大到 (rh, rh) 得到 tile；在 rect 内横向平铺 tile（从 rect 左沿开始，超出右沿裁掉）。若 tile 有 alpha<255，先合成到不透明底色（取该 tile 自身 RGB 忽略 alpha 后的颜色，即 alpha 强制 255）。
4. 在 rect 内画外描边：线宽 ow = max(2, round(rh/32))，颜色 `#1A1A1A` 实心；即沿 rect 内沿画 ow 宽的矩形框。
5. 顶部高光线：rect 内沿 y=m+ow 画 1 行 (ow) 高、宽 rw-2*ow 的白色 alpha=80；底部阴影线同样画在底部内沿、黑色 alpha=70。
6. 若文件名以 `_mh.png` 结尾：在深色描边内侧再画一圈米白 `#FFF4D6` 实心矩形框，线宽 ow（即在 rect 内缩 ow 处画线宽 ow）。
7. 保存 PNG（optimize=True）。结果必须包含 alpha=0 与 alpha=255 的像素。

### 4.2 hold（2 张/变体）
1. 画布 512×3072 RGBA。
2. 对 row=0..5：取对应方块 16×16 PNG，Image.NEAREST 放大到 512×512，粘贴到 (0, row*512)。
3. 裂纹叠加：row0 叠 destroy_stage_3.png；row1..4 叠 destroy_stage_5.png；row5 叠 destroy_stage_8.png。裂纹图同样 NEAREST 放大到 512×512 并用 alpha_composite 合成（先把裂纹 RGBA 化，确保尺寸一致）。
4. 保存 `build/tex/<variant>/hold.png`。
5. hold_mh.png：复制上述结果，再画 `#FFF4D6` 实心 8px 边框（左、右各 x<8 / x>=504；上、下各 y<8 / y>=3064）。

### 4.3 hit_fx.png（共用 1 张）
1. 画布 640×640 RGBA，4 列 × 4 行，每帧 160×160；帧索引 frame = row*4 + col（row-major）。
2. 帧 0..7：依次使用 destroy_stage_0,1,2,3,4,5,7,9（共 8 个），NEAREST 放大到 144×144，居中贴到 (col*160+8, row*160+8)，alpha_composite。
3. 帧 8..15：像素碎块爆散。固定随机种子 `random.Random(20261219)`。预生成 16 个粒子：角度 = 2π*i/16 + rng.uniform(-0.15,0.15)；初距 r0 = rng.uniform(4,14)；末距 r1 = rng.uniform(46,70)；尺寸 s0 = rng.randint(16,28)；颜色从调色板循环取 `[#A8E0FF, #6FA8FF, #E8D7A8, #F0DFAF, #B3261E, #6E2A2A, #F2F6FA]`（每个粒子一种）。t = (frame-8)/7（帧 8 为 0，帧 15 为 1）；中心 cx=col*160+80, cy=row*160+80；粒子位置 = (cx + cos(angle)*(r0+(r1-r0)*t), cy + sin(angle)*(r0+(r1-r0)*t))；粒子边长 = round(s0*(1-0.65*t))；alpha = round(255*(1-t)**1.2) 但最小 24；画实心矩形 `(px-size/2, py-size/2)`，用 ImageDraw.rectangle。
4. 保存 `build/tex/hit_fx.png`。

### 4.4 info.yml（每变体）
```yaml
name: "<见第1节>"
author: "gisgkbcsj"
description: "我的世界风格材质包"
hitFx: [4, 4]
hitFxDuration: 0.45
hitFxScale: 1.0
hitFxRotate: false
hideParticles: true
hitFxTinted: false
holdAtlas: [512, 512]
holdAtlasMH: [512, 512]
holdRepeat: true
```

## 5. 目录约定
- 脚本：`scripts/gen_notes.py`, `scripts/gen_holds.py`, `scripts/gen_hitfx.py`, `scripts/gen_sfx.py`, `scripts/validate_pack.py`。
- 产物：`build/tex/<a|b|c>/click.png` 等 6 张 + `hold.png`/`hold_mh.png`；`build/tex/hit_fx.png`；`build/sfx/<a|b|c>/{click,drag,flick}.ogg`。
- 打包：`build/pack/<a|b|c>/` 13 个文件；`dist/mc-phira-texture-pack.zip`、`dist/mc-phira-texture-pack-variant-b.zip`、`dist/mc-phira-texture-pack-variant-c.zip`；`dist/preview.png`、`dist/hit_fx.gif`、`dist/validation-report.md`。
- 文档：`docs/SPEC.md`, `docs/PROMPTS.md`, `docs/mc-asset-inventory.md`, `README.md`, `LICENSE`, `NOTICE.md`, `.gitignore`。

## 6. 验收规则（validate_pack.py）
- 每个 zip：根目录恰好 13 个文件，无子目录；zip.testzip() = None。
- info.yml：name 非空 ≤100；author 非空 ≤100；description ≤1000；hitFx 两整数乘积 1..10240；holdAtlas 与 holdAtlasMH 各自和 < 对应 hold 高度；必需字段完整；hitFx==[4,4]；holdAtlas==[512,512]；holdRepeat==true；hitFxTinted==false；hideParticles==true。
- PNG：格式 PNG、模式 RGBA、尺寸与第 4 节一致；alpha 最小值 0 且最大值 255；逐文件通过 Pillow verify+load。
- 音频：click.ogg/drag.ogg/flick.ogg 存在且 ffprobe 可解码为 vorbis；click 时长 ≤0.50s；drag/flick ≤1.0s；不含 ending.ogg。
- 退出码 0 表示全部通过；任何失败要打印具体文件与原因。
