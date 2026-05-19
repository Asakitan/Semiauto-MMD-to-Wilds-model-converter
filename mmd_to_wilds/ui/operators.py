# -*- coding: utf-8 -*-
"""Blender Operator classes — thin glue between UI buttons and ops/ modules."""
import bpy
from bpy.props import FloatProperty, StringProperty

from ..logger import clear_logs, log
from ..ops import bones, io, material, meshes, morphs
from ..ops import physics as physics_ops
from ..ops import pose as pose_ops
from ..ops import reorder as reorder_ops
from ..ops import vrc as vrc_ops
from ..state import get_state
from ..utils import find_meshes_of


def _logger(context):
    return lambda msg: log(context, msg)


def _push_undo(label: str):
    try:
        bpy.ops.ed.undo_push(message=f"MMD2Wilds: {label}")
    except Exception:
        pass


def _bind_armature(context, state):
    """If the user selected an armature in the viewport, pick it up."""
    if state.mmd_armature is not None and state.mmd_armature.name in bpy.data.objects:
        return state.mmd_armature
    for obj in context.selected_objects:
        if obj.type == 'ARMATURE':
            state.mmd_armature = obj
            return obj
    return None


def _meshes_for(state):
    return find_meshes_of(state.mmd_armature)


# ============================================================
# I/O
# ============================================================

class MMDWILDS_OT_ImportMMD(bpy.types.Operator):
    bl_idname = "mmdwilds.import_mmd"
    bl_label = "Import MMD"
    bl_description = "Import an MMD model (.pmx / .pmd) and bind it as the source armature"
    bl_options = {'REGISTER', 'UNDO'}

    filepath: StringProperty(subtype='FILE_PATH')
    filter_glob: StringProperty(default="*.pmx;*.pmd", options={'HIDDEN'})

    def execute(self, context):
        _push_undo("Import MMD")
        state = get_state(context)
        clear_logs(context)
        log(context, f"Import {self.filepath}")
        armature, mesh_list = io.import_mmd(self.filepath, log_fn=_logger(context))
        if not armature:
            self.report({'ERROR'}, "Import failed (see log)")
            return {'CANCELLED'}
        state.mmd_armature = armature
        self.report({'INFO'}, f"Imported {armature.name} ({len(mesh_list)} meshes)")
        return {'FINISHED'}

    def invoke(self, context, event):
        context.window_manager.fileselect_add(self)
        return {'RUNNING_MODAL'}


class MMDWILDS_OT_ImportHunter(bpy.types.Operator):
    bl_idname = "mmdwilds.import_hunter"
    bl_label = "Import Hunter Mesh"
    bl_description = "Import a hunter reference mesh (.mesh.*) via RE Mesh Editor"

    filepath: StringProperty(subtype='FILE_PATH')

    def execute(self, context):
        state = get_state(context)
        arm = io.import_hunter(self.filepath, log_fn=_logger(context))
        if arm:
            state.hunter_armature = arm
            self.report({'INFO'}, f"Hunter: {arm.name}")
            return {'FINISHED'}
        self.report({'WARNING'}, "Hunter import skipped")
        return {'CANCELLED'}

    def invoke(self, context, event):
        context.window_manager.fileselect_add(self)
        return {'RUNNING_MODAL'}


class MMDWILDS_OT_ImportVRC(bpy.types.Operator):
    bl_idname = "mmdwilds.import_vrc"
    bl_label = "Import VRC / VRM"
    bl_description = (
        "Import a VRChat / VRM / glTF avatar and bind it as the source armature. "
        "Auto-detects .vrm / .fbx / .glb / .gltf."
    )
    bl_options = {'REGISTER', 'UNDO'}

    filepath: StringProperty(subtype='FILE_PATH')
    filter_glob: StringProperty(
        default="*.vrm;*.fbx;*.glb;*.gltf", options={'HIDDEN'}
    )

    def execute(self, context):
        _push_undo("Import VRC/VRM")
        state = get_state(context)
        clear_logs(context)
        log(context, f"Import {self.filepath}")
        arm, mesh_list, fmt = vrc_ops.import_avatar(
            self.filepath, log_fn=_logger(context)
        )
        if not arm:
            self.report({'ERROR'}, "Import failed (see log)")
            return {'CANCELLED'}
        state.mmd_armature = arm
        self.report({'INFO'}, f"{fmt.upper()} imported: {arm.name} ({len(mesh_list)} meshes)")
        return {'FINISHED'}

    def invoke(self, context, event):
        context.window_manager.fileselect_add(self)
        return {'RUNNING_MODAL'}


