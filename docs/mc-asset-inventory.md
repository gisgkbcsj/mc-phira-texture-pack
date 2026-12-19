# Minecraft 原版素材清单

- 版本：Minecraft Java Edition **26.4.1**（releaseTime 2026-12-17T14:36:40Z）
- 来源：Mojang 官方 version manifest → version json → client.jar（贴图）/ asset index（sounds.json 与 OGG 音效，resources.download.minecraft.net）。
- 完整文件清单与 sha256：`source/manifest.json`（`source/` 不提交进 git）。

## 方块贴图（source/mc/26.4.1/assets/minecraft/textures/block/）
| 文件 | 用途 |
|---|---|
| ice.png | 主包 click、变体 B click_mh、变体 C click_mh、长键 A/C 部分块 |
| blue_ice.png | click_mh 等 |
| packed_ice.png | 变体 C click、长键块 |
| snow.png | 长键块 |
| sand.png | 主包 drag、变体 B drag_mh |
| sandstone.png | drag_mh / 变体 B drag |
| end_stone.png | 变体 C drag |
| redstone_block.png | 主包 flick、变体 C flick_mh |
| tnt_side.png | 主包 flick_mh、变体 B flick |
| netherrack.png | 变体 C flick |
| destroy_stage_0..9.png | 静态裂纹（音符叠 destroy_stage_4；长键叠 3/5/8） |

## 音效事件 → 文件（source/audio_events.json）
| 事件 | 使用文件（本包取 1 个变体） | 用于 |
|---|---|---|
| block.ice.hit / block.ice.break | block/ice/hit1.ogg, block/ice/break1.ogg | A click（hit+break 合成） |
| block.blue_ice.hit / block.blue_ice.break | block/blue_ice/hit1.ogg, block/blue_ice/break1.ogg | B click |
| block.packed_ice.hit / block.packed_ice.break | block/packed_ice/hit1.ogg, block/packed_ice/break1.ogg | C click |
| block.sand.break | dig/sand1.ogg | A drag |
| block.stone.break | dig/stone1.ogg | B/C drag、A flick |
| block.grass.break | dig/grass1.ogg | B flick |
| block.netherrack.break | block/netherrack/break1.ogg | C flick |

原版 `sounds.json` 已在 `source/mc/26.4.1/assets/minecraft/sounds.json`；所有音效仅作为原版素材被选用/叠加，版权归 Mojang Studios。