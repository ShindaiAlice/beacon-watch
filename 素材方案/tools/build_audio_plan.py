# -*- coding: utf-8 -*-
"""音乐音效采集执行单
把上一轮 17 项 x 3 来源的"来源池"升级为可执行采集单：
主选 / 备选1 / 备选2 + 目标参数 + 验收标准 + 采集状态 + 目标文件名
"""
import os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

HDR_FILL = PatternFill("solid", fgColor="1F3864")
HDR_FONT = Font(color="FFFFFF", bold=True, size=10)
THIN = Side(style="thin", color="BFBFBF")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
WRAP = Alignment(wrap_text=True, vertical="top")
CENTER = Alignment(wrap_text=True, vertical="center", horizontal="center")

H = ["序号", "资产", "主选（优先下载）", "备选 1", "备选 2",
     "目标参数（时长/BPM/调式）", "验收标准（可测）", "采集状态", "目标文件名"]
W = [5, 16, 40, 36, 34, 30, 40, 12, 22]

ROWS = [
    [1, "标题BGM", "Pixabay《Forbidden Echoes》中国·东方·史诗\nhttps://pixabay.com/zh/music/upbeat-forbidden-echoes-436919/",
     "OpenGameArt《Oriental Music C64 Style》(CC-BY 3.0/CC0)\nhttps://opengameart.org/content/oriental-music-c64-style",
     "Otomusu《Mist Over the Garden Wall》(二胡/琵琶/笛/古筝，商用免费)\nhttps://otomusu.com/2026/10/26/mist-over-the-garden-wall/",
     "≥120s 可循环；BPM 84-96；羽调式；前 8s 留白后鼓进",
     "①无削波(峰值≤-1dBFS)；②循环点无明显断点；③鼓点密度中(不密集)；④无电子鼓音色",
     "未开始", "bgm_title.ogg"],
    [2, "选关&设置BGM", "Pixabay《Chinese》- Kulakovka（古筝+笛，宁静）\nhttps://pixabay.com/zh/music/china-chinese-295886/",
     "Pixabay《Good music》东方风情（竹笛+古筝）\nhttps://pixabay.com/zh/music/acoustic-group-good-music-333619/",
     "Otomusu《A Boat in the Ink Painting》（水墨感，2:43）\nhttps://otomusu.com/en/music/",
     "≥90s 可循环；BPM 72-84；无鼓或少鼓；五声羽/商调",
     "①不能'欢乐'(避开大调欢快旋律)；②有轻微紧张感(低音持续音)；③循环无爆点",
     "未开始", "bgm_select.ogg"],
    [3, "关卡BGM-开始", "Pixabay《guzheng erhu (4)》- RainStreetCat\nhttps://pixabay.com/de/music/schl%25C3%25A4gt-guzheng-erhu-4-415096/",
     "OpenGameArt 搜 battle preparation（CC0）\nhttps://opengameart.org/art-search-advanced?keys=battle+preparation",
     "freesfx 战鼓分层自拼\nhttps://www.freesfx.co.uk/",
     "90-150s；BPM 60→100 渐强；前 20s 不爆；二胡长弓进旋律",
     "①首 8s 必须平缓；②40s 内完成一次明显渐强；③渐强段可切给战斗 BGM 无缝",
     "未开始", "bgm_level_start.ogg"],
    [4, "关卡BGM-战斗", "Creazilla《Laments of the War》- Cethiel（CC0，战鼓+合唱）\nhttps://creazilla.com/media/audio/15537056/laments-of-the-war",
     "Pixabay 搜 battle drums（可商用）\nhttps://pixabay.com/zh/music/search/battle%20drums/",
     "Pixabay《Taiko Drum》SoundReality 作鼓层叠加\nhttps://pixabay.com/sound-effects/film-special-effects-taiko-drum-367656/",
     "≥120s 可循环；BPM 120-140；密集战鼓 + 唢呐/琵琶刺入",
     "①'中式战场'感(鼓+唢呐，非西式管弦)；②循环点对齐小节；③与波次间 BGM 同调性",
     "未开始", "bgm_level_battle.ogg"],
    [5, "关卡BGM-波次间", "Pixabay 搜 oriental ambient\nhttps://pixabay.com/zh/music/search/oriental%20ambient/",
     "OpenGameArt 搜 ambient loop（CC0）\nhttps://opengameart.org/art-search-advanced?keys=ambient+loop",
     "耳聆网 环境声（风/水/鸟）\nhttps://www.ear0.com/",
     "60-90s；音景型(无明显节拍)；比战斗段 -6dB",
     "①有'喘口气'感；②古筝单音/风声为主；③切换时音量差 -6dB 不突兀",
     "未开始", "bgm_level_inter.ogg"],
    [6, "按钮音效", "freesfx 搜 wood knock\nhttps://www.freesfx.co.uk/",
     "sfxmint《Solid Wood Knock》(CC0, WAV)\nhttps://sfxmint.com/sounds/impact-wood-knock-56",
     "爱给网 木头敲击\nhttps://www.aigei.com/",
     "40-90ms；-12dB；3 个音高变体",
     "①短促不拖尾；②连点不糊；③比 SFX 总线低 6dB",
     "未开始", "sfx_ui_click_0{1,2,3}.wav"],
    [7, "受伤音效", "Freesound 搜 flesh stab（筛 CC0）\nhttps://freesound.org/search/?q=flesh+stab",
     "OpenGameArt 搜 hit flesh\nhttps://opengameart.org/art-search-advanced?keys=hit+flesh",
     "淘声网 受伤/打击\nhttps://www.tosound.com/",
     "80-200ms；低频为主；3 变体",
     "①无 >4kHz 尖锐成分；②'刺中不击穿'；③连打不刺耳",
     "未开始", "sfx_hit_flesh_0{1,2,3}.wav"],
    [8, "波次预警（号角）", "nullrights《War Horns》- Eldritch Grim（CC0）\nhttps://nullrights.com/track/020nszi8x6",
     "淘声网「吹黄铜喇叭」19s（截前 2s）\nhttps://www.tosound.com/sound/sound-KdqxoaK2/",
     "freesfx 搜 horn / bugle\nhttps://www.freesfx.co.uk/",
     "1.5-2.5s；带混响尾；中高频",
     "①混战中可辨识；②与箭/火器频段错开；③不盖过 BGM",
     "未开始", "sfx_wave_horn.wav"],
    [9, "攻击音效（箭）", "Freesound「Bow Drawn」(CC0)\nhttps://freesound.org/s/490556/",
     "Freesound「Longbow Release 2.wav」\nhttps://freesound.org/s/394179/",
     "freesfx 搜 bow arrow\nhttps://www.freesfx.co.uk/",
     "60-180ms；音高略高于火器",
     "①放弦感明确；②多塔齐射限 4 路并发；③无爆音",
     "未开始", "sfx_atk_arrow.wav"],
    [10, "攻击音效（火器）", "Pixabay《Brown Bess Musket Sound》\nhttps://pixabay.com/sound-effects/film-special-effects-brown-bess-musket-sound-326211/",
     "Pixabay《musket》fennelliott\nhttps://pixabay.com/sound-effects/film-special-effects-musket-82280/",
     "Pixabay《Musket Shot》mlsulli\nhttps://pixabay.com/sound-effects/film-special-effects-musket-shot-86526/",
     "150-400ms（含烟雾尾）；瞬态强",
     "①'啪'+烟嘶；②明代火铳感(非现代枪)；③Limiter 后峰值 ≤-1dBFS",
     "未开始", "sfx_atk_gun.wav"],
    [11, "攻击音效（投掷）", "Freesound 搜 throw whoosh\nhttps://freesound.org/search/?q=throw+whoosh",
     "OpenGameArt 搜 throw\nhttps://opengameart.org/art-search-advanced?keys=throw",
     "爱给网 投掷/挥动\nhttps://www.aigei.com/",
     "120-250ms；低频闷响",
     "①比 MC 投掷更沉(高通砍到 2kHz 以下)；②无清脆感",
     "未开始", "sfx_atk_throw.wav"],
    [12, "敌人死亡音效", "Freesound 搜 fire extinguish\nhttps://freesound.org/search/?q=fire+extinguish",
     "freesfx 搜 sand / fire\nhttps://www.freesfx.co.uk/",
     "OpenGameArt 搜 death sfx\nhttps://opengameart.org/art-search-advanced?keys=death",
     "≤700ms；三段式(噗→沙→倒地)；3 变体",
     "①三段清晰可辨；②末段有'倒地'重量感；③变体间不重复",
     "未开始", "sfx_enemy_die_0{1,2,3}.wav"],
    [13, "胜利音效", "Creazilla《Gong》- Rabban（CC0，18s）\nhttps://creazilla.com/media/audio/15454484/gong",
     "Freesound juskiddink「Gong」(CC BY，需署名)\nhttps://freesound.org/s/86773/",
     "爱给网「铜锣一声开场」\nhttps://www.aigei.com/item/tong_luo_yi_she.html",
     "2.0-3.0s；长尾；可叠一记堂鼓",
     "①真实锣声(非合成)；②尾音不糊；③CC BY 版本必须进 CREDITS",
     "未开始", "sfx_win_gong.wav"],
    [14, "失败音效", "Freesound 搜 taiko / muffled drum\nhttps://freesound.org/search/?q=taiko",
     "Pixabay《Taiko Drum》作素材截取\nhttps://pixabay.com/sound-effects/film-special-effects-taiko-drum-367656/",
     "freesfx 搜 drum\nhttps://www.freesfx.co.uk/",
     "600-900ms；三连间隔固定 120ms",
     "①三连清晰；②第三击 -3dB 且加长尾；③'闷'不通透",
     "未开始", "sfx_lose_drum.wav"],
    [15, "建造音效", "Freesound 搜 multiple footsteps\nhttps://freesound.org/search/?q=multiple+footsteps",
     "freesfx 搜 footsteps\nhttps://www.freesfx.co.uk/",
     "耳聆网 脚步\nhttps://www.ear0.com/",
     "300-500ms；多人急促",
     "①听得出≥3 人；②有工具敲击点缀；③不与 UI 音混淆",
     "未开始", "sfx_build_work.wav"],
    [16, "建造完成音效", "Freesound 搜 grunt / shout effort\nhttps://freesound.org/search/?q=grunt",
     "OpenGameArt 搜 voice\nhttps://opengameart.org/art-search-advanced?keys=voice",
     "爱给网 号子/喝声\nhttps://www.aigei.com/",
     "200-400ms；单人短喝；明亮",
     "①正向情绪；②中文'嘿'更贴题(可自录)；③含木槌落定",
     "未开始", "sfx_build_done.wav"],
    [17, "塔防回收音效", "Freesound 搜 grass step\nhttps://freesound.org/search/?q=grass+step",
     "freesfx 搜 swish / grass\nhttps://www.freesfx.co.uk/",
     "淘声网 草/摩擦\nhttps://www.tosound.com/",
     "180-300ms；-10dB；轻",
     "①高频操作下不烦人；②与按钮音区分；③草叶+轻 swish",
     "未开始", "sfx_tower_recycle.wav"],
]

