# -*- coding: utf-8 -*-
"""Parse BStemplefix `Expression.debug_list_blendshapes()` output.

BStemplefix/expression.lua writes lines like:

    [BStemplefix] ===== Player_Face BlendShape 列表 =====
    [BStemplefix] 总数: 45
    [BStemplefix] [0] BS_Eye_Close = 0.0000
    [BStemplefix] [1] BS_Eye_Close_L = 0.0000
    ...
    [BStemplefix] ===== 身体防具 BlendShape 列表 =====
    [BStemplefix] 总数: 12
    [BStemplefix] [0] BS_Eye_Close = 0.0000
    ...

This parser pulls those out of `reframework/log.txt`, separates Player_Face
from body-armor entries, and writes a JSON file with the canonical
index-ordered name list — which the Reorder operator then uses to
reorder Blender shape keys before export.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Dict, List


_HEADER_PLAYER_FACE = re.compile(r"=+\s*Player_Face BlendShape", re.IGNORECASE)
_HEADER_BODY_ARMOR = re.compile(r"=+\s*(?:身体防具|body armor|Body)", re.IGNORECASE)
_HEADER_END = re.compile(r"=+\s*列表完成|=+\s*end of list", re.IGNORECASE)
_ENTRY = re.compile(r"\[(\d+)\]\s+(\S+)(?:\s*=\s*([-+0-9.]+))?")


def parse_log(text: str) -> Dict[str, List[str]]:
    """Return {'player_face': [names], 'body_armor': [names]} in index order.

    Either section may be empty if it's not present in the log.
    """
    sections: Dict[str, List[str]] = {"player_face": [], "body_armor": []}
    current: str | None = None
    expected_idx = 0

    for raw in text.splitlines():
        line = raw.strip()
        if _HEADER_PLAYER_FACE.search(line):
            current = "player_face"
            expected_idx = 0
            continue
        if _HEADER_BODY_ARMOR.search(line):
            current = "body_armor"
            expected_idx = 0
            continue
        if _HEADER_END.search(line):
            current = None
            continue
        if current is None:
            continue

        m = _ENTRY.search(line)
        if not m:
            continue
        idx = int(m.group(1))
        name = m.group(2)
        # Fill any gaps with `_unknown_N` so list-position stays meaningful.
        while len(sections[current]) < idx:
            sections[current].append(f"_unknown_{len(sections[current])}")
        if idx == len(sections[current]):
            sections[current].append(name)
        else:
            # Out-of-order line; just append, but flag the offset shift.
            sections[current].append(f"{name}@displaced_{idx}")
        expected_idx = idx + 1

    return sections


def to_dump_dict(sections: Dict[str, List[str]]) -> dict:
    out = {
        "schema": "mmd_to_wilds.blendshape_dump.v1",
        "player_face": [
            {"index": i, "name": n}
            for i, n in enumerate(sections.get("player_face", []))
        ],
        "body_armor": [
            {"index": i, "name": n}
            for i, n in enumerate(sections.get("body_armor", []))
        ],
    }
    return out


def parse_file(path: str | Path) -> dict:
    text = Path(path).read_text(encoding="utf-8", errors="replace")
    return to_dump_dict(parse_log(text))


def _cli():
    if len(sys.argv) < 2:
        print("usage: python -m mmd_to_wilds.tools.parse_bs_log "
                "<reframework_log.txt> [output.json]")
        sys.exit(2)
    inp = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else \
        str(Path(inp).with_suffix('.bs_dump.json'))

    dump = parse_file(inp)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    with open(out, 'w', encoding='utf-8') as f:
        json.dump(dump, f, indent=2, ensure_ascii=False)

    pf = len(dump["player_face"])
    ba = len(dump["body_armor"])
    print(f"parsed Player_Face={pf} body_armor={ba} -> {out}")
    if pf:
        print("first 5 Player_Face entries:")
        for e in dump["player_face"][:5]:
            print(f"  [{e['index']}] {e['name']}")


if __name__ == "__main__":
    _cli()
