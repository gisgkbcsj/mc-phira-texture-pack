# Phira × Minecraft 材质包（mc-phira-texture-pack）

把 Phira 的音符换成 Minecraft Java 原版方块的同色系材质包：蓝键用冰/蓝冰/浮冰，黄键用沙子/沙石/末地石，红键用红石块/TNT/下界岩；长键是多种方块循环堆叠；命中时方块直接碎裂。全部音效取自 Minecraft 原版。

![预览](dist/preview.png)

## 包含文件
- `dist/mc-phira-texture-pack.zip`（主包 A：冰 / 沙子 / 红石块；长键=蓝冰+冰/浮冰/蓝冰/雪块）
- `dist/mc-phira-texture-pack-variant-b.zip`（变体 B：蓝冰 / 沙石 / TNT）
- `dist/mc-phira-texture-pack-variant-c.zip`（变体 C：浮冰 / 末地石 / 下界岩）
- `dist/preview.png`、`dist/hit_fx.gif`、`dist/validation-report.md`
- `docs/SPEC.md`（完整规格）、`docs/PROMPTS.md`（子代理逐步骤提示词）

## 导入方法（Phira）
1. 把 zip 传到手机（本仓库 Release 附件即可）。
2. 打开 Phira → 设置/资源包页面 → 导入资源包 → 选择 zip（zip 根目录直接是 `info.yml` 与贴图，不要解压后套多余文件夹）。
3. 在资源包列表选中 `mc-phira-texture-pack`（B/C 变体显示为 `mc-phira-texture-pack (B)` / `(C)`）。
4. 回到游戏即可看到方块音符。

## 内容说明
- 9 张贴图：`click` / `click_mh` / `drag` / `drag_mh` / `flick` / `flick_mh` / `hold` / `hold_mh` / `hit_fx`。
- 3 个音效：`click.ogg`（tap 与 hold 共用，原版 hit 受击 + break 破坏组合短音）、`drag.ogg`（对应方块破坏音）、`flick.ogg`（对应方块破坏音）。
- `_mh` 贴图只在 Phira 设置开启「多押提示」且该音符是多押时显示（会放大并带米白描边）。
- 命中特效 `hit_fx.png` 是 4×4=16 帧的 Minecraft 同款碎裂粒子动画：用原版方块贴图的 4×4 texel 碎片飞散、下坠、淡出；音符和长键贴图都是完整方块，不叠加裂纹。

## 限制（Phira 资源包格式决定，改不了）
- Phira 资源包只能替换音符贴图、打击特效和 click/drag/flick/ending 四个音效，**不能改 UI、背景、判定线、字体、重开倒计时/复活图腾动画**。
- 每类短键只有一张固定贴图，**不能每次随机方块**；`_mh` 只在多押提示时替换。长键可以沿长度循环平铺多种方块，看起来像随机堆叠，但同一贴图每次相同。
- **Hold 与 Click 共用 `click.ogg`，只播一次且不能循环**；无法做到长按=挖掘中、点按=破坏瞬间两段独立音频。本包用 hit+break 组合短音近似，长按的挖掘感主要由长按期间持续播放的碎裂粒子补足。
- **粒子行为**：短键命中播放一次 `hit_fx`（被挖掉那一刻的 Minecraft 同款碎片粒子）；长按期间 Phira 引擎每 0.15 秒在判定线播放一次 `hit_fx`（持续被挖掉的粒子），长键方块保持完整。
- **假键（fake note）与普通蓝键共用同一张贴图**；“裂成两半”等假键效果是谱面作者用谱面事件/假长条实现的，材质包无法只针对假键替换（要改需改谱面或 Phira 客户端）。
- 未包含 `ending.ogg`，沿用 Phira 自带结算音效。

## 素材来源与版权
- 使用 Minecraft Java Edition **26.4.1**（2026-12-17 发布）原版贴图与音效，来源：Mojang 官方 version manifest / client.jar / resources.download.minecraft.net；下载清单与 sha256 见 `source/manifest.json`（不提交进仓库）。
- **Minecraft 相关贴图与音效版权归 Mojang Studios 所有。本资源包为非官方爱好者作品，与 Mojang/Microsoft 无关；仅供学习交流使用，禁止商用；如有侵权请联系删除。** 详见 `NOTICE.md`。
- 本仓库的脚本与文档采用 MIT License（见 `LICENSE`），不覆盖 Mojang 素材。

## 重新构建
```bash
# 依赖：python3, Pillow, numpy, PyYAML, ffmpeg/ffprobe
python3 scripts/gen_notes.py
python3 scripts/gen_holds.py
python3 scripts/gen_hitfx.py
python3 scripts/gen_sfx.py
python3 scripts/build_pack.py
python3 scripts/validate_pack.py | tee dist/validation-report.md
```
- 重新下载原版素材（automatically，需要联网）：`python3 scripts/fetch_mc_assets.py`（如脚本缺失，可按 `docs/mc-asset-inventory.md` 的版本与文件路径从 Mojang 源提取）。

## 链接
- 仓库：https://github.com/gisgkbcsj/mc-phira-texture-pack
- Release：https://github.com/gisgkbcsj/mc-phira-texture-pack/releases/tag/v1.0.1
