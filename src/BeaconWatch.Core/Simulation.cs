namespace BeaconWatch.Core;

public enum GameStatus
{
    Running,
    Won,
    Lost,
}

public enum BuildResult
{
    Ok,
    NotRunning,
    UnknownTower,
    OutOfBounds,
    NotBuildable,
    NotAdjacentToPath,
    Occupied,
    NotEnoughGold,
}

/// <summary>模拟过程中发生的一件事。测试断言的就是这个序列。</summary>
public sealed class SimEvent
{
    public double Time { get; init; }
    public string Kind { get; init; } = "";
    public string Detail { get; init; } = "";

    public override string ToString() =>
        string.IsNullOrEmpty(Detail) ? $"[{Time,7:F2}] {Kind}" : $"[{Time,7:F2}] {Kind} {Detail}";
}

public sealed class EnemyInstance
{
    public int Id { get; init; }
    public required EnemyDefinition Def { get; init; }
    public string PathId { get; init; } = "main";
    public int WaveIndex { get; init; }

    public double Distance { get; set; }
    public double Hp { get; set; }
    public double Reveal { get; set; }
    public double X { get; set; }
    public double Y { get; set; }
    public bool Alive { get; set; } = true;

    public bool IsStealth => Def.Stealth;

    public GridPos Cell => new((int)Math.Floor(X), (int)Math.Floor(Y));
}

public sealed class TowerInstance
{
    public int Id { get; init; }
    public required TowerDefinition Def { get; init; }
    public int X { get; init; }
    public int Y { get; init; }

    public int Level { get; set; } = 1;
    public int? PendingLevel { get; set; }
    public double UpgradeRemaining { get; set; }
    public double BuildRemaining { get; set; }
    public double Cooldown { get; set; }
    public double Spent { get; set; }

    public bool IsBuilt => BuildRemaining <= 0;
}

public sealed class ProjectileInstance
{
    public int TowerId { get; init; }
    public double X { get; init; }
    public double Y { get; init; }
    public double Remaining { get; set; }
    public double Damage { get; init; }
    public double SplashRadius { get; init; }
}

/// <summary>
/// 无引擎依赖的塔防模拟内核。固定步长 1/60，同一份输入必得同一结果。
/// </summary>
public sealed class Simulation
{
    public const double FixedStep = 1.0 / 60.0;

    private sealed record SpawnEntry(double At, int WaveIndex, string EnemyId, string PathId);

    private readonly List<SpawnEntry> _schedule = new();
    private readonly bool[] _waveCleared;
    private readonly HashSet<int>[] _waveSpawned;
    private int _spawnCursor;
    private int _nextEnemyId = 1;
    private int _nextTowerId = 1;

    public Simulation(ContentPack pack, string mapId, string waveId)
    {
        Pack = pack;
        if (!pack.Maps.TryGetValue(mapId, out var map))
            throw new ArgumentException($"地图不存在：{mapId}", nameof(mapId));
        if (!pack.Waves.TryGetValue(waveId, out var script))
            throw new ArgumentException($"波次脚本不存在：{waveId}", nameof(waveId));

        Map = map;
        Script = script;
        Gold = map.StartGold;
        Life = map.StartLife;
        Status = GameStatus.Running;
        _waveCleared = new bool[script.Waves.Count];
        _waveSpawned = new HashSet<int>[script.Waves.Count];
        for (var i = 0; i < _waveSpawned.Length; i++) _waveSpawned[i] = new HashSet<int>();

        BuildSchedule();
        RecomputeFog();
        Emit("GameStarted", $"map={map.Id} gold={Gold} life={Life}");
    }

    public ContentPack Pack { get; }
    public MapDefinition Map { get; }
    public WaveScript Script { get; }

    public double Time { get; private set; }
    public double Gold { get; private set; }
    public double Life { get; private set; }
    public GameStatus Status { get; private set; }

    /// <summary>stealth 敌人需要被持续看见多久才能被锁定（秒）。</summary>
    public double StealthRevealSeconds { get; set; } = 0.8;