MIX_HEADERS = ["总线", "音量", "压缩/限制", "Unity 设置", "说明"]
MIX_ROWS = [
    ["Master", "-3 dB", "Limiter -1 dBFS", "AudioMixer 主输出", "防叠音削波"],
    ["BGM", "-8 dB", "轻压缩 2:1", "Streaming + Vorbis", "战斗段/波次间靠 -6dB 切换"],
    ["SFX", "-6 dB", "无", "Decompress On Load + PCM", "箭/火器 4 路 AudioSource 池"],
    ["UI", "-12 dB", "无", "Decompress On Load", "按钮/回收比 SFX 低 6dB"],
    ["Ambience", "-18 dB", "无", "Streaming", "风/水垫底"],
]

SPEC_HEADERS = ["类型", "格式", "采样率/位深", "声道", "说明"]
SPEC_ROWS = [
    ["BGM", "OGG Vorbis 128kbps", "44.1 kHz", "立体声", "循环点对齐小节线；导出前 -1dBFS"],
    ["SFX", "WAV PCM", "44.1 kHz / 16 bit", "单声道", "短音效用 WAV 延迟更低"],
    ["UI", "WAV PCM", "44.1 kHz / 16 bit", "单声道", "统一 -12dB 归一"],
    ["环境", "OGG Vorbis 96kbps", "44.1 kHz", "立体声", "可循环 30s 起"],
]

