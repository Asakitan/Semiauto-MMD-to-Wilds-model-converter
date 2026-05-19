# -*- coding: utf-8 -*-
"""Operators + panels (Blender UI layer)."""
from . import operators, panels


def register():
    operators.register()
    panels.register()


def unregister():
    panels.unregister()
    operators.unregister()