    public List<TowerInstance> Towers { get; } = new();
    public List<EnemyInstance> Enemies { get; } = new();
    public List<ProjectileInstance> Projectiles { get; } = new();
    public List<SimEvent> Events { get; } = new();

    /// <summary>当前可见（已去雾）的格。</summary>
    public HashSet<GridPos> Visible { get; } = new();

    /// <summary>建造栏里保留的等级：塔 id → 等级。</summary>
    public Dictionary<string, int> Barracks { get; } = new(StringComparer.Ordinal);

    public int TotalKills { get; private set; }
    public int TotalLeaks { get; private set; }
    public double TotalSpent => Towers.Sum(t => t.Spent);
    public bool IsOver => Status != GameStatus.Running;

    // ---------------------------------------------------------------- 建造 / 升级 / 回收

    public TowerInstance? TowerAt(int x, int y) =>
        Towers.FirstOrDefault(t => t.X == x && t.Y == y);

    public BuildResult TryBuild(string towerId, int x, int y)
    {
        if (Status != GameStatus.Running) return BuildResult.NotRunning;
        if (!Pack.Towers.TryGetValue(towerId, out var def)) return BuildResult.UnknownTower;
        if (!Map.InBounds(x, y)) return BuildResult.OutOfBounds;
        if (!Map.IsBuildableTerrain(x, y)) return BuildResult.NotBuildable;
        if (!Map.IsAdjacentToPath(x, y)) return BuildResult.NotAdjacentToPath;
        if (TowerAt(x, y) != null) return BuildResult.Occupied;

        var level = Barracks.TryGetValue(towerId, out var kept) ? Math.Clamp(kept, 1, def.MaxLevel) : 1;
        var cost = def.Cost + def.UpgradeCostTo(level);
        if (Gold + 1e-9 < cost) return BuildResult.NotEnoughGold;

        Gold -= cost;
        var tower = new TowerInstance
        {
            Id = _nextTowerId++,
            Def = def,
            X = x,
            Y = y,
            Level = level,
            BuildRemaining = def.BuildTime,
            Spent = cost,
        };
        Towers.Add(tower);
        RecomputeFog();
        Emit("TowerBuilt", $"{towerId}@({x},{y}) lv{level} cost={cost}");
        return BuildResult.Ok;
    }

    public bool TryUpgrade(int x, int y, out string reason)
    {
        reason = "";
        if (Status != GameStatus.Running) { reason = "游戏已结束"; return false; }
        var tower = TowerAt(x, y);
        if (tower == null) { reason = "该格没有塔"; return false; }
        if (!tower.IsBuilt) { reason = "建造中"; return false; }
        if (tower.UpgradeRemaining > 0) { reason = "升级中"; return false; }
        if (tower.Level >= tower.Def.MaxLevel) { reason = "已是最高级"; return false; }

        var cost = tower.Def.LevelAt(tower.Level).UpgradeCost ?? 0;
        if (Gold + 1e-9 < cost) { reason = "金币不足"; return false; }

        Gold -= cost;
        tower.Spent += cost;
        tower.PendingLevel = tower.Level + 1;
        tower.UpgradeRemaining = tower.Def.LevelAt(tower.Level).UpgradeTime ?? 0.0;
        if (tower.UpgradeRemaining <= 0)
        {
            tower.Level = tower.PendingLevel.Value;
            tower.PendingLevel = null;
            Emit("TowerUpgraded", $"{tower.Def.Id}@({x},{y}) lv{tower.Level}");
        }
        else
        {
            Emit("TowerUpgradeStarted", $"{tower.Def.Id}@({x},{y}) -> lv{tower.PendingLevel}");
        }

        return true;
    }

    public double TrySell(int x, int y)
    {
        var tower = TowerAt(x, y);
        if (tower == null || Status != GameStatus.Running) return 0;

        var refund = Math.Floor(tower.Spent * 0.6);
        Gold += refund;
        Barracks[tower.Def.Id] = tower.Level;
        Towers.Remove(tower);
        RecomputeFog();
        Emit("TowerSold", $"{tower.Def.Id}@({x},{y}) lv{tower.Level} refund={refund}");
        return refund;
    }

