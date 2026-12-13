# -*- coding: utf-8 -*-
"""路线 A：原生 64px 现成包落地
输入: _source/seamless-64px-rpg-tiles-1.1.0, _source/top-down-rpg-assets-1.1.0
输出:
  Assets/Art/Tiles/{terrain,object,minimap}/*.png   按项目命名重命名后的瓦片
  Assets/Art/Tiles/_mapping.csv                     资产映射表
  CREDITS.md                                        署名文件
  路线A_示例关卡.png                                 16x10 拼接验收图
  路线A_图集预览.png                                 分类总览
"""
import os
import csv
import shutil
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "_source")
TIL = os.path.join(SRC, "seamless-64px-rpg-tiles-1.1.0")
OBJ = os.path.join(SRC, "top-down-rpg-assets-1.1.0")
DEST = os.path.join(ROOT, "..", "Assets", "Art", "Tiles")
TILE = 64

# (项目资产名, 目标子目录, 目标文件名, 源包, 源文件名, 用途说明)
MAP = [
    # ---------------- 地形：草地
    ("地块-草地", "terrain", "tile_grass_00.png", "T", "grass", "基底草地"),
    ("地块-草地", "terrain", "tile_grass_01.png", "T", "grass dry", "干草变体"),
    ("地块-草地", "terrain", "tile_grass_02.png", "T", "junglegrass", "深草变体"),
    ("地块-草地", "terrain", "tile_grass_03.png", "T", "yellow grass", "黄草变体（秋季关）"),
    ("地块-草地", "terrain", "tile_grass_04.png", "T", "map tile grass", "整块草地图标（小地图/缩略）"),
    # ---------------- 地形：路径
    ("地块-路径", "terrain", "tile_path_00.png", "T", "path", "主路面"),
    ("地块-路径", "terrain", "tile_path_01.png", "T", "path2", "路面变体"),
    ("地块-路径", "terrain", "tile_path_02.png", "T", "construction path", "在建路面（施工态）"),
    ("地块-路径", "terrain", "tile_path_03.png", "T", "woodpath", "木栈道（城内段）"),
    ("地块-路径", "terrain", "tile_path_04.png", "T", "pebbles", "碎石路变体"),
    # ---------------- 地形：水
    ("地块-水地", "terrain", "tile_water_00.png", "T", "water", "护城河水面"),
    ("地块-水地", "terrain", "tile_water_01.png", "T", "shallowwater", "浅水/岸边"),
    ("地块-水地", "terrain", "tile_water_02.png", "T", "ocean", "深水"),
    ("地块-水地", "terrain", "tile_water_03.png", "T", "lilypad", "荷叶点缀"),
    # ---------------- 地形：裸地（可建）
    ("地块-裸地", "terrain", "tile_bare_00.png", "T", "dryland", "可建基底裸地"),
    ("地块-裸地", "terrain", "tile_bare_01.png", "T", "mud", "湿土变体"),
    ("地块-裸地", "terrain", "tile_bare_02.png", "T", "gravel", "碎石地"),
    ("地块-裸地", "terrain", "tile_bare_03.png", "T", "farmland", "农田（村民区）"),
    ("地块-裸地", "terrain", "tile_bare_04.png", "T", "stone tile", "石砖地面（城内）"),
    # ---------------- 地形：树林
    ("地块-树林", "terrain", "tile_forest_00.png", "T", "map tile forest", "成片树林地块"),
    ("地块-树林", "terrain", "tile_forest_01.png", "T", "taiga", "针叶林地面"),
    ("地块-树林", "terrain", "tile_forest_02.png", "T", "thornfloor", "荆棘地"),
    # ---------------- 地形：山地
    ("地块-山地", "terrain", "tile_mountain_00.png", "T", "map tile mountain", "成片山地地块"),
    ("地块-山地", "terrain", "tile_mountain_01.png", "T", "cliff", "崖壁"),
    ("地块-山地", "terrain", "tile_mountain_02.png", "T", "granite cliff", "花岗岩崖"),
    # ---------------- 城墙/城内地块（门口区）
    ("地块-门口", "terrain", "tile_wall_h.png", "T", "map tile city", "城墙内地块（暂代门口底）"),
    ("地块-门口", "object", "obj_wall_h.png", "O", "wall horisontal", "横向城墙"),
    ("地块-门口", "object", "obj_wall_v.png", "O", "wall vertical", "纵向城墙"),
    # ---------------- 物件：树
    ("地块-树林", "object", "obj_tree_pine_a.png", "O", "pine", "松树"),
    ("地块-树林", "object", "obj_tree_pine_b.png", "O", "red pine", "红松（可作秋色）"),
    ("地块-树林", "object", "obj_tree_cedar.png", "O", "cedar", "杉树"),
    ("地块-树林", "object", "obj_tree_broad_a.png", "O", "tree apr", "阔叶树"),
    ("地块-树林", "object", "obj_tree_willow.png", "O", "willow apr", "柳树（水边）"),
    ("地块-树林", "object", "obj_tree_tall.png", "O", "tall tree apr", "高树（可作古树）"),
    # ---------------- 物件：敌人出生点（营寨）
    ("地块-敌人出生点", "object", "obj_spawn_tent.png", "O", "tent", "倭寇营帐"),
    ("地块-敌人出生点", "object", "obj_spawn_tent2.png", "O", "tent 2", "营帐变体"),
    ("地块-敌人出生点", "object", "obj_spawn_campfire.png", "O", "campfire", "营火"),
    ("地块-敌人出生点", "object", "obj_spawn_smoke.png", "O", "smoke signal", "烽烟（标题/开局氛围）"),
    # ---------------- 物件：村民/中立建筑
    ("中立建筑-村民的房子", "object", "obj_house_villager.png", "O", "house", "村民房子"),
    ("中立建筑-村民的房子", "object", "obj_house_villager2.png", "O", "house2", "村民房子变体"),
    ("中立建筑-村民的房子", "object", "obj_workshop.png", "O", "workshop", "作坊（可作塔基底）"),
    ("中立建筑-村民的房子", "object", "obj_windmill.png", "O", "windmill", "风车（远景/装饰）"),
    ("中立建筑-村民的房子", "object", "obj_shop.png", "O", "shop", "商铺（装饰）"),
    # ---------------- 物件：建造中状态
    ("塔防-建造中", "object", "obj_building_constructing.png", "O", "constructing building 1", "建造中建筑"),
    ("塔防-建造中", "object", "obj_building_foundation.png", "O", "constructing building foundation", "地基（建造第一帧）"),
    # ---------------- 物件：石块/装饰
    ("地块-山地", "object", "obj_boulder_a.png", "O", "boulder", "巨石"),
    ("地块-山地", "object", "obj_boulder_b.png", "O", "cracked boulder", "裂石"),
    ("地块-裸地", "object", "obj_stone.png", "O", "stone", "小石"),
    ("地块-地标", "object", "obj_sign.png", "O", "sign", "路牌（地标占位）"),
    # ---------------- 小地图
    ("小地图", "minimap", "mm_grass.png", "T", "map tile grass", "小地图-草"),
    ("小地图", "minimap", "mm_forest.png", "T", "map tile forest", "小地图-林"),
    ("小地图", "minimap", "mm_mountain.png", "T", "map tile mountain", "小地图-山"),
    ("小地图", "minimap", "mm_ocean.png", "T", "map tile ocean", "小地图-水"),
    ("小地图", "minimap", "mm_sand.png", "T", "map tile sand", "小地图-沙"),
    ("小地图", "minimap", "mm_city.png", "T", "map tile city", "小地图-城"),
]


