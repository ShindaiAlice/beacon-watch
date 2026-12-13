using BeaconWatch.Core;

namespace BeaconWatch.Tests;

/// <summary>全部测试用例。没有 xUnit 之类的依赖，`dotnet run` 直接跑。</summary>
public static class Suite
{
    public static IReadOnlyList<TestCase> All(string dataDir) => new List<TestCase>
    {
        new("内容加载：3 塔 / 4 敌人 / 1 地图 / 1 波次", () => ContentLoads(dataDir)),
        new("地图：尺寸、城门与路径长度", () => MapShape(dataDir)),
        new("地图：路径端点坐标", () => PathEndpoints(dataDir)),
        new("建造：地形 / 邻接 / 占用 / 未知塔", () => BuildRules(dataDir)),
        new("建造：金币不足被拒绝", () => BuildNotEnoughGold(dataDir)),
        new("战斗：护甲减免与范围衰减", CombatMath),
        new("失败：无塔时敌人漏进城", () => LeakLosesGame(dataDir)),
        new("战斗：箭塔能击杀敌人并结算赏金", () => TowerKills(dataDir)),
        new("回收：返还 60% 并保留等级", () => SellRefundKeepsLevel(dataDir)),
        new("迷雾：建塔去雾，卖塔恢复", () => FogRestoredAfterSell(dataDir)),
        new("隐蔽：需要持续可见才可被锁定", () => StealthNeedsReveal(dataDir)),
        new("确定性：同一操作序列产生同一事件流", () => Determinism(dataDir)),
        new("波次：清空后发放奖励并判定胜利", () => SingleWaveClears(dataDir)),
        new("整局：真实数据可跑到结束", () => FullRun(dataDir)),
    };

    // ---------------------------------------------------------------- helpers

    private static ContentPack Load(string dataDir) => ContentLoader.Load(dataDir);

    private static Simulation NewSim(ContentPack pack) =>
        new(pack, "demo_16x10", "demo_yongchang");

    // ---------------------------------------------------------------- cases

    private static void ContentLoads(string dataDir)
    {
        var pack = Load(dataDir);
        Assert.Eq(3, pack.Towers.Count, "塔数量");
        Assert.Eq(4, pack.Enemies.Count, "敌人数量");
        Assert.Eq(1, pack.Maps.Count, "地图数量");
        Assert.Eq(1, pack.Waves.Count, "波次脚本数量");
        Assert.Eq(3, pack.Towers["tower_arrow"].MaxLevel, "箭塔等级数");
        Assert.Eq("箭塔", pack.Towers["tower_arrow"].NameZh, "箭塔中文名");
        Assert.True(pack.Enemies["samurai_stealth"].Stealth, "隐蔽斥候应有 stealth 特性");
    }

    private static void MapShape(string dataDir)
    {
        var map = Load(dataDir).Maps["demo_16x10"];
        Assert.Eq(16, map.Width, "宽");
        Assert.Eq(10, map.Height, "高");
        Assert.Eq('E', map.CharAt(15, 8), "城门地形");
        Assert.Eq('S', map.CharAt(0, 4), "出生点地形");
        Assert.Near(19, map.Paths["main"].Length, 1e-9, "主路径长度");
        Assert.True(map.IsBuildableTerrain(1, 3), "(1,3) 应可建造");
        Assert.True(map.IsAdjacentToPath(1, 3), "(1,3) 应邻接路径");
        Assert.False(map.IsBuildableTerrain(6, 4), "路径格不可建造");
        Assert.False(map.IsAdjacentToPath(0, 0), "(0,0) 不应邻接路径");
        Assert.Eq(Terrain.Path, map.TerrainAt(6, 4), "(6,4) 是路径");
    }

    private static void PathEndpoints(string dataDir)
    {
        var route = Load(dataDir).Maps["demo_16x10"].Paths["main"];
        var start = route.PositionAt(0);
        var end = route.PositionAt(route.Length);
        Assert.Near(0.5, start.X, 1e-9, "起点 X");
        Assert.Near(4.5, start.Y, 1e-9, "起点 Y");
        Assert.Near(15.5, end.X, 1e-9, "终点 X");
        Assert.Near(8.5, end.Y, 1e-9, "终点 Y");

        var mid = route.PositionAt(6);
        Assert.Near(6.5, mid.X, 1e-6, "第一折点 X");
        Assert.Near(4.5, mid.Y, 1e-6, "第一折点 Y");
    }

