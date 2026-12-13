# -*- coding: utf-8 -*-
"""烽火守望 - 素材方案构建脚本
产出:
  1) tiles_64_demo.png        8 种地块的 64x64 原生瓦片样例
  2) tiles_64_grid.png        带 64 网格与标注的验收图
  3) fog_demo.png             迷雾灰度滤镜效果对比(对应系统.pdf「迷雾」)
  4) 烽火守望_美术资产_素材来源.xlsx
  5) 烽火守望_音乐音效_素材来源.xlsx
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TILE = 64
LOGICAL = 16   # 逻辑像素，最近邻放大 4x -> 64
SCALE = TILE // LOGICAL


# ---------------------------------------------------------------- 瓦片生成
def _rng(seed):
    return np.random.default_rng(seed)


def _canvas(base):
    a = np.zeros((LOGICAL, LOGICAL, 4), dtype=np.uint8)
    a[:, :, :3] = base
    a[:, :, 3] = 255
    return a


def tile_grass(seed=1):
    a = _canvas((74, 122, 62))
    r = _rng(seed)
    n = r.integers(-14, 15, (LOGICAL, LOGICAL, 1))
    a[:, :, :3] = np.clip(a[:, :, :3].astype(int) + n, 0, 255).astype(np.uint8)
    for _ in range(14):  # 草簇
        x, y = r.integers(1, LOGICAL - 1, 2)
        a[y, x, :3] = (104, 158, 80)
        if y > 0:
            a[y - 1, x, :3] = (118, 172, 90)
    return a


def tile_path(seed=2):
    a = _canvas((150, 124, 86))
    r = _rng(seed)
    n = r.integers(-10, 11, (LOGICAL, LOGICAL, 1))
    a[:, :, :3] = np.clip(a[:, :, :3].astype(int) + n, 0, 255).astype(np.uint8)
    for _ in range(9):  # 碎石
        x, y = r.integers(0, LOGICAL, 2)
        a[y, x, :3] = (176, 156, 118)
    return a


def tile_water(seed=3):
    a = _canvas((46, 92, 140))
    r = _rng(seed)
    n = r.integers(-8, 9, (LOGICAL, LOGICAL, 1))
    a[:, :, :3] = np.clip(a[:, :, :3].astype(int) + n, 0, 255).astype(np.uint8)
    for y in range(2, LOGICAL, 5):  # 波纹
        for x in range(0, LOGICAL, 6):
            a[y, x:x + 3, :3] = (108, 158, 196)
    return a


def tile_bare(seed=4):
    a = _canvas((122, 102, 74))
    r = _rng(seed)
    n = r.integers(-12, 13, (LOGICAL, LOGICAL, 1))
    a[:, :, :3] = np.clip(a[:, :, :3].astype(int) + n, 0, 255).astype(np.uint8)
    for _ in range(7):
        x, y = r.integers(0, LOGICAL - 1, 2)
        a[y:y + 2, x:x + 2, :3] = (98, 82, 60)
    return a


def tile_forest(seed=5):
    a = tile_grass(seed)
    r = _rng(seed + 100)
    cx, cy = 8, 8
    for y in range(LOGICAL):
        for x in range(LOGICAL):
            if (x - cx) ** 2 + (y - cy) ** 2 <= 33:
                a[y, x, :3] = (44, 84, 50)
            elif (x - cx) ** 2 + (y - cy) ** 2 <= 42:
                a[y, x, :3] = (58, 102, 58)
    # 树干
    a[9:15, 7:10, :3] = (82, 58, 40)
    # 高光叶
    for _ in range(10):
        x, y = r.integers(4, 12, 2)
        a[y, x, :3] = (86, 134, 74)
    return a


def tile_mountain(seed=6):
    a = tile_grass(seed)
    pts = [(2, 22), (7, 8), (11, 15), (16, 6), (22, 22)]  # 山脊
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        for x in range(x0, x1 + 1):
            t = (x - x0) / max(1, (x1 - x0))
            y = int(round(y0 + (y1 - y0) * t))
            for yy in range(y, 32):
                if 0 <= yy < LOGICAL and 0 <= x < LOGICAL:
                    a[yy, x, :3] = (108, 104, 100)
    a[6:10, 6:9, :3] = (214, 214, 218)  # 雪线
    for y in range(LOGICAL):
        for x in range(LOGICAL):
            if a[y, x, 0] == 108 and a[y, x, 1] == 104:
                if (x + y) % 4 == 0:
                    a[y, x, :3] = (92, 88, 84)
    return a


def tile_gate(seed=7):
    a = tile_bare(seed)
    # 城墙砖
    for y in range(0, LOGICAL):
        for x in range(LOGICAL):
            if y < 5:
                a[y, x, :3] = (140, 132, 118) if (x + y // 2) % 5 else (118, 110, 98)
    # 门洞
    for y in range(3, LOGICAL):
        for x in range(5, 11):
            a[y, x, :3] = (96, 40, 32)
    a[3:6, 5:11, :3] = (52, 34, 28)  # 门楣
    a[10, 5:11, :3] = (196, 168, 96)  # 门钉横条
    return a


def tile_spawn(seed=8):
    a = tile_grass(seed)
    # 血色旗标
    a[2:12, 7:9, :3] = (58, 46, 40)
    for y in range(3, 9):
        for x in range(9, 14):
            a[y, x, :3] = (150, 40, 38)
    a[5:7, 10:12, :3] = (216, 190, 120)
    for y in range(11, LOGICAL):
        for x in range(4, 12):
            if (x - 8) ** 2 + (y - 13) ** 2 <= 4:
                a[y, x, :3] = (86, 60, 50)
    return a


TILES = [
    ("草地 grass", tile_grass),
    ("路径 path", tile_path),
    ("水地 water", tile_water),
    ("裸地 bare", tile_bare),
    ("树林 forest", tile_forest),
    ("山地 mountain", tile_mountain),
    ("门口 gate", tile_gate),
    ("出生点 spawn", tile_spawn),
]


def _font(size=12):
    for p in (r"C:\Windows\Fonts\msyh.ttc", r"C:\Windows\Fonts\simhei.ttf",
              r"C:\Windows\Fonts\Deng.ttf"):
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


def upscale(arr):
    img = Image.fromarray(arr, "RGBA").resize((TILE, TILE), Image.NEAREST)
    return img


def build_demo():
    cols = 4
    rows = (len(TILES) + cols - 1) // cols
    sheet = Image.new("RGBA", (cols * TILE, rows * TILE), (0, 0, 0, 0))
    for i, (_name, fn) in enumerate(TILES):
        x = (i % cols) * TILE
        y = (i // cols) * TILE
        sheet.alpha_composite(upscale(fn()), (x, y))
    sheet.save(os.path.join(OUT, "tiles_64_demo.png"))

    # 验收图: 放大 2x + 64 网格 + 名称
    S = 2
    big = sheet.resize((sheet.width * S, sheet.height * S), Image.NEAREST)
    canvas = Image.new("RGB", (big.width + 40, big.height + 80), (28, 28, 32))
    canvas.paste(big, (20, 20), big)
    d = ImageDraw.Draw(canvas)
    f = _font(14)
    fs = _font(13)
    for c in range(cols + 1):
        d.line([(20 + c * TILE * S, 20), (20 + c * TILE * S, 20 + rows * TILE * S)],
               fill=(80, 200, 255, 255), width=1)
    for r in range(rows + 1):
        d.line([(20, 20 + r * TILE * S), (20 + cols * TILE * S, 20 + r * TILE * S)],
               fill=(80, 200, 255, 255), width=1)
    for i, (name, _fn) in enumerate(TILES):
        x = 20 + (i % cols) * TILE * S
        y = 20 + (i // cols) * TILE * S
        d.text((x + 5, y + 4), "64x64", fill=(255, 240, 120), font=fs)
        d.text((x + 5, y + TILE * S - 20), name, fill=(255, 255, 255), font=f)
    d.text((20, canvas.height - 28), "每格 64×64 像素（16px 逻辑分辨率，最近邻放大 4×）",
           fill=(200, 200, 200), font=f)
    canvas.save(os.path.join(OUT, "tiles_64_grid.png"))

    # 迷雾滤镜对比: 对应 系统.pdf「迷雾会为地格添加灰色滤镜」
    fog = Image.new("RGB", (cols * TILE * 2 + 60, TILE + 70), (28, 28, 32))
    for i, (_n, fn) in enumerate(TILES[:4]):
        t = upscale(fn()).convert("RGBA")
        fog.paste(t, (10 + i * TILE, 30), t)
        arr = np.array(t).astype(np.float32)
        gray = arr[:, :, :3].mean(axis=2, keepdims=True) * 0.72 + \
               np.array([128, 134, 148]) * 0.28    # 灰度 + 冷色调（保持地形可辨）
        arr[:, :, :3] = np.clip(gray, 0, 255)
        arr[:, :, 3] = 255
        ft = Image.fromarray(arr.astype(np.uint8), "RGBA")
        fog.paste(ft, (10 + (i + 4) * TILE + 20, 30), ft)
    d = ImageDraw.Draw(fog)
    ff = _font(13)
    d.text((10, 8), "正常", fill=(255, 255, 255), font=ff)
    d.text((10 + 4 * TILE + 20, 8), "迷雾中（≈70% 去色 + 冷色偏移）", fill=(255, 255, 255), font=ff)
    fog.save(os.path.join(OUT, "fog_demo.png"))
    print("tiles ok")


# ---------------------------------------------------------------- 表格样式
HDR_FILL = PatternFill("solid", fgColor="1F3864")
HDR_FONT = Font(color="FFFFFF", bold=True, size=10)
SUB_FILL = PatternFill("solid", fgColor="2E5C8A")
THIN = Side(style="thin", color="BFBFBF")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
WRAP = Alignment(wrap_text=True, vertical="top")
CENTER = Alignment(wrap_text=True, vertical="center", horizontal="center")


def write_sheet(ws, headers, widths, rows, freeze="A3", title=None):
    r0 = 1
    if title:
        ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=len(headers))
        c = ws.cell(row=1, column=1, value=title)
        c.font = Font(bold=True, size=12, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor="8C2D2D")
        c.alignment = CENTER
        ws.row_dimensions[1].height = 24
        r0 = 2
    for j, h in enumerate(headers, 1):
        c = ws.cell(row=r0, column=j, value=h)
        c.fill = HDR_FILL
        c.font = HDR_FONT
        c.alignment = CENTER
        c.border = BORDER
    for i, row in enumerate(rows, r0 + 1):
        for j, v in enumerate(row, 1):
            c = ws.cell(row=i, column=j, value=v)
            c.alignment = WRAP
            c.border = BORDER
            c.font = Font(size=10)
    for j, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(j)].width = w
    ws.freeze_panes = freeze
    ws.auto_filter.ref = "A%d:%s%d" % (r0, get_column_letter(len(headers)),
                                       r0 + len(rows))


# ---------------------------------------------------------------- 美术表
ART_HEADERS = ["序号", "资产名称", "描述/规格 (64px 瓦片)", "来源 A（主选）",
               "来源 B（备选）", "来源 C（补充/自绘参考）", "许可证",
               "落地做法（导入与二次处理）"]

ART_ROWS = [
    [1, "地块-草地", "64×64 基底瓦片，需 ≥4 变体避免平铺感；支持 8 邻接过渡",
     "OpenGameArt｜Seamless 64px RPG Tiles（CodeSpree，原生 64×64，含 grass 组）\nhttps://opengameart.org/content/seamless-64px-rpg-tiles",
     "itch.io｜免费 tileset 标签页，筛 16×16/32×32 后最近邻放大 4×/2× 到 64\nhttps://itch.io/game-assets/free/tag-tileset/tag-top-down",
     "CraftPix Free｜Free Top-Down Trees Pixel Art（免费商用，补草地杂物）\nhttps://craftpix.net/freebies/",
     "CC BY-SA 4.0 / CC0 / CraftPix Freebie License",
     "PPU=64；Filter=Point；Compression=None；Sprite Mode=Multiple + Grid 64×64"],
    [2, "地块-路径", "64×64，需 4 向 + 转角 + T 形 + 十字，共 16 图（含纯色心）",
     "OpenGameArt｜Seamless 64px RPG Tiles 的 construction path / gravel 组",
     "OpenGameArt｜搜索 \"dirt path tileset\"（筛 64px）\nhttps://opengameart.org/art-search-advanced?keys=path+tileset",
     "Pixilart｜按主 tile 色板二次描改转角\nhttps://www.pixilart.com/",
     "CC BY-SA 4.0",
     "转角缺图用 9-slice 或程序化 autotile（见指南 §3.3）"],
    [3, "地块-水地", "64×64，需 2~4 帧循环动画（护城河/水道，永昌堡两条水道）",
     "OpenGameArt｜Seamless 64px RPG Tiles 的 water / ocean / cavewater 组",
     "itch.io｜搜索 \"animated water tileset 64\"\nhttps://itch.io/game-assets/free/tag-tileset",
     "Pixilart｜叠加波纹描改",
     "CC BY-SA 4.0",
     "Unity Animation 逐帧（4 帧 6fps）或 Shader UV 滚动；不要用序列图平铺"],
    [4, "地块-裸地", "64×64，可建塔基底；需与草地有过渡边",
     "OpenGameArt｜Seamless 64px RPG Tiles 的 clay / steppe / gravel 组",
     "CraftPix Free｜Free 64x64 地形包\nhttps://craftpix.net/freebies/",
     "Pixilart｜自绘",
     "CC BY-SA 4.0",
     "裸地=默认全支持建造（系统文档），视觉上加浅色描边提示可建"],
    [5, "地块-树林", "64×64 地格 + 透明底树冠 overlay（可遮挡敌人）",
     "OpenGameArt｜Top-down RPG Assets（CodeSpree，402 个 64px+ 透明底 object）\nhttps://opengameart.org/content/425-free-top-down-tiled-rpg-assets",
     "CraftPix Free｜Free Top-Down Trees Pixel Art（oak/sakura/palm/stump）",
     "itch.io｜搜索 \"forest tileset 64\"",
     "CC BY-SA 4.0 / CraftPix Freebie",
     "拆两层：layer_Terrain（树林地面）+ layer_Overlay（树冠，Sorting Order 高于敌人）"],
    [6, "地块-山地", "64×64 悬崖/岩壁，需上边沿与投影",
     "OpenGameArt｜Seamless 64px RPG Tiles 的 cliff / cavecliff 组",
     "OpenGameArt｜搜索 \"mountain tileset 64\"",
     "Pixilart｜描改",
     "CC BY-SA 4.0",
     "山地不可建造（系统文档），用暗边 + 高差阴影表达"],
    [7, "地块-敌人出生点", "64×64 地面瓦片 + 标记图（叠在标记层）",
     "自绘（需求特有）：在草地瓦片上叠血色旗标/营寨",
     "itch.io｜搜索 \"spawn point portal tileset\"",
     "CraftPix Free｜营寨/帐篷 object",
     "自有 / CC0",
     "瓦片层 + 标记层(layer_Mark, 优先级>迷雾)；标记 id=002"],
    [8, "地块-门口", "城门口 64×64（永昌堡东门环海楼带瓮城）",
     "自绘：砖石城墙 + 朱漆门 + 门钉（本项目标志物）",
     "OpenGameArt｜Minimalist Chinese Temple tileset（CC-BY 3.0，中式屋檐/门楼造型参考）\nhttps://opengameart.org/content/minimalist-chinese-temple-tileset",
     "itch.io｜搜索 \"chinese gate tileset\"",
     "CC BY 3.0（参考）/ 自有",
     "该中式包为侧视，仅作造型与配色参考，需按顶视重绘；标记 id=001"],
    [9, "地块-地标", "裸地 + 旗帜分离（旗帜可隐藏，对应'旗帜可分离隐藏'）",
     "自绘：旗杆与旗面分两张 PNG，旗面单独做飘动帧",
     "Kenney｜Assets 站内旗帜/道具 (CC0)\nhttps://kenney.nl/assets",
     "OpenGameArt｜搜索 \"flag banner pixel\"",
     "CC0 / 自有",
     "旗面 3 帧 8fps 飘动；用 SpriteRenderer 单独节点便于隐藏/换阵营色"],
    [10, "标题", "游戏名'烽火守望'毛笔/宋体标题字，512×160 透明底",
     "免费商用字体 + 自排：思源宋体（SIL OFL）/ 站酷系列（免费商用）",
     "演示悠然小楷、江西拙楷（开源中文书法字体）",
     "Photoshop/Krita 描边 + 火漆/烽火粒子叠加",
     "SIL OFL / 字体自带免费商用条款",
     "导出前把文字转曲（Path），避免字体文件随包分发踩授权"],
    [11, "选项背景", "按钮底板 9-slice，64×64 单元，可拉伸",
     "Kenney｜UI Pack（CC0，430 资产，button/panel/slider）\nhttps://kenney.nl/assets/ui-pack",
     "Kenney｜UI Pack - Pixel Adventure（像素风）\nhttps://kenney.nl/assets/ui-pack-pixel-adventure",
     "CraftPix Free｜UI 包（免费商用）",
     "CC0 / CraftPix Freebie",
     "Sprite Editor 设 Border 16px 做 9-slice，Sliced 模式"],
    [12, "开始界面背景", "1920×1080 或 1080×1920 竖屏；永昌堡鸟瞰 + 烽烟",
     "OpenGameArt｜Top-down RPG Assets 拼一张鸟瞰（CC BY-SA 4.0）",
     "CraftPix Free｜背景图包",
     "Pixilart｜自绘烽烟/远山视差层",
     "CC BY-SA 4.0 / CraftPix",
     "分 3 层视差（远山/城墙/烽烟），用 Canvas 缩放适配 16:9 与 9:19.5"],
    [13, "界面背景 / 界面背景（小）", "面板底纹 9-slice，木纹或宣纸质感",
     "Kenney｜Fantasy UI Borders（CC0）\nhttps://kenney.nl/assets/fantasy-ui-borders",
     "Kenney｜UI Pack panel",
     "CraftPix Free｜UI 包",
     "CC0",
     "同一张图两种 Border，'小'版只改 Border=8px"],
    [14, "图标-开始/重来/设置/退出/主界面/下一个", "48×48 或 64×64 线性图标，单色可染色",
     "Kenney｜Game Icons / UI Pack（CC0，站内搜索 \"icons\"）\nhttps://kenney.nl/assets",
     "OpenGameArt｜搜索 \"game icons set 64\"",
     "Pixilart｜按统一线宽重绘",
     "CC0",
     "白色图标 + Image.color 染色；统一 2px 线宽、外扩 4px 安全区"],
    [15, "敌人出生点标记 / 门口标记", "64×64 半透明标记，叠加层优先级 > 迷雾",
     "自绘：箭头/旗标/城门印，单色 + 50% 透明",
     "Kenney｜图标（CC0）作底形",
     "OpenGameArt｜marker 类素材",
     "CC0 / 自有",
     "layer_Mark Sorting Order 最高；对应标记 id 001/002（系统文档§标记）"],
]

ART_EXTRA_HEADERS = ["序号", "缺失但系统必需的资产", "为什么需要（来源文档）", "瓦片/尺寸规格",
                     "来源 A（主选）", "来源 B（备选）", "许可证"]
ART_EXTRA_ROWS = [
    [1, "塔防-箭塔 / 火器塔 / 投石塔", "系统.pdf §塔防：攻击塔三类，各有 3 级外观（最多升级 2 次）",
     "64×64 底格 + 96×96 溢出上盖；每塔 3 级 ×(静止+开火) ",
     "OpenGameArt｜搜索 \"tower defense 64x64 tower\"",
     "CraftPix Free｜Tower Defense 免费包",
     "CraftPix Freebie / CC BY"],
    [2, "中立建筑-村民的房子", "系统.pdf §村民的房子：+10% 攻击力光环",
     "64×64 底格 + 上盖",
     "OpenGameArt｜Top-down RPG Assets（房屋 object）",
     "CraftPix Free｜房屋包",
     "CC BY-SA 4.0"],
    [3, "民兵（底部绿色标记）", "系统.pdf §民兵：中立建筑、只能守望时生效",
     "64×64 底格；绿色标记单独一张叠加",
     "自绘：复用箭塔剪影 + 绿底标记",
     "OpenGameArt｜搜索 \"militia villager top down\"",
     "自有 / CC BY"],
    [4, "敌人-倭寇（4 类：普通/重甲/先锋/隐蔽）", "系统.pdf §敌人 + 敌人BUFF 表",
     "64×64 行走 4 向 ×4 帧；重甲加甲片、先锋加羽饰",
     "OpenGameArt｜搜索 \"samurai / bandit top down 64\"",
     "itch.io｜LPC / top-down character 生成器（Universal LPC Spritesheet）",
     "CC BY-SA 3.0/4.0"],
    [5, "投射物-箭 / 火器弹 / 投石", "系统.pdf §塔防效果：发射弹道，固定时间后造成伤害",
     "箭 32×8（旋转）、弹丸 16×16、石块 24×24",
     "Kenney｜UI/道具图标改造，或自绘 3 帧",
     "OpenGameArt｜搜索 \"arrow projectile pixel\"",
     "CC0 / 自有"],
    [6, "建造中状态（半透明 + 进度）", "系统.pdf §塔防建造：建造中视为不存在",
     "整塔 40% 透明 + 环形进度条（UI 层）",
     "程序化：Shader 透明度 + UI 环形进度，无需美术",
     "Kenney｜进度条 UI",
     "CC0"],
    [7, "迷雾遮罩层", "系统.pdf §迷雾：灰色滤镜，优先级高于建筑、低于标记",
     "整屏 1 张可平铺 noise（256×256）× 地块灰度滤镜",
     "程序化：地块 Sprite.color 灰度 + 全屏 noise 叠加",
     "OpenGameArt｜搜索 \"fog of war texture\"",
     "CC0"],
    [8, "货币'金'图标 + 血量/完整度图标", "系统.pdf §货币、§生命值、§完整度",
     "32×32 / 48×48 图标",
     "Kenney｜Game Icons（CC0）",
     "OpenGameArt｜coin icon",
     "CC0"],
]

SITES_HEADERS = ["站点", "用途", "直链", "许可证要点", "备注"]
SITES_ROWS = [
    ["OpenGameArt.org", "美术/音乐/音效 主粮", "https://opengameart.org/",
     "CC0 / CC BY 3.0-4.0 / CC BY-SA / GPL，逐个资源页标注",
     "下载即得 zip，含作者与署名文本，务必抄进 CREDITS"],
    ["itch.io（Game Assets）", "美术/音效 主粮", "https://itch.io/game-assets/free",
     "各作者自定；免费包里大量 CC0",
     "支持 tag 组合筛选：tag-tileset + tag-top-down + tag-pixel-art"],
    ["CraftPix.net", "美术/UI 补充", "https://craftpix.net/freebies/",
     "CraftPix Freebie License：可商用、不可转售素材本身",
     "以 64×64 见长，适合补 UI 与塔防件"],
    ["Kenney.nl", "UI/图标 首选", "https://kenney.nl/assets",
     "全站 CC0，无需署名",
     "UI Pack 430 件；9-slice 现成"],
    ["Pixilart.com", "二次描改 / 自绘", "https://www.pixilart.com/",
     "平台作品版权归作者，不可直接商用他人作品",
     "只用来画本项目自有瓦片，不拿来抓图"],
    ["Pixabay（音乐/音效）", "BGM 与中国风乐器", "https://pixabay.com/zh/music/",
     "Pixabay Content License：可商用、无需署名、不可转售原样文件",
     "中文站可直接搜'古筝/二胡/中国风'"],
    ["Freesound.org", "音效 主粮", "https://freesound.org/",
     "CC0 / CC BY（BY 需署名）；CC BY-NC 不可用",
     "注册后下载；按 license=Creative Commons 0 过滤"],
    ["耳聆网 ear0.com", "中文音效/环境声", "https://www.ear0.com/",
     "CC0 / BY / BY-NC；非营利站，需署名作者",
     "中式乐器实录多，适合'号角/锣/鼓'"],
    ["淘声网 tosound.com", "音效聚合检索", "https://www.tosound.com/",
     "聚合自耳聆网/Freesound 等，逐条看来源授权",
     "检索效率最高，注意回溯原始授权"],
    ["freesfx.co.uk", "音效补充", "https://www.freesfx.co.uk/",
     "免费商用，需注明来源 freesfx",
     "25 类主题，拟音（木头/脚步/火器）齐全"],
    ["Creazilla", "CC0 音效/音乐聚合", "https://creazilla.com/media/audio",
     "逐条标注，多为 CC0",
     "可直接搜 gong / war drum"],
    ["爱给网 / 菜鸟图库 / 包图网", "中文备用", "https://www.aigei.com/",
     "免费额度有限，商用条款各站不同",
     "仅在上述 CC 站找不到时使用，必须核授权"],
]


def build_art_xlsx():
    wb = Workbook()
    ws = wb.active
    ws.title = "美术资产-素材来源"
    write_sheet(ws, ART_HEADERS, [6, 18, 30, 42, 36, 32, 20, 32], ART_ROWS,
                freeze="C3",
                title="烽火守望 · 美术资产素材来源表（64×64 瓦片系统）")
    ws2 = wb.create_sheet("系统必需但表内缺失")
    write_sheet(ws2, ART_EXTRA_HEADERS, [6, 30, 34, 30, 34, 30, 18],
                ART_EXTRA_ROWS, freeze="C3",
                title="补充：策划表未列、但 系统.pdf 明确要求的美术资产")
    ws3 = wb.create_sheet("素材站点总表")
    write_sheet(ws3, SITES_HEADERS, [24, 22, 34, 40, 40], SITES_ROWS, freeze="A2")
    p = os.path.join(OUT, "烽火守望_美术资产_素材来源.xlsx")
    wb.save(p)
    print("art xlsx ok ->", os.path.basename(p))


# ---------------------------------------------------------------- 音乐表
AUD_HEADERS = ["序号", "资产名称", "描述（来自策划表）", "配器 / 音色建议",
               "来源 1", "来源 2", "来源 3", "检索关键词", "授权与备注"]

AUD_ROWS = [
    [1, "标题BGM", "烽烟起的史诗感 / 倭寇来袭前的宁静 / 暗流涌动",
     "大战鼓（堂鼓）+ 低音弦乐铺底 + 箫独奏动机 + 远处钟声；避免电子鼓",
     "Pixabay｜搜索 epic war drum / chinese epic\nhttps://pixabay.com/zh/music/search/epic%20war%20drum/",
     "OpenGameArt｜Cethiel《Laments of the War》(CC0，战鼓+合唱，3:48)\nhttps://creazilla.com/media/audio/15537056/laments-of-the-war",
     "淘声网｜中国风/史诗 分类\nhttps://www.tosound.com/",
     "epic war drum、chinese epic、battle preparation、dark oriental",
     "策划表评语『第一个还行，第二个太平，第三个太激烈』→ 目标：中速 90-100BPM、鼓点密度中、留 4 小节空拍"],
    [2, "选关 & 设置BGM", "平缓，但略带一点准备中的紧张感", 
     "古筝分解和弦 + 竹笛长音 + 极轻的梆子点；无鼓或少鼓",
     "Pixabay｜Kulakovka《Chinese》(古筝+笛，宁静优雅, 2:14 下载量)\nhttps://pixabay.com/zh/music/china-chinese-295886/",
     "Pixabay｜《Good music》东方风情（竹笛+古筝+木吉他）\nhttps://pixabay.com/zh/music/acoustic-group-good-music-333619/",
     "耳聆网｜搜索『古筝 纯音乐』\nhttps://www.ear0.com/",
     "calm guzheng、oriental ambient、chinese zither background",
     "策划表评语『太欢乐了』→ 避开五声音阶大调欢快旋律，选羽调式/小调式、慢速"],
    [3, "关卡BGM-开始", "平缓开始，渐强，有部署、动员的感觉",
     "由远及近的鼓点（60→100BPM）+ 二胡长弓 + 人声号子点缀；40 秒内完成一次渐强",
     "Pixabay｜RainStreetCat《guzheng erhu (4)》(古筝+二胡)\nhttps://pixabay.com/de/music/schl%25C3%25A4gt-guzheng-erhu-4-415096/",
     "OpenGameArt｜搜索 game start / preparation loop\nhttps://opengameart.org/art-search-advanced?keys=battle+preparation",
     "freesfx｜鼓类拟音自行拼层\nhttps://www.freesfx.co.uk/",
     "guzheng erhu、erhu emotional、military drum build up",
     "策划表评语『前两个平静，第三个不符合开局节奏』→ 必须含可循环的渐强段，首 8 秒不能爆"],
    [4, "关卡BGM-战斗", "快速渐强到激烈，战斗打响，士兵迂回交战的感觉",
     "密集战鼓（十六分）+ 琵琶轮指 + 唢呐高音刺入 + 铜锣重音；120-140BPM",
     "OpenGameArt｜Cethiel《Laments of the War》(CC0 战鼓+合唱)\nhttps://creazilla.com/media/audio/15537056/laments-of-the-war",
     "Pixabay｜搜索 battle drums / war percussion\nhttps://pixabay.com/zh/music/search/battle%20drums/",
     "淘声网｜战斗/激昂 标签\nhttps://www.tosound.com/",
     "battle drums loop、taiko war、epic percussion chinese",
     "策划表评语『除了第二个都行』→ 优先鼓+唢呐的'中式战场'而非西式管弦"],
    [5, "关卡BGM-波次间", "渐缓到一定程度，战斗间隔中喘口气的感觉",
     "只留古筝单音 + 风声环境 + 极远鼓点；音量比战斗段 -6dB",
     "Pixabay｜搜索 ambient oriental / calm meditation\nhttps://pixabay.com/zh/music/search/oriental%20ambient/",
     "OpenGameArt｜搜索 ambient loop\nhttps://opengameart.org/art-search-advanced?keys=ambient+loop",
     "耳聆网｜环境声（风/水/鸟）\nhttps://www.ear0.com/",
     "calm guzheng、wind ambience、interlude",
     "建议直接从战斗 BGM 抽主旋律做 -8dB 变奏，保证同调性无缝切换"],
    [6, "按钮音效", "轻敲厚木板",
     "木质短促、30-60ms、带一点低频厚度；音量 -12dB",
     "freesfx｜搜索 wood knock / wood tap\nhttps://www.freesfx.co.uk/",
     "Freesound｜q=wood+knock，筛 CC0\nhttps://freesound.org/search/?q=wood+knock&f=license:%22Creative+Commons+0%22",
     "爱给网｜『木头 敲击』\nhttps://www.aigei.com/",
     "wood knock、wood block tap、knuckle on wood",
     "UI 音必须短，超过 120ms 连点会糊；统一做 3 个音高变体随机播放"],
    [7, "受伤音效", "血肉刺中但不击穿，音调不宜过高，音量不宜过大",
     "低频闷响 + 短促布料摩擦；不加尖锐金属",
     "Freesound｜q=flesh+stab，筛 CC0\nhttps://freesound.org/search/?q=flesh+stab",
     "OpenGameArt｜搜索 hit flesh / impact\nhttps://opengameart.org/art-search-advanced?keys=hit+flesh",
     "淘声网｜『受伤/打击』\nhttps://www.tosound.com/",
     "flesh impact、punch body、wet hit low",
     "避开高频（>4kHz）成分，否则连打刺耳；做 3 个变体"],
    [8, "波次开始预警音效", "吹号角",
     "牛角号/铜角，1.5-2.5s，带混响尾；这是玩家最重要的信息音",
     "nullrights｜《War Horns》by Eldritch Grim（CC0）\nhttps://nullrights.com/track/020nszi8x6",
     "淘声网｜『吹黄铜喇叭』(19s，可截前 2s)\nhttps://www.tosound.com/sound/sound-KdqxoaK2/",
     "freesfx｜搜索 horn / bugle\nhttps://www.freesfx.co.uk/",
     "war horn、battle horn、bugle call",
     "必须与其他音效做频段区分（中高频），保证混战中可辨识"],
    [9, "攻击音效（箭）", "放弦",
     "弓弦释放 + 箭矢破空，80-200ms；音高略高于火器",
     "Freesound｜\"Bow Drawn\" CC0\nhttps://freesound.org/s/490556/",
     "Freesound｜\"Longbow Release 2.wav\"\nhttps://freesound.org/s/394179/",
     "freesfx｜搜索 bow arrow\nhttps://www.freesfx.co.uk/",
     "bow release、arrow whoosh、bowstring",
     "多塔齐射会叠音爆音，限制同帧最大播放数（Unity AudioSource 池 4 路）"],
    [10, "攻击音效（火器）", "（啪！）（烟雾）火器发射",
     "瞬态强的'啪' + 烟雾嘶声尾；明代火铳质感（不是现代枪声）",
     "Freesound｜q=musket，筛 CC0\nhttps://freesound.org/search/?q=musket",
     "freesfx｜搜索 musket / cannon\nhttps://www.freesfx.co.uk/",
     "耳聆网｜『火器/爆竹』\nhttps://www.ear0.com/",
     "musket shot、flintlock、black powder",
     "瞬态峰值要压限（Limiter），否则和 UI 音抢动态"],
    [11, "攻击音效（投掷）", "类似我的世界投掷，但是沉闷一些",
     "短促 air whoosh + 低频闷'咚'；去掉 MC 那种清脆感",
     "Freesound｜q=throw+whoosh\nhttps://freesound.org/search/?q=throw+whoosh",
     "OpenGameArt｜搜索 throw / swoosh\nhttps://opengameart.org/art-search-advanced?keys=throw",
     "爱给网｜『投掷/挥动』\nhttps://www.aigei.com/",
     "throw whoosh low、stone toss",
     "把 whoosh 高通砍到 2kHz 以下即可'沉闷化'"],
    [12, "敌人死亡音效", "火焰熄灭 / 沙子散开，然后立刻倒地的感觉",
     "三段式：短'噗'熄灭 + 沙粒散落 + 闷倒地；总长 ≤700ms",
     "Freesound｜q=fire+extinguish / sand+pour\nhttps://freesound.org/search/?q=fire+extinguish",
     "freesfx｜搜索 fire / sand\nhttps://www.freesfx.co.uk/",
     "OpenGameArt｜搜索 death / defeat sfx\nhttps://opengameart.org/art-search-advanced?keys=death",
     "fire extinguish、sand scatter、body fall",
     "三段素材用 Audacity 拼一条，做 3 个变体防重复感"],
    [13, "胜利音效", "敲铜锣",
     "大锣重击 + 长尾 2-3s；可叠一记堂鼓收束",
     "Creazilla｜《Gong》by Rabban（CC0，Freesound 源，18s）\nhttps://creazilla.com/media/audio/15454484/gong",
     "Freesound｜juskiddink \"Gong\"（CC BY，需署名）\nhttps://freesound.org/s/86773/",
     "淘声网｜『锣』\nhttps://www.tosound.com/",
     "gong hit、chinese gong、tam tam",
     "截取前 2.5s；CC BY 版本记得写进 CREDITS"],
    [14, "失败音效", "快速三连敲闷鼓",
     "堂鼓闷击三连（约 120ms 间隔）+ 逐渐走低的尾音",
     "Freesound｜q=taiko / muffled drum\nhttps://freesound.org/search/?q=taiko",
     "Pixabay｜搜索 drum hit\nhttps://pixabay.com/zh/sound-effects/search/drum/",
     "freesfx｜搜索 drum\nhttps://www.freesfx.co.uk/",
     "taiko hit、muffled drum、low tom",
     "三连间隔固定 120ms，第三击做 -3dB 且加长尾"],
    [15, "建造音效", "急促多人脚步声",
     "4-6 人急促脚步 + 工具敲击点缀；300-500ms",
     "Freesound｜q=multiple+footsteps\nhttps://freesound.org/search/?q=multiple+footsteps",
     "freesfx｜搜索 footsteps\nhttps://www.freesfx.co.uk/",
     "耳聆网｜『脚步』\nhttps://www.ear0.com/",
     "crowd footsteps、running steps group",
     "单人脚步可复制 3 份做 30-60ms 偏移，伪造成多人"],
    [16, "建造完成音效", "喝一声",
     "单人短促'喝！'+ 木槌落定；明亮、正向",
     "Freesound｜q=grunt / shout effort\nhttps://freesound.org/search/?q=grunt",
     "OpenGameArt｜搜索 voice / grunt\nhttps://opengameart.org/art-search-advanced?keys=voice",
     "爱给网｜『喊/号子/喝声』\nhttps://www.aigei.com/",
     "grunt、hey shout、effort voice",
     "中文'嘿！'更贴合题材；可自录（手机 + 安静房间足够）"],
    [17, "塔防回收音效", "踩草地 / 笔一划",
     "草叶摩擦 + 短 swish，180-300ms，音量 -10dB",
     "Freesound｜q=grass+step / swish\nhttps://freesound.org/search/?q=grass+step",
     "freesfx｜搜索 swish / grass\nhttps://www.freesfx.co.uk/",
     "淘声网｜『草/摩擦』\nhttps://www.tosound.com/",
     "grass rustle、cloth swish、pen stroke",
     "回收是高频操作，音色必须'轻'，否则烦人；与按钮音区分开"],
]


def build_audio_xlsx():
    wb = Workbook()
    ws = wb.active
    ws.title = "音乐音效-素材来源"
    write_sheet(ws, AUD_HEADERS, [6, 18, 30, 34, 42, 42, 34, 26, 40], AUD_ROWS,
                freeze="C3",
                title="烽火守望 · 音乐与音效素材来源表（每项 3 个来源）")
    ws2 = wb.create_sheet("中国古典乐器音源建议")
    rows = [
        ["大战鼓 / 堂鼓", "波次预警、战斗 BGM 骨架", "Freesound: taiko / war drum；freesfx: drum",
         "CC0 优先", "低频 60-120Hz 要给足，但混音时 -6dB 让出人声/UI 频段"],
        ["铜锣 / 云锣", "胜利、段落转折", "Creazilla Gong (CC0)、Freesound 86773 (CC BY)",
         "CC0 / CC BY", "长尾 2-3s，注意与 BGM 尾音打架，做侧链或 -4dB"],
        ["古筝", "选关、波次间、标题点缀", "Pixabay: chinese zither、guzheng",
         "Pixabay License", "轮指/刮奏适合做'暗流涌动'的紧张感"],
        ["二胡", "标题、开始 BGM 的情绪主奏", "Pixabay: erhu；耳聆网: 二胡",
         "Pixabay License / CC", "长弓滑音最能出'悲壮'，音准偏差是特色不是缺陷"],
        ["琵琶", "战斗 BGM 的密集节奏", "Freesound: pipa；淘声网: 琵琶",
         "CC0 / CC BY", "轮指可与战鼓十六分音符对位"],
        ["箫 / 竹笛", "标题'宁静'段、迷雾氛围", "Pixabay: bamboo flute / dizi",
         "Pixabay License", "气声（breath noise）不要压掉，是'中国风'辨识点"],
        ["唢呐", "战斗高潮刺入", "Freesound: suona；爱给网: 唢呐",
         "CC0 / 站内条款", "音量极大，务必 Limiter + -8dB，只在高潮 4-8 小节出现"],
        ["梆子 / 木鱼", "UI 点击、节拍点缀", "freesfx: wood block；Freesound: woodblock",
         "免费商用 / CC0", "与'按钮音效=轻敲厚木板'共用一条素材即可"],
    ]
    write_sheet(ws2, ["乐器", "在本项目中的用法", "推荐检索来源", "授权", "混音要点"],
                [20, 34, 46, 20, 44], rows, freeze="A2")
    p = os.path.join(OUT, "烽火守望_音乐音效_素材来源.xlsx")
    wb.save(p)
    print("audio xlsx ok ->", os.path.basename(p))


if __name__ == "__main__":
    build_demo()
    build_art_xlsx()
    build_audio_xlsx()
    print("done")
