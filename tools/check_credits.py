#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""烽火守望 / Beacon Watch —— 素材登记校验

目标：让「仓库里的每一张图」和「署名表里的每一行」永远对得上。
手写 CREDITS 迟早会漏，这个脚本就是防漏的那道闸。

校验内容
  1. Assets/Art/Tiles/_mapping.csv 每一行对应的文件真实存在
  2. assets 目录下每一张 PNG 都在 _mapping.csv 登记过（自绘目录除外）
  3. _mapping.csv 每行都有源文件名与用途（不能是空壳）
  4. CREDITS.md 里保留了必要的署名关键词（作者 + 许可）
  5. 自绘目录（Art_Cartoon）在 CREDITS.md 里被提到

用法
  python tools/check_credits.py           # 校验，出错退出码 1
  python tools/check_credits.py --write   # 顺带生成 docs/assets-index.md
"""

from __future__ import annotations

import argparse
import csv
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
THIRD_PARTY_ROOT = ROOT / "Assets" / "Art" / "Tiles"
SELF_DRAWN_ROOT = ROOT / "Assets" / "Art_Cartoon" / "Tiles"
MAPPING = THIRD_PARTY_ROOT / "_mapping.csv"
CREDITS = ROOT / "CREDITS.md"
INDEX_OUT = ROOT / "docs" / "assets-index.md"

REQUIRED_CREDITS_KEYWORDS = ["CodeSpree", "CC BY-SA 4.0", "LICENSE-ASSETS.md"]


class Report:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.notes: list[str] = []
        self.checks = 0

    def check(self, ok: bool, message: str) -> bool:
        self.checks += 1
        if not ok:
            self.errors.append(message)
        return ok


def load_mapping(rep: Report) -> list[dict[str, str]]:
    if not MAPPING.is_file():
        rep.errors.append(f"找不到 {MAPPING.relative_to(ROOT)}")
        return []
    with MAPPING.open(encoding="utf-8-sig", newline="") as fh:
        rows = [row for row in csv.DictReader(fh) if any((v or "").strip() for v in row.values())]
    rep.check(bool(rows), "_mapping.csv 是空的")
    return rows


def check_rows(rep: Report, rows: list[dict[str, str]]) -> None:
    for i, row in enumerate(rows, start=2):  # 2 = 表头之后的第一行
        filename = (row.get("项目文件名") or "").strip()
        source = (row.get("源文件名") or "").strip()
        usage = (row.get("用途") or "").strip()
        subdir = (row.get("子目录") or "").strip()

        rep.check(bool(filename), f"_mapping.csv 第 {i} 行缺少「项目文件名」")
        rep.check(bool(source), f"_mapping.csv 第 {i} 行（{filename}）缺少「源文件名」——无法溯源")
        rep.check(bool(usage), f"_mapping.csv 第 {i} 行（{filename}）缺少「用途」")
        rep.check(bool(subdir), f"_mapping.csv 第 {i} 行（{filename}）缺少「子目录」")

        if not filename:
            continue
        path = THIRD_PARTY_ROOT / subdir / filename if subdir else THIRD_PARTY_ROOT / filename
        rep.check(path.is_file(), f"_mapping.csv 登记了 {filename}，但文件不存在：{path.relative_to(ROOT)}")


def check_coverage(rep: Report, rows: list[dict[str, str]]) -> None:
    registered = {(row.get("项目文件名") or "").strip() for row in rows}
    on_disk = {p.name for p in THIRD_PARTY_ROOT.rglob("*.png")}

    missing_in_table = sorted(on_disk - registered)
    missing_on_disk = sorted(name for name in registered if name and name not in on_disk)

    for name in missing_in_table:
        rep.errors.append(f"Assets/Art/Tiles 下有未登记的素材：{name}（请补进 _mapping.csv 与 CREDITS.md）")
    for name in missing_on_disk:
        rep.errors.append(f"_mapping.csv 里登记了但磁盘上没有：{name}")

    rep.checks += 1
    if not missing_in_table and not missing_on_disk:
        rep.notes.append(f"第三方素材：{len(on_disk)} 张全部登记且存在")


def check_credits(rep: Report) -> None:
    if not CREDITS.is_file():
        rep.errors.append("找不到 CREDITS.md")
        return
    text = CREDITS.read_text(encoding="utf-8")
    for keyword in REQUIRED_CREDITS_KEYWORDS:
        rep.check(keyword in text, f"CREDITS.md 缺少必要署名关键词：{keyword}")
    rep.check("Art_Cartoon" in text, "CREDITS.md 未提及自绘目录 Assets/Art_Cartoon/")


def summarize(rep: Report, rows: list[dict[str, str]]) -> None:
    by_license = Counter((row.get("项目资产") or "").split("-")[0] for row in rows)
    if by_license:
        detail = "、".join(f"{k or '未分类'} {v} 张" for k, v in by_license.most_common())
        rep.notes.append(f"分类统计：{detail}")


def write_index(rows: list[dict[str, str]]) -> Path:
    lines = [
        "# 素材索引（自动生成）",
        "",
        "> 由 `python tools/check_credits.py --write` 生成，请勿手改。",
        "> 溯源与许可见 [`CREDITS.md`](../CREDITS.md) 与 [`LICENSE-ASSETS.md`](../LICENSE-ASSETS.md)。",
        "",
        f"第三方素材共 **{len(rows)}** 条。",
        "",
        "| 项目资产 | 子目录 | 文件名 | 源文件 | 尺寸 | 用途 |",
        "|---|---|---|---|---|---|",
    ]
    for row in rows:
        cells = [
            (row.get("项目资产") or "").strip(),
            (row.get("子目录") or "").strip(),
            (row.get("项目文件名") or "").strip(),
            (row.get("源文件名") or "").strip(),
            (row.get("尺寸") or "").strip(),
            (row.get("用途") or "").strip(),
        ]
        lines.append("| " + " | ".join(cells) + " |")

    lines += [
        "",
        "## 自绘素材",
        "",
        "`Assets/Art_Cartoon/Tiles/` 下的 22 张（14 地形 + 8 单位）为本项目自绘，许可 CC BY-SA 4.0，",
        "与上表文件**同名**，换皮时整目录覆盖即可。",
        "",
    ]
    INDEX_OUT.parent.mkdir(parents=True, exist_ok=True)
    INDEX_OUT.write_text("\n".join(lines), encoding="utf-8")
    return INDEX_OUT


def main() -> int:
    parser = argparse.ArgumentParser(description="校验素材登记与署名表是否一致")
    parser.add_argument("--write", action="store_true", help="生成 docs/assets-index.md")
    args = parser.parse_args()

    rep = Report()
    rows = load_mapping(rep)
    check_rows(rep, rows)
    check_coverage(rep, rows)
    check_credits(rep)
    summarize(rep, rows)

    for note in rep.notes:
        print(f"  {note}")

    if args.write and rows and not rep.errors:
        path = write_index(rows)
        print(f"  已写入 {path.relative_to(ROOT)}")

    if rep.errors:
        print(f"\n[FAIL] {len(rep.errors)} 个问题：")
        for err in rep.errors:
            print(f"  - {err}")
        return 1

    print(f"\n[OK] 素材登记一致（{rep.checks} 项检查，{len(rows)} 条登记）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