    // ---------------------------------------------------------------- 推进

    /// <summary>推进一个固定步长。</summary>
    public void Tick()
    {
        if (Status != GameStatus.Running) return;

        Time += FixedStep;

        SpawnPending();
        MoveEnemies();
        RecomputeFog();
        UpdateReveal();
        UpdateTowers();
        UpdateProjectiles();
        Enemies.RemoveAll(e => !e.Alive);
        SettleWaves();
        CheckEnd();
    }

    /// <summary>推进指定秒数（按固定步长取样）。</summary>
    public void RunFor(double seconds)
    {
        var steps = (int)Math.Round(seconds / FixedStep);
        for (var i = 0; i < steps && Status == GameStatus.Running; i++) Tick();
    }

    // ---------------------------------------------------------------- 内部

    private void BuildSchedule()
    {
        for (var w = 0; w < Script.Waves.Count; w++)
        {
            var wave = Script.Waves[w];
            foreach (var group in wave.Groups)
            {
                for (var i = 0; i < group.Count; i++)
                {
                    _schedule.Add(new SpawnEntry(
                        wave.At + group.Delay + i * group.Interval,
                        w,
                        group.Enemy,
                        group.Path));
                }
            }
        }

        _schedule.Sort((a, b) =>
        {
            var byTime = a.At.CompareTo(b.At);
            if (byTime != 0) return byTime;
            var byWave = a.WaveIndex.CompareTo(b.WaveIndex);
            return byWave != 0 ? byWave : string.CompareOrdinal(a.EnemyId, b.EnemyId);
        });
    }

    private void SpawnPending()
    {
        while (_spawnCursor < _schedule.Count && _schedule[_spawnCursor].At <= Time + 1e-9)
        {
            var entry = _schedule[_spawnCursor++];
            Spawn(entry);
        }
    }

    private void Spawn(SpawnEntry entry)
    {
        if (!Pack.Enemies.TryGetValue(entry.EnemyId, out var def))
        {
            Emit("SpawnFailed", entry.EnemyId);
            return;
        }

        var enemy = new EnemyInstance
        {
            Id = _nextEnemyId++,
            Def = def,
            PathId = entry.PathId,
            WaveIndex = entry.WaveIndex,
            Distance = 0,
            Hp = def.Hp,
        };
        var (x, y) = RouteFor(enemy.PathId).PositionAt(0);
        enemy.X = x;
        enemy.Y = y;

        Enemies.Add(enemy);
        _waveSpawned[entry.WaveIndex].Add(enemy.Id);
        Emit("EnemySpawned", $"{def.Id}#{enemy.Id} wave{entry.WaveIndex}");
    }

    private PathRoute RouteFor(string pathId)
    {
        if (Map.Paths.TryGetValue(pathId, out var route)) return route;
        if (Map.Paths.Count > 0) return Map.Paths.Values.First();
        return new PathRoute("empty", new[] { new GridPos(0, 0), new GridPos(0, 0) });
    }

    private void MoveEnemies()
    {
        foreach (var enemy in Enemies)
        {
            if (!enemy.Alive) continue;
            var route = RouteFor(enemy.PathId);
            enemy.Distance += enemy.Def.Speed * FixedStep;
            if (enemy.Distance >= route.Length)
            {
                enemy.Distance = route.Length;
                enemy.Alive = false;
                Life -= enemy.Def.Leak;
                TotalLeaks++;
                Emit("EnemyLeaked", $"{enemy.Def.Id}#{enemy.Id} leak={enemy.Def.Leak} life={Life}");
                continue;
            }

            var (x, y) = route.PositionAt(enemy.Distance);
            enemy.X = x;
            enemy.Y = y;
        }
    }

    private void RecomputeFog()
    {
        Visible.Clear();

        // 出生点周围 2 格、城门周围 3 格始终可见
        foreach (var spawn in FindTerrain(Terrain.Spawn)) Reveal(spawn, 2);
        Reveal(Map.Gate, 3);

        foreach (var tower in Towers)
        {
            if (!tower.IsBuilt) continue;
            Reveal(new GridPos(tower.X, tower.Y), tower.Def.LevelAt(tower.Level).Sight);
        }
    }

