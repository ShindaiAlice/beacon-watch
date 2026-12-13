using System.Text.Json;

namespace BeaconWatch.Core;

/// <summary>把 data/*.json 读成 <see cref="ContentPack"/>。不依赖 UnityEngine，可在任何 .NET 环境运行。</summary>
public static class ContentLoader
{
    public static ContentPack Load(string dataDirectory)
    {
        var towersPath = Path.Combine(dataDirectory, "towers.json");
        var enemiesPath = Path.Combine(dataDirectory, "enemies.json");
        var mapsDir = Path.Combine(dataDirectory, "maps");
        var wavesDir = Path.Combine(dataDirectory, "waves");

        var towers = new Dictionary<string, TowerDefinition>(StringComparer.Ordinal);
        var enemies = new Dictionary<string, EnemyDefinition>(StringComparer.Ordinal);
        var maps = new Dictionary<string, MapDefinition>(StringComparer.Ordinal);
        var waves = new Dictionary<string, WaveScript>(StringComparer.Ordinal);

        using var towersDoc = JsonDocument.Parse(File.ReadAllText(towersPath));
        foreach (var item in towersDoc.RootElement.GetProperty("towers").EnumerateArray())
        {
            var tower = ParseTower(item);
            towers[tower.Id] = tower;
        }

        using var enemiesDoc = JsonDocument.Parse(File.ReadAllText(enemiesPath));
        foreach (var item in enemiesDoc.RootElement.GetProperty("enemies").EnumerateArray())
        {
            var enemy = ParseEnemy(item);
            enemies[enemy.Id] = enemy;
        }

        if (Directory.Exists(mapsDir))
        {
            foreach (var file in Directory.GetFiles(mapsDir, "*.json").OrderBy(f => f, StringComparer.Ordinal))
            {
                var map = ParseMap(File.ReadAllText(file));
                maps[map.Id] = map;
            }
        }

        if (Directory.Exists(wavesDir))
        {
            foreach (var file in Directory.GetFiles(wavesDir, "*.json").OrderBy(f => f, StringComparer.Ordinal))
            {
                var script = ParseWaveScript(File.ReadAllText(file));
                waves[script.Id] = script;
            }
        }

        return new ContentPack { Towers = towers, Enemies = enemies, Maps = maps, Waves = waves };
    }

    public static TowerDefinition ParseTower(JsonElement e)
    {
        var build = Prop(e, "build");
        var attack = Prop(e, "attack");
        var levels = new List<TowerLevel>();
        if (e.TryGetProperty("levels", out var levelsElement) && levelsElement.ValueKind == JsonValueKind.Array)
        {
            foreach (var lv in levelsElement.EnumerateArray())
            {
                levels.Add(new TowerLevel
                {
                    Level = Int(lv, "level", levels.Count + 1),
                    Damage = Num(lv, "damage"),
                    Range = Num(lv, "range"),
                    Interval = Num(lv, "interval", 1),
                    Sight = Num(lv, "sight", 2),
                    UpgradeCost = NullableInt(lv, "upgradeCost"),
                    UpgradeTime = NullableNum(lv, "upgradeTime"),
                });
            }
        }

        return new TowerDefinition
        {
            Id = Str(e, "id"),
            NameZh = Str(Prop(e, "name"), "zh"),
            NameEn = Str(Prop(e, "name"), "en"),
            Category = Str(e, "category"),
            Description = Str(e, "description"),
            Cost = Int(build, "cost"),
            BuildTime = Num(build, "buildTime"),
            AttackType = Str(attack, "type", "single"),
            SplashRadius = Num(attack, "splashRadius"),
            ProjectileSpeed = Num(attack, "projectileSpeed", 6),
            Levels = levels,
        };
    }

    public static EnemyDefinition ParseEnemy(JsonElement e)
    {
        var traits = new List<string>();
        if (e.TryGetProperty("traits", out var traitsElement) && traitsElement.ValueKind == JsonValueKind.Array)
        {
            foreach (var t in traitsElement.EnumerateArray())
            {
                var value = t.GetString();
                if (!string.IsNullOrEmpty(value)) traits.Add(value);
            }
        }

        return new EnemyDefinition
        {
            Id = Str(e, "id"),
            NameZh = Str(Prop(e, "name"), "zh"),
            NameEn = Str(Prop(e, "name"), "en"),
            Description = Str(e, "description"),
            Hp = Num(e, "hp"),
            Speed = Num(e, "speed"),
            Armor = Num(e, "armor"),
            Bounty = Num(e, "bounty"),
            Leak = Int(e, "leak", 1),
            Stealth = traits.Contains("stealth"),
            Traits = traits,
        };
    }