VERIFIED_HEADERS = ["素材", "页面", "授权", "用在哪一项", "本轮核实方式"]
VERIFIED_ROWS = [
    ["Seamless 64px RPG Tiles — CodeSpree", "https://opengameart.org/content/seamless-64px-rpg-tiles", "CC BY-SA 4.0", "（美术）地形", "抓取页面 + 实际下载 630,782 字节，114 张全 64×64"],
    ["Top-down RPG Assets — CodeSpree", "https://opengameart.org/content/425-free-top-down-tiled-rpg-assets", "CC BY-SA 4.0", "（美术）物件", "抓取页面 + 实际下载 7,395,378 字节，402 张"],
    ["UI Pack — Kenney", "https://kenney.nl/assets/ui-pack", "CC0", "（美术）UI", "抓取页面，430 资产"],
    ["Minimalist Chinese Temple tileset — bart", "https://opengameart.org/content/minimalist-chinese-temple-tileset", "CC BY 3.0", "（美术）中式门楼参考", "抓取页面"],
    ["《Forbidden Echoes》", "https://pixabay.com/zh/music/upbeat-forbidden-echoes-436919/", "Pixabay License", "1 标题BGM", "检索结果含曲目页"],
    ["《Chinese》— Kulakovka", "https://pixabay.com/zh/music/china-chinese-295886/", "Pixabay License", "2 选关BGM", "检索结果含曲目页"],
    ["《Good music》— 东方风情", "https://pixabay.com/zh/music/acoustic-group-good-music-333619/", "Pixabay License", "2 选关BGM 备选", "检索结果含曲目页"],
    ["《guzheng erhu (4)》— RainStreetCat", "https://pixabay.com/de/music/schl%25C3%25A4gt-guzheng-erhu-4-415096/", "Pixabay License", "3 关卡开始BGM", "检索结果含曲目页"],
    ["《Laments of the War》— Cethiel", "https://creazilla.com/media/audio/15537056/laments-of-the-war", "CC0", "4 战斗BGM", "检索结果含 3:48 时长与授权"],
    ["《War Horns》— Eldritch Grim", "https://nullrights.com/track/020nszi8x6", "CC0", "8 波次预警", "检索结果含 OGA 来源与 CC0 声明"],
    ["《Gong》— Rabban", "https://creazilla.com/media/audio/15454484/gong", "CC0", "13 胜利音效", "检索结果含 17.9s 时长"],
    ["「Bow Drawn」/「Longbow Release 2」", "https://freesound.org/s/490556/ · /s/394179/", "CC0", "9 箭", "检索结果（CC0 素材清单引用）"],
    ["「Gong」— juskiddink", "https://freesound.org/s/86773/", "CC BY", "13 胜利备选", "检索结果（需署名）"],
    ["《Taiko Drum》— SoundReality", "https://pixabay.com/sound-effects/film-special-effects-taiko-drum-367656/", "Pixabay License", "4/14 鼓层", "检索结果含 19,748 下载量"],
    ["《Brown Bess Musket Sound》", "https://pixabay.com/sound-effects/film-special-effects-brown-bess-musket-sound-326211/", "Pixabay License", "10 火器", "检索结果含音效页"],
    ["《Solid Wood Knock》", "https://sfxmint.com/sounds/impact-wood-knock-56", "CC0", "6 按钮", "检索结果含 CC0 与 WAV 规格"],
    ["「铜锣一声开场」", "https://www.aigei.com/item/tong_luo_yi_she.html", "站内条款", "13 胜利备选", "检索结果含时长/格式"],
    ["《Oriental Music C64 Style》— skrjablin", "https://opengameart.org/content/oriental-music-c64-style", "CC-BY 3.0 / CC0", "1 标题备选", "检索结果（CREDITS.TXT 引用）"],
    ["《Mist Over the Garden Wall》— Otomusu", "https://otomusu.com/2026/10/26/mist-over-the-garden-wall/", "免费商用/加工可", "1 标题备选", "检索结果含乐器与利用条件"],
]