class MMDWILDS_OT_ImportFbxSkel(bpy.types.Operator):
    bl_idname = "mmdwilds.import_fbxskel"
    bl_label = "Import fbxskel.7 (Hunter Ref)"
    bl_description = (
        "Parse a Wilds fbxskel.7 directly into a Blender armature "
        "(use as Hunter Armature for Snap)"
    )

    filepath: StringProperty(subtype='FILE_PATH')
    filter_glob: StringProperty(default="*.7", options={'HIDDEN'})

    def execute(self, context):
        state = get_state(context)
        arm = io.import_fbxskel_as_armature(
            self.filepath, name="Hunter_Ref", log_fn=_logger(context)
        )
        if arm:
            state.hunter_armature = arm
            self.report({'INFO'}, f"Hunter ref: {arm.name}")
            return {'FINISHED'}
        self.report({'ERROR'}, "fbxskel import failed")
        return {'CANCELLED'}

    def invoke(self, context, event):
        context.window_manager.fileselect_add(self)
        return {'RUNNING_MODAL'}


# ============================================================
# Bones
# ============================================================

class MMDWILDS_OT_FixModel(bpy.types.Operator):
    bl_idname = "mmdwilds.fix_model"
    bl_label = "Fix Model"
    bl_description = "Remove locked vertex groups, strip IK bones, merge twist weights"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        _push_undo("Fix Model")
        state = get_state(context)
        arm = _bind_armature(context, state)
        if not arm:
            self.report({'ERROR'}, "Select / pick an armature first")
            return {'CANCELLED'}
        mesh_list = _meshes_for(state)
        bones.remove_locked_vertex_groups(mesh_list, log_fn=_logger(context))
        bones.remove_ik_bones(arm, log_fn=_logger(context))
        bones.merge_twist_weights(mesh_list, log_fn=_logger(context))
        self.report({'INFO'}, "Fix complete")
        return {'FINISHED'}


class MMDWILDS_OT_RenameBones(bpy.types.Operator):
    bl_idname = "mmdwilds.rename_bones"
    bl_label = "Rename Bones to Wilds"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        _push_undo("Rename Bones")
        state = get_state(context)
        arm = _bind_armature(context, state)
        if not arm:
            self.report({'ERROR'}, "No armature")
            return {'CANCELLED'}
        pairs = bones.rename_bones_to_wilds(arm, _meshes_for(state), log_fn=_logger(context))
        self.report({'INFO'}, f"Renamed {len(pairs)} bones")
        return {'FINISHED'}


class MMDWILDS_OT_SnapToHunter(bpy.types.Operator):
    bl_idname = "mmdwilds.snap_to_hunter"
    bl_label = "Snap to Hunter"
    bl_description = "Move matching-named bones to hunter positions (run after rename)"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        _push_undo("Snap to Hunter")
        state = get_state(context)
        if not state.mmd_armature or not state.hunter_armature:
            self.report({'ERROR'}, "Need both MMD + Hunter armatures")
            return {'CANCELLED'}
        n = bones.snap_to_hunter(
            state.mmd_armature, state.hunter_armature, log_fn=_logger(context)
        )
        self.report({'INFO'}, f"Snapped {n} bones")
        return {'FINISHED'}


class MMDWILDS_OT_AutoScale(bpy.types.Operator):
    bl_idname = "mmdwilds.auto_scale"
    bl_label = "Auto Scale"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        _push_undo("Auto Scale")
        state = get_state(context)
        arm = _bind_armature(context, state)
        if not arm:
            self.report({'ERROR'}, "No armature")
            return {'CANCELLED'}
        factor = bones.auto_scale(
            arm, _meshes_for(state), state.target_height, log_fn=_logger(context)
        )
        self.report({'INFO'}, f"Scale factor {factor:.4f}")
        return {'FINISHED'}


# ============================================================
# Pose
# ============================================================

class MMDWILDS_OT_AdjustPose(bpy.types.Operator):
    bl_idname = "mmdwilds.adjust_pose"
    bl_label = "A-Pose -> T-Pose"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        _push_undo("T-Pose")
        state = get_state(context)
        arm = _bind_armature(context, state)
        if not arm:
            self.report({'ERROR'}, "No armature")
            return {'CANCELLED'}
        pose_ops.adjust_to_tpose(arm, log_fn=_logger(context))
        self.report({'INFO'}, "T-Pose applied")
        return {'FINISHED'}


