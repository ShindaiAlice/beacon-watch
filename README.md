# 烽火守望 · Beacon Watch

> 数据驱动的 2D 守城塔防框架，附一套明代永昌堡抗倭题材的 64px 素材基线与完整设计规格。

[![tests](https://img.shields.io/badge/tests-14%2F14%20passing-brightgreen.svg)](src/tests/Tests.cs)
[![content check](https://img.shields.io/badge/content%20check-568%20passing-brightgreen.svg)](tools/check_content.py)
[![License: MIT](https://img.shields.io/badge/code-MIT-blue.svg)](LICENSE)
[![Assets: CC BY-SA 4.0](https://img.shields.io/badge/assets-CC%20BY--SA%204.0-orange.svg)](LICENSE-ASSETS.md)
[![Unity](https://img.shields.io/badge/Unity-2022.3%20LTS-black.svg)](docs/assets-pipeline.md)

---

## 这是什么

一句话：**把塔防游戏的「内容」从「代码」里拆出来** —— 塔、敌人、波次、地图全部是数据，加一种新塔不用改一行 C#。

三块可独立取用的东西：

| 你能拿走什么 | 在哪 | 对谁有用 |
|---|---|---|
| **设计规格**：格子地图 / 战争迷雾 / 预建造 / 回收保留等级 / 波次经济 | [`docs/design/`](docs/design/) | 想做一个不一样的塔防的人 |
| **素材基线**：77 张原生 64×64 瓦片 + 命名规范 + 两套可互换皮肤 | [`Assets/`](Assets/) | 缺美术、想直接开工的人 |
| **数据契约**：塔 / 敌人 / 波次 / 地图的 JSON 结构 + 校验脚本 | [`data/`](data/) · [`tools/`](tools/) | 想把内容交给策划配表的人 |

---

## 当前状态（诚实版）

| 模块 | 状态 | 说明 |
|---|---|---|
| 设计规格 | ✅ 完成 | 从草案整理成可实现条款，见 `docs/design/` |
| 美术素材 | ✅ 完成 | 55 张第三方 64px（CC BY-SA）+ 22 张自绘卡通，文件名完全一致，可一键换皮 |
| 素材管线脚本 | ✅ 可用 | 生成瓦片、图集、调色、素材来源表；`python 素材方案/tools/build_assets.py` |
| 数据契约 + 校验 | ✅ 完成 | `data/*.json` + `tools/check_content.py`，CI 每次提交都跑 |
| **逻辑内核（可跑）** | ✅ 完成 | `src/BeaconWatch.Core/`：建造/升级/回收、索敌、护甲、迷雾、波次、经济，固定步长确定性推进 |
| **测试** | ✅ 14/14 | `dotnet run --project src/tests`，零外部依赖，~0.3 秒跑完 |
| Unity 表现层 | 🚧 进行中 | 地块渲染、塔放置预览、HUD；见 [`docs/roadmap.md`](docs/roadmap.md) |
| 可玩 demo（WebGL） | ⬜ 未发布 | 目标 v0.2 上 itch.io |

> **不夸大**：本仓库目前**没有可 Play 的 Unity 工程**（缺 `ProjectSettings/` 与场景），但**有一个能真正跑完一整局的逻辑内核**——不需要 Unity，`dotnet run` 就能看到 43 只敌人被击杀、5 波清空。

```text
$ dotnet run --project src/tests -- --demo
=== 烽火守望 · headless 演示 ===
地图 demo_16x10（16×10） 起始金 200 生命 20
结束：Won  用时 204.8s  金 156  生命 20/20
击杀 43 · 漏怪 0 · 塔 10 · 波次清空 5/5
```

---

## 为什么做这个

打开任何一个「Unity 塔防教程」，你会看到这样的代码：

```csharp
public class ArrowTower : MonoBehaviour {
    public float range = 3f;
    public float damage = 10f;
    public float fireRate = 1.2f;   // 想加火器塔？复制一份，改这三个数
}
```

加第 4 种塔 = 第 4 个几乎相同的类；调平衡 = 改代码 + 重新编译；做本地化/多语言数值 = 灾难。

本项目把这些搬到数据层：

```json
{ "id": "tower_arrow", "levels": [ { "damage": 10, "range": 3.0, "interval": 0.83 } ] }
```

于是可以做到：

- 策划改表就能出新塔、新波次，不碰代码
- 同一份数据在编辑器里可视化编辑、在 CI 里被校验、在运行时被加载
- 换一整套美术（`Art` ↔ `Art_Cartoon`）不影响任何逻辑

---

## 仓库结构

```
.
├── Assets/
│   ├── Art/Tiles/            # 路线 A：第三方 64px（CC BY-SA 4.0），55 张
│   │   ├── terrain/ object/ minimap/
│   │   └── _mapping.csv      # 文件名 ← 源文件 + 尺寸 + 用途
│   └── Art_Cartoon/Tiles/    # 路线 C：自绘卡通 64px（CC BY-SA 4.0），22 张
├── data/                     # 数据契约（框架的「内容层」）
│   ├── towers.json           # 塔：3 类 × 3 级
│   ├── enemies.json          # 敌人：4 类（含隐蔽）
│   ├── maps/                 # 关卡：字符矩阵 + 折线路径 + 城门
│   └── waves/                # 波次：绝对时间轴 + 编队 + 奖励
├── src/
│   ├── BeaconWatch.Core/     # 逻辑内核（纯 C#，无 UnityEngine 依赖）
│   │   ├── Model.cs          # 数据模型与地图规则
│   │   ├── ContentLoader.cs  # JSON → 内容层
│   │   ├── Combat.cs         # 伤害规则（护甲、范围衰减）
│   │   └── Simulation.cs     # 固定步长推进、迷雾、索敌、经济、事件流
│   └── tests/                # 14 个用例 + --demo 战报，零外部依赖
├── docs/
│   ├── design/               # 设计规格（概念草案 / 系统设计）
│   ├── architecture.md       # 数据驱动架构与分层
│   ├── assets-pipeline.md    # 64px 规范、调色、Unity 导入设置
│   ├── assets-index.md       # 素材索引（自动生成）
│   └── roadmap.md            # 90 天路线图
├── tools/
│   ├── check_content.py      # 校验 data/ 与素材命名（CI 用）
│   ├── check_credits.py      # 校验素材登记与署名表；--write 刷新素材索引
│   └── README.md
├── 素材方案/                  # 素材检索过程、来源表、验收图（含 xlsx）
├── CREDITS.md                # 素材署名
├── LICENSE                   # 代码：MIT
└── LICENSE-ASSETS.md         # 素材：CC BY-SA 4.0（含传染性说明）
```

---

## 快速开始

### 路径 1：我只想看设计（5 分钟）

读 [`docs/design/系统设计.md`](docs/design/系统设计.md) 的「核心系统」一节，再看 [`data/towers.json`](data/towers.json) 怎么把它变成数据。

### 路径 2：我只想用美术（1 分钟）

```bash
git clone https://github.com/ShindaiAlice/beacon-watch.git
# 把 Assets/Art/Tiles/ 整个目录拷进你的 Unity 工程
# 选中 terrain 文件夹 → Inspector 一次性设置：
#   Texture Type = Sprite (2D and UI) | Pixels Per Unit = 64
#   Filter Mode = Point (no filter)  | Compression = None | Mip Maps = Off
```

文件名规范与完整导入参数见 [`docs/assets-pipeline.md`](docs/assets-pipeline.md)。**用了素材就必须署名**，见 [`LICENSE-ASSETS.md`](LICENSE-ASSETS.md)。

### 路径 3：我要跑脚本（有 Python 或 .NET 就行）

```bash
# 校验内容数据（零依赖）
python tools/check_content.py --verbose

# 跑测试（14 个用例，约 0.3 秒）
dotnet run --project src/tests

# 跑完整一局，打印战报
dotnet run --project src/tests -- --demo

# 重新生成瓦片样例与素材来源表
pip install numpy pillow openpyxl
python 素材方案/tools/build_assets.py
```

---

## 数据契约

内容层是纯 JSON，字段名即语义。塔的完整定义：

```json
{
  "id": "tower_arrow",
  "name": { "zh": "箭塔", "en": "Arrow Tower" },
  "category": "ranged",
  "build": { "cost": 60, "buildTime": 1.5, "footprint": [1, 1] },
  "attack": { "type": "single" },
  "targets": ["ground"],
  "levels": [
    { "level": 1, "damage": 10, "range": 3.0, "interval": 0.833, "sight": 2, "upgradeCost": 45, "upgradeTime": 0.8 },
    { "level": 2, "damage": 17, "range": 3.5, "interval": 0.714, "sight": 2, "upgradeCost": 90, "upgradeTime": 1.0 },
    { "level": 3, "damage": 26, "range": 4.0, "interval": 0.588, "sight": 3, "upgradeCost": null, "upgradeTime": null }
  ]
}
```

> 数值以 [`data/towers.json`](data/towers.json) 为准，上面是摘录。

波次是时间轴 + 编队：

```json
{
  "id": "wave_demo_03",
  "at": 90,
  "groups": [
    { "enemy": "samurai_normal", "count": 8, "interval": 1.2, "path": "main" },
    { "enemy": "samurai_armor", "count": 2, "interval": 3.0, "path": "main", "delay": 6 }
  ],
  "reward": { "gold": 45 }
}
```

`python tools/check_content.py` 会检查：ID 唯一、外键存在（塔/敌人/路径都被引用且存在）、数值为正、地图尺寸与地块矩阵一致、素材文件真实存在。

---

## 64px 素材规范（摘要）

| 项 | 值 | 理由 |
|---|---|---|
| 单元格 | 64×64，Padding 0 / Offset 0 | 留缝缩放时露黑边 |
| 逻辑分辨率 | 16px 画 → 最近邻 ×4 | 手绘量 ÷16，像素块统一 4px |
| Pixels Per Unit | 64 | 一格 = 1 世界单位 |
| Filter Mode | Point (no filter) | 双线性会让边缘发灰 |
| 命名 | `tile_<类别>_<变体>.png` / `obj_*` / `unit_*` / `mm_*` | 程序可解析、人可检索 |
| 图层风格 | 同一图层内不混风格 | 地形统一 A，单位统一 C |

细节（autotile、调色参数、图集页尺寸）见 [`docs/assets-pipeline.md`](docs/assets-pipeline.md)。

---

## 路线图

| 版本 | 内容 | 状态 |
|---|---|---|
| v0.1 | 规格 + 素材 + 数据契约 + CI | ✅ 当前 |
| v0.2 | Unity 运行时：地块渲染、路径行走、塔放置/升级/回收 | 🚧 |
| v0.3 | 战争迷雾 + 侦察 + 预建造延迟 | ⬜ |
| v0.4 | 编辑器工具：波次/地图可视化配置 + 一键校验 | ⬜ |
| v0.5 | WebGL demo 上线 itch.io | ⬜ |

详见 [`docs/roadmap.md`](docs/roadmap.md)。

---

## 许可

- **代码**（`tools/`、`data/`、文档示例）：[MIT](LICENSE)
- **美术素材**（`Assets/`）：[CC BY-SA 4.0](LICENSE-ASSETS.md)，署名见 [`CREDITS.md`](CREDITS.md)

代码与素材分离是刻意的：你可以只用代码、把美术换成自己的，MIT 义务照旧，CC 义务随之消失。

---

## 贡献

欢迎三类 PR：**数据/平衡**（改 JSON 就行）、**文档**（补一篇「怎么加新敌人」）、**美术**（自绘缺口：城门、旗帜、塔的 Lv2）。

提交前跑一遍 `python tools/check_content.py`。细节见 [`CONTRIBUTING.md`](CONTRIBUTING.md)，行为准则见 [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md)。

---

## 开发与 CI

```bash
python tools/check_content.py              # 内容校验（568 项）
python tools/check_credits.py              # 素材登记与署名表一致性（281 项）
dotnet run --project src/tests             # 14 个用例，约 0.3 秒
dotnet run --project src/tests -- --demo   # 跑完整一局，打印战报
```

Actions 配置在 [`ci/github-actions.yml`](ci/github-actions.yml)（内容校验 + 内核构建 + 测试 + headless 战报）。
推送 `.github/workflows/` 需要 token 带 `workflow` scope，因此先放在 `ci/`，启用只需一步：

```bash
gh auth refresh -h github.com -s workflow
mkdir -p .github/workflows && git mv ci/github-actions.yml .github/workflows/ci.yml
git commit -m "ci: enable GitHub Actions" && git push
```

---

## English

**Beacon Watch** — a data-driven 2D tower-defense framework for Unity, plus a Ming-era Chinese coastal-defense art baseline (77 tiles at native 64×64) and a written system spec. Towers, enemies, waves and maps live in JSON (`data/`), validated by `tools/check_content.py` in CI. Code is MIT; art is CC BY-SA 4.0 with attribution in `CREDITS.md`. The Unity runtime is in progress — see `docs/roadmap.md`. No playable build yet.

---

<sub>项目主题取自浙江温州龙湾永昌堡（明代抗倭城堡，城墙高 8m、13 座敌台、东门环海楼带瓮城）。地名与史实仅作题材背景。</sub>
