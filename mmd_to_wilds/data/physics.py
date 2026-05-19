# -*- coding: utf-8 -*-
"""RE Chain physics presets, auxiliary bone definitions, collision capsules."""


# Chain2 / RE Chain Editor v12 settings keys (best-effort superset; unknown keys
# are silently skipped at apply time so version drift does not crash the import).
CHAIN_PRESETS = {
    "hair": {
        "settings": {
            "gravityCoef": 1.0,
            "damping": 0.10,
            "secondaryDamping": 0.05,
            "stiffness": 0.30,
            "stiffnessDamping": 0.05,
            "windCoef": 0.5,
            "shapeType": 0,
            "collideMask": 0xFFFFFFFF,
        },
        "group": {
            "collisionFilterFlags": 0x00000001,
            "extraNodeLocalPosX": 0.0,
            "extraNodeLocalPosY": 0.0,
            "extraNodeLocalPosZ": 0.0,
        },
    },
    "skirt": {
        "settings": {
            "gravityCoef": 0.8,
            "damping": 0.15,
            "secondaryDamping": 0.08,
            "stiffness": 0.40,
            "stiffnessDamping": 0.08,
            "windCoef": 0.3,
            "shapeType": 0,
            "collideMask": 0xFFFFFFFF,
        },
        "group": {
            "collisionFilterFlags": 0x00000007,
        },
    },
    "cloth": {
        "settings": {
            "gravityCoef": 0.6,
            "damping": 0.2,
            "secondaryDamping": 0.1,
            "stiffness": 0.5,
            "stiffnessDamping": 0.1,
            "windCoef": 0.4,
            "shapeType": 0,
            "collideMask": 0xFFFFFFFF,
        },
        "group": {
            "collisionFilterFlags": 0x00000001,
        },
    },
    "accessory": {
        "settings": {
            "gravityCoef": 0.5,
            "damping": 0.25,
            "secondaryDamping": 0.12,
            "stiffness": 0.6,
            "stiffnessDamping": 0.15,
            "windCoef": 0.2,
            "shapeType": 0,
            "collideMask": 0xFFFFFFFF,
        },
        "group": {
            "collisionFilterFlags": 0x00000001,
        },
    },
}


# (offset_local_to_parent_head, parent_bone). Offsets in meters.
# Parent names follow real Wilds joint convention (L_Thigh / R_Thigh).
AUXILIARY_BONES = {
    "aux_skirt_front_L": {"offset": (-0.08, 0.05, 0.00), "parent": "L_Thigh"},
    "aux_skirt_front_R": {"offset": (0.08, 0.05, 0.00), "parent": "R_Thigh"},
    "aux_skirt_back_L": {"offset": (-0.08, -0.05, 0.00), "parent": "L_Thigh"},
    "aux_skirt_back_R": {"offset": (0.08, -0.05, 0.00), "parent": "R_Thigh"},
    "aux_skirt_side_L": {"offset": (-0.12, 0.00, 0.00), "parent": "L_Thigh"},
    "aux_skirt_side_R": {"offset": (0.12, 0.00, 0.00), "parent": "R_Thigh"},
}


# (bone, radius_m, length_multiplier_relative_to_bone)
# Bone names follow real Wilds joint convention from BStemplefix joints.lua.
COLLISION_CAPSULES = [
    ("Head", 0.12, 1.0),
    ("Neck_0", 0.06, 1.0),
    ("Spine_2", 0.16, 1.0),       # chest
    ("Spine_1", 0.14, 1.0),
    ("Hip", 0.16, 1.0),
    ("L_Thigh", 0.09, 0.9),
    ("R_Thigh", 0.09, 0.9),
    ("L_Knee", 0.07, 0.9),        # upper calf in Wilds is L_Knee bone
    ("R_Knee", 0.07, 0.9),
    ("L_Shin", 0.06, 0.9),        # lower calf
    ("R_Shin", 0.06, 0.9),
    ("L_UpperArm", 0.06, 0.9),
    ("R_UpperArm", 0.06, 0.9),
    ("L_Forearm", 0.05, 0.9),
    ("R_Forearm", 0.05, 0.9),
]


HAIR_KEYWORDS = [
    "hair", "髪", "前髪", "後髪", "横髪", "ヘア",
    "bangs", "fringe", "ponytail", "twin", "ahoge", "アホ毛",
    "サイドテール", "ツインテール",
]

SKIRT_KEYWORDS = [
    "skirt", "スカート", "裙", "dress", "ドレス",
]

CLOTH_KEYWORDS = [
    "cape", "マント", "cloak", "shawl",
    "cloth", "布", "袖", "sleeve",
]

ACCESSORY_KEYWORDS = [
    "リボン", "ribbon", "蝶", "bow",
    "tail", "尻尾", "尾",
    "ear", "耳",
]
