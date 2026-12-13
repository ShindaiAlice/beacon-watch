# CREDITS / 素材署名

本项目美术素材部分采用 **代码（MIT）与美术素材（各自许可）分离** 的授权结构。
完整许可条款见 [`LICENSE-ASSETS.md`](LICENSE-ASSETS.md)；逐项溯源见 [`Assets/Art/Tiles/_mapping.csv`](Assets/Art/Tiles/_mapping.csv)
与自动生成的 [`docs/assets-index.md`](docs/assets-index.md)。

## 美术

### 第三方：地形与物件（主粮，64×64 原生）

- **Seamless 64px RPG Tiles** — by CodeSpree, **CC BY-SA 4.0**
  https://opengameart.org/content/seamless-64px-rpg-tiles
  使用范围：草地 / 路径 / 水 / 裸地 / 树林 / 山地 / 城墙地块 / 小地图图标

- **Top-down RPG Assets** — by CodeSpree, **CC BY-SA 4.0**
  https://opengameart.org/content/425-free-top-down-tiled-rpg-assets
  使用范围：树木 / 营帐 / 营火 / 烽烟 / 村民房屋 / 建造中建筑 / 石块 / 路牌 / 城墙

合计 55 张，位于 `Assets/Art/Tiles/`（26 地形 + 23 物件 + 6 小地图），逐项对应关系在 `_mapping.csv`。

### 自绘：卡通风皮肤

`Assets/Art_Cartoon/Tiles/` 下 22 张（14 地形 + 8 单位）为**本项目自绘**：

- 地形：草地 / 路径 / 水 / 裸地 / 树林 / 山地 / 中式城门 / 营寨出生点 / 地标
- 单位：箭塔 Lv1、箭塔 Lv3、火器塔、投石塔、倭寇、重甲、先锋、民兵
- 调色板：`Assets/Art_Cartoon/palette_cartoon.json`（14 色 + 统一描边）

许可：**CC BY-SA 4.0**，与第三方素材**同名同尺寸**，可整目录覆盖换皮。

### 需替换为自绘的部分（当前为占位）

- `obj_wall_h.png` 暂代城门 —— 目标：自绘永昌堡东门环海楼带瓮城
- 旗帜 / 地标 —— 自绘（旗面需可分离隐藏）
- 塔的 Lv2 与开火帧 —— 尚未产出
- 投射物（箭矢 / 弹丸 / 石弹）—— 尚未产出

### UI（计划）

- **Kenney UI Pack / UI Pack - Pixel Adventure / Fantasy UI Borders** — **CC0**
  https://kenney.nl/assets/ui-pack

## 音乐 / 音效

见 `素材方案/烽火守望_音乐音效_素材来源.xlsx`，采集后逐条补齐作者与协议。**未补齐的一律不入库。**

## 许可说明

- CC BY-SA 4.0 具有传染性：上述地形与物件**以原样使用为主（仅允许调色/裁切）**，不视为改编；
  如需大幅重绘，产出部分同样以 CC BY-SA 4.0 释出。
- 代码仓库使用 MIT，与美术素材许可互不影响。
- 想完全避开 CC 义务：替换掉 `Assets/Art/Tiles/` 整个目录即可，代码与数据结构不受影响。

## 维护约定

```bash
python tools/check_credits.py --write   # 校验登记一致性并刷新 docs/assets-index.md
```

新增素材必须同时更新 `_mapping.csv` 与本文件，否则 CI 会红。
