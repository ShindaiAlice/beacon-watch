# 路线 A + 路线 C 双方案落地（实测版）

> 本轮已完成：**A 路线现成包已真实下载、解压、按项目命名归位 55 张；C 路线卡通风已自绘 22 张**，两套**文件名完全一致**，可在 Unity 里一键换肤。
> 配套图：`路线A_示例关卡.png`、`路线A_图集预览.png`、`路线A_调色对比.png`、`tiles_64_cartoon_atlas.png`、`tiles_64_cartoon_units.png`

---

## 1. 先看结论：A 与 C 的真实差距（这次是实测，不是估算）

| 维度 | 路线 A（现成包） | 路线 C（卡通风自绘） |
|---|---|---|
| 已产出 | **55 张**（26 地形 + 23 物件 + 6 小地图） | **22 张**（14 地形变体 + 8 单位样张） |
| 覆盖 9 类地块 | ✅ 全齐（草地/路径/水/裸地/树林/山地/城内；城门 1 项缺） | ✅ 全齐（含中式城门、营帐、旗标） |
| 覆盖塔/敌人/民兵 | ❌ 一张没有（包内无塔防件） | ✅ 箭塔 Lv1/Lv3、火器塔、投石塔、倭寇/重甲/先锋/民兵 |
| 风格一致性 | ⚠️ 差：草地是荧光绿像素，房子是写实大图（见示例关卡） | ✅ 好：全图统一描边 + 同一套 14 色调色板 |
| 中式题材贴合 | ❌ 无（西式中世纪/自然） | ✅ 城门是永昌堡东门式（石砖+朱门+卷棚檐） |
| 出图速度 | 已可用（今天就能拼关卡） | 每张 20-40 分钟；全套 60 张约 30-40 小时 |
| 授权风险 | CC BY-SA 4.0（有传染性，需 CREDITS） | 自有（无风险） |
| 适合谁 | 想 3 天内出可玩关卡 | 要冲美术评分 / 追求统一风格 |

**"都做"的正确用法**：不是二选一，而是**A 打底先跑通玩法，C 逐步替换美术**。因为两套文件名一致，替换是纯拷贝操作。

---

## 2. 路线 A：已完成的落地

### 2.1 真实下载记录（可复现）

```powershell
# 已执行并通过校验
Invoke-WebRequest -Uri 'https://opengameart.org/sites/default/files/seamless-64px-rpg-tiles-1.1.0_0.zip' -OutFile 'seamless-64px-rpg-tiles-1.1.0.zip'
#   630,782 字节   SHA256=6BC3A0F69789FA8414AB53CFEE43F73FC74A924E0EF6C05B156A8436EA3B5593

Invoke-WebRequest -Uri 'https://opengameart.org/sites/default/files/top-down-rpg-assets-1.1.0.zip' -OutFile 'top-down-rpg-assets-1.1.0.zip'
#   7,395,378 字节 SHA256=B1379D4A8FF550D592C83AC304859A9E87CADED72CCD9C0F3C1B3CBCC9B7D6C2
```

解压结果与页面描述完全一致：**114 张全 64×64 地形**、**402 张物件**（252 张 64×64，其余 128×192 / 256×320 等多格大件）。

### 2.2 已归位的文件（55 张，按项目命名）

```
Assets/Art/Tiles/
├── terrain/   26 张   tile_grass_00~04 / tile_path_00~04 / tile_water_00~03
│                      tile_bare_00~04 / tile_forest_00~02 / tile_mountain_00~02
│                      tile_wall_h（城内石砖）
├── object/    23 张   obj_tree_*（6）/ obj_wall_h,v / obj_spawn_*（4）
│                      obj_house_villager*（2）/ obj_workshop / obj_windmill / obj_shop
│                      obj_building_constructing / obj_building_foundation
│                      obj_boulder_a,b / obj_stone / obj_sign
├── minimap/    6 张   mm_grass / mm_forest / mm_mountain / mm_ocean / mm_sand / mm_city
└── _mapping.csv       完整映射（项目名 ← 源文件名 + 尺寸 + 用途）
```

**几个意外收获（包里本来就有，正好对上系统.pdf 的需求）**：

| 包里文件 | 对应需求 |
|---|---|
| `map tile grass/forest/mountain/ocean/sand/city` | **6 张现成的地块整图** —— 直接可当小地图或关卡缩略图 |
| `constructing building 1` / `constructing building foundation` | **"建造中状态"**（系统.pdf §塔防建造），地基 → 建成有现成过渡 |
| `tent` / `tent 2` / `campfire` | **敌人出生点**（倭寇营寨） |
| `smoke signal` | **烽烟** —— 标题 BGM"烽烟起"的视觉锚点 |
| `house` / `house2` / `workshop` | **中立建筑"村民的房子"**（+10% 攻击力光环） |
| `wall horisontal` / `wall vertical` | 城墙（但见下方缺口说明） |

