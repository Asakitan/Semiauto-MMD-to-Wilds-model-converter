# -*- coding: utf-8 -*-
"""Monster Hunter Wilds Player_Face BlendShape index table.

================================================================
STATUS: PLACEHOLDER — NOT YET CALIBRATED FROM REAL GAME DUMP
================================================================

The order below is INFERRED from MMD morph panel conventions plus the
BStemplefix `expression.lua` workflow (Player_Face viseme + emotion +
look-direction). It is NOT confirmed to match the real `ch00_*_0000.mesh`
BlendShape order shipped with the game.

How to calibrate — TWO paths, the first is MUCH easier:

  A) From the .mesh file directly (NO game, NO REFramework needed)
     -----------------------------------------------------------
     The BlendShape names live in the mesh's name table, indexed by a
     small remap array. We don't need vertex deltas (which RE-Mesh-Editor
     can't parse on Wilds yet) — only the names.

     CLI:
        python -m mmd_to_wilds.tools.mesh_blendshapes \
            "natives/stm/Art/Model/Character/ch00/001/0000/ch00_001_0000.mesh.241111606" \
            wilds_blendshapes.json

     Blender:
        Sidebar -> Pipeline -> "Extract BS Names from .mesh"

  B) From in-game dump (fallback if A) doesn't work on your version)
     -----------------------------------------------------------
     1. In game with REFramework + BStemplefix loaded, click
        `Expression.debug_list_blendshapes()` in the GUI.
     2. REFramework writes
            [BStemplefix] [0] BS_Eye_Close = 0.0000
            ...
        to `reframework/log.txt`.
     3. Sidebar -> "Load Player_Face BS Dump" -> select log.txt.

================================================================
Provenance markers — each entry has a `source` field:
    "real"     — confirmed by an in-game dump (committed by users)
    "inferred" — pattern-extrapolation from RE Engine conventions
    "guess"    — pure guess, treat as a stub
================================================================
"""

# Schema:
#   index -> {
#       "name":     str       # BlendShape name as it should appear in Blender
#       "category": "eye" | "brow" | "mouth" | "other"
#       "source":   "real" | "inferred" | "guess"
#       "note":     str (optional)
#   }
#
# We expose this as a list so that the *index* (list position) is the
# game's BlendShape index — the canonical thing the converter cares about.

PLACEHOLDER_PLAYER_FACE_BLENDSHAPES = [
    # ===== Eye region — typically slots 0..N (RE Engine convention puts
    # blink/squint/wide first because they're driven by gameplay AI) =====
    {"name": "BS_Eye_Close",          "category": "eye",   "source": "inferred"},
    {"name": "BS_Eye_Close_L",        "category": "eye",   "source": "inferred"},
    {"name": "BS_Eye_Close_R",        "category": "eye",   "source": "inferred"},
    {"name": "BS_Eye_Squint",         "category": "eye",   "source": "inferred"},
    {"name": "BS_Eye_Squint_L",       "category": "eye",   "source": "inferred"},
    {"name": "BS_Eye_Squint_R",       "category": "eye",   "source": "inferred"},
    {"name": "BS_Eye_Wide",           "category": "eye",   "source": "inferred"},
    {"name": "BS_Eye_Happy",          "category": "eye",   "source": "inferred"},
    {"name": "BS_Eye_Surprise",       "category": "eye",   "source": "inferred"},
    {"name": "BS_Eye_Sharp",          "category": "eye",   "source": "guess"},
    {"name": "BS_Eye_LookUp",         "category": "eye",   "source": "inferred"},
    {"name": "BS_Eye_LookDown",       "category": "eye",   "source": "inferred"},
    {"name": "BS_Eye_LookLeft",       "category": "eye",   "source": "inferred"},
    {"name": "BS_Eye_LookRight",      "category": "eye",   "source": "inferred"},
    {"name": "BS_EyeLid_U_Up",        "category": "eye",   "source": "guess"},
    {"name": "BS_EyeLid_U_Down",      "category": "eye",   "source": "guess"},
    {"name": "BS_EyeLid_D_Up",        "category": "eye",   "source": "guess"},
    {"name": "BS_EyeLid_D_Down",      "category": "eye",   "source": "guess"},
    # ===== Brow =====
    {"name": "BS_Brow_Up",            "category": "brow",  "source": "inferred"},
    {"name": "BS_Brow_Down",          "category": "brow",  "source": "inferred"},
    {"name": "BS_Brow_Angry",         "category": "brow",  "source": "inferred"},
    {"name": "BS_Brow_Sad",           "category": "brow",  "source": "inferred"},
    {"name": "BS_Brow_Happy",         "category": "brow",  "source": "inferred"},
    {"name": "BS_Brow_Serious",       "category": "brow",  "source": "guess"},
    # ===== Mouth (visemes + emotion) =====
    {"name": "BS_Mouth_A",            "category": "mouth", "source": "inferred"},
    {"name": "BS_Mouth_I",            "category": "mouth", "source": "inferred"},
    {"name": "BS_Mouth_U",            "category": "mouth", "source": "inferred"},
    {"name": "BS_Mouth_E",            "category": "mouth", "source": "inferred"},
    {"name": "BS_Mouth_O",            "category": "mouth", "source": "inferred"},
    {"name": "BS_Mouth_N",            "category": "mouth", "source": "inferred"},
    {"name": "BS_Mouth_Smile",        "category": "mouth", "source": "inferred"},
    {"name": "BS_Mouth_Grin",         "category": "mouth", "source": "inferred"},
    {"name": "BS_Mouth_Open",         "category": "mouth", "source": "inferred"},
    {"name": "BS_Mouth_Corner_Up",    "category": "mouth", "source": "inferred"},
    {"name": "BS_Mouth_Corner_Down",  "category": "mouth", "source": "inferred"},
    # ===== Other =====
    {"name": "BS_Cheek_Blush",        "category": "other", "source": "inferred"},
    {"name": "BS_Cheek_Puff",         "category": "other", "source": "guess"},
    {"name": "BS_Face_Pale",          "category": "other", "source": "guess"},
    {"name": "BS_Tear",               "category": "other", "source": "guess"},
    {"name": "BS_Sweat",              "category": "other", "source": "guess"},
]


PROVENANCE_LEGEND = {
    "real":     "Confirmed via in-game dump (BStemplefix Expression.debug_list_blendshapes)",
    "inferred": "Pattern-extrapolated from RE Engine BlendShape naming + BStemplefix expression bindings",
    "guess":    "Pure guess — please replace with a real dump before relying on it",
}


def name_order() -> list[str]:
    """Return just the names in order — used by the reorder operator."""
    return [entry["name"] for entry in PLACEHOLDER_PLAYER_FACE_BLENDSHAPES]


def is_calibrated() -> bool:
    """True only if every entry is sourced from a real dump."""
    return all(e.get("source") == "real" for e in PLACEHOLDER_PLAYER_FACE_BLENDSHAPES)


def calibration_summary() -> dict:
    counts = {"real": 0, "inferred": 0, "guess": 0}
    for e in PLACEHOLDER_PLAYER_FACE_BLENDSHAPES:
        counts[e.get("source", "guess")] = counts.get(e.get("source", "guess"), 0) + 1
    return counts
