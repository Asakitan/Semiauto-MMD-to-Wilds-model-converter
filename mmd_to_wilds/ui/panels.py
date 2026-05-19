# -*- coding: utf-8 -*-
"""Sidebar panels: main pipeline, morph preview, log."""
import bpy

from ..ops.morphs import categorize_shape_keys, detect_symmetry
from ..state import get_state
from ..utils import find_meshes_of


CATEGORY = 'MMD2Wilds'


class MMDWILDS_PT_Main(bpy.types.Panel):
    bl_label = "MMD -> Wilds"
    bl_idname = "MMDWILDS_PT_main"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = CATEGORY

    def draw(self, context):
        layout = self.layout
        state = get_state(context)

        # Targets
        box = layout.box()
        box.label(text="Targets", icon='ARMATURE_DATA')
        box.prop(state, "mmd_armature", text="MMD")
        box.prop(state, "hunter_armature", text="Hunter")
        row = box.row(align=True)
        row.prop(state, "armor_id")
        box.prop(state, "output_dir")

        # Progress
        if state.current_step:
            box = layout.box()
            row = box.row()
            row.label(text=f"Step: {state.current_step}")
            row.label(text=f"{int(state.progress * 100)}%")

        # One-click
        row = layout.row()
        row.scale_y = 2.0
        row.operator("mmdwilds.full_convert", text="One-Click Convert", icon='PLAY')

        # Step-by-step
        box = layout.box()
        box.label(text="Pipeline", icon='LINENUMBERS_ON')
        col = box.column(align=True)
        col.operator("mmdwilds.import_mmd", icon='IMPORT')
        col.operator("mmdwilds.import_vrc", icon='IMPORT')
        col.operator("mmdwilds.import_hunter", icon='IMPORT')
        col.operator("mmdwilds.import_fbxskel", icon='ARMATURE_DATA')
        col.separator()
        col.operator("mmdwilds.fix_model", icon='MODIFIER')
        col.operator("mmdwilds.rename_bones", icon='BONE_DATA')
        col.operator("mmdwilds.snap_to_hunter", icon='SNAP_ON')
        col.operator("mmdwilds.auto_scale", icon='FULLSCREEN_ENTER')
        col.operator("mmdwilds.adjust_pose", icon='POSE_HLT')
        col.separator()
        col.operator("mmdwilds.map_morphs", icon='SHAPEKEY_DATA')
        col.operator("mmdwilds.clean_morphs", icon='X')
        col.operator("mmdwilds.reorder_to_wilds", icon='SORTBYEXT')
        col.operator("mmdwilds.extract_mesh_bs", icon='IMPORT')
        col.operator("mmdwilds.load_bs_dump", icon='FILE_TEXT')
        col.operator("mmdwilds.clean_weights", icon='GROUP_VERTEX')
        col.operator("mmdwilds.name_meshes", icon='MESH_DATA')
        col.separator()
        col.operator("mmdwilds.detect_physics", icon='PHYSICS')
        col.operator("mmdwilds.create_aux_bones", icon='BONE_DATA')
        col.operator("mmdwilds.create_physics", icon='FORCE_MAGNETIC')
        col.separator()
        col.operator("mmdwilds.generate_mdf", icon='MATERIAL')


class MMDWILDS_PT_Settings(bpy.types.Panel):
    bl_label = "Settings"
    bl_idname = "MMDWILDS_PT_settings"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = CATEGORY
    bl_options = {'DEFAULT_CLOSED'}

    def draw(self, context):
        layout = self.layout
        state = get_state(context)

        col = layout.column(align=True)
        col.prop(state, "auto_scale")
        col.prop(state, "target_height")
        col.separator()
        col.prop(state, "auto_pose_adjust")
        col.separator()
        col.prop(state, "auto_morph_map")
        col.prop(state, "morph_target_style")
        col.separator()
        col.prop(state, "auto_physics")
        col.prop(state, "auto_aux_bones")
        col.prop(state, "skirt_method")
        col.separator()
        col.prop(state, "weight_limit_per_vertex")
        col.separator()

        row = layout.row(align=True)
        row.operator("mmdwilds.save_config", icon='FILE_TICK')
        row.operator("mmdwilds.load_config", icon='FILE_FOLDER')


