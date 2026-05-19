# -*- coding: utf-8 -*-
"""Extract BlendShape names + index order from a RE Engine `.mesh.*` file
WITHOUT reading vertex deltas.

Why this matters:
  - NSACloud/RE-Mesh-Editor's full BlendShape import is disabled
    (`file_re_mesh.py:13 -> IMPORT_BLEND_SHAPES = False`) because the
    vertex-delta parsing on newer RE Engine games is unfinished.
  - HOWEVER, BlendShape **names** live in the mesh file's name table,
    indexed by a separate `blendShapeNameOffset` remap array — completely
    independent of the broken delta path.
  - So if we parse just the FileHeader + the BS-name remap + the C-string
    name blob, we can dump the canonical Player_Face BlendShape order
    *directly from `ch00_001_0000.mesh.241111606`* without entering the
    game, without REFramework, and without RE-Mesh-Editor.

Layout reference (Wilds / VERSION_ONI2..MHWILDS):
  - file_re_mesh.py:932-1029  -> FileHeader.read for `version >= VERSION_ONI2`
  - file_re_mesh.py:1591-1596 -> blendShapeNameRemapList read loop

Supported file versions (magic at offset 4):
    240820143  beta MHWilds
    240827123  ONI2 (transitional)
    241111606  MHWilds release
"""
from __future__ import annotations

import json
import struct
import sys
from pathlib import Path
from typing import List


MESH_MAGIC = 0x4853454D  # b'MESH' little-endian = 1213416781

# file_version -> internal name
VERSION_MAP = {
    1808282334: "DMC5",
    1808312334: "RE2",
    1902042334: "RE3",
    2101050001: "RE8",
    2109108288: "RERT",
    220128762:  "RE7RT",
    2109148288: "MHRSB",
    230110883:  "SF6",
    221108797:  "RE4",
    231011879:  "DD2",
    240306278:  "KG",
    240423143:  "DD2NEW",
    240424828:  "DR",
    240827123:  "ONI2",
    241111606:  "MHWILDS",
    240820143:  "MHWILDS_BETA",
}

# Versions that follow the ONI2-branch header layout (Wilds-like)
WILDS_LIKE = {"ONI2", "MHWILDS", "MHWILDS_BETA"}


def _u16(f): return struct.unpack('<H', f.read(2))[0]
def _i16(f): return struct.unpack('<h', f.read(2))[0]
def _u32(f): return struct.unpack('<I', f.read(4))[0]
def _u64(f): return struct.unpack('<Q', f.read(8))[0]


def _read_cstring(buf: bytes, offset: int) -> str:
    end = buf.find(b'\x00', offset)
    if end < 0:
        return ""
    return buf[offset:end].decode('utf-8', errors='replace')


