# -*- coding: utf-8 -*-
"""Legacy single-file entry point.

The implementation now lives in the `mmd_to_wilds/` package. This shim keeps
the old workflow working — open this file in Blender's text editor and click
Run — by adding the parent directory to sys.path and delegating to the
package's register().

To install as a proper add-on, zip the `mmd_to_wilds/` directory and use
  Edit -> Preferences -> Add-ons -> Install...
"""
import os
import sys

_here = os.path.dirname(os.path.abspath(__file__))
if _here not in sys.path:
    sys.path.insert(0, _here)

from mmd_to_wilds import bl_info, register, unregister  # noqa: E402,F401


if __name__ == "__main__":
    register()