def style(ws, headers, widths, rows, title, freeze="A3", status_col=None):
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=len(headers))
    c = ws.cell(row=1, column=1, value=title)
    c.font = Font(bold=True, size=12, color="FFFFFF")
    c.fill = PatternFill("solid", fgColor="8C2D2D")
    c.alignment = CENTER
    ws.row_dimensions[1].height = 24
    for j, h in enumerate(headers, 1):
        c = ws.cell(row=2, column=j, value=h)
        c.fill = HDR_FILL
        c.font = HDR_FONT
        c.alignment = CENTER
        c.border = BORDER
    for i, row in enumerate(rows, 3):
        for j, v in enumerate(row, 1):
            c = ws.cell(row=i, column=j, value=v)
            c.alignment = WRAP
            c.border = BORDER
            c.font = Font(size=10)
    for j, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(j)].width = w
    ws.freeze_panes = freeze
    ws.auto_filter.ref = "A2:%s%d" % (get_column_letter(len(headers)), 2 + len(rows))
    if status_col:
        dv = DataValidation(type="list",
                            formula1='"未开始,已下载,已试听,已入库,已弃用"',
                            allow_blank=True)
        ws.add_data_validation(dv)
        col = get_column_letter(status_col)
        dv.add("%s3:%s%d" % (col, col, 2 + len(rows)))


def main():
    wb = Workbook()
    ws = wb.active
    ws.title = "采集执行单"
    style(ws, H, W, ROWS,
          "烽火守望 · 音乐音效采集执行单（17 项，每项主选+2 备选）",
          status_col=8)

    ws2 = wb.create_sheet("混音与引擎配置")
    style(ws2, MIX_HEADERS, [16, 12, 24, 34, 40], MIX_ROWS,
          "混音总线与 Unity AudioMixer 配置", freeze="A2")

    ws3 = wb.create_sheet("音频规格与命名")
    style(ws3, SPEC_HEADERS, [16, 26, 22, 14, 46], SPEC_ROWS,
          "音频格式规格", freeze="A2")

    ws4 = wb.create_sheet("已核实素材索引")
    style(ws4, VERIFIED_HEADERS, [40, 58, 22, 26, 40], VERIFIED_ROWS,
          "本轮已核实素材索引（含核实方式，未核实项不列入）", freeze="A2")

    p = os.path.join(ROOT, "烽火守望_音乐音效_采集执行单.xlsx")
    wb.save(p)
    print("audio plan ok ->", os.path.basename(p))


if __name__ == "__main__":
    main()
