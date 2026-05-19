# -*- coding: utf-8 -*-
"""Mesh-level operations: weight cleanup, naming, LOD suffix."""
import bpy

from ..data.meshes import MESH_BODY_GROUPS, DEFAULT_LOD_SUFFIX, make_mesh_name
from ..utils import set_active, temp_mode


def limit_weights_per_vertex(meshes, limit: int = 4, log_fn=print):
    n = 0
    for mesh in meshes:
        if mesh.type != 'MESH':
            continue
        with temp_mode(mesh, 'WEIGHT_PAINT'):
            bpy.ops.object.vertex_group_limit_total(
                group_select_mode='ALL', limit=limit
            )
        n += 1
    log_fn(f"[Weight] limit={limit} on {n} meshes")


def normalize_weights(meshes, log_fn=print):
    n = 0
    for mesh in meshes:
        if mesh.type != 'MESH':
            continue
        with temp_mode(mesh, 'WEIGHT_PAINT'):
            bpy.ops.object.vertex_group_normalize_all(lock_active=False)
        n += 1
    log_fn(f"[Weight] normalized {n} meshes")


def remove_zero_weights(meshes, threshold: float = 1e-4, log_fn=print):
    total_groups = 0
    for mesh in meshes:
        if mesh.type != 'MESH':
            continue
        with temp_mode(mesh, 'WEIGHT_PAINT'):
            bpy.ops.object.vertex_group_clean(
                group_select_mode='ALL', limit=threshold, keep_single=False
            )

        # Drop fully-empty groups (no vertex weights at all).
        used = set()
        for v in mesh.data.vertices:
            for g in v.groups:
                if g.weight > threshold:
                    used.add(g.group)
        empty = [vg for vg in mesh.vertex_groups if vg.index not in used]
        for vg in empty:
            mesh.vertex_groups.remove(vg)
            total_groups += 1
    log_fn(f"[Weight] removed {total_groups} empty groups")


def _detect_body_group(name: str) -> str:
    low = name.lower()
    for group, keywords in MESH_BODY_GROUPS.items():
        if any(kw.lower() in low for kw in keywords):
            return group
    return "body"


def normalize_mesh_names(meshes, armor_id: str = "001", lod: int = 0, log_fn=print):
    """Rename meshes to ch03_<armor>_000_<group>_LOD<n>."""
    renamed = 0
    counter = {}
    for mesh in meshes:
        if mesh.type != 'MESH':
            continue
        group = _detect_body_group(mesh.name)
        base = make_mesh_name(armor_id, group, lod)
        counter[base] = counter.get(base, 0) + 1
        new_name = base if counter[base] == 1 else f"{base}_{counter[base]}"
        # Bump if collision with unrelated existing object
        while new_name in bpy.data.objects and bpy.data.objects[new_name] is not mesh:
            counter[base] += 1
            new_name = f"{base}_{counter[base]}"
        if mesh.name != new_name:
            log_fn(f"[Mesh] {mesh.name} -> {new_name}")
            mesh.name = new_name
            mesh.data.name = new_name
            renamed += 1
    log_fn(f"[Mesh] renamed {renamed} meshes")


def add_lod_suffix(meshes, suffix: str = DEFAULT_LOD_SUFFIX, log_fn=print):
    n = 0
    for mesh in meshes:
        if mesh.type != 'MESH':
            continue
        if not mesh.name.endswith(suffix):
            new_name = mesh.name + suffix
            mesh.name = new_name
            mesh.data.name = new_name
            n += 1
    log_fn(f"[Mesh] added LOD suffix to {n} meshes")