class MMDWILDS_PT_Morphs(bpy.types.Panel):
    bl_label = "Morph Preview"
    bl_idname = "MMDWILDS_PT_morphs"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = CATEGORY
    bl_options = {'DEFAULT_CLOSED'}

    def draw(self, context):
        layout = self.layout
        state = get_state(context)

        # Calibration banner — always visible so the user knows whether the
        # Reorder operator is using a real dump or the bundled placeholder.
        from ..data.wilds_blendshapes import is_calibrated, calibration_summary
        calib = calibration_summary()
        box = layout.box()
        if is_calibrated():
            box.label(text=f"BS table: CALIBRATED ({calib['real']} entries)",
                      icon='CHECKMARK')
        else:
            box.label(text="BS table: PLACEHOLDER — extract from .mesh",
                      icon='ERROR')
            box.label(
                text=f"  real:{calib['real']}  inferred:{calib['inferred']}  guess:{calib['guess']}"
            )
            row = box.row(align=True)
            row.operator("mmdwilds.extract_mesh_bs", icon='IMPORT',
                          text="From .mesh")
            row.operator("mmdwilds.load_bs_dump", icon='FILE_TEXT',
                          text="From dump")

        if not state.mmd_armature:
            layout.label(text="(no model loaded)")
            return

        mesh_list = find_meshes_of(state.mmd_armature)
        mesh_list = [m for m in mesh_list if m.type == 'MESH' and m.data.shape_keys]
        if not mesh_list:
            layout.label(text="(no shape keys)")
            return

        cat = categorize_shape_keys(mesh_list)
        sym = detect_symmetry(mesh_list)

        row = layout.row(align=True)
        row.label(text=(
            f"Brow:{len(cat['brow'])}  Eye:{len(cat['eye'])}  "
            f"Mouth:{len(cat['mouth'])}  Other:{len(cat['other'])}"
        ))
        row.operator("mmdwilds.reset_morphs", text="Reset", icon='LOOP_BACK')

        layout.label(text=f"Symmetric pairs: {len(sym) // 2}")

        for cat_name in ("brow", "eye", "mouth", "other"):
            items = cat.get(cat_name) or []
            if not items:
                continue
            box = layout.box()
            box.label(text=cat_name.capitalize(), icon='SHAPEKEY_DATA')
            for mesh_name, key_name in items:
                obj = bpy.data.objects.get(mesh_name)
                if not obj or not obj.data.shape_keys:
                    continue
                kb = obj.data.shape_keys.key_blocks.get(key_name)
                if not kb:
                    continue
                row = box.row(align=True)
                row.prop(kb, "value", text=key_name, slider=True)
                if (mesh_name, key_name) in sym:
                    row.label(text="", icon='MOD_MIRROR')


class MMDWILDS_PT_BSWizard(bpy.types.Panel):
    """Help users locate the .mesh file they need for BS calibration."""
    bl_label = "How to get ch00 Face Mesh"
    bl_idname = "MMDWILDS_PT_bswizard"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = CATEGORY
    bl_options = {'DEFAULT_CLOSED'}
    bl_parent_id = "MMDWILDS_PT_morphs"

    def draw(self, context):
        from ..data.wilds_mesh_paths import (
            WILDS_FACE_MESHES,
            WILDS_MESH_SUFFIXES,
            EXTRACTION_GUIDE,
        )

        layout = self.layout
        layout.label(text="Player_Face BS source files:", icon='ARMATURE_DATA')

        box = layout.box()
        col = box.column(align=True)
        col.scale_y = 0.85
        for relpath, name, _cat in WILDS_FACE_MESHES:
            col.label(text=name)
            col.label(text=f"  {relpath}", icon='FILE_FOLDER')

        layout.label(text=f"Mesh suffixes: {' / '.join(WILDS_MESH_SUFFIXES)}")

        layout.separator()
        layout.label(text="Step-by-step:", icon='LINENUMBERS_ON')
        box = layout.box()
        col = box.column(align=True)
        col.scale_y = 0.85
        for step, detail in EXTRACTION_GUIDE:
            col.label(text=step)
            col.label(text=f"   {detail}")

        layout.separator()
        layout.operator("mmdwilds.extract_mesh_bs",
                         text="Extract Now (file picker)", icon='IMPORT')


class MMDWILDS_PT_Log(bpy.types.Panel):
    bl_label = "Log"
    bl_idname = "MMDWILDS_PT_log"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = CATEGORY
    bl_options = {'DEFAULT_CLOSED'}

    def draw(self, context):
        layout = self.layout
        logs = context.scene.mmd_wilds_logs
        if not logs:
            layout.label(text="(empty)")
            return

        # Last 30 entries, oldest first
        box = layout.box()
        col = box.column(align=True)
        col.scale_y = 0.7
        recent = list(logs)[-30:]
        for entry in recent:
            icon = 'ERROR' if entry.level == 'ERROR' else 'INFO'
            col.label(text=entry.text, icon=icon)


_classes = (
    MMDWILDS_PT_Main,
    MMDWILDS_PT_Settings,
    MMDWILDS_PT_Morphs,
    MMDWILDS_PT_BSWizard,
    MMDWILDS_PT_Log,
)


def register():
    for c in _classes:
        bpy.utils.register_class(c)


def unregister():
    for c in reversed(_classes):
        bpy.utils.unregister_class(c)
