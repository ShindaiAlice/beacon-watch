namespace BeaconWatch.Core;

/// <summary>网格坐标。X 向右、Y 向下（与字符矩阵的行序一致）。</summary>
public readonly record struct GridPos(int X, int Y)
{
    public override string ToString() => $"({X},{Y})";
}

/// <summary>地形。字符映射见 <see cref="MapDefinition.CharToTerrain"/>。</summary>
public enum Terrain
{
    Grass,
    Path,
    Water,
    Bare,
    Forest,
    Mountain,
    Wall,
    Spawn,
    Exit,
    Landmark,
    Unknown,
}

public sealed class TowerLevel
{
    public int Level { get; init; }
    public double Damage { get; init; }
    public double Range { get; init; }
    public double Interval { get; init; }
    public double Sight { get; init; }
    public int? UpgradeCost { get; init; }
    public double? UpgradeTime { get; init; }
}

public sealed class TowerDefinition
{
    public string Id { get; init; } = "";
    public string NameZh { get; init; } = "";
    public string NameEn { get; init; } = "";
    public string Category { get; init; } = "";
    public string Description { get; init; } = "";

    public int Cost { get; init; }
    public double BuildTime { get; init; }

    /// <summary>single | splash | projectile</summary>
    public string AttackType { get; init; } = "single";
    public double SplashRadius { get; init; }
    public double ProjectileSpeed { get; init; }

    public IReadOnlyList<TowerLevel> Levels { get; init; } = Array.Empty<TowerLevel>();

    public int MaxLevel => Levels.Count;

    public TowerLevel LevelAt(int level)
    {
        if (Levels.Count == 0) throw new InvalidOperationException($"塔 {Id} 没有任何等级");
        var index = Math.Clamp(level, 1, Levels.Count) - 1;
        return Levels[index];
    }

    /// <summary>从 Lv1 一路升到指定等级所需的累计成本（不含建造费）。</summary>
    public int UpgradeCostTo(int level)
    {
        var total = 0;
        for (var lv = 1; lv < level && lv < Levels.Count; lv++)
        {
            total += Levels[lv - 1].UpgradeCost ?? 0;
        }

        return total;
    }
}

public sealed class EnemyDefinition
{
    public string Id { get; init; } = "";
    public string NameZh { get; init; } = "";
    public string NameEn { get; init; } = "";
    public string Description { get; init; } = "";

    public double Hp { get; init; }
    public double Speed { get; init; }
    public double Armor { get; init; }
    public double Bounty { get; init; }
    public int Leak { get; init; } = 1;

    public bool Stealth { get; init; }
    public IReadOnlyList<string> Traits { get; init; } = Array.Empty<string>();
}

public sealed class WaveGroup
{
    public string Enemy { get; init; } = "";
    public int Count { get; init; }
    public double Interval { get; init; }
    public string Path { get; init; } = "main";
    public double Delay { get; init; }
}

public sealed class WaveDefinition
{
    public string Id { get; init; } = "";
    public double At { get; init; }
    public IReadOnlyList<WaveGroup> Groups { get; init; } = Array.Empty<WaveGroup>();
    public double RewardGold { get; init; }

    /// <summary>本波最后一只敌人出现的相对时间。</summary>
    public double Duration
    {
        get
        {
            var longest = 0.0;
            foreach (var g in Groups)
            {
                var end = g.Delay + Math.Max(0, g.Count - 1) * g.Interval;
                if (end > longest) longest = end;
            }

            return longest;
        }
    }
}

public sealed class WaveScript
{
    public string Id { get; init; } = "";
    public string MapId { get; init; } = "";
    public string NameZh { get; init; } = "";
    public IReadOnlyList<WaveDefinition> Waves { get; init; } = Array.Empty<WaveDefinition>();
}

/// <summary>一条折线路径，带按距离取点的能力。</summary>
public sealed class PathRoute
{
    public string Id { get; init; } = "";
    public IReadOnlyList<GridPos> Points { get; init; } = Array.Empty<GridPos>();

    private readonly List<double> _cumulative = new();