### 2.3 示例关卡验了什么

`路线A_示例关卡.png`（16×10 格 = 1024×640）实际拼了一张关，验证：

- ✅ 64 网格严丝合缝（网格线对齐，无半像素）
- ✅ 草地/路径/水/树林/山地/裸地/城内 7 类地块可混铺
- ✅ 物件叠加层级正确（树压在草地上、房子占 4×3 格）
- ⚠️ **发现 3 个真问题**（这就是验收的价值）：

| 问题 | 现象 | 处理 |
|---|---|---|
| **风格断层** | 草地是荧光绿像素（#C4E01E 感），房子是写实 256×192 大图，像两张皮 | 调色统一（见 2.4），或把房子换成 C 路线的卡通房子 |
| **`wall` 素材不能用** | `wall horisontal/vertical` 渲染出来像**铁轨/管道**，完全不像城墙 | 城墙与城门必须自绘（C 路线已给出样板） |
| **多格物件占位** | 房子 256×192 = 占 4×3 格，按 1 格贴会盖住路径 | 已在 `_mapping.csv` 记录尺寸，摆放时按 `w/64 × h/64` 计算占位 |

### 2.4 调色统一（解决"荧光绿"）

`路线A_调色对比.png` 实测效果：饱和度 **0.68**、亮度 **0.95**、冷调 **(-3, 0, +4)**。

两种落地方式，二选一：

**方式一（推荐，改图）**——导入前批量处理：
```python
# 对 Assets/Art/Tiles/terrain 下所有 png 执行
from PIL import Image
import numpy as np, pathlib
for p in pathlib.Path('Assets/Art/Tiles/terrain').glob('*.png'):
    im = Image.open(p).convert('RGBA')
    a = np.array(im).astype(np.float32)
    rgb = a[..., :3]
    lum = rgb @ np.array([0.299, 0.587, 0.114])
    rgb = lum[..., None] * 0.32 + rgb * 0.68          # 饱和度 0.68
    rgb = rgb * 0.95 + np.array([-3, 0, 4])           # 亮度 + 冷调
    a[..., :3] = np.clip(rgb, 0, 255)
    Image.fromarray(a.astype(np.uint8), 'RGBA').save(p)
```

**方式二（不动图）**——Unity 后期：
- URP：Global Volume → `Color Adjustments`（Saturation -25、Post Exposure -0.04）+ `White Balance`（Temperature -5）
- 内置管线：给所有地形 Sprite 挂同一个材质，用 `Color` 属性乘一个偏冷的灰（`SpriteRenderer.color` 只影响整体，不够精细）

### 2.5 Unity 导入（照抄）

```
Texture Type      : Sprite (2D and UI)
Sprite Mode       : Single（单张图，不用图集切片，因为已经是 1:1 的 64px 图）
Pixels Per Unit   : 64
Pivot             : Center（地块）/ Bottom Center（物件、单位）
Filter Mode       : Point (no filter)   ← 像素风必须
Compression       : None
Generate Mip Maps : Off
Max Size          : 512（单张 64 够用）
```

批量设置：Project 窗口选中整个 `terrain` 文件夹 → Inspector 里改一次，全部生效。

### 2.6 路径自动拼接（RuleTile，不写代码）

1. Package Manager 装 **2D Tilemap Extras**（Unity 官方，含 RuleTile）
2. `Create > 2D > Tiles > Rule Tile`，新建 `Rule_Path.asset`
3. 把 `tile_path_00/01` 拖进 Tiles 列表，**Output = Single**
4. 规则设置（每个方向三态：This / Not This / Don't Care）：
   - 上下左右都连 → 直路/十字
   - 只有左右 → 横路
   - 只有上 → 上端
   - 以此类推，共 16 条规则
5. Tilemap 上用画笔刷，自动拼接

> 包里的 path/path2 是**独立无缝瓦片**，不是 16 图拼接集。所以要么按上面 16 条规则手工指定（够用），要么做 **47-tile blob**（更漂亮，工作量大 3 倍）。**建议先用 16 图**。

### 2.7 A 路线的真实缺口（必须在排期里留时间）

| 缺什么 | 为什么必须自绘 | 建议 |
|---|---|---|
| **城门（永昌堡东门环海楼 + 瓮城）** | 包内 `wall` 是铁轨状，完全不可用 | C 路线已给出样板 `tile_gate_00.png`，可直接用或照着重绘 |
| **城墙** | 同上 | 用 `stone tile` 地块 + 自绘墙顶，或直接拿 C 的砖墙 |
| **塔防三类 × 3 级 × 2 状态** | 包内无塔防件 | 6×3=18 张，建议照 C 路线样板重绘 |
| **倭寇 4 类** | 包内无角色 | 见 C 路线 `unit_samurai_*`（可直接用/改） |
| **旗标（可分离隐藏）** | 需求特有 | C 路线 `tile_landmark_00.png` 的旗面可拆成独立图层 |

