using System.Diagnostics;
using System.Text;
using BeaconWatch.Core;

namespace BeaconWatch.Tests;

public sealed record TestCase(string Name, Action Body);

public static class Program
{
    public static int Main(string[] args)
    {
        try { Console.OutputEncoding = Encoding.UTF8; } catch { /* 某些终端不支持，忽略 */ }

        var dataDir = LocateData();
        if (args.Any(a => a is "--demo" or "-d")) return Demo.Run(dataDir);
        return TestRunner.Run(Suite.All(dataDir));
    }

    private static string LocateData()
    {
        var dir = new DirectoryInfo(AppContext.BaseDirectory);
        while (dir != null)
        {
            var candidate = Path.Combine(dir.FullName, "data");
            if (File.Exists(Path.Combine(candidate, "towers.json"))) return candidate;
            dir = dir.Parent;
        }

        throw new DirectoryNotFoundException($"从 {AppContext.BaseDirectory} 向上找不到 data/towers.json");
    }
}

public static class Assert
{
    public static void True(bool condition, string message)
    {
        if (!condition) throw new Exception($"期望为 true：{message}");
    }

    public static void False(bool condition, string message)
    {
        if (condition) throw new Exception($"期望为 false：{message}");
    }

    public static void Eq<T>(T expected, T actual, string message)
    {
        if (!EqualityComparer<T>.Default.Equals(expected, actual))
            throw new Exception($"{message}：期望 {expected}，实际 {actual}");
    }

    public static void Near(double expected, double actual, double tolerance, string message)
    {
        if (Math.Abs(expected - actual) > tolerance)
            throw new Exception($"{message}：期望 {expected} ±{tolerance}，实际 {actual}");
    }

    public static void GreaterThan(double actual, double floor, string message)
    {
        if (!(actual > floor)) throw new Exception($"{message}：期望 > {floor}，实际 {actual}");
    }
}

public static class TestRunner
{
    public static int Run(IReadOnlyList<TestCase> cases)
    {
        Console.WriteLine($"运行 {cases.Count} 个测试");
        Console.WriteLine();

        var passed = 0;
        var failures = new List<string>();
        var total = Stopwatch.StartNew();

        foreach (var testCase in cases)
        {
            var sw = Stopwatch.StartNew();
            try
            {
                testCase.Body();
                sw.Stop();
                passed++;
                Console.WriteLine($"  PASS  {testCase.Name}  ({sw.ElapsedMilliseconds} ms)");
            }
            catch (Exception ex)
            {
                sw.Stop();
                failures.Add(testCase.Name);
                Console.WriteLine($"  FAIL  {testCase.Name}  ({sw.ElapsedMilliseconds} ms)");
                Console.WriteLine($"        {ex.Message}");
            }
        }

        total.Stop();
        Console.WriteLine();
        Console.WriteLine($"{passed}/{cases.Count} 通过，用时 {total.ElapsedMilliseconds} ms");

        if (failures.Count == 0) return 0;

        Console.WriteLine("失败用例：" + string.Join(", ", failures));
        return 1;
    }
}

/// <summary>
/// --demo：用真实数据跑完整一局。策略是「按预设点位贪心建塔 + 有闲钱就升级」，
/// 用来证明内核能独立跑完一整场，不代表最优打法。
/// </summary>
public static class Demo
{
    private static readonly (string Tower, int X, int Y)[] Plan =
    {
        ("tower_arrow", 1, 3),
        ("tower_arrow", 5, 3),
        ("tower_arrow", 2, 5),
        ("tower_arrow", 5, 6),
        ("tower_arrow", 7, 7),
        ("tower_gun", 9, 7),
        ("tower_arrow", 11, 7),
        ("tower_catapult", 13, 7),
        ("tower_arrow", 14, 9),
        ("tower_arrow", 3, 3),
    };

    public static int Run(string dataDir)
    {
        var pack = ContentLoader.Load(dataDir);
        var sim = new Simulation(pack, "demo_16x10", "demo_yongchang");

        Console.WriteLine("=== 烽火守望 · headless 演示 ===");
        Console.WriteLine($"地图 {sim.Map.Id}（{sim.Map.Width}×{sim.Map.Height}） 起始金 {sim.Gold} 生命 {sim.Life}");
        Console.WriteLine();

        var next = 0;
        var guard = 0;

        while (!sim.IsOver && guard++ < 900)
        {
            sim.RunFor(1.0);

            // 有钱就按点位建塔
            while (next < Plan.Length)
            {
                var (tower, x, y) = Plan[next];
                var result = sim.TryBuild(tower, x, y);
                if (result == BuildResult.NotEnoughGold) break;
                if (result == BuildResult.Ok)
                    Console.WriteLine($"[{sim.Time,6:F1}s] 建造 {tower} @({x},{y})  金 {sim.Gold,5}  生命 {sim.Life}");
                next++;
            }

            // 有余钱就升级最靠前的塔
            if (sim.Gold >= 90)
            {
                foreach (var tower in sim.Towers.OrderBy(t => t.Id).ToList())
                {
                    if (sim.Gold < 90) break;
                    sim.TryUpgrade(tower.X, tower.Y, out _);
                }
            }
        }

        Console.WriteLine();
        Console.WriteLine($"结束：{sim.Status}  用时 {sim.Time:F1}s  金 {sim.Gold}  生命 {sim.Life}/{sim.Map.StartLife}");
        Console.WriteLine($"击杀 {sim.TotalKills} · 漏怪 {sim.TotalLeaks} · 塔 {sim.Towers.Count} · 波次清空 {sim.Events.Count(e => e.Kind == "WaveCleared")}/{sim.Script.Waves.Count}");
        Console.WriteLine($"事件 {sim.Events.Count} 条");

        var tail = sim.Events.TakeLast(6).ToList();
        if (tail.Count > 0)
        {
            Console.WriteLine("最后事件：");
            foreach (var e in tail) Console.WriteLine("  " + e);
        }

        return sim.IsOver ? 0 : 1;
    }
}
