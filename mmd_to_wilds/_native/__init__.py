# -*- coding: utf-8 -*-
"""Native acceleration wrapper.

Tries to import the compiled Cython extension; on failure falls back to
a numpy-only implementation so the rest of the package keeps working
even on platforms where the .pyd/.so isn't built yet.

Public API:
    HAS_NATIVE                              # bool, True if .pyd loaded
    max_shape_key_delta_sq(basis, kb, threshold)
    convolve2d_3x3(padded, kernel)
    normal_map_from_height(height, strength, invert_y)
"""
from __future__ import annotations

import numpy as np

HAS_NATIVE = False
_accel = None

try:
    from . import _accel as _accel_mod
    _accel = _accel_mod
    HAS_NATIVE = True
except ImportError:
    HAS_NATIVE = False


# =========================================================================
# Public functions — auto-route to native if available, else numpy
# =========================================================================

def max_shape_key_delta_sq(basis: np.ndarray, kb: np.ndarray,
                            threshold: float = 0.0) -> float:
    """Max squared per-vertex displacement |kb - basis|^2.

    basis, kb : float32 ``(n_verts, 3)`` ndarrays.
    threshold : early-exit threshold; pass 0.0 to scan the full array.
    """
    basis = np.ascontiguousarray(basis, dtype=np.float32)
    kb = np.ascontiguousarray(kb, dtype=np.float32)
    if HAS_NATIVE:
        return float(_accel.max_shape_key_delta_sq(basis, kb, float(threshold)))
    # numpy fallback
    delta = kb - basis
    sq = np.einsum('ij,ij->i', delta, delta)
    if threshold > 0.0:
        above = sq[sq > threshold]
        if above.size:
            return float(above[0])
    return float(sq.max()) if sq.size else 0.0


def convolve2d_3x3(padded: np.ndarray, kernel: np.ndarray) -> np.ndarray:
    """3x3 convolution. `padded` is (h+2, w+2), `kernel` is (3, 3).

    Returns (h, w) float32 array.
    """
    padded = np.ascontiguousarray(padded, dtype=np.float32)
    kernel = np.ascontiguousarray(kernel, dtype=np.float32)
    if HAS_NATIVE:
        return _accel.convolve2d_3x3(padded, kernel)
    # numpy fallback via stride trick
    from numpy.lib.stride_tricks import sliding_window_view
    windows = sliding_window_view(padded, (3, 3))
    return np.einsum('ijkl,kl->ij', windows, kernel).astype(np.float32)


def normal_map_from_height(height: np.ndarray, strength: float = 1.0,
                            invert_y: bool = False) -> np.ndarray:
    """Generate a normal map RGB uint8 image from a height (h, w) float32 array."""
    height = np.ascontiguousarray(height, dtype=np.float32)
    if HAS_NATIVE:
        return _accel.normal_map_from_height(height, float(strength), bool(invert_y))

    # numpy fallback
    sobel_x = np.array([[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]], dtype=np.float32)
    sobel_y = np.array([[-1, -2, -1], [0, 0, 0], [1, 2, 1]], dtype=np.float32)
    padded = np.pad(height, 1, mode='edge')
    dx = convolve2d_3x3(padded, sobel_x) * strength
    dy = convolve2d_3x3(padded, sobel_y) * (-strength if invert_y else strength)
    dz = np.ones_like(dx)
    inv_len = 1.0 / np.sqrt(dx * dx + dy * dy + dz * dz)
    dx *= inv_len
    dy *= inv_len
    dz *= inv_len
    r = ((dx + 1.0) * 127.5).clip(0, 255).astype(np.uint8)
    g = ((dy + 1.0) * 127.5).clip(0, 255).astype(np.uint8)
    b = ((dz + 1.0) * 127.5).clip(0, 255).astype(np.uint8)
    return np.stack([r, g, b], axis=-1)
