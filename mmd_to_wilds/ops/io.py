# -*- coding: utf-8 -*-
"""Import / export operations for MMD and RE Engine formats."""
import os
import bpy

from ..utils import collect_imported, scene_snapshot


def import_mmd(filepath: str, log_fn=print):
    if not filepath or not os.path.exists(filepath):
        log_fn(f"[Import] file missing: {filepath}")
        return None, []

    arms_before, meshes_before = scene_snapshot()

    if hasattr(bpy.ops, "cats_importer"):
        bpy.ops.cats_importer.import_any_model(filepath=filepath)
    elif hasattr(bpy.ops, "mmd_tools"):
        bpy.ops.mmd_tools.import_model(filepath=filepath)
    else:
        log_fn("[Import] CATS / mmd_tools not installed")
        return None, []

    arms, meshes = collect_imported(arms_before, meshes_before)
    armature = arms[0] if arms else None
    log_fn(f"[Import] MMD: arm={armature.name if armature else None} meshes={len(meshes)}")
    return armature, meshes


def import_hunter(filepath: str, log_fn=print):
    if not filepath or not os.path.exists(filepath):
        log_fn(f"[Import] hunter file missing: {filepath}")
        return None

    arms_before, _ = scene_snapshot()
    if not (hasattr(bpy.ops, "import_mesh") and hasattr(bpy.ops.import_mesh, "re_mesh")):
        log_fn("[Import] RE Mesh Editor not installed")
        return None

    try:
        bpy.ops.import_mesh.re_mesh(filepath=filepath)
    except Exception as e:
        log_fn(f"[Import] hunter import failed: {e}")
        return None

    new_arms = [
        o for o in bpy.data.objects
        if o.type == 'ARMATURE' and o.name not in arms_before
    ]
    if not new_arms:
        log_fn("[Import] no new armature found from hunter file")
        return None
    log_fn(f"[Import] hunter armature: {new_arms[0].name}")
    return new_arms[0]


def import_fbxskel_as_armature(filepath: str, name: str = "Hunter_Ref",
                                log_fn=print):
    """Parse a `*.fbxskel.7` file and build a Blender armature from it.

    This gives the user a real Wilds reference skeleton (bone positions +
    rotations) without going through RE Mesh Editor — useful for Snap to
    Hunter when only the fbxskel is available.
    """
    import os
    from mathutils import Matrix, Quaternion, Vector

    if not filepath or not os.path.exists(filepath):
        log_fn(f"[fbxskel] file missing: {filepath}")
        return None

    from ..tools.fbxskel import parse_fbxskel

    try:
        bones = parse_fbxskel(filepath)
    except Exception as e:
        log_fn(f"[fbxskel] parse failed: {e}")
        return None
    if not bones:
        log_fn("[fbxskel] no bones parsed")
        return None

    arm_data = bpy.data.armatures.new(name)
    arm_obj = bpy.data.objects.new(name, arm_data)
    bpy.context.collection.objects.link(arm_obj)

    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode='EDIT')

    # World-space matrices accumulated parent->child
    world_mats = [None] * len(bones)
    edit_bones = arm_data.edit_bones
    created = []

    for i, b in enumerate(bones):
        local_rot = Quaternion((b.rotation[3], b.rotation[0],
                                 b.rotation[1], b.rotation[2]))  # (w,x,y,z)
        local_mat = Matrix.Translation(Vector(b.position)) @ local_rot.to_matrix().to_4x4()
        if b.parent < 0 or b.parent >= i or world_mats[b.parent] is None:
            world_mats[i] = local_mat
        else:
            world_mats[i] = world_mats[b.parent] @ local_mat

        eb = edit_bones.new(b.name)
        head = world_mats[i].to_translation()
        # Default 10cm bone length along world Y; user can edit later
        tail = head + Vector((0.0, 0.05, 0.0))
        eb.head = head
        eb.tail = tail
        eb.use_connect = False
        created.append(eb.name)

    # Parent linkage (second pass — edit_bones can be reordered freely)
    for i, b in enumerate(bones):
        if b.parent < 0:
            continue
        if not (0 <= b.parent < len(bones)):
            continue
        child = edit_bones.get(b.name)
        parent = edit_bones.get(bones[b.parent].name)
        if child and parent:
            child.parent = parent

    bpy.ops.object.mode_set(mode='OBJECT')
    log_fn(f"[fbxskel] imported {len(created)} bones as {arm_obj.name}")
    return arm_obj


def export_all(armature, meshes, output_dir: str, armor_id: str,
                export_mesh: bool = True, export_chain: bool = True,
                export_clsp: bool = True, log_fn=print) -> bool:
    os.makedirs(output_dir, exist_ok=True)
    ok = True

    if export_mesh and hasattr(bpy.ops, "export_mesh") and hasattr(bpy.ops.export_mesh, "re_mesh"):
        path = os.path.join(output_dir, f"ch03_{armor_id}_000.mesh.2109148288")
        try:
            bpy.ops.export_mesh.re_mesh(filepath=path, selection_only=False)
            log_fn(f"[Export] mesh: {path}")
        except Exception as e:
            log_fn(f"[Export] mesh failed: {e}")
            ok = False

    if export_chain and hasattr(bpy.ops, "export_re_chain"):
        path = os.path.join(output_dir, f"ch03_{armor_id}.chain2")
        try:
            bpy.ops.export_re_chain.re_chain2(filepath=path)
            log_fn(f"[Export] chain: {path}")
        except Exception as e:
            log_fn(f"[Export] chain failed: {e}")
            ok = False

    if export_clsp and hasattr(bpy.ops, "export_re_chain"):
        path = os.path.join(output_dir, f"ch03_{armor_id}.clsp")
        try:
            bpy.ops.export_re_chain.re_clsp(filepath=path)
            log_fn(f"[Export] clsp: {path}")
        except Exception as e:
            log_fn(f"[Export] clsp failed: {e}")
            ok = False

    return ok