    public static MapDefinition ParseMap(string json)
    {
        using var doc = JsonDocument.Parse(json);
        var root = doc.RootElement;

        var width = Int(root, "width");
        var height = Int(root, "height");
        var tiles = new char[height, width];
        if (root.TryGetProperty("tiles", out var rows) && rows.ValueKind == JsonValueKind.Array)
        {
            var y = 0;
            foreach (var row in rows.EnumerateArray())
            {
                var text = row.GetString() ?? "";
                for (var x = 0; x < width && x < text.Length; x++)
                {
                    tiles[y, x] = text[x];
                }

                y++;
                if (y >= height) break;
            }
        }

        var paths = new Dictionary<string, PathRoute>(StringComparer.Ordinal);
        if (root.TryGetProperty("paths", out var pathsElement) && pathsElement.ValueKind == JsonValueKind.Object)
        {
            foreach (var entry in pathsElement.EnumerateObject())
            {
                var points = new List<GridPos>();
                foreach (var pt in entry.Value.EnumerateArray())
                {
                    points.Add(new GridPos(pt[0].GetInt32(), pt[1].GetInt32()));
                }

                paths[entry.Name] = new PathRoute(entry.Name, points);
            }
        }

        var gate = new GridPos(0, 0);
        if (root.TryGetProperty("gate", out var gateElement) && gateElement.ValueKind == JsonValueKind.Array)
        {
            gate = new GridPos(gateElement[0].GetInt32(), gateElement[1].GetInt32());
        }

        return new MapDefinition
        {
            Id = Str(root, "id"),
            NameZh = Str(Prop(root, "name"), "zh"),
            Width = width,
            Height = height,
            StartGold = Num(root, "startGold", 150),
            StartLife = Num(root, "startLife", 20),
            Tiles = tiles,
            Paths = paths,
            Gate = gate,
        };
    }

    public static WaveScript ParseWaveScript(string json)
    {
        using var doc = JsonDocument.Parse(json);
        var root = doc.RootElement;
        var waves = new List<WaveDefinition>();

        if (root.TryGetProperty("waves", out var wavesElement) && wavesElement.ValueKind == JsonValueKind.Array)
        {
            foreach (var wv in wavesElement.EnumerateArray())
            {
                var groups = new List<WaveGroup>();
                if (wv.TryGetProperty("groups", out var groupsElement) && groupsElement.ValueKind == JsonValueKind.Array)
                {
                    foreach (var g in groupsElement.EnumerateArray())
                    {
                        groups.Add(new WaveGroup
                        {
                            Enemy = Str(g, "enemy"),
                            Count = Int(g, "count"),
                            Interval = Num(g, "interval", 1),
                            Path = Str(g, "path", "main"),
                            Delay = Num(g, "delay"),
                        });
                    }
                }

                waves.Add(new WaveDefinition
                {
                    Id = Str(wv, "id"),
                    At = Num(wv, "at"),
                    Groups = groups,
                    RewardGold = Num(Prop(wv, "reward"), "gold"),
                });
            }
        }

        return new WaveScript
        {
            Id = Str(root, "id"),
            MapId = Str(root, "map"),
            NameZh = Str(Prop(root, "name"), "zh"),
            Waves = waves,
        };
    }

    // ---------------------------------------------------------------- JSON helpers

    private static JsonElement Prop(JsonElement e, string name) =>
        e.ValueKind == JsonValueKind.Object && e.TryGetProperty(name, out var value) ? value : default;

    private static string Str(JsonElement e, string name, string fallback = "") =>
        e.ValueKind == JsonValueKind.Object && e.TryGetProperty(name, out var value) &&
        value.ValueKind == JsonValueKind.String
            ? value.GetString() ?? fallback
            : fallback;

    private static double Num(JsonElement e, string name, double fallback = 0) =>
        e.ValueKind == JsonValueKind.Object && e.TryGetProperty(name, out var value) &&
        value.ValueKind == JsonValueKind.Number
            ? value.GetDouble()
            : fallback;

    private static int Int(JsonElement e, string name, int fallback = 0) =>
        e.ValueKind == JsonValueKind.Object && e.TryGetProperty(name, out var value) &&
        value.ValueKind == JsonValueKind.Number
            ? (int)Math.Round(value.GetDouble())
            : fallback;

    private static int? NullableInt(JsonElement e, string name)
    {
        if (e.ValueKind != JsonValueKind.Object || !e.TryGetProperty(name, out var value)) return null;
        return value.ValueKind == JsonValueKind.Number ? (int)Math.Round(value.GetDouble()) : null;
    }

    private static double? NullableNum(JsonElement e, string name)
    {
        if (e.ValueKind != JsonValueKind.Object || !e.TryGetProperty(name, out var value)) return null;
        return value.ValueKind == JsonValueKind.Number ? value.GetDouble() : null;
    }
}
