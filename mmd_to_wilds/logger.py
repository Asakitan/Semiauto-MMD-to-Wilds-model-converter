# -*- coding: utf-8 -*-
"""Conversion log routed to a Scene CollectionProperty so the UI can show it."""
import bpy
from bpy.props import StringProperty, CollectionProperty, IntProperty


_LOG_LIMIT = 500


class MMDWildsLogEntry(bpy.types.PropertyGroup):
    level: StringProperty(default="INFO")
    text: StringProperty()


def log(context, text: str, level: str = "INFO") -> None:
    print(f"[MMD2Wilds][{level}] {text}")
    scene = getattr(context, "scene", None) if context else None
    if scene is None:
        return
    logs = getattr(scene, "mmd_wilds_logs", None)
    if logs is None:
        return
    entry = logs.add()
    entry.level = level
    entry.text = text
    while len(logs) > _LOG_LIMIT:
        logs.remove(0)


def clear_logs(context) -> None:
    scene = getattr(context, "scene", None) if context else None
    if scene is None:
        return
    logs = getattr(scene, "mmd_wilds_logs", None)
    if logs is not None:
        logs.clear()


def register():
    bpy.utils.register_class(MMDWildsLogEntry)
    bpy.types.Scene.mmd_wilds_logs = CollectionProperty(type=MMDWildsLogEntry)
    bpy.types.Scene.mmd_wilds_log_index = IntProperty(default=0)


def unregister():
    if hasattr(bpy.types.Scene, "mmd_wilds_log_index"):
        del bpy.types.Scene.mmd_wilds_log_index
    if hasattr(bpy.types.Scene, "mmd_wilds_logs"):
        del bpy.types.Scene.mmd_wilds_logs
    bpy.utils.unregister_class(MMDWildsLogEntry)
