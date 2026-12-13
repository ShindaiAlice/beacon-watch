# -*- coding: utf-8 -*-
"""路线 C：卡通风（王国保卫战式）64x64 自绘瓦片
特点：4x 超采样绘制 + LANCZOS 缩小 = 平滑圆润边缘（非像素风）
输出目录与路线 A 完全同名同结构，可在 Unity 中一键换肤：
  Assets/Art_Cartoon/Tiles/terrain/tile_grass_00.png ...
  Assets/Art_Cartoon/Tiles/unit/*.png
  Assets/Art_Cartoon/palette_cartoon.json
  tiles_64_cartoon_atlas.png      9 类地块
  tiles_64_cartoon_units.png      塔/敌人样张
"""
import os
import json
import math
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "..", "Assets", "Art_Cartoon")
TILE = 64
S = 4                      # 超采样倍数
W = TILE * S               # 256
LW = 3 * S                 # 描边宽度（最终约 3px）

# ---------------------------------------------------------------- 调色板
PAL = {
    "ink":        (42, 34, 48),      # 统一描边
    "ink_soft":   (70, 58, 74),
    "grass_mid":  (124, 176, 84),
    "grass_dark": (96, 148, 68),
    "grass_lit":  (160, 202, 106),
    "path_mid":   (214, 184, 138),
    "path_dark":  (186, 152, 108),
    "path_lit":   (236, 214, 178),
    "water_mid":  (86, 172, 214),
    "water_dark": (52, 126, 178),
    "water_lit":  (150, 214, 236),
    "bare_mid":   (198, 168, 118),
    "bare_dark":  (166, 134, 92),
    "bare_lit":   (224, 200, 158),
    "stone_mid":  (166, 164, 170),
    "stone_dark": (120, 118, 128),
    "stone_lit":  (206, 206, 212),
    "leaf_dark":  (46, 106, 62),
    "leaf_mid":   (74, 148, 82),
    "leaf_lit":   (112, 182, 100),
    "wood_mid":   (150, 104, 66),
    "wood_dark":  (112, 74, 46),
    "roof_mid":   (176, 68, 62),
    "roof_dark":  (132, 44, 44),
    "roof_lit":   (214, 104, 88),
    "gold":       (232, 190, 96),
    "snow":       (238, 240, 244),
    "cloth_red":  (196, 62, 54),
    "cloth_blue": (58, 92, 150),
}


def canvas():
    return Image.new("RGBA", (W, W), (0, 0, 0, 0))


def mix(c1, c2, t):
    """实色混色（Pillow 的 alpha fill 是直接覆盖而非合成，必须手算）"""
    return tuple(int(c1[i] * (1 - t) + c2[i] * t) for i in range(3))


def save(img, *parts):
    d = os.path.join(OUT, "Tiles", *parts)
    os.makedirs(os.path.dirname(d), exist_ok=True)
    img.resize((TILE, TILE), Image.LANCZOS).save(d)
    return d


def nn(img):
    """最近邻缩小，用于需要锐利边缘的部件（可选）"""
    return img.resize((TILE, TILE), Image.LANCZOS)


# ---------------------------------------------------------------- 地块
def bg_grass(seed=0):
    img = canvas()
    d = ImageDraw.Draw(img)
    base = mix(PAL["grass_mid"], PAL["grass_lit"], 0.18)
    d.rectangle([0, 0, W, W], fill=base)
    import random
    r = random.Random(seed)
    spot = mix(PAL["grass_mid"], PAL["grass_dark"], 0.42)
    for _ in range(16):
        x, y = r.randint(0, W), r.randint(0, W)
        rr = r.randint(20, 44)
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=spot)
    lit = mix(base, PAL["grass_lit"], 0.6)
    for _ in range(10):
        x, y = r.randint(0, W), r.randint(0, W)
        rr = r.randint(8, 18)
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=lit)
    return img


