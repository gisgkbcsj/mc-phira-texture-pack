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
2. 对 row=0..5：取对应方块 16×16 PNG，Image.NEAREST 放大到 512×512（保持完整方块，不叠加裂纹；alpha 强制 255），粘贴到 (0, row*512)。
3. 保存 `build/tex/<variant>/hold.png`。
4. hold_mh.png：复制上述结果，再画 `#FFF4D6` 实心 8px 边框（左、右各 x<8 / x>=504；上、下各 y<8 / y>=3064）。

### 4.3 hit_fx.png（共用 1 张；Minecraft 同款方块纹理碎片粒子）
1. 画布 640×640 RGBA，4 列 × 4 行，每帧 160×160；帧索引 frame = row*4 + col（row-major）。
2. 16 个粒子，固定随机种子 `random.Random(20261219)`；纹理依次循环取原版 16×16 方块图 ice, blue_ice, packed_ice, snow, sand, sandstone, end_stone, redstone_block, netherrack；每个粒子从 16×16 贴图随机裁 4×4 texel 碎片（不重绘、不换色）。
3. 运动：角度 = 2π*i/16 + rng.uniform(-0.25,0.25)，速度 rng.uniform(40,95) px/s，外加向上初速 rng.uniform(10,40) px/s，重力 320 px/s²；初距中心 2–10 px；初始尺寸 20–30 px，随时间缩到 65%；固定旋转角 -30/-15/0/15/30/45；帧 0..15 对应 t=0..0.45s；p=t/0.45，p<0.6 时 alpha=255，之后线性淡出到最小 24；NEAREST 放大/旋转后粘贴。
4. 表现：短键命中播一次（被挖掉那一刻的粒子）；长按期间引擎每 0.15s 在判定线播一次（持续被挖掉的粒子）；方块贴图保持完整、不含裂纹。
5. 保存 `build/tex/hit_fx.png`。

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