    private static void BuildRules(string dataDir)
    {
        var sim = NewSim(Load(dataDir));
        Assert.Eq(BuildResult.NotBuildable, sim.TryBuild("tower_arrow", 6, 4), "路径格不可建");
        Assert.Eq(BuildResult.NotAdjacentToPath, sim.TryBuild("tower_arrow", 0, 0), "(0,0) 不邻接路径");
        Assert.Eq(BuildResult.OutOfBounds, sim.TryBuild("tower_arrow", 99, 99), "越界");
        Assert.Eq(BuildResult.UnknownTower, sim.TryBuild("tower_nope", 1, 3), "未知塔");

        Assert.Eq(BuildResult.Ok, sim.TryBuild("tower_arrow", 1, 3), "合法建造");
        Assert.Near(140, sim.Gold, 1e-9, "建造后金币");
        Assert.Eq(BuildResult.Occupied, sim.TryBuild("tower_arrow", 1, 3), "同格重复建造");
        Assert.Eq(1, sim.Towers.Count, "塔数量");
    }

    private static void BuildNotEnoughGold(string dataDir)
    {
        var sim = NewSim(Load(dataDir));
        Assert.Eq(BuildResult.Ok, sim.TryBuild("tower_arrow", 1, 3), "第一座");
        Assert.Eq(BuildResult.Ok, sim.TryBuild("tower_arrow", 5, 3), "第二座");
        Assert.Eq(BuildResult.Ok, sim.TryBuild("tower_arrow", 3, 3), "第三座");
        Assert.Near(20, sim.Gold, 1e-9, "三座后金币");
        Assert.Eq(BuildResult.NotEnoughGold, sim.TryBuild("tower_arrow", 2, 5), "金币不足");
    }

    private static void CombatMath()
    {
        Assert.Near(4, Combat.EffectiveDamage(10, 6), 1e-9, "10 打 6 甲");
        Assert.Near(1, Combat.EffectiveDamage(1, 10), 1e-9, "至少 1 点伤害");
        Assert.Near(26, Combat.EffectiveDamage(26, 0), 1e-9, "无甲");
        Assert.Near(10, Combat.SplashDamage(20, false), 1e-9, "边缘衰减 50%");
        Assert.Near(20, Combat.SplashDamage(20, true), 1e-9, "中心不衰减");
    }

    private static void LeakLosesGame(string dataDir)
    {
        var sim = NewSim(Load(dataDir));
        sim.RunFor(500);
        Assert.True(sim.IsOver, "500 秒无塔应已结束");
        Assert.Eq(GameStatus.Lost, sim.Status, "应失败");
        Assert.Near(0, sim.Life, 1e-9, "生命归零");
        Assert.True(sim.TotalLeaks >= 10, $"漏怪数应不少于 10，实际 {sim.TotalLeaks}");
        Assert.Eq(0, sim.TotalKills, "无塔不应有击杀");
    }

    private static void TowerKills(string dataDir)
    {
        var sim = NewSim(Load(dataDir));
        sim.TryBuild("tower_arrow", 1, 3);
        sim.TryBuild("tower_arrow", 5, 3);
        sim.RunFor(40);
        Assert.True(sim.TotalKills > 0, $"应有击杀，实际 {sim.TotalKills}");
        Assert.True(sim.Events.Any(e => e.Kind == "TowerFired"), "应发生开火");
        Assert.True(sim.Events.Any(e => e.Kind == "EnemyKilled"), "应发生击杀");
        Assert.True(sim.Gold > 80, $"击杀赏金应让金币高于 80，实际 {sim.Gold}");
    }

    private static void SellRefundKeepsLevel(string dataDir)
    {
        var sim = NewSim(Load(dataDir));
        Assert.Eq(BuildResult.Ok, sim.TryBuild("tower_arrow", 1, 3), "建造");
        Assert.Near(140, sim.Gold, 1e-9, "建造后金币");

        sim.RunFor(2.0); // 等建造完成（buildTime 1.5）

        Assert.True(sim.TryUpgrade(1, 3, out var reason), $"升级应成功：{reason}");
        Assert.Near(95, sim.Gold, 1e-9, "升级后金币");

        sim.RunFor(1.0); // 等升级完成（upgradeTime 0.8）
        var tower = sim.TowerAt(1, 3);
        Assert.True(tower != null, "塔应还在");
        Assert.Eq(2, tower!.Level, "升级完成");

        var refund = sim.TrySell(1, 3);
        Assert.Near(63, refund, 1e-9, "返还 = floor(105*0.6)");
        Assert.Near(158, sim.Gold, 1e-9, "卖塔后金币");
        Assert.True(sim.Barracks.ContainsKey("tower_arrow"), "建造栏应保留该塔");
        Assert.Eq(2, sim.Barracks["tower_arrow"], "保留等级");

        Assert.Eq(BuildResult.Ok, sim.TryBuild("tower_arrow", 1, 3), "重建（保留 Lv2）");
        Assert.Near(53, sim.Gold, 1e-9, "重建费用 = 60 + 45");
        Assert.Eq(2, sim.TowerAt(1, 3)!.Level, "重建后等级仍为 2");
    }

