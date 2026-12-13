namespace BeaconWatch.Core;

/// <summary>伤害结算规则。集中在一处，便于平衡与测试。</summary>
public static class Combat
{
    /// <summary>无论护甲多高，一次命中至少造成 1 点伤害。</summary>
    public const double MinimumDamage = 1;

    /// <summary>范围伤害对边缘目标（非中心）的衰减。</summary>
    public const double SplashFalloff = 0.5;

    public static double EffectiveDamage(double raw, double armor) =>
        Math.Max(MinimumDamage, raw - armor);

    public static double SplashDamage(double raw, bool isCenter) =>
        isCenter ? raw : raw * SplashFalloff;
}