    private IEnumerable<GridPos> FindTerrain(Terrain terrain)
    {
        for (var y = 0; y < Map.Height; y++)
        for (var x = 0; x < Map.Width; x++)
        {
            if (Map.CharAt(x, y) == 'S' && terrain == Terrain.Spawn) yield return new GridPos(x, y);
        }
    }

    private void Reveal(GridPos center, double radius)
    {
        var r = (int)Math.Ceiling(radius);
        var rr = radius * radius;
        for (var dy = -r; dy <= r; dy++)
        for (var dx = -r; dx <= r; dx++)
        {
            if (dx * dx + dy * dy > rr) continue;
            var x = center.X + dx;
            var y = center.Y + dy;
            if (Map.InBounds(x, y)) Visible.Add(new GridPos(x, y));
        }
    }

    private bool IsCellVisible(GridPos cell) => Visible.Contains(cell);

    private void UpdateReveal()
    {
        foreach (var enemy in Enemies)
        {
            if (!enemy.Alive) continue;
            if (!enemy.IsStealth) continue;
            enemy.Reveal = IsCellVisible(enemy.Cell) ? enemy.Reveal + FixedStep : 0;
        }
    }

    private bool CanBeTargeted(EnemyInstance enemy)
    {
        if (!enemy.Alive) return false;
        if (!IsCellVisible(enemy.Cell)) return false;
        return !enemy.IsStealth || enemy.Reveal + 1e-9 >= StealthRevealSeconds;
    }

    private void UpdateTowers()
    {
        foreach (var tower in Towers)
        {
            if (tower.UpgradeRemaining > 0)
            {
                tower.UpgradeRemaining -= FixedStep;
                if (tower.UpgradeRemaining <= 0 && tower.PendingLevel.HasValue)
                {
                    tower.Level = tower.PendingLevel.Value;
                    tower.PendingLevel = null;
                    Emit("TowerUpgraded", $"{tower.Def.Id}@({tower.X},{tower.Y}) lv{tower.Level}");
                }
            }

            if (tower.BuildRemaining > 0)
            {
                tower.BuildRemaining -= FixedStep;
                if (tower.BuildRemaining <= 0) Emit("TowerCompleted", $"{tower.Def.Id}@({tower.X},{tower.Y})");
                continue;
            }

            if (tower.Cooldown > 0) tower.Cooldown -= FixedStep;
            if (tower.Cooldown > 0) continue;

            var level = tower.Def.LevelAt(tower.Level);
            var target = SelectTarget(tower, level.Range);
            if (target == null) continue;

            Fire(tower, level, target);
            tower.Cooldown = level.Interval;
        }
    }

    private EnemyInstance? SelectTarget(TowerInstance tower, double range)
    {
        EnemyInstance? best = null;
        var cx = tower.X + 0.5;
        var cy = tower.Y + 0.5;

        foreach (var enemy in Enemies)
        {
            if (!CanBeTargeted(enemy)) continue;
            var dx = enemy.X - cx;
            var dy = enemy.Y - cy;
            if (dx * dx + dy * dy > range * range) continue;

            if (best == null) { best = enemy; continue; }
            if (enemy.Distance > best.Distance + 1e-9) { best = enemy; continue; }
            if (Math.Abs(enemy.Distance - best.Distance) <= 1e-9 && enemy.Id < best.Id) best = enemy;
        }

        return best;
    }