# ============================================================
# Morphs
# ============================================================

class MMDWILDS_OT_MapMorphs(bpy.types.Operator):
    bl_idname = "mmdwilds.map_morphs"
    bl_label = "Map Shape Keys"
    bl_description = "Rename PMX shape keys to the selected style"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        _push_undo("Map Morphs")
        state = get_state(context)
        mesh_list = _meshes_for(state)
        if not mesh_list:
            self.report({'ERROR'}, "No meshes on armature")
            return {'CANCELLED'}
        mapped = morphs.auto_rename_shape_keys(
            mesh_list, state.morph_target_style, log_fn=_logger(context)
        )
        self.report({'INFO'}, f"Renamed {len(mapped)} shape keys")
        return {'FINISHED'}


class MMDWILDS_OT_CleanMorphs(bpy.types.Operator):
    bl_idname = "mmdwilds.clean_morphs"
    bl_label = "Drop Empty Shape Keys"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        _push_undo("Clean Morphs")
        state = get_state(context)
        n = morphs.remove_empty_shape_keys(_meshes_for(state), log_fn=_logger(context))
        self.report({'INFO'}, f"Removed {n}")
        return {'FINISHED'}


class MMDWILDS_OT_ResetMorphs(bpy.types.Operator):
    bl_idname = "mmdwilds.reset_morphs"
    bl_label = "Reset"

    def execute(self, context):
        state = get_state(context)
        morphs.reset_shape_keys(_meshes_for(state))
        return {'FINISHED'}


# ============================================================
# Meshes
# ============================================================

class MMDWILDS_OT_CleanWeights(bpy.types.Operator):
    bl_idname = "mmdwilds.clean_weights"
    bl_label = "Clean Weights"
    bl_description = "Remove empty groups, limit weights/vertex, normalize"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        _push_undo("Clean Weights")
        state = get_state(context)
        mesh_list = _meshes_for(state)
        meshes.remove_zero_weights(mesh_list, log_fn=_logger(context))
        meshes.limit_weights_per_vertex(
            mesh_list, state.weight_limit_per_vertex, log_fn=_logger(context)
        )
        meshes.normalize_weights(mesh_list, log_fn=_logger(context))
        self.report({'INFO'}, "Weights cleaned")
        return {'FINISHED'}


class MMDWILDS_OT_NameMeshes(bpy.types.Operator):
    bl_idname = "mmdwilds.name_meshes"
    bl_label = "Normalize Mesh Names"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        _push_undo("Name Meshes")
        state = get_state(context)
        mesh_list = _meshes_for(state)
        meshes.normalize_mesh_names(
            mesh_list, state.armor_id, lod=0, log_fn=_logger(context)
        )
        self.report({'INFO'}, f"Renamed {len(mesh_list)} meshes")
        return {'FINISHED'}


# ============================================================
# Physics
# ============================================================

class MMDWILDS_OT_DetectPhysics(bpy.types.Operator):
    bl_idname = "mmdwilds.detect_physics"
    bl_label = "Detect Physics Bones"

    def execute(self, context):
        state = get_state(context)
        arm = _bind_armature(context, state)
        if not arm:
            self.report({'ERROR'}, "No armature")
            return {'CANCELLED'}
        d = physics_ops.detect_physics_bones(arm, log_fn=_logger(context))
        state.detected_hair_bones = ",".join(d["hair"])
        state.detected_skirt_bones = ",".join(d["skirt"])
        self.report(
            {'INFO'},
            f"hair={len(d['hair'])} skirt={len(d['skirt'])} "
            f"cloth={len(d['cloth'])} acc={len(d['accessory'])}",
        )
        return {'FINISHED'}


class MMDWILDS_OT_CreateAuxBones(bpy.types.Operator):
    bl_idname = "mmdwilds.create_aux_bones"
    bl_label = "Create Skirt Aux Bones"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        _push_undo("Aux Bones")
        state = get_state(context)
        arm = _bind_armature(context, state)
        if not arm:
            self.report({'ERROR'}, "No armature")
            return {'CANCELLED'}
        created = physics_ops.create_aux_skirt_bones(arm, log_fn=_logger(context))
        self.report({'INFO'}, f"Created {len(created)} aux bones")
        return {'FINISHED'}