def tuft(d, x, y, s=1.0, col=None):
    col = col or PAL["grass_dark"]
    d.line([(x, y), (x - 6 * s, y - 12 * s)], fill=col, width=int(3 * s))
    d.line([(x + 6 * s, y), (x + 10 * s, y - 14 * s)], fill=col, width=int(3 * s))
    d.line([(x + 1 * s, y), (x + 2 * s, y - 16 * s)], fill=col, width=int(3 * s))


def tile_grass(variant=0):
    img = bg_grass(variant)
    d = ImageDraw.Draw(img)
    import random
    r = random.Random(100 + variant)
    for _ in range(7):
        tuft(d, r.randint(20, W - 20), r.randint(40, W - 10), r.uniform(0.9, 1.4))
    return img


def tile_path(variant=0):
    img = canvas()
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, W], fill=PAL["path_mid"])
    import random
    r = random.Random(200 + variant)
    shade = mix(PAL["path_mid"], PAL["path_dark"], 0.45)
    for _ in range(13):
        x, y = r.randint(0, W), r.randint(0, W)
        rr = r.randint(18, 40)
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=shade)
    # 圆润石子（浅色 + 同色系描边，避免"气泡"感）
    for _ in range(6):
        x, y = r.randint(18, W - 18), r.randint(18, W - 18)
        rr = r.randint(11, 17)
        d.ellipse([x - rr, y - rr, x + rr, y + rr],
                  fill=PAL["path_lit"], outline=PAL["path_dark"], width=3)
    return img


def tile_water(variant=0):
    img = canvas()
    d = ImageDraw.Draw(img)
    for y in range(W):
        t = y / W
        c = mix(PAL["water_mid"], PAL["water_dark"], t)
        d.line([(0, y), (W, y)], fill=c)
    for k, y in enumerate((int(W * 0.28), int(W * 0.54), int(W * 0.8))):
        off = (variant * 34 + k * 40) % 120
        for x0 in range(-W, W * 2, 100):
            bx = x0 + off
            d.arc([bx, y - 16, bx + 64, y + 16], 200, 340,
                  fill=PAL["snow"], width=9)
    return img


def tile_bare(variant=0):
    img = canvas()
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, W], fill=PAL["bare_mid"])
    import random
    r = random.Random(300 + variant)
    shade = mix(PAL["bare_mid"], PAL["bare_dark"], 0.45)
    for _ in range(12):
        x, y = r.randint(0, W), r.randint(0, W)
        rr = r.randint(20, 44)
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=shade)
    for _ in range(12):
        x, y = r.randint(10, W - 10), r.randint(10, W - 10)
        rr = r.randint(3, 7)
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=PAL["bare_lit"])
    return img


def tile_forest(variant=0):
    """合并轮廓画法：先用墨色画放大版轮廓，再填色，最后加高光"""
    img = tile_grass(variant)
    d = ImageDraw.Draw(img)
    cx, cy = W // 2, W // 2 + 14
    # 树干
    d.rounded_rectangle([cx - 11, cy + 4, cx + 11, W - 2], radius=8,
                        fill=PAL["wood_mid"], outline=PAL["ink"], width=LW)
    blobs = [(-32, -36, 30), (30, -40, 28), (0, -58, 32),
             (-14, -18, 26), (22, -16, 24)]
    for dx, dy, rr in blobs:            # 轮廓层
        d.ellipse([cx + dx - rr - LW, cy + dy - rr - LW,
                   cx + dx + rr + LW, cy + dy + rr + LW], fill=PAL["ink"])
    for dx, dy, rr in blobs:            # 填充层
        d.ellipse([cx + dx - rr, cy + dy - rr,
                   cx + dx + rr, cy + dy + rr], fill=PAL["leaf_mid"])
    # 暗部（左下）
    for dx, dy, rr in blobs:
        d.ellipse([cx + dx - rr, cy + dy + rr * 0.1,
                   cx + dx + rr * 0.9, cy + dy + rr],
                  fill=mix(PAL["leaf_mid"], PAL["leaf_dark"], 0.55))
    # 高光（右上）
    for dx, dy, rr in blobs[:3]:
        d.ellipse([cx + dx - rr * 0.1, cy + dy - rr * 0.85,
                   cx + dx + rr * 0.6, cy + dy - rr * 0.2],
                  fill=PAL["leaf_lit"])
    return img


