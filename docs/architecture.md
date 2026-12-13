# 架构

## 1. 分层

```
┌──────────────────────────────────────────────┐
│  表现层  Unity (BeaconWatch.Unity)            │  只做：渲染、输入、音频
│  · 把 Core 的状态画出来                        │  不含任何游戏规则
│  · 把玩家操作翻译成 Core 的命令                 │
├──────────────────────────────────────────────┤
│  逻辑层  BeaconWatch.Core（纯 C#，无引擎依赖）  │  ← 本项目的主体
│  · 网格地图 / 路径行进 / 索敌 / 伤害 / 波次 / 经济 / 迷雾
│  · 固定步长 1/60，确定性推进
│  · 输出事件流（SimulationEvent）
├──────────────────────────────────────────────┤
│  内容层  data/*.json                          │  塔 / 敌人 / 波次 / 地图
│  · 策划改表即可出新内容，不碰代码                │
└──────────────────────────────────────────────┘
```

**判断一个实现该放哪一层的标准**：这段逻辑能不能在不开引擎、不看画面的情况下断言对错？能 → `Core`；不能 → `Unity`。

## 2. 为什么逻辑层不依赖 UnityEngine

| 若依赖 | 后果 |
|---|---|
| `MonoBehaviour` 里写规则 | 无法单测；改一个数值要重编译+开编辑器；CI 要 Unity license |
| 用 `Time.deltaTime` | 帧率不同结果不同，回放/断言全部失效 |
| 用 `Physics2D` 判定射程 | 与渲染耦合，headless 跑不了 |

所以：`Core` 只用 BCL（`System`, `System.Text.Json`, `System.Collections.Generic`），CI 里 `dotnet build` + `dotnet run --project tests` 就能验证全部规则。

## 3. 一次 tick 的顺序（顺序即语义，不可随意调换）

```
tick(dt):
  1. 时间推进 t += dt
  2. 生成：到点的波次 → 生成敌人（按组 interval 排队）
  3. 移动：敌人沿路径前进；到终点则 leak → life--
  4. 索敌与开火：塔按「路径进度最大」选目标；冷却到了就打
  5. 伤害结算：护甲减免 → hp；hp≤0 → 死亡 → 发 bounty
  6. 波次结算：该波敌人全消失 → 发 reward.gold
  7. 胜负判定：life≤0 → 失败；所有波次清空且场上无敌人 → 胜利
  8. 发事件
```

- 移动在开火之前：这一帧刚进入射程的敌人会被打到（手感上「塔反应灵敏」）。
- 伤害结算在开火之后、波次结算之前：这一帧被打死的敌人算进本波结算。

## 4. 确定性三原则

1. **固定步长**：`dt = 1/60`，禁止可变步长。
2. **不依赖迭代顺序**：所有需要「选择」的地方显式排序（`OrderBy(progress).ThenBy(id)`）。
3. **随机数集中**：如需随机，只从 `DeterministicRng(seed)` 取；当前版本不用随机。

## 5. 怎么加内容（不用改代码）

| 想加 | 改哪里 |
|---|---|
| 新塔 | `data/towers.json` 加一项（`id` 唯一，`levels` 至少 1 级） |
| 新敌人 | `data/enemies.json` 加一项 |
| 新波次 | `data/waves/*.json` 加一项 |
| 新关卡 | `data/maps/*.json` 加一个字符矩阵 |
| 新皮肤 | `Assets/` 换一套同名图，不改数据 |

## 6. 事件流

```
SimulationEvent
├── GameStarted(mapId, gold, life)
├── WaveStarted(waveId, at)
├── EnemySpawned(enemyId, instanceId, pathId)
├── TowerBuilt(towerId, x, y, level)
├── TowerUpgraded(towerId, x, y, level)
├── TowerSold(towerId, x, y, refund)
├── TowerFired(towerId, targetInstanceId, damage)
├── EnemyDamaged(instanceId, hp, byTowerId)
├── EnemyKilled(instanceId, bounty)
├── EnemyLeaked(instanceId, lifeLeft)
├── WaveCleared(waveId, reward)
├── FogChanged(visibleCells)
├── GameWon()
└── GameLost()
```

测试断言的是这个序列的子集（例如「第 3 波清空后金币恰好增加 45」）。

## 7. 目录

```
src/
├── BeaconWatch.Core/          # 逻辑层（可被任何引擎或服务端复用）
│   ├── Model/                 # 数据模型：MapDefinition, TowerDefinition...
│   ├── Runtime/               # Simulation, PathWalker, TargetSelector
│   ├── Events/                # SimulationEvent
│   └── Content/               # JSON 加载与校验
├── BeaconWatch.Unity/         # 表现层（v0.2 起）
└── tests/                     # 无外部依赖的测试运行器
data/                          # 内容层
tools/                         # 素材与内容校验
```
