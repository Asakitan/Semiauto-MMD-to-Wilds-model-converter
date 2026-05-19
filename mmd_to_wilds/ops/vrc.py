# -*- coding: utf-8 -*-
"""VRChat / VRM avatar import + auto-detect.

Supports three source formats:
  - `.vrm`        -> needs `VRM_Addon_for_Blender` (saturday06/VRM-Addon-for-Blender)
  - `.fbx`        -> Blender's built-in FBX importer (avatars exported from
                     Unity / Mixamo / VRoid Studio fall here)
  - `.glb`/`.gltf` -> built-in glTF 2.0 importer

After import we tag the imported armature/meshes on the converter state and
report what was found. The user's regular Pipeline buttons (Rename Bones,
Map Shape Keys, etc.) then transform Unity Humanoid / VRM names into
Standard EN -> real Wilds joints.

VRM SpringBone / VRC PhysBones detection is name-based (the underlying
Unity components are lost crossing the format boundary into Blender, but
the bone hierarchy itself survives). The physics detect step in
`ops/physics.py` already covers `hair`/`skirt`/`cloth`/`accessory`
keywords, which is what most avatars use.
"""
import os
import bpy

from ..utils import collect_imported, scene_snapshot


VRM_EXTS = {".vrm"}
FBX_EXTS = {".fbx"}
GLTF_EXTS = {".glb", ".gltf"}


def detect_format(filepath: str) -> str:
    ext = os.path.splitext(filepath)[1].lower()
    if ext in VRM_EXTS:
        return "vrm"
    if ext in FBX_EXTS:
        return "fbx"
    if ext in GLTF_EXTS:
        return "gltf"
    return ""


def _has_vrm_addon() -> bool:
    return hasattr(bpy.ops, "import_scene") and hasattr(bpy.ops.import_scene, "vrm")


def import_avatar(filepath: str, log_fn=print):
    """Auto-detect and import a VRC / VRM / glTF avatar.

    Returns (armature, [meshes], format) or (None, [], "").
    """
    if not filepath or not os.path.exists(filepath):
        log_fn(f"[VRC] file missing: {filepath}")
        return None, [], ""

    fmt = detect_format(filepath)
    if not fmt:
        log_fn(f"[VRC] unsupported extension for {filepath}")
        return None, [], ""

    arms_before, meshes_before = scene_snapshot()

    try:
        if fmt == "vrm":
            if not _has_vrm_addon():
                log_fn("[VRC] VRM-Addon-for-Blender not installed "
                        "(https://github.com/saturday06/VRM-Addon-for-Blender)")
                return None, [], ""
            bpy.ops.import_scene.vrm(filepath=filepath)
        elif fmt == "fbx":
            bpy.ops.import_scene.fbx(filepath=filepath, automatic_bone_orientation=True)
        else:  # gltf / glb
            bpy.ops.import_scene.gltf(filepath=filepath)
    except Exception as e:
        log_fn(f"[VRC] import failed ({fmt}): {e}")
        return None, [], ""

    arms, meshes = collect_imported(arms_before, meshes_before)
    armature = arms[0] if arms else None

    if not armature:
        log_fn(f"[VRC] no armature found in {filepath}")
        return None, meshes, fmt

    log_fn(f"[VRC] imported {fmt.upper()}: arm={armature.name}, meshes={len(meshes)}")
    _report_vrc_components(armature, meshes, log_fn)
    return armature, meshes, fmt


def _report_vrc_components(armature, meshes, log_fn):
    """Heuristic detection of VRC / VRM features and shape keys."""
    bone_names = {b.name for b in armature.data.bones}

    # Humanoid root markers
    if any(n in bone_names for n in ("Hips", "hips", "mixamorig:Hips")):
        log_fn("[VRC] humanoid root detected")
    if any(n in bone_names for n in ("UpperChest", "upperChest")):
        log_fn("[VRC] UpperChest present (will map to Wilds Spine_2)")
    if "Jaw" in bone_names or "jaw" in bone_names:
        log_fn("[VRC] Jaw bone present (Wilds has no Jaw; will be skipped)")

    # Shape key inventory
    sk_counts = {"vrc_viseme": 0, "vrm_preset": 0, "mmd_jp": 0, "other": 0}
    for m in meshes:
        if m.type != 'MESH' or not m.data.shape_keys:
            continue
        for kb in m.data.shape_keys.key_blocks:
            n = kb.name
            if n == "Basis":
                continue
            if n in ("sil", "pp", "ff", "th", "dd", "kk", "ch", "ss", "nn", "rr",
                     "aa", "e", "i", "o", "u") or n.startswith("vrc."):
                sk_counts["vrc_viseme"] += 1
            elif n in ("NEUTRAL", "JOY", "FUN", "ANGRY", "SORROW", "SURPRISED",
                       "BLINK", "BLINK_L", "BLINK_R", "A", "I", "U", "E", "O") \
                    or n in ("blink", "blinkLeft", "blinkRight", "happy", "sad",
                             "angry", "surprised", "relaxed", "ih", "ou", "ee", "oh",
                             "lookUp", "lookDown", "lookLeft", "lookRight"):
                sk_counts["vrm_preset"] += 1
            elif any(c in n for c in ("あ", "い", "う", "え", "お", "まばたき", "ウインク")):
                sk_counts["mmd_jp"] += 1
            else:
                sk_counts["other"] += 1

    log_fn(
        f"[VRC] shape keys: visemes={sk_counts['vrc_viseme']}  "
        f"vrm={sk_counts['vrm_preset']}  mmd={sk_counts['mmd_jp']}  "
        f"other={sk_counts['other']}"
    )

    # Physics bones — keyword scan (the names survive even though
    # PhysBone / SpringBone Unity components do not).
    hair = sum(1 for n in bone_names if "hair" in n.lower() or "髪" in n)
    skirt = sum(1 for n in bone_names if "skirt" in n.lower() or "スカート" in n)
    tail = sum(1 for n in bone_names if any(k in n.lower() for k in ("tail", "tale")) or "尻尾" in n)
    if hair or skirt or tail:
        log_fn(f"[VRC] physics-candidate bones by name: hair={hair} skirt={skirt} tail={tail}")
