# 素材管线（64×64）

本文件是「照做就不会返工」的操作手册。素材检索过程与来源表见 `素材方案/`。

---

## 1. 硬规范

| 项 | 值 | 为什么 |
|---|---|---|
| 单元格 | 64×64 px | 一格 = 一个世界单位 |
| Padding / Offset | 0 / 0 | 留缝缩放时会露黑边 |
| 图集页 | 16×16 格 = 1024×1024 px | 超宽图集在移动端会爆内存 |
| 逻辑分辨率 | 16px 画 → 最近邻 ×4 | 手绘量 ÷16，像素块统一 4px |
| 缩放算法 | **NEAREST** | 双线性会让边缘发灰 |
| Pixels Per Unit | 64 | 与格子对齐 |
| Filter Mode | Point (no filter) | 像素风必须 |
| Compression | None | 压缩会让描边糊 |
| Mip Maps | Off | 2D 不需要 |
| 颜色空间 | sRGB | — |

---

## 2. 命名规范

```
tile_<类别>_<变体>.png      地块    tile_grass_00 .. tile_grass_04
obj_<物件>_<变体>.png       物件    obj_tree_pine_a.png  obj_wall_h.png
unit_<单位>_<状态>.png      单位    unit_arrow_tower_lv1.png  unit_samurai_heavy_idle_0.png
mm_<类别>.png               小地图  mm_grass.png  mm_city.png
ui_<控件>_<状态>.png        界面    ui_btn_primary_hover.png
```

- 全小写，下划线分隔，两位数字补零（`00` 而不是 `0`），保证按文件名排序即按语义排序。
- **两套皮肤文件名必须完全一致**（`Art/` 与 `Art_Cartoon/`），换皮 = 整目录覆盖，不是逐个替换。

---

## 3. 两套皮肤（A / C）

| | 路线 A | 路线 C |
|---|---|---|
| 位置 | `Assets/Art/Tiles/` | `Assets/Art_Cartoon/Tiles/` |
| 来源 | CodeSpree 开源包（CC BY-SA 4.0） | 自绘 |
| 数量 | 55 张（26 地形 + 23 物件 + 6 小地图） | 22 张（14 地形 + 8 单位） |
| 风格 | 写实鲜艳，草地偏荧光绿 | 统一描边 + 14 色调色板 |
| 强项 | 地块齐全，今天就能拼关 | 有塔/敌人/城门，中式贴合 |
| 弱项 | 没有塔和敌人；`wall` 渲染像铁轨 | 每张 20–40 分钟，整套约 30–40 小时 |

**推荐用法**：A 打底跑通玩法，C 逐步替换美术。因为文件名一致，替换是纯拷贝。

---

## 4. 调色统一（解决「荧光绿」）

对 `Assets/Art/Tiles/terrain/` 下所有 PNG 执行（实测参数）：

```python
from PIL import Image
import numpy as np, pathlib
for p in pathlib.Path('Assets/Art/Tiles/terrain').glob('*.png'):
    im = Image.open(p).convert('RGBA')
    a = np.array(im).astype(np.float32)
    rgb = a[..., :3]
    lum = rgb @ np.array([0.299, 0.587, 0.114])       # 亮度
    rgb = lum[..., None] * 0.32 + rgb * 0.68          # 饱和度 0.68
    rgb = rgb * 0.95 + np.array([-3, 0, 4])           # 亮度 0.95 + 冷调 (-3,0,+4)
    a[..., :3] = np.clip(rgb, 0, 255)
    Image.fromarray(a.astype(np.uint8), 'RGBA').save(p)
```

不想改图的话，用 Unity 后期：

| 管线 | 设置 |
|---|---|
| URP | Global Volume → Color Adjustments（Saturation −25、Post Exposure −0.04）+ White Balance（Temperature −5） |
| 内置 | 所有地形 Sprite 挂同一材质，`_Color` 乘一个偏冷灰（`SpriteRenderer.color` 粒度不够） |

---

## 5. Unity 导入设置（照抄）

```
Texture Type      : Sprite (2D and UI)
Sprite Mode       : Single            # 已是 1:1 的 64px 图，不用切片
Pixels Per Unit   : 64
Pivot             : Center（地块）/ Bottom Center（物件、单位）
Filter Mode       : Point (no filter)
Compression       : None
Generate Mip Maps : Off
Max Size          : 512
```

批量设置：Project 窗口选中整个 `terrain` 文件夹 → Inspector 改一次 → 全部生效。

---

## 6. 多格物件占位

部分物件不是 1×1（例如村民房子 256×192 = 4×3 格）。摆放时必须按 `w/64 × h/64` 计算占位，否则会压住路径。每条记录都在 `Assets/Art/Tiles/_mapping.csv` 里。

CSV 字段：

```
项目文件名, 源文件名, 宽, 高, 占格, 用途, 来源, 许可
```

---

## 7. 路径与水的自动拼接

不要手摆过渡块。规则：

- 路径与水用 **47 图（blob）** 或 **16 图（4-bit 邻居）** 自动选块
- 判定只看 4 邻接（上右下左），不看斜角；斜角用单独一层「内角」补
- 生成器输入：地块布尔矩阵；输出：每格应贴的图序号 + 旋转/翻转

当前版本用手工拼的 5 变体（`tile_path_00..04`）够用；等关卡变大再上 autotile，**先别过度工程**。

---

## 8. 素材来源与再生成

| 包 | 地址 | 字节数 | SHA256 |
|---|---|---|---|
| seamless-64px-rpg-tiles-1.1.0.zip | `https://opengameart.org/sites/default/files/seamless-64px-rpg-tiles-1.1.0_0.zip` | 630,782 | `6BC3A0F69789FA8414AB53CFEE43F73FC74A924E0EF6C05B156A8436EA3B5593` |
| top-down-rpg-assets-1.1.0.zip | `https://opengameart.org/sites/default/files/top-down-rpg-assets-1.1.0.zip` | 7,395,378 | `B1379D4A8FF550D592C83AC304859A9E87CADED72CCD9C0F3C1B3CBCC9B7D6C2` |

原始压缩包**不入库**（`素材方案/_source/` 在 `.gitignore` 里），需要时按上表下载并校验 SHA256。

生成脚本：

```bash
python 素材方案/tools/build_assets.py     # 瓦片样例、网格验收图、迷雾效果、来源表
python 素材方案/tools/build_cartoon.py    # 卡通风 22 张
python 素材方案/tools/stage_A.py          # 把 A 路线解压结果按项目命名归位
```

---

## 9. 验收清单（提交素材 PR 前）

- [ ] 64×64，PNG-32，透明背景
- [ ] 文件名符合 §2，且两套皮肤同名
- [ ] 已加入 `_mapping.csv` 与 `CREDITS.md`
- [ ] 许可允许再分发，且已写进 PR 描述
- [ ] 在 1024×1024 图集里对齐、无 1px 缝隙
- [ ] 与 `palette_cartoon.json` 的描边与主色一致
