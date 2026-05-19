# -*- coding: utf-8 -*-
"""A-Pose -> T-Pose adjustment with proper rotation_mode handling."""
import math
import bpy

from ..utils import set_active, temp_mode


ARM_BONE_CANDIDATES_L = ("L_UpperArm", "arm_L", "LeftArm", "左腕", "Left arm")
ARM_BONE_CANDIDATES_R = ("R_UpperArm", "arm_R", "RightArm", "右腕", "Right arm")


def _find_bone(armature, names):
    for n in names:
        if n in armature.pose.bones:
            return armature.pose.bones[n]
    return None


def _rotate_pose_bone(pose_bone, axis: str, degrees: float):
    """Set Euler rotation along a single axis, switching rotation_mode if needed.

    v2 used `rotation_euler.z = ...` without changing rotation_mode, so the
    default QUATERNION mode silently discarded it. This explicitly switches
    to XYZ before writing.
    """
    pose_bone.rotation_mode = 'XYZ'
    rad = math.radians(degrees)
    if axis == 'X':
        pose_bone.rotation_euler[0] = rad
    elif axis == 'Y':
        pose_bone.rotation_euler[1] = rad
    elif axis == 'Z':
        pose_bone.rotation_euler[2] = rad


def adjust_to_tpose(armature, arm_degrees: float = 35.0, finger_degrees: float = 5.0,
                    apply_as_rest: bool = True, log_fn=print) -> bool:
    if armature is None:
        log_fn("[Pose] no armature")
        return False

    with temp_mode(armature, 'POSE'):
        arm_l = _find_bone(armature, ARM_BONE_CANDIDATES_L)
        arm_r = _find_bone(armature, ARM_BONE_CANDIDATES_R)
        if arm_l:
            _rotate_pose_bone(arm_l, 'Z', arm_degrees)
            log_fn(f"[Pose] {arm_l.name} Z+{arm_degrees}")
        if arm_r:
            _rotate_pose_bone(arm_r, 'Z', -arm_degrees)
            log_fn(f"[Pose] {arm_r.name} Z-{arm_degrees}")

        for bone in armature.pose.bones:
            n = bone.name.lower()
            # Wilds finger bones: L_Thumb1/2/3, L_IndexF1/2/3 etc.
            # Skip helper joints (_HJ_) — those are constraint-driven.
            if "_hj_" in n:
                continue
            is_finger = any(t in n for t in (
                "thumb", "indexf", "middlef", "ringf", "pinkyf",
                "index", "middle", "ring", "pinky", "finger", "指",
            ))
            if not is_finger:
                continue
            sign = +1.0
            # Wilds uses R_ prefix; MMD/CATS use _R suffix / "right" / "右"
            if (bone.name.startswith("R_") or bone.name.endswith("_R")
                    or "right" in n or "右" in bone.name):
                sign = -1.0
            _rotate_pose_bone(bone, 'X', sign * finger_degrees)

    if apply_as_rest:
        _apply_pose_as_rest(armature, log_fn)
    return True


def _apply_pose_as_rest(armature, log_fn=print):
    """Bake the current pose into the rest position.

    Prefer CATS' helper (handles shape keys + armature modifier reinsertion);
    otherwise fall back to a hand-rolled per-mesh apply.
    """
    if hasattr(bpy.ops, "cats_armature") and hasattr(bpy.ops.cats_armature, "apply_as_rest_pose"):
        set_active(armature)
        try:
            bpy.ops.cats_armature.apply_as_rest_pose()
            log_fn("[Pose] applied via CATS")
            return
        except Exception as e:
            log_fn(f"[Pose] CATS apply failed ({e}); using fallback")

    # Fallback: apply armature modifier on every dependent mesh, re-add modifier,
    # then armature_apply.
    meshes = [
        o for o in bpy.data.objects
        if o.type == 'MESH' and any(
            m.type == 'ARMATURE' and m.object == armature for m in o.modifiers
        )
    ]

    for mesh in meshes:
        set_active(mesh)
        amod = next(
            (m for m in mesh.modifiers if m.type == 'ARMATURE' and m.object == armature),
            None,
        )
        if not amod:
            continue
        mod_name = amod.name

        has_shape_keys = bool(mesh.data.shape_keys)
        try:
            if has_shape_keys and hasattr(bpy.ops.object, "modifier_apply_as_shapekey"):
                bpy.ops.object.modifier_apply_as_shapekey(modifier=mod_name, keep_modifier=True)
                last = mesh.data.shape_keys.key_blocks[-1]
                last.value = 1.0
            else:
                bpy.ops.object.modifier_apply(modifier=mod_name)
                new_mod = mesh.modifiers.new(name=mod_name, type='ARMATURE')
                new_mod.object = armature
        except Exception as e:
            log_fn(f"[Pose] mesh {mesh.name} bake failed: {e}")

    set_active(armature)
    try:
        bpy.ops.object.mode_set(mode='POSE')
        bpy.ops.pose.armature_apply(selected=False)
        log_fn("[Pose] applied via fallback")
    finally:
        bpy.ops.object.mode_set(mode='OBJECT')
