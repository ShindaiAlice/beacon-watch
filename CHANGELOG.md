# 变更记录

格式参考 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/)，版本号遵循语义化版本。

## [Unreleased]

## [0.1.0] — 2026-12-13

首个可用版本：**规格 + 素材 + 数据契约 + 可跑的内核**。

### 新增

- **设计规格**：`docs/design/系统设计.md` —— 格子地图、战争迷雾、预建造、回收保留等级、波次经济，逐条可实现
- **素材基线**：77 张原生 64×64 PNG
  - `Assets/Art/Tiles/`：55 张（第三方，CC BY-SA 4.0），含 `_mapping.csv` 溯源表
  - `Assets/Art_Cartoon/Tiles/`：22 张（自绘，CC BY-SA 4.0），文件名与上者一致，可整目录换皮
- **素材管线**：`docs/assets-pipeline.md` + `素材方案/tools/*.py`（瓦片生成、调色、来源表）
- **数据契约**：`data/towers.json`（3 塔 × 3 级）、`data/enemies.json`（4 类）、`data/maps/demo_16x10.json`、`data/waves/demo_yongchang.json`（5 波）
- **内容校验**：`tools/check_content.py`，568 项检查，零第三方依赖
- **素材登记校验**：`tools/check_credits.py`，281 项检查；`--write` 生成 `docs/assets-index.md`（55 条溯源表）
- **逻辑内核**：`src/BeaconWatch.Core/` —— 不依赖 UnityEngine 的塔防模拟
  - 固定步长 1/60，确定性回放
  - 建造 / 升级（有升级时长）/ 回收（返还 60%、保留等级）
  - 索敌（按路径进度）、护甲减免、范围衰减、抛射飞行时间
  - 迷雾（塔视野去雾，卖塔即恢复）、隐蔽单位显形延迟
  - 事件流（14 种 `SimulationEvent`）
- **测试**：`src/tests/`，14 个用例，零外部依赖（`dotnet run` 直接跑）
- **CI**：内容校验 + 素材登记校验 + 内核构建 + 测试 + headless 战报（GitHub Actions，`.github/workflows/ci.yml`）

### 已知限制

- **没有 Unity 工程**：仓库不含可 Play 的 `.unity` 场景与 `ProjectSettings/`，表现层在 v0.2
- **只有一个关卡**：`demo_16x10` 是跑通系统的示例，不是正式关卡
- **平衡很软**：参考策略可满血通关（43 击杀 0 漏怪），难度曲线待调
- **音频未入库**：音效与 BGM 只在 `素材方案/*.xlsx` 里做了来源规划
- **城门、旗帜、塔的 Lv2/开火帧仍缺**：当前用占位

[Unreleased]: https://github.com/ShindaiAlice/beacon-watch/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/ShindaiAlice/beacon-watch/releases/tag/v0.1.0