def find(name, pkg):
    base = TIL if pkg == "T" else OBJ
    for dp, _dn, fs in os.walk(base):
        for f in fs:
            if f.lower() == name.lower() + ".png":
                return os.path.join(dp, f)
    return None


def stage():
    for sub in ("terrain", "object", "minimap"):
        os.makedirs(os.path.join(DEST, sub), exist_ok=True)
    rows, missing = [], []
    for asset, sub, outname, pkg, src, note in MAP:
        p = find(src, pkg)
        if not p:
            missing.append(src)
            continue
        dst = os.path.join(DEST, sub, outname)
        shutil.copy2(p, dst)
        w, h = Image.open(dst).size
        rows.append([asset, sub, outname, os.path.basename(src) + ".png",
                     "%dx%d" % (w, h), note])
    with open(os.path.join(DEST, "_mapping.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["项目资产", "子目录", "项目文件名", "源文件名", "尺寸", "用途"])
        w.writerows(rows)
    print("staged %d files, missing %d %s" % (len(rows), len(missing), missing))
    return rows


def _font(size=13):
    for p in (r"C:\Windows\Fonts\msyh.ttc", r"C:\Windows\Fonts\simhei.ttf"):
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


LAYOUT_W, LAYOUT_H = 16, 10


def build_sample():
    """用归位后的瓦片拼 16x10 示例关卡（v2：修正房子占位与门/墙的处理）"""
    def T(n):
        return Image.open(os.path.join(DEST, "terrain", n)).convert("RGBA")

    def O(n):
        return Image.open(os.path.join(DEST, "object", n)).convert("RGBA")

    canvas = Image.new("RGBA", (LAYOUT_W * TILE, LAYOUT_H * TILE), (0, 0, 0, 255))

    # 1) 底：草地
    grass = T("tile_grass_00.png")
    grass_alt = T("tile_grass_02.png")
    for y in range(LAYOUT_H):
        for x in range(LAYOUT_W):
            canvas.alpha_composite(grass if (x + y) % 3 else grass_alt,
                                   (x * TILE, y * TILE))

    # 2) 水：最底行护城河
    water = T("tile_water_00.png")
    edge = T("tile_water_01.png")
    for x in range(LAYOUT_W):
        canvas.alpha_composite(water, (x * TILE, 9 * TILE))
    canvas.alpha_composite(edge, (0, 9 * TILE))
    canvas.alpha_composite(edge, ((LAYOUT_W - 1) * TILE, 9 * TILE))

    # 3) 路径：横向主路 y=5，支路 x=5 向上，再 y=3 向右
    path = T("tile_path_00.png")
    pathb = T("tile_path_01.png")
    for x in range(0, 11):
        canvas.alpha_composite(path if x % 2 == 0 else pathb, (x * TILE, 5 * TILE))
    for y in range(3, 5):
        canvas.alpha_composite(path, (5 * TILE, y * TILE))
    for x in range(6, 9):
        canvas.alpha_composite(pathb, (x * TILE, 3 * TILE))

    # 4) 树林：地块 + 树 overlay
    forest = T("tile_forest_00.png")
    for (x, y) in [(1, 1), (2, 1), (1, 2), (13, 1)]:
        canvas.alpha_composite(forest, (x * TILE, y * TILE))
    tree = O("obj_tree_pine_a.png")
    canvas.alpha_composite(tree, (2 * TILE, 2 * TILE))
    canvas.alpha_composite(O("obj_tree_pine_b.png"), (13 * TILE, 2 * TILE))

    # 5) 山地
    mtn = T("tile_mountain_00.png")
    for (x, y) in [(14, 1), (15, 1), (15, 2)]:
        canvas.alpha_composite(mtn, (x * TILE, y * TILE))

    # 6) 裸地（可建塔位）
    bare = T("tile_bare_00.png")
    for (x, y) in [(3, 4), (4, 4), (8, 4), (9, 4), (3, 6), (8, 6), (9, 6)]:
        canvas.alpha_composite(bare, (x * TILE, y * TILE))

    # 7) 城内（门口以西）：石砖地块，门本身待自绘
    city = T("tile_wall_h.png")
    for (x, y) in [(12, 4), (13, 4), (12, 5), (13, 5), (12, 6), (13, 6)]:
        canvas.alpha_composite(city, (x * TILE, y * TILE))

    # 8) 敌人出生点（营寨）
    canvas.alpha_composite(O("obj_spawn_tent.png"), (0 * TILE, 4 * TILE))
    canvas.alpha_composite(O("obj_spawn_campfire.png"), (1 * TILE, 3 * TILE))

    # 9) 村民房子（256x192 = 占 4x3 格）—— 放在空地，避免压路径
    house = O("obj_house_villager.png")
    canvas.alpha_composite(house, (2 * TILE, 6 * TILE))

    # 10) 建造中状态（地基）
    canvas.alpha_composite(O("obj_building_foundation.png"), (3 * TILE, 4 * TILE))

    # 11) 烽烟（标题氛围）
    canvas.alpha_composite(O("obj_spawn_smoke.png"), (15 * TILE, 0 * TILE))

    # 12) 网格 + 门位虚线标注
    out = Image.new("RGB", (canvas.width, canvas.height + 46), (26, 26, 30))
    out.paste(canvas, (0, 0), canvas)
    d = ImageDraw.Draw(out)
    for x in range(LAYOUT_W + 1):
        d.line([(x * TILE, 0), (x * TILE, LAYOUT_H * TILE)], fill=(0, 0, 0), width=1)
    for y in range(LAYOUT_H + 1):
        d.line([(0, y * TILE), (LAYOUT_W * TILE, y * TILE)], fill=(0, 0, 0), width=1)

    # 门位虚线框（14,5）—— 待自绘永昌堡东门
    gx, gy = 14 * TILE, 5 * TILE
    for i in range(0, TILE, 8):
        d.line([(gx + i, gy), (gx + min(i + 4, TILE), gy)], fill=(255, 90, 90), width=2)
        d.line([(gx + i, gy + TILE - 1), (gx + min(i + 4, TILE), gy + TILE - 1)],
               fill=(255, 90, 90), width=2)
        d.line([(gx, gy + i), (gx, gy + min(i + 4, TILE))], fill=(255, 90, 90), width=2)
        d.line([(gx + TILE - 1, gy + i), (gx + TILE - 1, gy + min(i + 4, TILE))],
               fill=(255, 90, 90), width=2)
    f = _font(13)
    d.text((gx + 2, gy + 24), "门待自绘", fill=(255, 140, 140), font=f)

    f2 = _font(14)
    d.text((6, LAYOUT_H * TILE + 12),
           "路线A 验收：16×10 × 64px = 1024×640 | 地形/树/营帐/房子/地基 来自现成包；城门+城墙需自绘（A 路线唯一缺口）",
           fill=(210, 210, 215), font=f2)
    out.save(os.path.join(ROOT, "路线A_示例关卡.png"))
    print("sample layout v2 ok")


def _desat(img, sat=0.68, bright=0.95, warm=(-3, 0, 4)):
    """降饱和 + 轻微冷调，压掉 CodeSpree 草地的荧光感"""
    import numpy as np
    a = np.array(img.convert("RGB")).astype(np.float32)
    lum = a @ np.array([0.299, 0.587, 0.114], dtype=np.float32)
    a = lum[..., None] * (1 - sat) + a * sat
    a = a * bright + np.array(warm, dtype=np.float32)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGB")


def build_tone_compare():
    """调色对比：原色 vs 降饱和（解决草地荧光绿）"""
    items = [("tile_grass_00.png", "草地"), ("tile_grass_02.png", "深草"),
             ("tile_forest_00.png", "树林"), ("tile_mountain_00.png", "山地")]
    S = 2
    cell = TILE * S
    pad = 12
    w = pad + len(items) * (cell + pad)
    h = 40 + 2 * (cell + 26) + 60
    img = Image.new("RGB", (w, h), (28, 28, 32))
    d = ImageDraw.Draw(img)
    f = _font(13)
    for i, (fn, label) in enumerate(items):
        x = pad + i * (cell + pad)
        raw = Image.open(os.path.join(DEST, "terrain", fn)).convert("RGB")
        tuned = _desat(raw)
        img.paste(raw.resize((cell, cell), Image.NEAREST), (x, 30))
        d.text((x, 30 + cell + 4), label + " 原色", fill=(235, 235, 240), font=f)
        img.paste(tuned.resize((cell, cell), Image.NEAREST), (x, 30 + cell + 26))
        d.text((x, 30 + 2 * cell + 30), label + " 调色后", fill=(160, 230, 160), font=f)
    d.text((pad, 8), "路线A 调色统一：饱和度 0.68 + 亮度 0.95 + 冷调 (-3,0,+4)",
           fill=(255, 220, 140), font=f)
    d.text((pad, h - 24),
           "目的：压掉 CC 包草地的荧光绿，使其与写实物件、UI 更协调",
           fill=(185, 185, 192), font=f)
    img.save(os.path.join(ROOT, "路线A_调色对比.png"))
    print("tone compare ok")


def build_preview():
    """分类总览：每类取 4 张 64px 瓦片平铺。"""
    groups = [
        ("草地 grass", ["tile_grass_00.png", "tile_grass_01.png", "tile_grass_02.png", "tile_grass_03.png"]),
        ("路径 path", ["tile_path_00.png", "tile_path_01.png", "tile_path_03.png", "tile_path_04.png"]),
        ("水 water", ["tile_water_00.png", "tile_water_01.png", "tile_water_02.png", "tile_water_03.png"]),
        ("裸地 bare", ["tile_bare_00.png", "tile_bare_01.png", "tile_bare_02.png", "tile_bare_04.png"]),
        ("树林 forest", ["tile_forest_00.png", "tile_forest_01.png", "tile_forest_02.png", "tile_grass_00.png"]),
        ("山地 mountain", ["tile_mountain_00.png", "tile_mountain_01.png", "tile_mountain_02.png", "tile_bare_02.png"]),
    ]
    cols, rows = 4, len(groups)
    pad = 8
    lab = 150
    cw = cols * TILE + (cols + 1) * pad + lab
    ch = rows * (TILE + pad) + pad + 40
    img = Image.new("RGB", (cw, ch), (32, 32, 36))
    d = ImageDraw.Draw(img)
    f = _font(14)
    fs = _font(12)
    for r, (name, files) in enumerate(groups):
        y = pad + 10 + r * (TILE + pad)
        d.text((8, y + TILE // 2 - 8), name, fill=(230, 230, 235), font=f)
        for c, fn in enumerate(files):
            p = os.path.join(DEST, "terrain", fn)
            t = Image.open(p).convert("RGBA")
            x = lab + pad + c * (TILE + pad)
            img.paste(t, (x, y), t)
            d.rectangle([x, y, x + TILE - 1, y + TILE - 1], outline=(70, 70, 78))
    d.text((8, ch - 28), "路线A 现成包分类预览（每格 64×64，来自 CodeSpree CC BY-SA 4.0）",
           fill=(200, 200, 205), font=fs)
    img.save(os.path.join(ROOT, "路线A_图集预览.png"))
    print("preview ok")


CREDITS = """# CREDITS / 素材署名

本项目美术素材部分采用 **代码（MIT）与美术素材（各自许可）分离** 的授权结构。

## 美术

### 地形与物件（主粮，64×64 原生）
- **Seamless 64px RPG Tiles** — by CodeSpree, **CC BY-SA 4.0**
  https://opengameart.org/content/seamless-64px-rpg-tiles
  使用范围：草地 / 路径 / 水 / 裸地 / 树林 / 山地 / 城墙地块 / 小地图图标

- **Top-down RPG Assets** — by CodeSpree, **CC BY-SA 4.0**
  https://opengameart.org/content/425-free-top-down-tiled-rpg-assets
  使用范围：树木 / 营帐 / 营火 / 烽烟 / 村民房屋 / 建造中建筑 / 石块 / 路牌 / 城墙

### 需替换为自绘的部分（当前为占位）
- `obj_wall_h.png` 暂代城门 —— 目标：自绘永昌堡东门环海楼带瓮城
- 旗帜 / 地标 —— 自绘（旗面需可分离隐藏，见美术资产表第 9 项）
- 塔防（箭塔/火器塔/投石塔）与倭寇四类 —— 尚未外采，见 `系统必需但表内缺失`

### UI（计划）
- **Kenney UI Pack / UI Pack - Pixel Adventure / Fantasy UI Borders** — **CC0**
  https://kenney.nl/assets/ui-pack

## 音乐 / 音效
见 `烽火守望_音乐音效_素材来源.xlsx`，采集后逐条补齐作者与协议。

## 许可说明
- CC BY-SA 4.0 具有传染性：上述地形与物件**以原样使用为主（仅允许调色/裁切）**，不视为改编；
  如需大幅重绘，产出部分同样以 CC BY-SA 4.0 释出。
- 代码仓库使用 MIT，与美术素材许可互不影响。
"""


def write_credits():
    with open(os.path.join(ROOT, "..", "CREDITS.md"), "w", encoding="utf-8") as f:
        f.write(CREDITS)
    print("credits ok")


if __name__ == "__main__":
    stage()
    build_sample()
    build_preview()
    build_tone_compare()
    write_credits()
    print("A route done")