def extract_blendshape_names(path: str | Path) -> dict:
    """Parse a Wilds-era `.mesh.*` and return BlendShape names in index order.

    Returns a dict with:
        version              str    e.g. "MHWILDS"
        file_version         int    raw magic (e.g. 241111606)
        name_count           int    total names in the table
        all_names            list[str]
        blendshape_count     int    declared in BlendShapeHeader
        blendshape_names     list[str]   ← in canonical slot order
        blendshape_remap_indices  list[int]  (debug: raw ushort remap)
    """
    p = Path(path)
    data = p.read_bytes()

    with open(p, 'rb') as f:
        magic = _u32(f)
        if magic != MESH_MAGIC:
            raise ValueError(f"not a MESH file (magic 0x{magic:08X})")

        file_version = _u32(f)
        version = VERSION_MAP.get(file_version, f"UNKNOWN_{file_version}")
        if version not in WILDS_LIKE:
            raise ValueError(
                f"only Wilds-era layout (ONI2 / MHWILDS) supported. "
                f"got version {file_version} ({version}). Use "
                f"NSACloud/RE-Mesh-Editor for older formats."
            )

        _file_size = _u32(f)
        _lod_hash = _u32(f)

        # Wilds branch  (mirrors file_re_mesh.py:999-1029)
        _wilds_unkn1 = _u32(f)
        name_count = _i16(f)
        _content_flag = _u16(f)
        _sf6_unkn_count = _i16(f)
        _wilds_unkn2 = _u32(f)
        _wilds_unkn3 = _u32(f)
        _wilds_unkn4 = _u32(f)
        _wilds_unkn5 = _i16(f)

        verticesOffset = _u64(f)
        meshGroupOffset = _u64(f)
        shadowMeshGroupOffset = _u64(f)
        occlusionMeshGroupOffset = _u64(f)
        normalRecalcOffset = _u64(f)
        blendShapesOffset = _u64(f)
        meshOffset = _u64(f)
        sf6unkn1 = _u64(f)
        floatsOffset = _u64(f)
        aabbOffset = _u64(f)
        skeletonOffset = _u64(f)
        materialNameRemapOffset = _u64(f)
        boneNameRemapOffset = _u64(f)
        blendShapeNameOffset = _u64(f)
        nameOffsetsOffset = _u64(f)
        # streamingInfoOffset etc. ignored

        # === All name strings ===
        if nameOffsetsOffset == 0 or name_count <= 0:
            raise ValueError("no name table — mesh has no named entries")
        f.seek(nameOffsetsOffset)
        name_offsets = [_u64(f) for _ in range(name_count)]
        names = [_read_cstring(data, off) for off in name_offsets]

        # === Declared BlendShape count from the BlendShape header ===
        bs_header_count = 0
        if blendShapesOffset:
            f.seek(blendShapesOffset)
            bs_header_count = _u64(f)

        # === BlendShape name remap (ushort indices into names[]) ===
        blendshape_names: List[str] = []
        bs_remap: List[int] = []
        if blendShapeNameOffset and nameOffsetsOffset > blendShapeNameOffset:
            f.seek(blendShapeNameOffset)
            region_bytes = nameOffsetsOffset - blendShapeNameOffset
            n_ushorts = region_bytes // 2
            raw = f.read(n_ushorts * 2)
            ushorts = list(struct.unpack(f'<{n_ushorts}H', raw))

            # Trim trailing zero padding (16-byte alignment leaves up to 7
            # trailing zeros). A real BS index of 0 would refer to names[0]
            # which is typically the LOD/material root name and is never
            # used as a BlendShape — so trimming trailing zeros is safe.
            while ushorts and ushorts[-1] == 0:
                ushorts.pop()

            bs_remap = ushorts
            blendshape_names = [
                names[i] if 0 <= i < len(names) else f"_invalid_{i}"
                for i in bs_remap
            ]

    return {
        "version": version,
        "file_version": file_version,
        "name_count": name_count,
        "all_names": names,
        "blendshape_count": bs_header_count,
        "blendshape_names": blendshape_names,
        "blendshape_remap_indices": bs_remap,
    }


def to_dump_dict(info: dict) -> dict:
    """Match the schema used by tools.parse_bs_log so the same loader works."""
    return {
        "schema": "mmd_to_wilds.blendshape_dump.v1",
        "source": "mesh_extract",
        "mesh_version": info["version"],
        "mesh_file_version": info["file_version"],
        "player_face": [
            {"index": i, "name": n}
            for i, n in enumerate(info["blendshape_names"])
        ],
        "body_armor": [],
    }


def _cli():
    if len(sys.argv) < 2:
        print(
            "usage: python -m mmd_to_wilds.tools.mesh_blendshapes "
            "<ch00_001_0000.mesh.241111606> [output.json]"
        )
        sys.exit(2)

    inp = sys.argv[1]
    info = extract_blendshape_names(inp)

    print(f"version          : {info['version']} (file:{info['file_version']})")
    print(f"name_count       : {info['name_count']}")
    print(f"declared BS count: {info['blendshape_count']}")
    print(f"recovered names  : {len(info['blendshape_names'])}")
    print()
    for i, n in enumerate(info["blendshape_names"]):
        print(f"  [{i:3d}] {n}")

    if len(sys.argv) > 2:
        out = sys.argv[2]
        Path(out).parent.mkdir(parents=True, exist_ok=True)
        with open(out, "w", encoding="utf-8") as f:
            json.dump(to_dump_dict(info), f, indent=2, ensure_ascii=False)
        print(f"\nwrote -> {out}")


if __name__ == "__main__":
    _cli()
