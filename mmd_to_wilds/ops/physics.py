# -*- coding: utf-8 -*-
"""Physics: detect chains, create RE Chain entries with presets, build aux bones."""
import bpy
from mathutils import Vector

from ..data.physics import (
    ACCESSORY_KEYWORDS,
    AUXILIARY_BONES,
    CHAIN_PRESETS,
    CLOTH_KEYWORDS,
    COLLISION_CAPSULES,
    HAIR_KEYWORDS,
    SKIRT_KEYWORDS,
)
from ..utils import set_active, temp_mode


def detect_physics_bones(armature, log_fn=print):
    """Categorize bones by keyword match."""
    out = {"hair": [], "skirt": [], "cloth": [], "accessory": []}
    if armature is None:
        return out

    for bone in armature.data.bones:
        low = bone.name.lower()
        if any(k.lower() in low for k in HAIR_KEYWORDS) or any(k in bone.name for k in HAIR_KEYWORDS):
            out["hair"].append(bone.name)
        elif any(k.lower() in low for k in SKIRT_KEYWORDS) or any(k in bone.name for k in SKIRT_KEYWORDS):
            out["skirt"].append(bone.name)
        elif any(k.lower() in low for k in CLOTH_KEYWORDS) or any(k in bone.name for k in CLOTH_KEYWORDS):
            out["cloth"].append(bone.name)
        elif any(k.lower() in low for k in ACCESSORY_KEYWORDS) or any(k in bone.name for k in ACCESSORY_KEYWORDS):
            out["accessory"].append(bone.name)

    for cat, lst in out.items():
        log_fn(f"[Physics] {cat}: {len(lst)} bones")
    return out


def get_root_bones(armature, bone_names):
    """Filter to bones whose parent is not in `bone_names` (chain roots)."""
    if armature is None:
        return []
    s = set(bone_names)
    roots = []
    for name in bone_names:
        b = armature.data.bones.get(name)
        if not b:
            continue
        if (b.parent is None) or (b.parent.name not in s):
            roots.append(name)
    return roots


def create_aux_skirt_bones(armature, log_fn=print):
    """Add the AUXILIARY_BONES underneath their hip/thigh parents."""
    if armature is None:
        return []
    created = []
    with temp_mode(armature, 'EDIT'):
        ebs = armature.data.edit_bones
        for name, spec in AUXILIARY_BONES.items():
            parent_name = spec["parent"]
            parent = ebs.get(parent_name)
            if not parent:
                log_fn(f"[Aux] parent missing: {parent_name}")
                continue
            if name in ebs:
                log_fn(f"[Aux] {name} already exists")
                continue
            new = ebs.new(name)
            offset = Vector(spec["offset"])
            head = parent.head + offset
            new.head = head
            new.tail = head + Vector((0.0, 0.0, -0.15))
            new.parent = parent
            new.use_connect = False
            created.append(name)
            log_fn(f"[Aux] created {name} under {parent_name}")
    return created


def create_chains_with_presets(armature, detected: dict, log_fn=print) -> bool:
    if not hasattr(bpy.ops, "re_chain"):
        log_fn("[Chain] RE Chain Editor not installed")
        return False

    set_active(armature)
    try:
        bpy.ops.re_chain.create_chain_header(
            chain_name="character_physics",
            file_type='CHAIN2',
        )
        log_fn("[Chain] created CHAIN2 header")
    except Exception as e:
        log_fn(f"[Chain] header create failed: {e}")
        return False

    for category in ("hair", "skirt", "cloth", "accessory"):
        bones = detected.get(category, [])
        if not bones:
            continue
        preset = CHAIN_PRESETS.get(category)
        if not preset:
            continue

        try:
            bpy.ops.re_chain.create_chain_settings()
        except Exception as e:
            log_fn(f"[Chain] settings create failed for {category}: {e}")
            continue

        _apply_preset_to_active_settings(preset["settings"], log_fn)

        for root in get_root_bones(armature, bones):
            _create_chain_from_bone(armature, root, log_fn)

        _apply_preset_to_recent_group(preset["group"], log_fn)

    return True


def _apply_preset_to_active_settings(settings: dict, log_fn=print):
    """Locate the RE Chain settings collection on the scene and patch the latest entry.

    RE Chain Editor stores settings differently across versions; we try a few
    known property names and silently skip unknown keys so version drift
    doesn't break the pipeline.
    """
    scene = bpy.context.scene
    coll = (
        getattr(scene, "re_chain_chainsettings", None)
        or getattr(scene, "re_chain_chainsettings_list", None)
        or getattr(scene, "chain_chainsettings", None)
    )
    if not coll or len(coll) == 0:
        log_fn("[Chain] settings collection not found (RE Chain version mismatch)")
        return
    target = coll[-1]
    for k, v in settings.items():
        if hasattr(target, k):
            try:
                setattr(target, k, v)
            except Exception as e:
                log_fn(f"[Chain] could not set {k}={v}: {e}")


def _apply_preset_to_recent_group(group: dict, log_fn=print):
    """Find the most recently created chain group object and patch its IDProps."""
    for obj in reversed(bpy.data.objects):
        n_lower = obj.name.lower()
        if obj.get("re_chain_type") == "CHAIN_GROUP" or "chaingroup" in n_lower or "chain_group" in n_lower:
            for k, v in group.items():
                try:
                    if hasattr(obj, k):
                        setattr(obj, k, v)
                    else:
                        obj[k] = v
                except Exception:
                    pass
            return


def _create_chain_from_bone(armature, bone_name: str, log_fn=print):
    with temp_mode(armature, 'POSE'):
        bpy.ops.pose.select_all(action='DESELECT')
        pb = armature.pose.bones.get(bone_name)
        if not pb:
            return
        pb.bone.select = True
        armature.data.bones.active = pb.bone
        try:
            bpy.ops.re_chain.create_chain_from_bone()
            log_fn(f"[Chain] {bone_name}")
        except Exception as e:
            log_fn(f"[Chain] {bone_name} failed: {e}")


def create_collision_capsules(armature, log_fn=print) -> bool:
    if armature is None or not hasattr(bpy.ops, "re_chain"):
        log_fn("[Collision] RE Chain Editor not installed")
        return False

    with temp_mode(armature, 'POSE'):
        for name, radius, _length_mult in COLLISION_CAPSULES:
            pb = armature.pose.bones.get(name)
            if not pb:
                continue
            bpy.ops.pose.select_all(action='DESELECT')
            pb.bone.select = True
            armature.data.bones.active = pb.bone
            try:
                bpy.ops.re_chain.create_collision_from_bone(collision_type='CAPSULE')
                log_fn(f"[Collision] {name} r={radius}")
            except Exception as e:
                log_fn(f"[Collision] {name} failed: {e}")
    return True
