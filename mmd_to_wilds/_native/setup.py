# -*- coding: utf-8 -*-
"""Build the Cython acceleration extension in-place.

Usage:
    cd mmd_to_wilds/_native
    python setup.py build_ext --inplace

The resulting .pyd / .so file should be committed to the repo so users
don't need a C compiler. One binary per (CPython version, OS, arch);
the loader in __init__.py picks the right one automatically.

Requirements (host machine):
    - C compiler matching the target Python's ABI
      (Windows: MSVC matching CPython build, e.g. VS Build Tools 2022)
    - Cython >= 0.29
    - numpy
"""
from setuptools import setup
from Cython.Build import cythonize
import numpy as np


setup(
    name="mmd_to_wilds_accel",
    ext_modules=cythonize(
        "_accel.pyx",
        language_level=3,
        compiler_directives={
            "boundscheck": False,
            "wraparound": False,
            "cdivision": True,
        },
    ),
    include_dirs=[np.get_include()],
)