class MMDWILDS_OT_CreatePhysics(bpy.types.Operator):
    bl_idname = "mmdwilds.create_physics"
    bl_label = "Create Physics + Collision"

    def execute(self, context):
        state = get_state(context)
        arm = _bind_armature(context, state)
        if not arm:
            self.report({'ERROR'}, "No armature")
            return {'CANCELLED'}
        detected = physics_ops.detect_physics_bones(arm, log_fn=_logger(context))
        physics_ops.create_chains_with_presets(arm, detected, log_fn=_logger(context))
        physics_ops.create_collision_capsules(arm, log_fn=_logger(context))
        self.report({'INFO'}, "Physics created")
        return {'FINISHED'}


# ============================================================
# Material
# ============================================================

class MMDWILDS_OT_GenerateMDF(bpy.types.Operator):
    bl_idname = "mmdwilds.generate_mdf"
    bl_label = "Generate MDF Draft"
    bl_description = "Write a JSON draft enumerating materials, slots and shader hints"

    def execute(self, context):
        state = get_state(context)
        mesh_list = _meshes_for(state)
        if not mesh_list:
            self.report({'ERROR'}, "No meshes")
            return {'CANCELLED'}
        out_dir = state.output_dir or "//mdf_draft"
        out_path = f"{out_dir.rstrip('/')}/ch03_{state.armor_id}_000.mdf2.json"
        material.generate_mdf_draft(
            mesh_list, state.armor_id, out_path, log_fn=_logger(context)
        )
        self.report({'INFO'}, f"MDF draft: {out_path}")
        return {'FINISHED'}


# ============================================================
# Config save / load
# ============================================================

class MMDWILDS_OT_SaveConfig(bpy.types.Operator):
    bl_idname = "mmdwilds.save_config"
    bl_label = "Save Config"

    filepath: StringProperty(subtype='FILE_PATH', default="//mmd2wilds_config.json")
    filter_glob: StringProperty(default="*.json", options={'HIDDEN'})

    def execute(self, context):
        from ..config import ConversionConfig, SkirtMethod
        state = get_state(context)
        cfg = ConversionConfig(
            armor_id=state.armor_id,
            output_dir=state.output_dir,
            auto_scale=state.auto_scale,
            target_height=state.target_height,
            auto_pose_adjust=state.auto_pose_adjust,
            auto_physics=state.auto_physics,
            auto_aux_bones=state.auto_aux_bones,
            auto_morph_map=state.auto_morph_map,
            morph_target_style=state.morph_target_style,
            weight_limit_per_vertex=state.weight_limit_per_vertex,
            skirt_method=SkirtMethod(state.skirt_method),
        )
        cfg.save(bpy.path.abspath(self.filepath))
        self.report({'INFO'}, f"Saved: {self.filepath}")
        return {'FINISHED'}

    def invoke(self, context, event):
        context.window_manager.fileselect_add(self)
        return {'RUNNING_MODAL'}


class MMDWILDS_OT_LoadConfig(bpy.types.Operator):
    bl_idname = "mmdwilds.load_config"
    bl_label = "Load Config"

    filepath: StringProperty(subtype='FILE_PATH')
    filter_glob: StringProperty(default="*.json", options={'HIDDEN'})

    def execute(self, context):
        from ..config import ConversionConfig
        cfg = ConversionConfig.load(bpy.path.abspath(self.filepath))
        state = get_state(context)
        state.armor_id = cfg.armor_id
        state.output_dir = cfg.output_dir
        state.auto_scale = cfg.auto_scale
        state.target_height = cfg.target_height
        state.auto_pose_adjust = cfg.auto_pose_adjust
        state.auto_physics = cfg.auto_physics
        state.auto_aux_bones = cfg.auto_aux_bones
        state.auto_morph_map = cfg.auto_morph_map
        state.morph_target_style = cfg.morph_target_style
        state.weight_limit_per_vertex = cfg.weight_limit_per_vertex
        state.skirt_method = cfg.skirt_method.value if hasattr(cfg.skirt_method, 'value') else cfg.skirt_method
        self.report({'INFO'}, "Loaded")
        return {'FINISHED'}

    def invoke(self, context, event):
        context.window_manager.fileselect_add(self)
        return {'RUNNING_MODAL'}


# ============================================================
# Full pipeline
# ============================================================

