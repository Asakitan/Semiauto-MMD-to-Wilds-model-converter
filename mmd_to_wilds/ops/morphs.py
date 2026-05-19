# -*- coding: utf-8 -*-
"""Shape key (morph) operations: PMX rename -> target style, dedup, symmetry."""
import bpy

from ..data.morphs import (
    MMD_MORPH_TRANSLATIONS,
    STYLE_MAPS,
    SYMMETRY_TOKEN_PAIRS,
    MorphPanel,
    build_full_morph_to_standard,
)
from ..utils import normalize, swap_side_tokens


def _shape_meshes(meshes):
    return [m for m in meshes if m.type == 'MESH' and m.data.shape_keys]


def _standard_to_category():
    """{standard_en_name: panel_category}"""
    return {en: cat for en, cat in MMD_MORPH_TRANSLATIONS.values()}


def _guess_category(name: str) -> str:
    low = name.lower()
    if any(k in low for k in ("eye", "blink", "wink", "lid", "pupil")) \
       or any(k in name for k in ("目", "瞳", "眼")):
        return MorphPanel.EYE
    if "brow" in low or "眉" in name:
        return MorphPanel.EYEBROW
    if any(k in low for k in ("mouth", "jaw", "lip", "tongue")) \
       or any(k in name for k in ("口", "唇", "舌", "あ", "い", "う", "え", "お", "ん")):
        return MorphPanel.MOUTH
    return MorphPanel.OTHER


def auto_rename_shape_keys(meshes, style: str = "re_engine", log_fn=print):
    """Two-stage rename: MMD JP -> Standard EN -> target style.

    Style values:
      're_engine'     -> Capcom BS_* names
      'arkit'         -> Apple ARKit (first shape of any '+' combo)
      'vrchat'        -> VRChat visemes
      'standard'      -> Generic English (Blink/Smile/A/I/U/...)
      'keep_japanese' -> No rename

    Returns list of (mesh_name, old, new, category).
    """
    style_map = STYLE_MAPS.get(style)  # None=use Standard EN; False=keep JP
    if style == "keep_japanese":
        log_fn("[Morph] keep_japanese — no rename performed")
        return []

    mapped = []
    full_map = build_full_morph_to_standard()
    norm_lookup = {normalize(k): v for k, v in full_map.items()}

    for mesh in _shape_meshes(meshes):
        keys = mesh.data.shape_keys.key_blocks
        for kb in list(keys):
            if kb.name == "Basis":
                continue
            old = kb.name

            std_pair = full_map.get(old) or norm_lookup.get(normalize(old))
            if not std_pair:
                continue
            std_name, category = std_pair
            # Empty target (e.g. Neutral in VRChat which has no equivalent) -> skip
            if not std_name:
                continue

            if style_map is None:                   # standard
                new_name = std_name
            else:
                new_name = style_map.get(std_name, std_name)

            if "+" in new_name:
                # Multi-shape combos collapse to the first canonical name —
                # a single shape key can't drive two ARKit shapes at once.
                new_name = new_name.split("+")[0]

            if new_name == old:
                continue
            if new_name in keys and keys[new_name] != kb:
                base, idx = new_name, 2
                while f"{base}_{idx}" in keys:
                    idx += 1
                new_name = f"{base}_{idx}"

            kb.name = new_name
            mapped.append((mesh.name, old, new_name, category))
            log_fn(f"[Morph] {mesh.name}: {old} -> {new_name} [{category}]")

    log_fn(f"[Morph] renamed {len(mapped)} shape keys")
    return mapped


def remove_empty_shape_keys(meshes, threshold: float = 1e-7, log_fn=print) -> int:
    """Drop shape keys whose max vertex displacement from Basis is below threshold.

    Uses ``foreach_get`` to bulk-copy vertex coords into numpy, then the
    Cython ``max_shape_key_delta_sq`` for the per-vertex distance scan
    (~1000x faster than the previous python loop on dense face meshes).
    Falls back to a numpy einsum if the native module isn't compiled.
    """
    import numpy as np
    from .._native import max_shape_key_delta_sq, HAS_NATIVE

    if not HAS_NATIVE:
        log_fn("[Morph] _native not compiled — using numpy fallback")

    removed = 0
    for mesh in _shape_meshes(meshes):
        skeys = mesh.data.shape_keys
        basis = skeys.key_blocks.get("Basis")
        if not basis:
            continue

        n_verts = len(basis.data)
        basis_co = np.empty(n_verts * 3, dtype=np.float32)
        basis.data.foreach_get("co", basis_co)
        basis_co = basis_co.reshape(-1, 3)

        empty_names = []
        for kb in list(skeys.key_blocks):
            if kb.name == "Basis":
                continue
            kb_co = np.empty(n_verts * 3, dtype=np.float32)
            kb.data.foreach_get("co", kb_co)
            kb_co = kb_co.reshape(-1, 3)
            max_sq = max_shape_key_delta_sq(basis_co, kb_co, threshold)
            if max_sq <= threshold:
                empty_names.append(kb.name)

        for name in empty_names:
            mesh.shape_key_remove(skeys.key_blocks[name])
            removed += 1
            log_fn(f"[Morph] removed empty: {mesh.name}.{name}")

    log_fn(f"[Morph] removed {removed} empty keys")
    return removed


def detect_symmetry(meshes):
    """Returns {(mesh_name, key_name): counterpart_key_name}."""
    sym = {}
    for mesh in _shape_meshes(meshes):
        names = {kb.name for kb in mesh.data.shape_keys.key_blocks if kb.name != "Basis"}
        for name in names:
            other, swapped = swap_side_tokens(name, SYMMETRY_TOKEN_PAIRS)
            if swapped and other in names and other != name:
                sym[(mesh.name, name)] = other
    return sym


def categorize_shape_keys(meshes):
    """Group shape keys by panel category for the morph preview panel."""
    out = {
        MorphPanel.EYEBROW: [],
        MorphPanel.EYE: [],
        MorphPanel.MOUTH: [],
        MorphPanel.OTHER: [],
    }
    std_to_cat = _standard_to_category()
    for mesh in _shape_meshes(meshes):
        for kb in mesh.data.shape_keys.key_blocks:
            if kb.name == "Basis":
                continue
            cat = std_to_cat.get(kb.name) or _guess_category(kb.name)
            out[cat].append((mesh.name, kb.name))
    return out


def reset_shape_keys(meshes):
    for mesh in _shape_meshes(meshes):
        for kb in mesh.data.shape_keys.key_blocks:
            if kb.name != "Basis":
                kb.value = 0.0
