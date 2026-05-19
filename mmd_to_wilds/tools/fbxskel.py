# -*- coding: utf-8 -*-
"""Parser for RE Engine `*.fbxskel.7` skeleton files.

Format reverse-engineered by V.A.L.I.S. / BStemplefix; this is a pure-Python
port that does not depend on Blender so it can also be used as a CLI tool.

Header (0x30 bytes):
    +0x00  uint32  version (= 7)
    +0x04  uint32  magic   (= 'skln' = 0x6E6C6B73)
    +0x08  uint64  (unused / padding)
    +0x10  uint64  bone_data_offset
    +0x18  uint64  hash_offset
    +0x20  uint16  bone_count

Each bone (0x40 bytes):
    +0x00  uint64  name_offset                 -> UTF-16LE NUL-terminated string
    +0x08  uint32  name_hash
    +0x0C  int16   parent index (-1 = root)
    +0x0E  uint16  bone id
    +0x10  float[4] rotation quaternion (x,y,z,w)
    +0x20  float[3] local position    (x,y,z)
    +0x2C  float[3] local scale       (x,y,z)
    +0x38  uint64  padding
"""
from __future__ import annotations

import json
import struct
import sys
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Dict, List, Optional, Tuple


_MAGIC = 0x6E6C6B73  # 'skln'
_VERSION = 7
_BONE_SIZE = 0x40


@dataclass
class FbxSkelBone:
    name: str
    parent: int               # -1 = root
    position: Tuple[float, float, float]
    rotation: Tuple[float, float, float, float]   # quaternion x y z w
    scale: Tuple[float, float, float]


def _read_utf16le_z(data: bytes, offset: int, max_chars: int = 256) -> str:
    chars = []
    for i in range(max_chars):
        p = offset + i * 2
        if p + 2 > len(data):
            break
        code = struct.unpack_from('<H', data, p)[0]
        if code == 0:
            break
        chars.append(chr(code))
    return ''.join(chars)


def parse_fbxskel(path: str | Path) -> List[FbxSkelBone]:
    """Parse `*.fbxskel.7` into a list of FbxSkelBone, indexed in file order."""
    data = Path(path).read_bytes()
    if len(data) < 0x30:
        raise ValueError(f"file too small: {len(data)} bytes")

    version, magic = struct.unpack_from('<II', data, 0)
    if version != _VERSION or magic != _MAGIC:
        raise ValueError(f"not a fbxskel.7 file (version={version}, magic=0x{magic:08X})")

    bone_offset = struct.unpack_from('<Q', data, 0x10)[0]
    bone_count = struct.unpack_from('<H', data, 0x20)[0]

    if bone_count <= 0 or bone_count > 4096:
        raise ValueError(f"unreasonable bone_count {bone_count}")

    bones: List[FbxSkelBone] = []
    for i in range(bone_count):
        base = bone_offset + i * _BONE_SIZE
        if base + _BONE_SIZE > len(data):
            break

        name_offset, _name_hash, parent, _bone_id = struct.unpack_from(
            '<QIhH', data, base
        )
        rx, ry, rz, rw = struct.unpack_from('<ffff', data, base + 0x10)
        px, py, pz = struct.unpack_from('<fff', data, base + 0x20)
        sx, sy, sz = struct.unpack_from('<fff', data, base + 0x2C)

        if 0 < name_offset < len(data):
            name = _read_utf16le_z(data, name_offset)
        else:
            name = f"bone_{i}"

        bones.append(FbxSkelBone(
            name=name or f"bone_{i}",
            parent=parent,
            position=(px, py, pz),
            rotation=(rx, ry, rz, rw),
            scale=(sx, sy, sz),
        ))

    return bones


def to_position_dict(bones: List[FbxSkelBone]) -> Dict[str, dict]:
    """Compact JSON form: {name: {x,y,z}} — matches BStemplefix JSON cache layout."""
    return {b.name: {'x': b.position[0], 'y': b.position[1], 'z': b.position[2]} for b in bones}


def to_full_dict(bones: List[FbxSkelBone]) -> Dict[str, dict]:
    return {b.name: asdict(b) for b in bones}


def dump_json(path: str | Path, bones: List[FbxSkelBone], full: bool = False) -> None:
    payload = to_full_dict(bones) if full else to_position_dict(bones)
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)


def _cli():
    if len(sys.argv) < 2:
        print("usage: python -m mmd_to_wilds.tools.fbxskel <input.fbxskel.7> [output.json] [--full]")
        sys.exit(2)
    inp = sys.argv[1]
    full = '--full' in sys.argv
    out = next(
        (a for a in sys.argv[2:] if not a.startswith('--')),
        Path(inp).with_suffix('').with_suffix('.json'),
    )
    bones = parse_fbxskel(inp)
    dump_json(out, bones, full=full)
    print(f"parsed {len(bones)} bones -> {out}")
    for b in bones[:10]:
        print(f"  {b.name:<28} parent={b.parent:<4} "
              f"pos=({b.position[0]:.3f},{b.position[1]:.3f},{b.position[2]:.3f})")
    if len(bones) > 10:
        print(f"  ... and {len(bones) - 10} more")


if __name__ == "__main__":
    _cli()
