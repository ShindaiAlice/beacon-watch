## 这个 PR 做了什么

<!-- 一句话说清 -->

## 类型

- [ ] 内容/平衡（只改 `data/`）
- [ ] 逻辑（`src/BeaconWatch.Core`，附带测试）
- [ ] 表现层（Unity）
- [ ] 素材（附来源与许可）
- [ ] 文档
- [ ] 工具 / CI

## 自检

- [ ] `python tools/check_content.py` 通过
- [ ] `dotnet run --project src/tests` 通过（改了 Core 时）
- [ ] 新增素材已登记进 `Assets/Art/Tiles/_mapping.csv` 与 `CREDITS.md`
- [ ] 新增素材许可允许再分发
- [ ] 没有提交 `素材方案/_source/`、`Library/`、`obj/` 等不该入库的东西
- [ ] 改了游戏规则时，同步更新了 `docs/design/系统设计.md`

## 数值变更（如果是平衡 PR）

| 对象 | 字段 | 旧值 | 新值 | 理由 |
|---|---|---|---|---|
|  |  |  |  |  |

## 截图 / 日志

<!-- 行为变更请贴 dotnet run 的关键输出 -->