**结论**：A 路线能解决 **地形 + 装饰物 + 中立建筑 + 建造中状态**（约 60% 工作量），剩下的 **塔/敌人/城门** 无论走哪条路线都得自己画。

---

## 3. 路线 C：卡通风自绘（已出 22 张）

### 3.1 绘制法则（这三条决定"像不像卡通风"）

| 法则 | 具体做法 | 为什么 |
|---|---|---|
| **超采样** | 256×256 画布绘制 → LANCZOS 缩到 64×64 | 直接画 64×64 边缘全是锯齿；4× 超采样后边缘柔和，才是"卡通"而不是"像素" |
| **合并轮廓** | 先画所有形状的**放大版轮廓**（墨色），再填色覆盖内侧 → 得到一条连续外描边 | 逐个形状描边会出现"气泡串"（第一版树冠就是这个毛病，已修） |
| **两段明暗** | 每个物体只有"亮面 + 暗面"，不用三阶以上渐变 | 卡通风靠色块对比，不靠写实光影 |

描边宽度：`3px`（64 尺度）。描边色统一 `#2A2230`（不是纯黑，纯黑会显脏）。

### 3.2 调色板（14 色，`Assets/Art_Cartoon/palette_cartoon.json`）

| 用途 | 色值 | 说明 |
|---|---|---|
| 描边 | `#2A2230` | 全图统一，不用纯黑 |
| 草地 | `#7CB054` / `#609444` / `#A0CA6A` | 中/暗/亮 |
| 路径 | `#D6B88A` / `#BA986C` / `#ECD6B2` | 暖沙 |
| 水 | `#56ACD6` / `#347EB2` / `#96D6EC` | 中/暗/亮 |
| 裸地 | `#C6A876` / `#A6865C` / `#E0C89E` | 土 |
| 岩石 | `#A6A4AA` / `#787682` / `#CECED4` | 灰 |
| 树叶 | `#2E6A3E` / `#4A9452` / `#70B664` | 暗/中/亮 |
| 木 | `#966842` / `#704A2E` | 塔身、旗杆 |
| 屋顶 | `#B0443E` / `#842C2C` / `#D66858` | 朱红（中式） |
| 金 | `#E8BE60` | 门钉、茅草顶、奖章 |
| 雪 | `#EEF0F4` | 山顶、水波 |
| 红布 | `#C43E36` | 营帐、旗帜 |
| 蓝布 | `#3A5C96` | 先锋羽饰、头巾 |

**配色原则**：暖色（草/土/木）占 70%，冷色（水/石/蓝布）占 25%，朱红只做点缀（≤5%）。这是"中式战场"的视觉比例，红用多了会变成喜庆风。

### 3.3 已产出清单（22 张）

**地形（14 张）**：草地×3（变体防平铺感）、路径×2、水×2（可做 2 帧动画）、裸地×2、树林、山地、**城门**、**营帐出生点**、**旗标地标**

**单位（8 张）**：箭塔 Lv1、箭塔 Lv3（带金边升级标识）、火器塔（石砌+雉堞+炮口）、投石塔（木架+石弹）、倭寇（红身+斗笠+刀）、重甲（灰甲+肩甲+金腰带）、先锋（蓝衣+金羽）、民兵（**脚下绿色标记**，符合系统.pdf 要求）

### 3.4 美术接手时的规范（照这个画，风格不会跑）

```
1. 新建 256×256 透明画布（Photoshop 里 400% 显示）
2. 用 palette_cartoon.json 里的色，不要吸色管乱取
3. 先画剪影 → 再画"放大版轮廓层"（描边色） → 再填亮面 → 最后压暗面
4. 描边宽度恒定 3px（最终尺寸），任何物体都不例外
5. 导出 64×64 PNG，命名与路线 A 完全一致（tile_grass_00.png / obj_*.png / unit_*.png）
6. 缩小检查：在 100% 缩放下还能一眼认出是什么，才算过
```

**工作量**：单张 20-40 分钟（地形）／40-90 分钟（单位带朝向）。全套 60 张 ≈ 30-40 小时，1 人 2 周（含返工）。

### 3.5 切换机制（A ↔ C 一键换）

因为两套文件名一致，三种做法：

