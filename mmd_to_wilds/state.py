# -*- coding: utf-8 -*-
"""Per-scene state shared across operators."""
import bpy
from bpy.props import (
    PointerProperty, StringProperty, BoolProperty,
    FloatProperty, IntProperty, EnumProperty,
)


def _armature_poll(self, obj):
    return obj.type == 'ARMATURE'


class MMDWildsState(bpy.types.PropertyGroup):
    mmd_armature: PointerProperty(
        name="MMD Armature", type=bpy.types.Object, poll=_armature_poll
    )
    hunter_armature: PointerProperty(
        name="Hunter Armature", type=bpy.types.Object, poll=_armature_poll
    )

    armor_id: StringProperty(name="Armor ID", default="001")
    output_dir: StringProperty(name="Output Dir", default="", subtype='DIR_PATH')

    auto_scale: BoolProperty(name="Auto Scale", default=True)
    target_height: FloatProperty(
        name="Target Height", default=1.6, min=0.5, max=3.0, unit='LENGTH'
    )

    auto_pose_adjust: BoolProperty(name="Auto T-Pose", default=True)
    auto_physics: BoolProperty(name="Auto Physics", default=True)
    auto_aux_bones: BoolProperty(name="Auto Aux Bones", default=True)
    auto_morph_map: BoolProperty(name="Auto Morph Map", default=True)

    morph_target_style: EnumProperty(
        name="Morph Style",
        items=[
            ('re_engine', "RE Engine", "Capcom RE Engine BlendShape naming (BS_*)"),
            ('arkit', "ARKit", "Apple ARKit 52 blendshape naming"),
            ('vrchat', "VRChat", "VRChat visemes + standard"),
            ('keep_japanese', "Keep Japanese", "Do not rename"),
            ('standard', "Standard EN", "Generic English (Blink, Smile, A, I, U, ...)"),
        ],
        default='re_engine',
    )

    skirt_method: EnumProperty(
        name="Skirt Method",
        items=[
            ('auxiliary_bone', "Auxiliary Bone", ""),
            ('leg_binding', "Leg Binding", ""),
        ],
        default='auxiliary_bone',
    )

    weight_limit_per_vertex: IntProperty(
        name="Weight Limit/Vertex", default=4, min=1, max=8
    )

    detected_hair_bones: StringProperty(default="")
    detected_skirt_bones: StringProperty(default="")

    progress: FloatProperty(default=0.0, min=0.0, max=1.0)
    current_step: StringProperty(default="")


_classes = (MMDWildsState,)


def register():
    for c in _classes:
        bpy.utils.register_class(c)
    bpy.types.Scene.mmd_wilds_state = PointerProperty(type=MMDWildsState)


def unregister():
    if hasattr(bpy.types.Scene, "mmd_wilds_state"):
        del bpy.types.Scene.mmd_wilds_state
    for c in reversed(_classes):
        bpy.utils.unregister_class(c)


def get_state(context) -> MMDWildsState:
    return context.scene.mmd_wilds_state