class MMDWILDS_OT_FullConvert(bpy.types.Operator):
    bl_idname = "mmdwilds.full_convert"
    bl_label = "One-Click Convert"
    bl_options = {'REGISTER', 'UNDO'}

    filepath: StringProperty(subtype='FILE_PATH')
    filter_glob: StringProperty(
        default="*.pmx;*.pmd;*.vrm;*.fbx;*.glb;*.gltf",
        options={'HIDDEN'},
    )

    def execute(self, context):
        _push_undo("Full Convert")
        state = get_state(context)
        clear_logs(context)
        steps = [
            ("Import", self._do_import),
            ("Fix", self._do_fix),
            ("Rename Bones", self._do_rename),
            ("Auto Scale", self._do_scale),
            ("T-Pose", self._do_pose),
            ("Map Morphs", self._do_morphs),
            ("Clean Morphs", self._do_clean_morphs),
            ("Clean Weights", self._do_clean_weights),
            ("Detect Physics", self._do_detect_physics),
            ("Aux Bones", self._do_aux_bones),
            ("Physics + Collision", self._do_physics),
            ("MDF Draft", self._do_mdf),
        ]
        for i, (name, fn) in enumerate(steps):
            state.current_step = name
            state.progress = i / len(steps)
            log(context, f"=== {name} ===")
            try:
                fn(context, state)
            except Exception as e:
                log(context, f"[{name}] FAIL: {e}", "ERROR")
        state.progress = 1.0
        state.current_step = "Done"
        log(context, "=== Full conversion complete ===")
        self.report({'INFO'}, "Done — see Log panel")
        return {'FINISHED'}

    def invoke(self, context, event):
        if not self.filepath:
            context.window_manager.fileselect_add(self)
            return {'RUNNING_MODAL'}
        return self.execute(context)

    def _do_import(self, context, state):
        if not self.filepath:
            return
        # Auto-route by extension: .vrm/.fbx/.glb/.gltf go through vrc_ops,
        # .pmx/.pmd go through MMD importer.
        fmt = vrc_ops.detect_format(self.filepath)
        if fmt:
            arm, _, _ = vrc_ops.import_avatar(self.filepath, log_fn=_logger(context))
        else:
            arm, _ = io.import_mmd(self.filepath, log_fn=_logger(context))
        if arm:
            state.mmd_armature = arm

    def _do_fix(self, context, state):
        if not state.mmd_armature:
            return
        mesh_list = _meshes_for(state)
        bones.remove_locked_vertex_groups(mesh_list, log_fn=_logger(context))
        bones.remove_ik_bones(state.mmd_armature, log_fn=_logger(context))
        bones.merge_twist_weights(mesh_list, log_fn=_logger(context))

    def _do_rename(self, context, state):
        if state.mmd_armature:
            bones.rename_bones_to_wilds(
                state.mmd_armature, _meshes_for(state), log_fn=_logger(context)
            )

    def _do_scale(self, context, state):
        if state.auto_scale and state.mmd_armature:
            bones.auto_scale(
                state.mmd_armature, _meshes_for(state),
                state.target_height, log_fn=_logger(context),
            )

    def _do_pose(self, context, state):
        if state.auto_pose_adjust and state.mmd_armature:
            pose_ops.adjust_to_tpose(state.mmd_armature, log_fn=_logger(context))

    def _do_morphs(self, context, state):
        if state.auto_morph_map:
            morphs.auto_rename_shape_keys(
                _meshes_for(state), state.morph_target_style, log_fn=_logger(context)
            )

    def _do_clean_morphs(self, context, state):
        morphs.remove_empty_shape_keys(_meshes_for(state), log_fn=_logger(context))

    def _do_clean_weights(self, context, state):
        mesh_list = _meshes_for(state)
        meshes.remove_zero_weights(mesh_list, log_fn=_logger(context))
        meshes.limit_weights_per_vertex(
            mesh_list, state.weight_limit_per_vertex, log_fn=_logger(context)
        )
        meshes.normalize_weights(mesh_list, log_fn=_logger(context))

    def _do_detect_physics(self, context, state):
        if state.mmd_armature:
            d = physics_ops.detect_physics_bones(state.mmd_armature, log_fn=_logger(context))
            state.detected_hair_bones = ",".join(d["hair"])
            state.detected_skirt_bones = ",".join(d["skirt"])

    def _do_aux_bones(self, context, state):
        if state.auto_aux_bones and state.mmd_armature:
            physics_ops.create_aux_skirt_bones(state.mmd_armature, log_fn=_logger(context))

    def _do_physics(self, context, state):
        if state.auto_physics and state.mmd_armature:
            d = physics_ops.detect_physics_bones(state.mmd_armature, log_fn=_logger(context))
            physics_ops.create_chains_with_presets(state.mmd_armature, d, log_fn=_logger(context))
            physics_ops.create_collision_capsules(state.mmd_armature, log_fn=_logger(context))

    def _do_mdf(self, context, state):
        if not state.output_dir:
            log(context, "[MDF] output_dir empty — skipping draft")
            return
        out_path = f"{state.output_dir.rstrip('/')}/ch03_{state.armor_id}_000.mdf2.json"
        material.generate_mdf_draft(
            _meshes_for(state), state.armor_id, out_path, log_fn=_logger(context)
        )