**做法一：改文件夹名（最省事）**
```powershell
Rename-Item Assets\Art\Tiles        Assets\Art\Tiles_A
Rename-Item Assets\Art_Cartoon\Tiles Assets\Art\Tiles
```
前提：两套都被 Sprite 导入过、`.meta` 里的 GUID 各自独立 —— 换完 Unity 里 Tilemap 引用会丢，需重刷。**只适合临时对比**。

**做法二：图集切换（推荐）**
- 分别打 `SpriteAtlas`：`atlas_A.spriteatlas`、`atlas_C.spriteatlas`
- 代码里 `AtlasManager.Set(AtlasStyle.Cartoon)` 切换 `SpriteAtlasManager.atlasRequested` 的加载源
- 适合**运行时换皮**（甚至做成设置项）

**做法三：资源目录 + Addressables（长期方案）**
- `Addressables` 两组：`art-default`（A）、`art-cartoon`（C）
- key 用逻辑名（`tile.grass.00`），不绑文件名
- 这是正式项目该走的路，前期成本高

**建议**：先走**做法二的简化版** —— 直接换 Sprite 引用（Inspector 里批量拖），把 C 的一套做成 Prefab 变体，验收时两版截图对比。

---

## 4. 建议的执行顺序（"都做"不等于同时做）

| 阶段 | 做什么 | 产出 | 用时 |
|---|---|---|---|
| **第 1 周** | 用 A 路线拼 1 张能跑的关卡（地形 + 营寨 + 房子 + 建造中），塔和敌人先用 **C 的样张占位** | 可玩原型 | 2-3 天 |
| **第 2 周** | 按 C 规范重绘塔（3 类×3 级）与敌人（4 类），替换占位 | 风格统一的战斗层 | 5 天 |
| **第 3 周** | 城门/城墙/旗标/UI 图标，同时把地形换成 C（如果决定全卡通） | 全套 C | 5 天 |
| **随时** | 音乐按 `采集执行单.xlsx` 逐项下（每项 15 分钟） | 17 项音效/BGM | 4 小时 |

**关键决策点**：第 2 周末看 C 的实际效果 —— 如果 C 的地形比 A 好看且时间够，就整体切 C；如果不够，就"**A 地形 + C 单位**"混合（这是最省力的高分配置，因为玩家注意力 80% 在单位和战斗上）。

---

## 5. 音乐部分（本轮已升级为执行单）

`烽火守望_音乐音效_采集执行单.xlsx` 相比上一轮的"来源池"，多了 4 样东西：

1. **每项 1 主选 + 2 备选**（不是给 3 个让你挑，而是按优先级排好了）
2. **目标参数**：BPM、调式、时长、循环要求（写死，避免又"太欢乐了"）
3. **可测的验收标准**：如"无削波（峰值 ≤ -1dBFS）""三连间隔固定 120ms""首 8s 必须平缓"
4. **采集状态列**（下拉：未开始/已下载/已试听/已入库），可直接当看板用

另外新增 sheet：`混音与引擎配置`、`音频规格与命名`、`已核实素材索引`（19 条，每条标注了核实方式）。

**本轮新核实的可用素材**（都能直接下）：
- 《Forbidden Echoes》中国·东方·史诗 → 标题BGM 主选
- 《Taiko Drum》SoundReality（19,748 下载）→ 战斗/失败鼓层
- 《Brown Bess Musket Sound》→ 火器塔（明代火铳感，不是现代枪声）
- 《Solid Wood Knock》(CC0) → 按钮音
- Otomusu《Mist Over the Garden Wall》（二胡/琵琶/笛/古筝，免费商用）→ 标题备选
- OpenGameArt《Oriental Music C64 Style》(CC-BY 3.0/CC0) → 标题备选

---

## 6. 现在的文件在哪

| 路径 | 内容 |
|---|---|
| `Assets/Art/Tiles/` | **A 路线 55 张已归位** + `_mapping.csv` |
| `Assets/Art_Cartoon/Tiles/` | **C 路线 22 张** + `palette_cartoon.json` |
| `CREDITS.md` | 署名文件（A 路线 CC BY-SA 已写好，音乐待补） |
| `素材方案/路线A_示例关卡.png` | 16×10 验收图（含"门待自绘"标注） |
| `素材方案/路线A_图集预览.png` | 6 类地形 × 4 变体总览 |
| `素材方案/路线A_调色对比.png` | 荧光绿 → 调色后对比 |
| `素材方案/tiles_64_cartoon_atlas.png` | C 路线 14 张地形 |
| `素材方案/tiles_64_cartoon_units.png` | C 路线 8 个单位 |
| `素材方案/烽火守望_音乐音效_采集执行单.xlsx` | 采集看板（4 sheet） |
| `素材方案/_source/` | 原始包 + 解压（114+402 张，未导入 Unity） |
| `素材方案/tools/*.py` | 5 个生成脚本，改数据可重跑 |