    public PathRoute(string id, IReadOnlyList<GridPos> points)
    {
        Id = id;
        Points = points;
        _cumulative.Add(0);
        var total = 0.0;
        for (var i = 1; i < points.Count; i++)
        {
            total += Distance(points[i - 1], points[i]);
            _cumulative.Add(total);
        }

        Length = total;
    }

    public double Length { get; }

    private static double Distance(GridPos a, GridPos b)
    {
        var dx = b.X - a.X;
        var dy = b.Y - a.Y;
        return Math.Sqrt(dx * dx + dy * dy);
    }

    /// <summary>按沿路径的距离取世界坐标（格单位，格中心为整数坐标 + 0.5）。</summary>
    public (double X, double Y) PositionAt(double distance)
    {
        if (Points.Count == 0) return (0, 0);
        if (distance <= 0) return Center(Points[0]);
        if (distance >= Length) return Center(Points[^1]);

        var index = 1;
        while (index < _cumulative.Count && _cumulative[index] < distance) index++;
        if (index >= Points.Count) return Center(Points[^1]);

        var segmentStart = _cumulative[index - 1];
        var segmentLength = _cumulative[index] - segmentStart;
        var t = segmentLength <= 0 ? 0 : (distance - segmentStart) / segmentLength;
        var a = Center(Points[index - 1]);
        var b = Center(Points[index]);
        return (a.X + (b.X - a.X) * t, a.Y + (b.Y - a.Y) * t);
    }

    private static (double X, double Y) Center(GridPos p) => (p.X + 0.5, p.Y + 0.5);
}

public sealed class MapDefinition
{
    public string Id { get; init; } = "";
    public string NameZh { get; init; } = "";
    public int Width { get; init; }
    public int Height { get; init; }
    public double StartGold { get; init; } = 150;
    public double StartLife { get; init; } = 20;

    public char[,] Tiles { get; init; } = new char[0, 0];
    public IReadOnlyDictionary<string, PathRoute> Paths { get; init; } =
        new Dictionary<string, PathRoute>();

    public GridPos Gate { get; init; }

    public static Terrain CharToTerrain(char c) => c switch
    {
        'G' => Terrain.Grass,
        'P' => Terrain.Path,
        'W' => Terrain.Water,
        'B' => Terrain.Bare,
        'F' => Terrain.Forest,
        'M' => Terrain.Mountain,
        '#' => Terrain.Wall,
        'S' => Terrain.Spawn,
        'E' => Terrain.Exit,
        'L' => Terrain.Landmark,
        _ => Terrain.Unknown,
    };

    public bool InBounds(int x, int y) => x >= 0 && y >= 0 && x < Width && y < Height;

    public char CharAt(int x, int y) => InBounds(x, y) ? Tiles[y, x] : '?';

    public Terrain TerrainAt(int x, int y) => InBounds(x, y) ? CharToTerrain(Tiles[y, x]) : Terrain.Unknown;

    /// <summary>该格能否建塔（只看地形，不看邻接与占用）。</summary>
    public bool IsBuildableTerrain(int x, int y)
    {
        var t = TerrainAt(x, y);
        return t is Terrain.Grass or Terrain.Bare;
    }

    /// <summary>该格是否紧邻路径（4 邻接）。</summary>
    public bool IsAdjacentToPath(int x, int y)
    {
        return IsPathLike(x + 1, y) || IsPathLike(x - 1, y) || IsPathLike(x, y + 1) || IsPathLike(x, y - 1);
    }

    private bool IsPathLike(int x, int y)
    {
        var t = TerrainAt(x, y);
        return t is Terrain.Path or Terrain.Spawn or Terrain.Exit;
    }
}

/// <summary>一次加载进来的全部内容。</summary>
public sealed class ContentPack
{
    public IReadOnlyDictionary<string, TowerDefinition> Towers { get; init; } =
        new Dictionary<string, TowerDefinition>();
    public IReadOnlyDictionary<string, EnemyDefinition> Enemies { get; init; } =
        new Dictionary<string, EnemyDefinition>();
    public IReadOnlyDictionary<string, MapDefinition> Maps { get; init; } =
        new Dictionary<string, MapDefinition>();
    public IReadOnlyDictionary<string, WaveScript> Waves { get; init; } =
        new Dictionary<string, WaveScript>();
}
