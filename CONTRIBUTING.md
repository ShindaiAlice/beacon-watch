# 贡献指南

本项目有两种「难度」的贡献方式。**不需要会 Unity 也能贡献。**

---

## 方式一：改数据（最简单，无需写代码）

`data/` 下是纯 JSON。调平衡、加新塔、改波次都属于这一类。

```bash
# 1. 改完一定要跑校验
python tools/check_content.py

# 2. 通过后提交
git checkout -b balance/nerf-arrow-tower
git commit -am "balance: 箭塔 Lv2 伤害 17 → 15"
```

**可以放心改的**：`damage` / `range` / `interval` / `cost` / `reward` 这类数值。
**需要先在 Issue 里讨论的**：新增字段、改结构、改 ID。

## 方式二：写代码

| 方向 | 目录 | 说明 |
|---|---|---|
| 运行时逻辑 | `src/BeaconWatch.Core/` | 纯 C#，不依赖 UnityEngine，可单测 |
| Unity 适配 | `src/BeaconWatch.Unity/` | MonoBehaviour 薄壳，只做表现与输入 |
| 工具 | `tools/` | Python，素材与内容校验 |
| 文档 | `docs/` | 最缺：教程、示意图、翻译 |

### 两条硬规矩

1. **逻辑不进 MonoBehaviour。** 塔的索敌、波次调度、经济结算必须在 `Core` 里，Unity 层只负责把结果画出来。这样才可测、可换引擎。
2. **改核心逻辑必须带测试。** 见 `tests/`。

```bash
dotnet run --project src/tests        # 全部测试（14 个用例）
```

---

## 美术贡献

缺口（自绘，欢迎 PR）：

- 城门：永昌堡东门「环海楼」带瓮城（当前用 `obj_wall_h.png` 占位）
- 旗帜：需可分离（旗面单独一层，便于换色表示阵营）
- 塔的 Lv2 / 开火帧
- 火器塔、投石塔的弹道

要求：

- 64×64，PNG-32，`Pixels Per Unit = 64` 的含义下 1 图 = 1 格
- 命名遵守 `tile_*` / `obj_*` / `unit_*` / `mm_*`
- 描边与调色板对齐 `Assets/Art_Cartoon/palette_cartoon.json`
- 在你的 PR 里声明许可（默认按 [CC BY-SA 4.0](LICENSE-ASSETS.md) 释出；如要保留其他许可请写明）

---

## 提交信息格式

```
<type>: <一句话>

type ∈ feat | fix | balance | art | docs | test | chore | refactor
```

例：`feat: 波次支持 delay 字段用于错峰出兵`

---

## PR 检查清单

- [ ] `python tools/check_content.py` 通过
- [ ] `python tools/check_credits.py` 通过（改了素材时）
- [ ] `dotnet run --project src/tests` 通过（改了 Core 时）
- [ ] 新增素材已登记进 `Assets/Art/Tiles/_mapping.csv` 与 `CREDITS.md`
- [ ] 新增素材的许可允许再分发
- [ ] 没有把 `素材方案/_source/`（第三方原始压缩包）提交进来
- [ ] 没有提交 `Library/` `Temp/` `obj/` 等构建产物

---

## Issue 模板怎么选

| 你要说的事 | 用哪个 |
|---|---|
| 数值/关卡不平衡 | Bug report（选 balance 标签） |
| 想要新功能 | Feature request |
| 缺某个美术资源 | Asset request |
| 想认领一个任务 | 直接评论路线图里的条目 |

---

## 行为准则

参与即表示同意 [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)。一句话：对事不对人。
