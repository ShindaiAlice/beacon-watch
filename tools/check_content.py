#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""烽火守望 / Beacon Watch —— 内容校验

校验 data/ 下的塔、敌人、地图、波次是否合法且互相引用一致。
零第三方依赖，CI 与本地都能直接跑：

    python tools/check_content.py
    python tools/check_content.py --verbose

退出码：0 全部通过；1 有错误。
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

VALID_TILE_CHARS = set("GPWBFM#SEL")
BUILDABLE = set("GB")
WALKABLE = set("PSEL")
VALID_ATTACK_TYPES = {"single", "splash", "projectile"}
VALID_TRAITS = {"fast", "stealth", "flying"}


class Report:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []
        self.checks = 0

    def check(self, ok: bool, where: str, message: str) -> bool:
        self.checks += 1
        if not ok:
            self.errors.append(f"{where}: {message}")
        return ok

    def warn(self, where: str, message: str) -> None:
        self.warnings.append(f"{where}: {message}")


def load(path: Path, rep: Report) -> dict | None:
    if not path.is_file():
        rep.errors.append(f"{path.relative_to(ROOT)}: 文件不存在")
        return None
    try:
        with path.open(encoding="utf-8") as fh:
            return json.load(fh)
    except json.JSONDecodeError as exc:
        rep.errors.append(f"{path.relative_to(ROOT)}: JSON 解析失败 —— {exc}")
        return None


