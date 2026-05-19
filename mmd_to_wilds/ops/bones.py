# -*- coding: utf-8 -*-
"""Bone operations: rename, IK strip, twist merge, hunter snap, auto-scale."""
import bpy
from mathutils import Vector

from ..data.bones import (
    BONES_TO_MERGE_WEIGHTS,
    BONES_TO_REMOVE,
    build_full_mmd_to_wilds_map,
)
from ..utils import normalize, set_active, temp_mode, bbox_world


def rename_bones_to_wilds(armature, meshes, log_fn=print):
    """Rename armature bones to Wilds names; mirror to mesh vertex groups."""
    if armature is None:
        return []

    full_map = build_full_mmd_to_wilds_map()
    fuzzy = {normalize(k): v for k, v in full_map.items()}

    pairs = []
    with temp_mode(armature, 'EDIT'):
        ebs = armature.data.edit_bones
        for bone in ebs:
            new_name = full_map.get(bone.name) or fuzzy.get(normalize(bone.name))
            if not new_name or new_name == bone.name:
                continue
            existing = ebs.get(new_name)
            if existing and existing != bone:
                log_fn(f"[Rename] skip {bone.name} -> {new_name} (target in use)")
                continue
            pairs.append((bone.name, new_name))
            bone.name = new_name

    rename_dict = dict(pairs)
    for mesh in meshes:
        if mesh.type != 'MESH':
            continue
        for vg in mesh.vertex_groups:
            target = rename_dict.get(vg.name)
            if target and target != vg.name:
                vg.name = target

    log_fn(f"[Rename] {len(pairs)} bones renamed")
    return pairs


def remove_ik_bones(armature, log_fn=print):
    if armature is None:
        return []
    removed = []
    with temp_mode(armature, 'EDIT'):
        ebs = armature.data.edit_bones
        for name in BONES_TO_REMOVE:
            if name in ebs:
                ebs.remove(ebs[name])
                removed.append(name)
    log_fn(f"[IK] removed {len(removed)} bones")
    return removed


def remove_locked_vertex_groups(meshes, log_fn=print):
    total = 0
    for mesh in meshes:
        if mesh.type != 'MESH':
            continue
        to_remove = [vg.name for vg in mesh.vertex_groups if vg.lock_weight]
        for name in to_remove:
            mesh.vertex_groups.remove(mesh.vertex_groups[name])
        total += len(to_remove)
    log_fn(f"[VGroup] removed {total} locked groups")
    return total


def merge_twist_weights(meshes, log_fn=print):
    """Add each twist-bone weight onto the parent bone, then drop the twist group.

    Uses vertex.groups iteration (which only enumerates the groups actually
    weighted on each vertex) instead of vg.weight() in a per-vertex try/except,
    which is what made v2 hang on dense meshes.
    """
    total = 0
    for mesh in meshes:
        if mesh.type != 'MESH':
            continue
        for twist_name, target_name in BONES_TO_MERGE_WEIGHTS.items():
            twist_vg = mesh.vertex_groups.get(twist_name)
            if not twist_vg:
                continue
            target_vg = mesh.vertex_groups.get(target_name)
            if target_vg is None:
                target_vg = mesh.vertex_groups.new(name=target_name)

            twist_idx = twist_vg.index
            target_idx = target_vg.index

            for v in mesh.data.vertices:
                tw = 0.0
                tg = 0.0
                for g in v.groups:
                    if g.group == twist_idx:
                        tw = g.weight
                    elif g.group == target_idx:
                        tg = g.weight
                if tw > 0.0:
                    target_vg.add([v.index], tg + tw, 'REPLACE')

            mesh.vertex_groups.remove(twist_vg)
            total += 1
            log_fn(f"[Twist] {mesh.name}: {twist_name} -> {target_name}")
    log_fn(f"[Twist] merged {total} vertex groups")
    return total


def snap_to_hunter(armature, hunter_armature, log_fn=print, snap_roll=True):
    """Move bones in `armature` whose name matches a bone in `hunter_armature`
    to that bone's head/tail (and optionally roll). Assumes bones already
    renamed to Wilds convention."""
    if armature is None or hunter_armature is None:
        log_fn("[Snap] need both armatures")
        return 0

    with temp_mode(hunter_armature, 'EDIT'):
        wm_h = hunter_armature.matrix_world
        targets = {
            eb.name: (
                wm_h @ eb.head.copy(),
                wm_h @ eb.tail.copy(),
                eb.roll,
            )
            for eb in hunter_armature.data.edit_bones
        }

    snapped = 0
    with temp_mode(armature, 'EDIT'):
        wm_inv = armature.matrix_world.inverted()
        for eb in armature.data.edit_bones:
            t = targets.get(eb.name)
            if not t:
                continue
            head_w, tail_w, roll = t
            eb.head = wm_inv @ head_w
            eb.tail = wm_inv @ tail_w
            if snap_roll:
                eb.roll = roll
            snapped += 1

    log_fn(f"[Snap] {snapped} bones aligned to hunter")
    return snapped


def auto_scale(armature, meshes, target_height: float = 1.6, log_fn=print) -> float:
    """Scale armature + meshes uniformly so head-to-foot height == target_height.

    All objects get the same scale set then applied together — avoids the
    armature-vs-mesh double-scale bug from v2.
    """
    if armature is None:
        return 1.0

    head = None
    foot = None
    for n in ("Head", "head", "頭"):
        if n in armature.data.bones:
            head = armature.data.bones[n]
            break
    for n in ("L_Foot", "R_Foot", "foot_L", "LeftAnkle", "左足首",
              "L_Toe", "R_Toe", "toe_L", "LeftToe"):
        if n in armature.data.bones:
            foot = armature.data.bones[n]
            break

    if head and foot:
        wm = armature.matrix_world
        height = abs((wm @ head.head_local).z - (wm @ foot.head_local).z)
    else:
        if not meshes:
            log_fn("[Scale] no bones / mesh to measure")
            return 1.0
        z_vals = [c.z for m in meshes for c in bbox_world(m)]
        height = max(z_vals) - min(z_vals)

    if height <= 0:
        log_fn("[Scale] bad height")
        return 1.0

    factor = target_height / height
    targets = [armature] + [m for m in meshes if m.type == 'MESH']

    # Deselect all and select targets
    for o in bpy.context.selected_objects:
        o.select_set(False)
    for o in targets:
        o.select_set(True)
        o.scale = (factor, factor, factor)
    set_active(armature)
    # Re-apply selection (set_active in utils deselects)
    for o in targets:
        o.select_set(True)
    bpy.context.view_layer.objects.active = armature
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)

    log_fn(f"[Scale] {height:.4f}m -> {target_height}m  factor={factor:.4f}")
    return factor
