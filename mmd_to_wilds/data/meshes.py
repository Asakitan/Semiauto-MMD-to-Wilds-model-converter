# -*- coding: utf-8 -*-
"""Mesh naming conventions for Monster Hunter Wilds character meshes."""

# Keyword -> body group used to pick the canonical mesh name.
MESH_BODY_GROUPS = {
    "head": ["head", "face", "顔", "頭", "髪", "hair"],
    "body": ["body", "torso", "体", "服", "shirt", "jacket", "tops"],
    "lower": ["skirt", "pants", "裙", "ズボン", "下半身", "bottoms", "trousers"],
    "arm": ["arm", "腕", "袖", "sleeve", "hand", "手", "glove"],
    "leg": ["leg", "boots", "shoes", "靴", "足"],
    "acc": ["acc", "ribbon", "リボン", "bow", "earring", "necklace", "kazari"],
}


DEFAULT_LOD_SUFFIX = "_LOD0"


def make_mesh_name(armor_id: str, group: str, lod: int = 0) -> str:
    """Wilds armor mesh naming: ch03_<armor>_000_<group>_LOD<n>."""
    return f"ch03_{armor_id}_000_{group}_LOD{lod}"