def is_number(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def positive(value, rep: Report, where: str, name: str) -> None:
    if not rep.check(is_number(value), where, f"{name} 必须是数字"):
        return
    rep.check(value > 0, where, f"{name} 必须 > 0（当前 {value}）")


def non_negative(value, rep: Report, where: str, name: str) -> None:
    if not rep.check(is_number(value), where, f"{name} 必须是数字"):
        return
    rep.check(value >= 0, where, f"{name} 必须 >= 0（当前 {value}）")


# ---------------------------------------------------------------- 塔
def check_towers(rep: Report) -> dict[str, dict]:
    doc = load(DATA / "towers.json", rep)
    if doc is None:
        return {}
    towers = doc.get("towers")
    if not rep.check(isinstance(towers, list) and towers, "towers.json", "towers 必须是非空数组"):
        return {}

    by_id: dict[str, dict] = {}
    for i, tw in enumerate(towers):
        where = f"towers.json[{i}]"
        if not rep.check(isinstance(tw, dict), where, "必须是对象"):
            continue
        tid = tw.get("id")
        if not rep.check(isinstance(tid, str) and tid, where, "缺少 id"):
            continue
        where = f"towers.json:{tid}"
        rep.check(tid not in by_id, where, "id 重复")
        by_id[tid] = tw
        rep.check(tid.startswith("tower_"), where, f"id 应以 tower_ 开头（当前 {tid}）")
        rep.check(isinstance(tw.get("name"), dict) and tw["name"].get("zh"), where, "缺少 name.zh")

        build = tw.get("build") or {}
        positive(build.get("cost"), rep, where, "build.cost")
        positive(build.get("buildTime"), rep, where, "build.buildTime")
        footprint = build.get("footprint")
        rep.check(
            isinstance(footprint, list) and len(footprint) == 2 and all(is_number(v) and v >= 1 for v in footprint),
            where,
            "build.footprint 必须是 [宽, 高] 且 >= 1",
        )

        attack = tw.get("attack") or {}
        atype = attack.get("type")
        rep.check(atype in VALID_ATTACK_TYPES, where, f"attack.type 必须是 {sorted(VALID_ATTACK_TYPES)} 之一（当前 {atype}）")
        if atype == "splash":
            positive(attack.get("splashRadius"), rep, where, "attack.splashRadius")
        if atype == "projectile":
            positive(attack.get("projectileSpeed"), rep, where, "attack.projectileSpeed")

        targets = tw.get("targets")
        rep.check(isinstance(targets, list) and targets, where, "targets 必须是非空数组")
        if isinstance(targets, list):
            for t in targets:
                rep.check(t in {"ground", "air"}, where, f"targets 含未知值 {t}")

        levels = tw.get("levels")
        if not rep.check(isinstance(levels, list) and levels, where, "levels 必须是非空数组"):
            continue
        rep.check(len(levels) <= 3, where, f"等级最多 3 级（当前 {len(levels)}）")
        for j, lv in enumerate(levels):
            lw = f"{where}.levels[{j}]"
            rep.check(lv.get("level") == j + 1, lw, f"level 必须从 1 连续递增（当前 {lv.get('level')}）")
            positive(lv.get("damage"), rep, lw, "damage")
            positive(lv.get("range"), rep, lw, "range")
            positive(lv.get("interval"), rep, lw, "interval")
            positive(lv.get("sight"), rep, lw, "sight")
            is_last = j == len(levels) - 1
            if is_last:
                rep.check(lv.get("upgradeCost") is None, lw, "最后一层的 upgradeCost 必须是 null")
            else:
                positive(lv.get("upgradeCost"), rep, lw, "upgradeCost")
                positive(lv.get("upgradeTime"), rep, lw, "upgradeTime")
                nxt = levels[j + 1]
                if is_number(lv.get("damage")) and is_number(nxt.get("damage")):
                    rep.check(nxt["damage"] > lv["damage"], lw, "伤害必须逐级递增")
                if is_number(lv.get("range")) and is_number(nxt.get("range")):
                    rep.check(nxt["range"] >= lv["range"], lw, "射程不得逐级下降")
    return by_id


# ---------------------------------------------------------------- 敌人
def check_enemies(rep: Report) -> dict[str, dict]:
    doc = load(DATA / "enemies.json", rep)
    if doc is None:
        return {}
    enemies = doc.get("enemies")
    if not rep.check(isinstance(enemies, list) and enemies, "enemies.json", "enemies 必须是非空数组"):
        return {}

    by_id: dict[str, dict] = {}
    for i, en in enumerate(enemies):
        where = f"enemies.json[{i}]"
        if not rep.check(isinstance(en, dict), where, "必须是对象"):
            continue
        eid = en.get("id")
        if not rep.check(isinstance(eid, str) and eid, where, "缺少 id"):
            continue
        where = f"enemies.json:{eid}"
        rep.check(eid not in by_id, where, "id 重复")
        by_id[eid] = en
        rep.check(isinstance(en.get("name"), dict) and en["name"].get("zh"), where, "缺少 name.zh")
        positive(en.get("hp"), rep, where, "hp")
        positive(en.get("speed"), rep, where, "speed")
        non_negative(en.get("armor"), rep, where, "armor")
        non_negative(en.get("bounty"), rep, where, "bounty")
        positive(en.get("leak"), rep, where, "leak")
        traits = en.get("traits", [])
        rep.check(isinstance(traits, list), where, "traits 必须是数组")
        if isinstance(traits, list):
            for t in traits:
                rep.check(t in VALID_TRAITS, where, f"traits 含未知值 {t}（可选 {sorted(VALID_TRAITS)}）")
    return by_id


# ---------------------------------------------------------------- 地图
def check_maps(rep: Report) -> dict[str, dict]:
    maps: dict[str, dict] = {}
    for path in sorted((DATA / "maps").glob("*.json")):
        doc = load(path, rep)
        if doc is None:
            continue
        rel = path.relative_to(ROOT)
        mid = doc.get("id")
        if not rep.check(isinstance(mid, str) and mid, str(rel), "缺少 id"):
            continue
        where = f"{rel}:{mid}"
        rep.check(mid not in maps, where, "地图 id 重复（文件名应与 id 一致）")
        maps[mid] = doc

        width, height = doc.get("width"), doc.get("height")
        rep.check(is_number(width) and width > 0, where, "width 必须 > 0")
        rep.check(is_number(height) and height > 0, where, "height 必须 > 0")

        tiles = doc.get("tiles")
        if not rep.check(isinstance(tiles, list) and tiles, where, "tiles 必须是非空字符串数组"):
            continue
        rep.check(len(tiles) == height, where, f"tiles 行数 {len(tiles)} 与 height {height} 不一致")
        for y, row in enumerate(tiles):
            if not rep.check(isinstance(row, str), where, f"tiles[{y}] 必须是字符串"):
                continue
            rep.check(len(row) == width, where, f"tiles[{y}] 长度 {len(row)} 与 width {width} 不一致")
            bad = set(row) - VALID_TILE_CHARS
            rep.check(not bad, where, f"tiles[{y}] 含非法字符 {sorted(bad)}")

        def char_at(x: int, y: int) -> str:
            if 0 <= y < len(tiles) and 0 <= x < len(tiles[y]):
                return tiles[y][x]
            return "?"

        gate = doc.get("gate")
        if rep.check(isinstance(gate, list) and len(gate) == 2, where, "gate 必须是 [x, y]"):
            gx, gy = gate
            rep.check(char_at(gx, gy) == "E", where, f"gate({gx},{gy}) 所在地形应为 E（当前 {char_at(gx, gy)}）")

        paths = doc.get("paths")
        if not rep.check(isinstance(paths, dict) and paths, where, "paths 必须是非空对象"):
            continue
        for pid, points in paths.items():
            pw = f"{where}.paths.{pid}"
            if not rep.check(isinstance(points, list) and len(points) >= 2, pw, "折点至少 2 个"):
                continue
            for k, pt in enumerate(points):
                if not rep.check(isinstance(pt, list) and len(pt) == 2 and all(is_number(v) for v in pt), pw, f"折点[{k}] 必须是 [x, y]"):
                    continue
                x, y = int(pt[0]), int(pt[1])
                rep.check(char_at(x, y) in WALKABLE, pw, f"折点[{k}]({x},{y}) 地形为 {char_at(x, y)}，应可通行（{sorted(WALKABLE)}）")
            for k in range(len(points) - 1):
                (x1, y1), (x2, y2) = points[k], points[k + 1]
                rep.check(
                    int(x1) == int(x2) or int(y1) == int(y2),
                    pw,
                    f"折点 {k}→{k+1} 必须是水平或垂直线段（({x1},{y1})→({x2},{y2})）",
                )
            # 折线段上的每一格都必须是可通行的
            for k in range(len(points) - 1):
                x1, y1 = int(points[k][0]), int(points[k][1])
                x2, y2 = int(points[k + 1][0]), int(points[k + 1][1])
                step_x = (x2 > x1) - (x2 < x1)
                step_y = (y2 > y1) - (y2 < y1)
                x, y = x1, y1
                while (x, y) != (x2, y2):
                    rep.check(char_at(x, y) in WALKABLE, pw, f"路径经过 ({x},{y}) 但地形是 {char_at(x, y)}")
                    x += step_x
                    y += step_y

        positive(doc.get("startGold"), rep, where, "startGold")
        positive(doc.get("startLife"), rep, where, "startLife")
    return maps


# ---------------------------------------------------------------- 波次
def check_waves(rep: Report, enemies: dict[str, dict], maps: dict[str, dict]) -> None:
    for path in sorted((DATA / "waves").glob("*.json")):
        doc = load(path, rep)
        if doc is None:
            continue
        rel = path.relative_to(ROOT)
        wid = doc.get("id")
        if not rep.check(isinstance(wid, str) and wid, str(rel), "缺少 id"):
            continue
        where = f"{rel}:{wid}"

        map_id = doc.get("map")
        if rep.check(isinstance(map_id, str) and map_id, where, "缺少 map"):
            rep.check(map_id in maps, where, f"引用了不存在的地图 {map_id}")
        known_paths = set()
        if isinstance(map_id, str) and map_id in maps:
            known_paths = set((maps[map_id].get("paths") or {}).keys())

        waves = doc.get("waves")
        if not rep.check(isinstance(waves, list) and waves, where, "waves 必须是非空数组"):
            continue

        seen: set[str] = set()
        last_at = -1.0
        for i, wv in enumerate(waves):
            lw = f"{where}.waves[{i}]"
            if not rep.check(isinstance(wv, dict), lw, "必须是对象"):
                continue
            wvid = wv.get("id")
            if not rep.check(isinstance(wvid, str) and wvid, lw, "缺少 id"):
                continue
            lw = f"{where}.{wvid}"
            rep.check(wvid not in seen, lw, "波次 id 重复")
            seen.add(wvid)
            non_negative(wv.get("at"), rep, lw, "at")
            if is_number(wv.get("at")):
                rep.check(wv["at"] >= last_at, lw, f"at 应不减（前一波 {last_at}，当前 {wv['at']}）")
                last_at = wv["at"]
            reward = wv.get("reward") or {}
            non_negative(reward.get("gold"), rep, lw, "reward.gold")

            groups = wv.get("groups")
            if not rep.check(isinstance(groups, list) and groups, lw, "groups 必须是非空数组"):
                continue
            for j, grp in enumerate(groups):
                gw = f"{lw}.groups[{j}]"
                en = grp.get("enemy")
                rep.check(en in enemies, gw, f"引用了不存在的敌人 {en}")
                rep.check(isinstance(grp.get("count"), int) and grp["count"] > 0, gw, "count 必须是正整数")
                positive(grp.get("interval"), rep, gw, "interval")
                non_negative(grp.get("delay", 0), rep, gw, "delay")
                p = grp.get("path")
                rep.check(isinstance(p, str) and p, gw, "缺少 path")
                if isinstance(p, str) and known_paths:
                    rep.check(p in known_paths, gw, f"引用了地图里不存在的路径 {p}（可用 {sorted(known_paths)}）")


# ---------------------------------------------------------------- 素材命名
def check_assets(rep: Report) -> None:
    art = ROOT / "Assets" / "Art" / "Tiles"
    cartoon = ROOT / "Assets" / "Art_Cartoon" / "Tiles"
    if not art.is_dir():
        rep.warn("Assets/Art/Tiles", "目录不存在，跳过素材检查")
        return
    prefixes = ("tile_", "obj_", "unit_", "mm_", "ui_")
    count = 0
    for png in art.rglob("*.png"):
        count += 1
        name = png.name
        rep.check(name.islower(), f"Assets/Art/Tiles/{png.name}", "文件名必须全小写")
        rep.check(name.startswith(prefixes), f"Assets/Art/Tiles/{png.name}", f"文件名必须以 {prefixes} 开头")
    for png in cartoon.rglob("*.png"):
        count += 1
        rep.check(png.name.islower(), f"Assets/Art_Cartoon/Tiles/{png.name}", "文件名必须全小写")
    print(f"  素材：扫描 {count} 张 PNG")

    # 两套皮肤同名可换皮（只报告差异，不判失败：数量本来就不同）
    if cartoon.is_dir():
        a = {p.name for p in art.rglob("*.png")}
        c = {p.name for p in cartoon.rglob("*.png")}
        shared = a & c
        if shared:
            print(f"  两套皮肤同名文件：{len(shared)} 张（换皮时可直接覆盖）")


def main() -> int:
    parser = argparse.ArgumentParser(description="校验 Beacon Watch 的内容数据")
    parser.add_argument("--verbose", action="store_true", help="打印通过的检查项数量与警告")
    args = parser.parse_args()

    rep = Report()
    towers = check_towers(rep)
    enemies = check_enemies(rep)
    maps = check_maps(rep)
    check_waves(rep, enemies, maps)
    check_assets(rep)

    print()
    print(f"塔 {len(towers)} · 敌人 {len(enemies)} · 地图 {len(maps)}")
    if args.verbose:
        print(f"检查项 {rep.checks} · 警告 {len(rep.warnings)}")
    for w in rep.warnings:
        print(f"[warn] {w}")

    if rep.errors:
        print(f"\n[FAIL] {len(rep.errors)} 个错误：")
        for e in rep.errors:
            print(f"  - {e}")
        return 1

    print(f"\n[OK] 全部 {rep.checks} 项检查通过")
    return 0


if __name__ == "__main__":
    sys.exit(main())