# ============================================================
# Inline shape-key setter (used by future quick-test buttons)
# ============================================================

class MMDWILDS_OT_ReorderToWilds(bpy.types.Operator):
    bl_idname = "mmdwilds.reorder_to_wilds"
    bl_label = "Reorder Shape Keys to Wilds Index"
    bl_description = (
        "Reorder shape keys to match Player_Face's BlendShape index order. "
        "Uses placeholder table unless you load a real dump first."
    )
    bl_options = {'REGISTER', 'UNDO'}

    create_missing: bpy.props.BoolProperty(
        name="Pad Missing Slots",
        description="Add zero-weight placeholder shape keys for any index "
                    "not present locally — keeps slot alignment intact",
        default=True,
    )

    def execute(self, context):
        _push_undo("Reorder Shape Keys")
        state = get_state(context)
        mesh_list = _meshes_for(state)
        if not mesh_list:
            self.report({'ERROR'}, "No meshes")
            return {'CANCELLED'}
        n = reorder_ops.reorder_to_wilds_index(
            mesh_list,
            target_order=None,  # use bundled (placeholder) table
            create_missing=self.create_missing,
            log_fn=_logger(context),
        )
        self.report({'INFO'}, f"Reordered shape keys on {n} meshes")
        return {'FINISHED'}


class MMDWILDS_OT_ExtractMeshBS(bpy.types.Operator):
    bl_idname = "mmdwilds.extract_mesh_bs"
    bl_label = "Extract BS Names from .mesh"
    bl_description = (
        "Parse a Wilds .mesh.* file directly (e.g. ch00_001_0000.mesh.241111606) "
        "to recover Player_Face BlendShape names + index order. "
        "No game / REFramework needed."
    )

    filepath: StringProperty(subtype='FILE_PATH')
    filter_glob: StringProperty(default="*.mesh*", options={'HIDDEN'})

    def execute(self, context):
        _push_undo("Extract Mesh BS")
        state = get_state(context)
        try:
            from ..tools.mesh_blendshapes import extract_blendshape_names, to_dump_dict
            info = extract_blendshape_names(self.filepath)
        except Exception as e:
            self.report({'ERROR'}, f"Extract failed: {e}")
            log(context, f"[Extract] failed: {e}", "ERROR")
            return {'CANCELLED'}

        names = info["blendshape_names"]
        log(context, f"[Extract] {info['version']} file_version={info['file_version']}")
        log(context, f"[Extract] declared BS count={info['blendshape_count']} recovered={len(names)}")
        for i, n in enumerate(names[:20]):
            log(context, f"  [{i:3d}] {n}")
        if len(names) > 20:
            log(context, f"  ... and {len(names) - 20} more")

        # Persist as JSON beside the mesh for re-use across sessions
        import json as _json
        from pathlib import Path as _Path
        out_json = _Path(self.filepath).with_suffix(".bs_dump.json")
        try:
            with open(out_json, "w", encoding="utf-8") as f:
                _json.dump(to_dump_dict(info), f, indent=2, ensure_ascii=False)
            log(context, f"[Extract] wrote dump -> {out_json}")
        except Exception as e:
            log(context, f"[Extract] couldn't save dump JSON: {e}", "ERROR")

        # If a model is loaded, immediately reorder
        mesh_list = _meshes_for(state)
        if mesh_list and names:
            n = reorder_ops.reorder_to_wilds_index(
                mesh_list, target_order=names, create_missing=True,
                log_fn=_logger(context),
            )
            self.report({'INFO'}, f"Extracted {len(names)} names; reordered {n} meshes")
        else:
            self.report(
                {'INFO'},
                f"Extracted {len(names)} BS names — saved to "
                f"{out_json.name}. Load a model and run Reorder.",
            )
        return {'FINISHED'}

    def invoke(self, context, event):
        context.window_manager.fileselect_add(self)
        return {'RUNNING_MODAL'}


