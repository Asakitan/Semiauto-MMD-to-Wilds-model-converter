# -*- coding: utf-8 -*-
"""MMD to Monster Hunter Wilds — Blender add-on (modular v2.1)."""

bl_info = {
    "name": "MMD to Monster Hunter Wilds Converter",
    "author": "Chain",
    "version": (2, 1, 0),
    "blender": (4, 3, 0),
    "location": "View3D > Sidebar > MMD2Wilds",
    "description": "MMD -> MH Wilds: bones, morphs (PMX BlendShape), physics, MDF draft, hunter snap.",
    "category": "Import-Export",
}

from . import state, logger
from . import ui


def register():
    state.register()
    logger.register()
    ui.register()
    print("[MMD2Wilds] registered")


def unregister():
    ui.unregister()
    logger.unregister()
    state.unregister()
    print("[MMD2Wilds] unregistered")


if __name__ == "__main__":
    register()
