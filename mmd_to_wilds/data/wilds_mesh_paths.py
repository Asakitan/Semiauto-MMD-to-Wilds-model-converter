# -*- coding: utf-8 -*-
"""Catalog of Wilds character mesh paths needed for BlendShape extraction.

Source:
    NSACloud/RE-Asset-Library-Collection
    https://github.com/NSACloud/RE-Asset-Library-Collection
    `ExtraUtils/Scripts/MHWilds/Overrides/Diff_REAssetCatalog_MHWILDS_*.tsv`

This module ONLY contains string paths and human descriptions — it does
NOT redistribute any Capcom-owned mesh / texture / model data. Users must
extract the actual `.mesh.*` files from their own legitimate copy of the
game using one of:

  - RE Asset Library  (Blender addon)         https://www.nexusmods.com/monsterhunterwilds/mods/41
  - ree-pak-rs        (CLI .pak unpacker)     https://github.com/zhxoshi/ree-pak-rs

The mesh file ships with a version suffix derived from the build:
    *.mesh.241111606   = MHWilds release
    *.mesh.240820143   = MHWilds beta
"""

# (game_relpath, display_name, category)
WILDS_FACE_MESHES = (
    ("Art/Model/Character/ch00/000/0000/ch00_000_0000.mesh",
        "Player Head (Male) — base face", "player_face_m"),
    ("Art/Model/Character/ch00/001/0000/ch00_001_0000.mesh",
        "Player Head (Female) — base face (PRIMARY for BS extraction)",
        "player_face_f"),
    ("Art/Model/Character/ch00/500/0000/ch00_500_0000.mesh",
        "Alma Head (NPC) — useful as comparison reference",
        "npc_alma"),
    ("Art/Model/Character/ch00/505/0000/ch00_505_0000.mesh",
        "Gemma Head (NPC) — useful as comparison reference",
        "npc_gemma"),
)


# Latest known release-build mesh suffixes; the parser handles any of these.
WILDS_MESH_SUFFIXES = (
    "241111606",   # MHWILDS release
    "240820143",   # MHWILDS beta (older builds)
    "240827123",   # ONI2 transitional (some pre-release files)
)


# Typical install search paths for extracted mesh files.
# `<game>` is whatever the user pointed REAssetLibrary / ree-pak at.
TYPICAL_EXTRACTED_LOCATIONS = (
    "<extract_root>/natives/stm/{relpath}.{suffix}",
    "<extract_root>/natives/STM/{relpath}.{suffix}",
    "<extract_root>/re_chunk_000/natives/stm/{relpath}.{suffix}",
)


def candidate_paths(relpath: str, extract_root: str = "<extract_root>"):
    """Generate likely locations for a given catalog path."""
    out = []
    for tmpl in TYPICAL_EXTRACTED_LOCATIONS:
        for sfx in WILDS_MESH_SUFFIXES:
            out.append(
                tmpl
                .replace("<extract_root>", extract_root)
                .format(relpath=relpath, suffix=sfx)
            )
    return out


# Step-by-step instructions surfaced in the Blender wizard panel.
EXTRACTION_GUIDE = [
    ("1. Install RE Asset Library",
        "Nexus #41 — point it at your MHWilds install"),
    ("2. Browse to Player/Head/Female",
        "right-click ch00_001_0000.mesh -> Extract"),
    ("3. The extracted file will be named",
        "ch00_001_0000.mesh.241111606"),
    ("4. In this addon click 'Extract BS Names from .mesh'",
        "and select that file"),
    ("5. The bundled BS table calibrates to CALIBRATED",
        "now Reorder Shape Keys uses the real Player_Face order"),
]