class MMDWILDS_OT_LoadBSDump(bpy.types.Operator):
    bl_idname = "mmdwilds.load_bs_dump"
    bl_label = "Load Player_Face BS Dump"
    bl_description = (
        "Load a BlendShape dump JSON (from .mesh extract, BStemplefix log, "
        "or hand-written) and reorder shape keys against it."
    )

    filepath: StringProperty(subtype='FILE_PATH')
    filter_glob: StringProperty(default="*.txt;*.log;*.json", options={'HIDDEN'})

    def execute(self, context):
        _push_undo("Load BS Dump")
        state = get_state(context)

        # Try JSON first; fall back to raw log parsing.
        try:
            if self.filepath.lower().endswith(".json"):
                order = reorder_ops.load_dump_json(self.filepath)
            else:
                from ..tools.parse_bs_log import parse_file
                dump = parse_file(self.filepath)
                entries = dump.get("player_face") or dump.get("body_armor") or []
                if not entries:
                    self.report({'ERROR'}, "No BlendShape entries in log")
                    return {'CANCELLED'}
                order = [e["name"] for e in entries]
        except Exception as e:
            self.report({'ERROR'}, f"Parse failed: {e}")
            log(context, f"[Reorder] parse failed: {e}", "ERROR")
            return {'CANCELLED'}

        log(context, f"[Reorder] loaded {len(order)} BS names from dump")
        mesh_list = _meshes_for(state)
        if not mesh_list:
            self.report({'WARNING'}, f"Dump loaded ({len(order)} entries) — "
                        "no meshes to reorder yet")
            return {'FINISHED'}
        n = reorder_ops.reorder_to_wilds_index(
            mesh_list, target_order=order, create_missing=True,
            log_fn=_logger(context),
        )
        self.report({'INFO'}, f"Reordered {n} meshes against dump")
        return {'FINISHED'}

    def invoke(self, context, event):
        context.window_manager.fileselect_add(self)
        return {'RUNNING_MODAL'}


class MMDWILDS_OT_SetMorph(bpy.types.Operator):
    bl_idname = "mmdwilds.set_morph"
    bl_label = "Set Morph"

    mesh_name: StringProperty()
    key_name: StringProperty()
    value: FloatProperty(default=1.0, min=0.0, max=1.0)

    def execute(self, context):
        obj = bpy.data.objects.get(self.mesh_name)
        if not obj or not obj.data.shape_keys:
            return {'CANCELLED'}
        kb = obj.data.shape_keys.key_blocks.get(self.key_name)
        if kb:
            kb.value = self.value
        return {'FINISHED'}


# ============================================================
# Registration
# ============================================================

_classes = (
    MMDWILDS_OT_ImportMMD,
    MMDWILDS_OT_ImportVRC,
    MMDWILDS_OT_ImportHunter,
    MMDWILDS_OT_ImportFbxSkel,
    MMDWILDS_OT_FixModel,
    MMDWILDS_OT_RenameBones,
    MMDWILDS_OT_SnapToHunter,
    MMDWILDS_OT_AutoScale,
    MMDWILDS_OT_AdjustPose,
    MMDWILDS_OT_MapMorphs,
    MMDWILDS_OT_CleanMorphs,
    MMDWILDS_OT_ResetMorphs,
    MMDWILDS_OT_ReorderToWilds,
    MMDWILDS_OT_ExtractMeshBS,
    MMDWILDS_OT_LoadBSDump,
    MMDWILDS_OT_SetMorph,
    MMDWILDS_OT_CleanWeights,
    MMDWILDS_OT_NameMeshes,
    MMDWILDS_OT_DetectPhysics,
    MMDWILDS_OT_CreateAuxBones,
    MMDWILDS_OT_CreatePhysics,
    MMDWILDS_OT_GenerateMDF,
    MMDWILDS_OT_SaveConfig,
    MMDWILDS_OT_LoadConfig,
    MMDWILDS_OT_FullConvert,
)


def register():
    for c in _classes:
        bpy.utils.register_class(c)


def unregister():
    for c in reversed(_classes):
        bpy.utils.unregister_class(c)