    private static void FogRestoredAfterSell(string dataDir)
    {
        var sim = NewSim(Load(dataDir));
        sim.RunFor(0.1);
        var before = sim.Visible.Count;

        sim.TryBuild("tower_arrow", 1, 3);
        sim.RunFor(2.0);
        var during = sim.Visible.Count;
        Assert.GreaterThan(during, before, "建成后视野应扩大");

        sim.TrySell(1, 3);
        Assert.Eq(before, sim.Visible.Count, "卖塔后视野应恢复到建塔前");
    }

    private static void StealthNeedsReveal(string dataDir)
    {
        var pack = Load(dataDir);
        var sim = NewSim(pack);
        var def = pack.Enemies["samurai_stealth"];
        var (x, y) = sim.Map.Paths["main"].PositionAt(0);

        var intruder = new EnemyInstance
        {
            Id = 9001,
            Def = def,
            PathId = "main",
            WaveIndex = 0,
            Hp = def.Hp,
            Distance = 0,
            X = x,
            Y = y,
        };
        sim.Enemies.Add(intruder);

        sim.RunFor(0.5);
        Assert.True(intruder.Reveal < sim.StealthRevealSeconds, $"0.5s 时不该完全显形（{intruder.Reveal:F2}）");
        Assert.Near(0.5, intruder.Reveal, 0.05, "显形进度应约等于可见时长");

        sim.RunFor(0.6);
        Assert.True(intruder.Reveal >= sim.StealthRevealSeconds, $"1.1s 时应已显形（{intruder.Reveal:F2}）");
    }

    private static void Determinism(string dataDir)
    {
        static List<string> RunOnce(ContentPack pack)
        {
            var sim = NewSim(pack);
            sim.TryBuild("tower_arrow", 1, 3);
            sim.TryBuild("tower_gun", 5, 3);
            sim.RunFor(75);
            sim.TryUpgrade(1, 3, out _);
            sim.RunFor(75);
            return sim.Events.Select(e => $"{e.Time:F6}|{e.Kind}|{e.Detail}").ToList();
        }

        var pack = Load(dataDir);
        var a = RunOnce(pack);
        var b = RunOnce(pack);

        Assert.True(a.Count > 0, "事件流不应为空");
        Assert.Eq(a.Count, b.Count, "两次事件数量");
        for (var i = 0; i < a.Count; i++)
        {
            if (a[i] != b[i]) throw new Exception($"第 {i} 条事件不一致：\n  A: {a[i]}\n  B: {b[i]}");
        }
    }

    private static void SingleWaveClears(string dataDir)
    {
        var pack = Load(dataDir);
        var single = new WaveScript
        {
            Id = "single_wave",
            MapId = "demo_16x10",
            NameZh = "测试用单波",
            Waves = new[] { pack.Waves["demo_yongchang"].Waves[0] },
        };
        var isolated = new ContentPack
        {
            Towers = pack.Towers,
            Enemies = pack.Enemies,
            Maps = pack.Maps,
            Waves = new Dictionary<string, WaveScript> { ["single_wave"] = single },
        };

        var sim = new Simulation(isolated, "demo_16x10", "single_wave");
        sim.TryBuild("tower_arrow", 1, 3);
        sim.TryBuild("tower_arrow", 5, 3);
        sim.RunFor(120);

        var cleared = sim.Events.Where(e => e.Kind == "WaveCleared").ToList();
        Assert.Eq(1, cleared.Count, "应清空 1 波");
        Assert.Eq(GameStatus.Won, sim.Status, "单波清空后应胜利");
        Assert.True(cleared[0].Detail.Contains("30"), "奖励应为 30 金");
    }

    private static void FullRun(string dataDir)
    {
        var pack = Load(dataDir);
        var sim = NewSim(pack);

        sim.RunFor(2);
        sim.TryBuild("tower_arrow", 1, 3);
        sim.RunFor(10);
        sim.TryBuild("tower_arrow", 5, 3);
        sim.RunFor(15);
        sim.TryBuild("tower_gun", 5, 5);

        var guard = 0;
        while (!sim.IsOver && guard++ < 800) sim.RunFor(1);
        sim.RunFor(1);

        Assert.True(sim.IsOver, $"整局应在有限时间内结束（当前 {sim.Time:F0}s）");
        Assert.True(
            sim.Events.Any(e => e.Kind is "GameWon" or "GameLost"),
            "应出现胜负事件");
        Assert.True(sim.Events.Any(e => e.Kind is "EnemyKilled" or "EnemyLeaked"), "应有战斗结果");
    }
}
