# -*- coding: utf-8 -*-
"""Blender + text helpers shared across ops."""
import re
import bpy
from contextlib import contextmanager
from mathutils import Vector


_NORMALIZE_RE = re.compile(r"[\s_\-\.]")


def normalize(name: str) -> str:
    return _NORMALIZE_RE.sub("", name).lower()


def swap_side_tokens(name: str, pairs):
    """Return (swapped_name, did_swap)."""
    for left, right in pairs:
        if left in name:
            return name.replace(left, right), True
        if right in name:
            return name.replace(right, left), True
    return name, False


def set_active(obj: bpy.types.Object) -> None:
    for o in bpy.context.selected_objects:
        o.select_set(False)
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj


def select_only(*objs: bpy.types.Object) -> None:
    for o in bpy.context.selected_objects:
        o.select_set(False)
    for o in objs:
        o.select_set(True)
    if objs:
        bpy.context.view_layer.objects.active = objs[0]


@contextmanager
def temp_mode(obj: bpy.types.Object, mode: str):
    """Set obj as active and switch to `mode`; restore OBJECT mode on exit."""
    prev_active = bpy.context.view_layer.objects.active
    set_active(obj)
    try:
        bpy.ops.object.mode_set(mode=mode)
    except RuntimeError:
        # Already in target mode or context wrong; best-effort
        pass
    try:
        yield obj
    finally:
        try:
            bpy.ops.object.mode_set(mode='OBJECT')
        except RuntimeError:
            pass
        if prev_active is not None and prev_active.name in bpy.data.objects:
            bpy.context.view_layer.objects.active = prev_active


def find_meshes_of(armature: bpy.types.Object):
    """Meshes parented to or modified by armature."""
    if armature is None:
        return []
    out = []
    for obj in bpy.data.objects:
        if obj.type != 'MESH':
            continue
        if obj.parent == armature:
            out.append(obj)
            continue
        for mod in obj.modifiers:
            if mod.type == 'ARMATURE' and mod.object == armature:
                out.append(obj)
                break
    return out


def scene_snapshot():
    return (
        {o.name for o in bpy.data.objects if o.type == 'ARMATURE'},
        {o.name for o in bpy.data.objects if o.type == 'MESH'},
    )


def collect_imported(armatures_before: set, meshes_before: set):
    arms = [o for o in bpy.data.objects if o.type == 'ARMATURE' and o.name not in armatures_before]
    meshes = [o for o in bpy.data.objects if o.type == 'MESH' and o.name not in meshes_before]
    return arms, meshes


def bbox_world(obj: bpy.types.Object):
    return [obj.matrix_world @ Vector(c) for c in obj.bound_box]