    private void Fire(TowerInstance tower, TowerLevel level, EnemyInstance target)
    {
        switch (tower.Def.AttackType)
        {
            case "projectile":
            {
                var cx = tower.X + 0.5;
                var cy = tower.Y + 0.5;
                var dx = target.X - cx;
                var dy = target.Y - cy;
                var distance = Math.Sqrt(dx * dx + dy * dy);
                var speed = tower.Def.ProjectileSpeed > 0 ? tower.Def.ProjectileSpeed : 6;
                Projectiles.Add(new ProjectileInstance
                {
                    TowerId = tower.Id,
                    X = target.X,
                    Y = target.Y,
                    Remaining = Math.Max(0.05, distance / speed),
                    Damage = level.Damage,
                    SplashRadius = Math.Max(0.35, tower.Def.SplashRadius > 0 ? tower.Def.SplashRadius : 0.6),
                });
                Emit("TowerFired", $"{tower.Def.Id}#{tower.Id} -> {target.Def.Id}#{target.Id} (projectile)");
                break;
            }
            case "splash":
            {
                var radius = Math.Max(0.3, tower.Def.SplashRadius);
                Emit("TowerFired", $"{tower.Def.Id}#{tower.Id} -> {target.Def.Id}#{target.Id} (splash)");
                foreach (var enemy in Enemies.ToList())
                {
                    if (!enemy.Alive) continue;
                    var dx = enemy.X - target.X;
                    var dy = enemy.Y - target.Y;
                    if (dx * dx + dy * dy > radius * radius) continue;
                    var amount = Combat.SplashDamage(level.Damage, ReferenceEquals(enemy, target));
                    ApplyDamage(tower, enemy, amount);
                }

                break;
            }
            default:
                Emit("TowerFired", $"{tower.Def.Id}#{tower.Id} -> {target.Def.Id}#{target.Id} dmg={level.Damage}");
                ApplyDamage(tower, target, level.Damage);
                break;
        }
    }

    private void UpdateProjectiles()
    {
        foreach (var projectile in Projectiles)
        {
            projectile.Remaining -= FixedStep;
            if (projectile.Remaining > 0) continue;
            projectile.Remaining = 0;

            foreach (var enemy in Enemies.ToList())
            {
                if (!enemy.Alive) continue;
                var dx = enemy.X - projectile.X;
                var dy = enemy.Y - projectile.Y;
                if (dx * dx + dy * dy > projectile.SplashRadius * projectile.SplashRadius) continue;
                ApplyDamage(null, enemy, projectile.Damage);
            }

            Emit("ProjectileLanded", $"({projectile.X:F1},{projectile.Y:F1}) dmg={projectile.Damage}");
        }

        Projectiles.RemoveAll(p => p.Remaining <= 0);
    }

    private void ApplyDamage(TowerInstance? tower, EnemyInstance enemy, double amount)
    {
        var actual = Combat.EffectiveDamage(amount, enemy.Def.Armor);
        enemy.Hp -= actual;
        Emit("EnemyDamaged", $"{enemy.Def.Id}#{enemy.Id} -{actual:F1} hp={Math.Max(0, enemy.Hp):F1}");

        if (enemy.Hp > 0) return;

        enemy.Alive = false;
        enemy.Hp = 0;
        Gold += enemy.Def.Bounty;
        TotalKills++;
        Emit("EnemyKilled", $"{enemy.Def.Id}#{enemy.Id} bounty={enemy.Def.Bounty} gold={Gold}");
    }

    private void SettleWaves()
    {
        for (var w = 0; w < Script.Waves.Count; w++)
        {
            if (_waveCleared[w]) continue;
            var spawned = _waveSpawned[w];
            var allSpawned = _schedule.Where(s => s.WaveIndex == w).All(s => s.At <= Time + 1e-9);
            if (!allSpawned) continue;
            if (Enemies.Any(e => e.WaveIndex == w)) continue;

            _waveCleared[w] = true;
            var reward = Script.Waves[w].RewardGold;
            Gold += reward;
            Emit("WaveCleared", $"{Script.Waves[w].Id} reward={reward} gold={Gold}");
        }
    }

    private void CheckEnd()
    {
        if (Life <= 0)
        {
            Life = 0;
            Status = GameStatus.Lost;
            Emit("GameLost", $"t={Time:F2}");
            return;
        }

        if (_waveCleared.Length > 0 && _waveCleared.All(c => c) && Enemies.Count == 0 && Projectiles.Count == 0)
        {
            Status = GameStatus.Won;
            Emit("GameWon", $"t={Time:F2} life={Life} gold={Gold}");
        }
    }

    private void Emit(string kind, string detail = "") =>
        Events.Add(new SimEvent { Time = Time, Kind = kind, Detail = detail });
}
