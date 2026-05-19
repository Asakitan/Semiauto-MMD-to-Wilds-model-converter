# -*- coding: utf-8 -*-
"""Reorder Blender shape keys to match the Wilds Player_Face index table.

The game matches BlendShape weights by **index**, not by name (see
BStemplefix/expression.lua). So the body-armor mesh's shape key array
must be reordered to match Player_Face's order before exporting via
RE Mesh Editor.

Strategy:
  1. Load the canonical name-by-index list (real dump preferred, fall
     back to placeholder).
  2. For each target index, find the matching shape key on the mesh and
     move it to that position. Missing shape keys become a placeholder
     `_pad_<i>` with zero offset so the index stays aligned.
  3. Trailing shape keys not present in the target list stay at the end.

This is non-destructive aside from order — the shape data and names are
preserved.
"""
import bpy
from typing import List

from ..data.wilds_blendshapes import (
    PLACEHOLDER_PLAYER_FACE_BLENDSHAPES,
    is_calibrated,
    name_order,
)


def _shape_meshes(meshes):
    return [m for m in meshes if m.type == 'MESH' and m.data.shape_keys]


def _move_shape_key_to_index(mesh, key_name: str, target_index: int) -> bool:
    """Use bpy.ops.object.shape_key_move to position a key.

    Blender 4.x has no direct "set index" API for shape keys, so we move
    the active key up/down one slot at a time.
    """
    skeys = mesh.data.shape_keys.key_blocks
    kb = skeys.get(key_name)
    if kb is None:
        return False
    current = list(skeys).index(kb)
    if current == target_index:
        return True

    # Activate the key so the move ops act on it.
    mesh.active_shape_key_index = current

    prev_active = bpy.context.view_layer.objects.active
    bpy.context.view_layer.objects.active = mesh
    try:
        if current < target_index:
            for _ in range(target_index - current):
                bpy.ops.object.shape_key_move(type='DOWN')
        else:
            for _ in range(current - target_index):
                bpy.ops.object.shape_key_move(type='UP')
    finally:
        bpy.context.view_layer.objects.active = prev_active
    return True


def _add_empty_shape_key(mesh, name: str):
    """Add an all-zero shape key (matches Basis exactly)."""
    sk = mesh.shape_key_add(name=name, from_mix=False)
    sk.value = 0.0
    return sk


def reorder_to_wilds_index(meshes, target_order: List[str] = None,
                             create_missing: bool = True,
                             log_fn=print):
    """Reorder shape keys on each mesh to match target_order.

    If `target_order` is None, uses the placeholder Wilds table from
    `data.wilds_blendshapes`.
    """
    order = target_order or name_order()
    if not is_calibrated() and target_order is None:
        log_fn("[Reorder] WARNING: using PLACEHOLDER Wilds BS order. "
                "Calibrate via tools/parse_bs_log first for in-game accuracy.")

    total = 0
    for mesh in _shape_meshes(meshes):
        skeys = mesh.data.shape_keys.key_blocks
        present = {kb.name for kb in skeys}

        if create_missing:
            for name in order:
                if name == "Basis":
                    continue
                if name not in present:
                    _add_empty_shape_key(mesh, name)
                    log_fn(f"[Reorder] {mesh.name}: padded missing key '{name}'")

        # Make sure Basis stays at slot 0.
        if "Basis" in skeys:
            _move_shape_key_to_index(mesh, "Basis", 0)

        # Walk target order and move each key to its slot (1..N).
        for slot, name in enumerate(order, start=1):
            if name == "Basis":
                continue
            if name in mesh.data.shape_keys.key_blocks:
                _move_shape_key_to_index(mesh, name, slot)

        total += 1
        log_fn(f"[Reorder] {mesh.name}: reordered to {len(order)} slots")

    log_fn(f"[Reorder] done on {total} meshes "
            f"(target order is {'CALIBRATED' if is_calibrated() else 'PLACEHOLDER'})")
    return total


def load_dump_json(path: str) -> List[str]:
    """Load a JSON dump produced by tools.parse_bs_log into a name list."""
    import json
    with open(path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    entries = data.get("player_face") or data.get("body_armor") or []
    if not entries:
        raise ValueError(f"no player_face / body_armor entries in {path}")
    return [e["name"] for e in entries]