def tile_mountain(variant=0):
    img = tile_grass(variant)
    d = ImageDraw.Draw(img)
    peak = [(14, W - 8), (W // 2, 18), (W - 12, W - 8)]
    d.line(peak + [peak[0]], fill=PAL["ink"], width=LW + 10, joint="curve")
    d.polygon(peak, fill=PAL["stone_mid"])
    d.polygon([(W // 2, 18), (W // 2 + 10, W - 8), (W - 12, W - 8)],
              fill=mix(PAL["stone_mid"], PAL["stone_dark"], 0.55))
    # 山脊线
    d.line([(W // 2, 20), (W // 2 - 22, W // 2 + 14), (W // 2 - 36, W - 12)],
           fill=mix(PAL["stone_mid"], PAL["stone_lit"], 0.6), width=6)
    # 雪帽
    snow = [(W // 2 - 30, 66), (W // 2, 20), (W // 2 + 30, 66),
            (W // 2 + 14, 58), (W // 2, 70), (W // 2 - 14, 58)]
    d.polygon(snow, fill=PAL["snow"], outline=PAL["ink"])
    d.line([(W // 2, 20), (W // 2 + 30, 66)], fill=PAL["ink"], width=6)
    d.line([(W // 2, 20), (W // 2 - 30, 66)], fill=PAL["ink"], width=6)
    return img


def tile_gate(variant=0):
    """永昌堡东门：石砖城墙 + 朱漆门 + 中式卷棚顶"""
    img = canvas()
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, W], fill=PAL["stone_mid"])
    # 砖缝
    for y in range(0, W, 26):
        d.line([(0, y), (W, y)], fill=PAL["stone_dark"], width=3)
        off = 0 if (y // 26) % 2 == 0 else 30
        for x in range(off, W, 60):
            d.line([(x, y), (x, y + 26)], fill=PAL["stone_dark"], width=3)
    # 门洞
    d.rounded_rectangle([W * 0.22, W * 0.34, W * 0.78, W],
                        radius=26, fill=PAL["ink"])
    d.rounded_rectangle([W * 0.26, W * 0.40, W * 0.74, W],
                        radius=22, fill=PAL["roof_dark"], outline=PAL["ink"], width=LW)
    # 门钉
    for i in range(3):
        for j in range(3):
            x = W * 0.32 + i * W * 0.18
            y = W * 0.52 + j * W * 0.15
            d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=PAL["gold"])
    # 中式屋檐（卷棚）
    d.polygon([(W * 0.06, W * 0.34), (W * 0.5, W * 0.14),
               (W * 0.94, W * 0.34), (W * 0.86, W * 0.38),
               (W * 0.5, W * 0.22), (W * 0.14, W * 0.38)],
              fill=PAL["roof_mid"], outline=PAL["ink"])
    d.line([(W * 0.06, W * 0.34), (W * 0.5, W * 0.14), (W * 0.94, W * 0.34)],
           fill=PAL["ink"], width=LW, joint="curve")
    # 屋檐高光
    d.line([(W * 0.18, W * 0.33), (W * 0.5, W * 0.19)], fill=PAL["roof_lit"], width=6)
    return img


def tile_spawn(variant=0):
    """敌人出生点：草地 + 倭寇营帐 + 旗"""
    img = tile_grass(variant)
    d = ImageDraw.Draw(img)
    # 帐篷主体
    d.polygon([(W * 0.5, W * 0.12), (W * 0.86, W * 0.86), (W * 0.14, W * 0.86)],
              fill=PAL["cloth_red"], outline=PAL["ink"])
    d.line([(W * 0.5, W * 0.12), (W * 0.86, W * 0.86)], fill=PAL["ink"], width=LW)
    d.line([(W * 0.5, W * 0.12), (W * 0.14, W * 0.86)], fill=PAL["ink"], width=LW)
    # 门帘
    d.polygon([(W * 0.5, W * 0.34), (W * 0.63, W * 0.86), (W * 0.37, W * 0.86)],
              fill=(120, 34, 34))
    # 顶部小旗
    d.line([(W * 0.5, W * 0.12), (W * 0.5, W * 0.02)], fill=PAL["ink"], width=6)
    d.polygon([(W * 0.5, W * 0.02), (W * 0.72, W * 0.08), (W * 0.5, W * 0.14)],
              fill=PAL["gold"], outline=PAL["ink"])
    return img


def tile_landmark(variant=0):
    """地标：草地 + 旗杆 + 飘旗（旗面可分离，此处合并版）"""
    img = tile_grass(variant)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([W * 0.46, W * 0.18, W * 0.54, W * 0.92], radius=6,
                        fill=PAL["wood_mid"], outline=PAL["ink"], width=LW)
    # 飘旗（波浪）
    pts = []
    for i in range(11):
        t = i / 10
        pts.append((W * 0.54 + t * W * 0.32, W * 0.24 + math.sin(t * 5) * 8))
    for i in range(10, -1, -1):
        t = i / 10
        pts.append((W * 0.54 + t * W * 0.32, W * 0.46 + math.sin(t * 5) * 8))
    d.polygon(pts, fill=PAL["cloth_red"], outline=PAL["ink"])
    d.line(pts[:11], fill=PAL["ink"], width=LW)
    # 基座
    d.ellipse([W * 0.36, W * 0.86, W * 0.64, W * 0.98], fill=PAL["stone_dark"],
              outline=PAL["ink"], width=LW)
    return img


# ---------------------------------------------------------------- 单位
def unit_arrow_tower(level=1):
    """箭塔：木塔身 + 茅草顶 + 箭孔"""
    img = canvas()
    d = ImageDraw.Draw(img)
    # 投影
    d.ellipse([W * 0.18, W * 0.78, W * 0.82, W * 0.96], fill=(0, 0, 0, 60))
    # 塔身
    body_top = W * 0.42
    d.rounded_rectangle([W * 0.3, body_top, W * 0.7, W * 0.88], radius=10,
                        fill=PAL["wood_mid"], outline=PAL["ink"], width=LW)
    # 木板横纹
    for i in range(3):
        y = body_top + 20 + i * 26
        d.line([(W * 0.32, y), (W * 0.68, y)], fill=PAL["wood_dark"], width=5)
    # 箭孔
    d.rounded_rectangle([W * 0.42, W * 0.52, W * 0.58, W * 0.62], radius=4,
                        fill=PAL["ink"])
    # 观景台
    d.rounded_rectangle([W * 0.22, W * 0.34, W * 0.78, W * 0.46], radius=8,
                        fill=PAL["wood_dark"], outline=PAL["ink"], width=LW)
    # 茅草顶
    d.polygon([(W * 0.5, W * 0.08), (W * 0.84, W * 0.36), (W * 0.16, W * 0.36)],
              fill=PAL["gold"], outline=PAL["ink"])
    d.line([(W * 0.5, W * 0.08), (W * 0.84, W * 0.36)], fill=PAL["ink"], width=LW)
    d.line([(W * 0.5, W * 0.08), (W * 0.16, W * 0.36)], fill=PAL["ink"], width=LW)
    # 顶旗
    d.line([(W * 0.5, W * 0.08), (W * 0.5, W * 0.0)], fill=PAL["ink"], width=5)
    if level >= 2:
        d.rounded_rectangle([W * 0.16, W * 0.46, W * 0.84, W * 0.5], radius=4,
                            fill=PAL["gold"], outline=PAL["ink"], width=3)
    if level >= 3:
        # 三级加装饰箭袋/金边
        d.ellipse([W * 0.44, W * 0.14, W * 0.56, W * 0.24], fill=PAL["cloth_blue"],
                  outline=PAL["ink"], width=3)
    return img


def unit_gun_tower():
    """火器塔：石砌 + 铁炮口"""
    img = canvas()
    d = ImageDraw.Draw(img)
    d.ellipse([W * 0.14, W * 0.76, W * 0.86, W * 0.98], fill=(0, 0, 0, 60))
    # 石塔身
    d.rounded_rectangle([W * 0.26, W * 0.3, W * 0.74, W * 0.9], radius=12,
                        fill=PAL["stone_mid"], outline=PAL["ink"], width=LW)
    # 砖纹
    for i, y in enumerate((W * 0.46, W * 0.62, W * 0.78)):
        d.line([(W * 0.28, y), (W * 0.72, y)], fill=PAL["stone_dark"], width=5)
    # 雉堞
    for i in range(4):
        x = W * 0.28 + i * W * 0.13
        d.rectangle([x, W * 0.22, x + W * 0.08, W * 0.32],
                    fill=PAL["stone_lit"], outline=PAL["ink"], width=4)
    # 炮口
    d.rounded_rectangle([W * 0.44, W * 0.5, W * 0.56, W * 0.66], radius=6, fill=PAL["ink"])
    d.ellipse([W * 0.45, W * 0.52, W * 0.55, W * 0.62], fill=(30, 30, 34))
    return img


def unit_catapult():
    """投石塔：木架 + 石弹"""
    img = canvas()
    d = ImageDraw.Draw(img)
    d.ellipse([W * 0.12, W * 0.78, W * 0.88, W * 0.98], fill=(0, 0, 0, 60))
    # 底座
    d.rounded_rectangle([W * 0.24, W * 0.74, W * 0.76, W * 0.9], radius=8,
                        fill=PAL["wood_dark"], outline=PAL["ink"], width=LW)
    # 支腿
    d.line([(W * 0.34, W * 0.78), (W * 0.46, W * 0.4)], fill=PAL["wood_mid"], width=12)
    d.line([(W * 0.66, W * 0.78), (W * 0.54, W * 0.4)], fill=PAL["wood_mid"], width=12)
    # 抛臂
    d.line([(W * 0.3, W * 0.34), (W * 0.72, W * 0.5)], fill=PAL["wood_mid"], width=11)
    # 石弹
    d.ellipse([W * 0.62, W * 0.34, W * 0.82, W * 0.54], fill=PAL["stone_mid"],
              outline=PAL["ink"], width=LW)
    d.ellipse([W * 0.66, W * 0.38, W * 0.74, W * 0.44], fill=PAL["stone_lit"])
    return img


def unit_samurai(kind="normal"):
    """倭寇（顶视）：双脚 + 梯形身 + 肩 + 斗笠 + 刀"""
    img = canvas()
    d = ImageDraw.Draw(img)
    body = {"normal": PAL["cloth_red"], "armor": PAL["stone_dark"],
            "vanguard": PAL["cloth_blue"]}[kind]
    skin = (226, 190, 154)
    # 投影
    d.ellipse([W * 0.26, W * 0.8, W * 0.74, W * 0.94], fill=(30, 30, 40, 140))
    # 双脚
    for dx in (-0.14, 0.14):
        d.ellipse([W * (0.5 + dx) - 9, W * 0.78, W * (0.5 + dx) + 9, W * 0.88],
                  fill=PAL["ink"])
    # 身体（肩宽腰窄的梯形）
    d.polygon([(W * 0.3, W * 0.46), (W * 0.7, W * 0.46),
               (W * 0.64, W * 0.82), (W * 0.36, W * 0.82)],
              fill=body, outline=PAL["ink"])
    d.line([(W * 0.3, W * 0.46), (W * 0.7, W * 0.46), (W * 0.64, W * 0.82),
            (W * 0.36, W * 0.82), (W * 0.3, W * 0.46)],
           fill=PAL["ink"], width=LW, joint="curve")
    # 手臂
    for dx in (-1, 1):
        x = W * 0.5 + dx * W * 0.245
        d.line([(x, W * 0.5), (x + dx * W * 0.04, W * 0.66)],
               fill=body, width=16)
        d.line([(x, W * 0.5), (x + dx * W * 0.04, W * 0.66)],
               fill=PAL["ink"], width=3)
    # 手
    d.ellipse([W * 0.66, W * 0.62, W * 0.78, W * 0.74], fill=skin,
              outline=PAL["ink"], width=3)
    # 刀：深色柄 + 白色刃
    d.line([(W * 0.72, W * 0.68), (W * 0.9, W * 0.34)], fill=PAL["ink"], width=14)
    d.line([(W * 0.72, W * 0.68), (W * 0.9, W * 0.34)], fill=PAL["stone_lit"], width=7)
    # 斗笠（比身体窄，露出肩膀）
    hat_r = W * 0.175
    hx, hy = W * 0.5, W * 0.33
    d.ellipse([hx - hat_r - LW, hy - hat_r * 0.86 - LW,
               hx + hat_r + LW, hy + hat_r * 0.86 + LW], fill=PAL["ink"])
    d.ellipse([hx - hat_r, hy - hat_r * 0.86, hx + hat_r, hy + hat_r * 0.86],
              fill=PAL["bare_mid"])
    d.arc([hx - hat_r * 0.9, hy - hat_r * 0.5, hx + hat_r * 0.9, hy + hat_r * 0.6],
          200, 340, fill=PAL["bare_dark"], width=6)
    d.ellipse([hx - 7, hy - 24, hx + 7, hy - 10], fill=PAL["bare_lit"])
    # 帽缨
    d.ellipse([hx - 5, hy - 34, hx + 5, hy - 24], fill=PAL["ink"])
    if kind == "armor":
        for dx in (-1, 1):   # 肩甲
            d.ellipse([W * (0.5 + dx * 0.22) - 16, W * 0.44, W * (0.5 + dx * 0.22) + 16, W * 0.6],
                      fill=PAL["stone_lit"], outline=PAL["ink"], width=4)
        d.line([(W * 0.4, W * 0.62), (W * 0.6, W * 0.62)], fill=PAL["gold"], width=5)
    if kind == "vanguard":
        d.line([(hx, hy - 30), (hx, hy - 46)], fill=PAL["ink"], width=5)
        d.ellipse([hx - 8, hy - 56, hx + 8, hy - 40], fill=PAL["gold"],
                  outline=PAL["ink"], width=3)
    return img


def unit_militia():
    """民兵：脚下绿色标记 + 简易人形 + 草叉（系统.pdf 要求底部绿色标记）"""
    img = canvas()
    d = ImageDraw.Draw(img)
    skin = (226, 190, 154)
    # 绿色标记（脚下小椭圆，不占满格）
    d.ellipse([W * 0.26, W * 0.8, W * 0.74, W * 0.94], fill=(74, 196, 110))
    d.ellipse([W * 0.26, W * 0.8, W * 0.74, W * 0.94], outline=(40, 140, 76), width=5)
    # 身体
    d.polygon([(W * 0.34, W * 0.46), (W * 0.66, W * 0.46),
               (W * 0.62, W * 0.82), (W * 0.38, W * 0.82)],
              fill=PAL["bare_mid"], outline=PAL["ink"])
    d.line([(W * 0.34, W * 0.46), (W * 0.66, W * 0.46), (W * 0.62, W * 0.82),
            (W * 0.38, W * 0.82), (W * 0.34, W * 0.46)],
           fill=PAL["ink"], width=LW, joint="curve")
    # 头
    d.ellipse([W * 0.38, W * 0.2, W * 0.62, W * 0.46], fill=skin,
              outline=PAL["ink"], width=LW)
    # 头巾
    d.arc([W * 0.37, W * 0.18, W * 0.63, W * 0.4], 190, 350,
          fill=PAL["cloth_blue"], width=9)
    # 草叉
    d.line([(W * 0.76, W * 0.78), (W * 0.86, W * 0.22)], fill=PAL["wood_dark"], width=8)
    d.line([(W * 0.8, W * 0.22), (W * 0.9, W * 0.18)], fill=PAL["stone_lit"], width=4)
    return img


# ---------------------------------------------------------------- 输出
GROUPS_TERRAIN = [
    ("草地", [("tile_grass_00.png", lambda: tile_grass(0)),
              ("tile_grass_01.png", lambda: tile_grass(1)),
              ("tile_grass_02.png", lambda: tile_grass(2))]),
    ("路径", [("tile_path_00.png", lambda: tile_path(0)),
              ("tile_path_01.png", lambda: tile_path(1))]),
    ("水地", [("tile_water_00.png", lambda: tile_water(0)),
              ("tile_water_01.png", lambda: tile_water(1))]),
    ("裸地", [("tile_bare_00.png", lambda: tile_bare(0)),
              ("tile_bare_01.png", lambda: tile_bare(1))]),
    ("树林", [("tile_forest_00.png", lambda: tile_forest(0))]),
    ("山地", [("tile_mountain_00.png", lambda: tile_mountain(0))]),
    ("门口", [("tile_gate_00.png", lambda: tile_gate(0))]),
    ("出生点", [("tile_spawn_00.png", lambda: tile_spawn(0))]),
    ("地标", [("tile_landmark_00.png", lambda: tile_landmark(0))]),
]

GROUPS_UNIT = [
    ("箭塔 Lv1", "unit_arrow_tower_lv1.png", lambda: unit_arrow_tower(1)),
    ("箭塔 Lv3", "unit_arrow_tower_lv3.png", lambda: unit_arrow_tower(3)),
    ("火器塔", "unit_gun_tower.png", lambda: unit_gun_tower()),
    ("投石塔", "unit_catapult.png", lambda: unit_catapult()),
    ("倭寇", "unit_samurai_normal.png", lambda: unit_samurai("normal")),
    ("重甲", "unit_samurai_armor.png", lambda: unit_samurai("armor")),
    ("先锋", "unit_samurai_vanguard.png", lambda: unit_samurai("vanguard")),
    ("民兵", "unit_militia.png", lambda: unit_militia()),
]


def _font(size=14):
    for p in (r"C:\Windows\Fonts\msyh.ttc", r"C:\Windows\Fonts\simhei.ttf"):
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


def sheet(items, cols, title, outname, label_h=26, scale=2):
    rows = (len(items) + cols - 1) // cols
    cell = TILE * scale
    pad = 10
    lab = 96
    w = lab + cols * (cell + pad) + pad
    h = pad + rows * (cell + pad + label_h) + 40
    img = Image.new("RGB", (w, h), (30, 30, 34))
    d = ImageDraw.Draw(img)
    f = _font(14)
    fs = _font(12)
    for i, (name, im) in enumerate(items):
        r, c = divmod(i, cols)
        x = lab + pad + c * (cell + pad)
        y = pad + r * (cell + pad + label_h)
        big = im.resize((cell, cell), Image.LANCZOS)
        img.paste(big, (x, y), big)
        d.rectangle([x, y, x + cell - 1, y + cell - 1], outline=(80, 80, 90))
        d.text((x + 3, y + cell + 4), name, fill=(225, 225, 230), font=fs)
    d.text((8, 8), title, fill=(255, 220, 140), font=f)
    d.text((8, h - 26), "路线C 卡通风自绘 · 4× 超采样 + LANCZOS 缩放到 64×64 · 统一描边 3px",
           fill=(180, 180, 188), font=fs)
    img.save(os.path.join(ROOT, outname))
    print("sheet ->", outname)


def main():
    terrain_items = []
    for gname, lst in GROUPS_TERRAIN:
        for fname, fn in lst:
            im = fn()
            save(im, "terrain", fname)
            terrain_items.append(("%s %s" % (gname, fname.replace("tile_", "").replace(".png", "")), im))
    unit_items = []
    for label, fname, fn in GROUPS_UNIT:
        im = fn()
        save(im, "unit", fname)
        unit_items.append((label, im))
    sheet(terrain_items, 4, "路线C · 地块瓦片（64×64 卡通风）", "tiles_64_cartoon_atlas.png")
    sheet(unit_items, 4, "路线C · 塔防与倭寇（64×64 卡通风）", "tiles_64_cartoon_units.png")

    with open(os.path.join(OUT, "palette_cartoon.json"), "w", encoding="utf-8") as f:
        json.dump({k: "#%02X%02X%02X" % v for k, v in PAL.items()}, f,
                  ensure_ascii=False, indent=2)
    print("cartoon done")


if __name__ == "__main__":
    main()
