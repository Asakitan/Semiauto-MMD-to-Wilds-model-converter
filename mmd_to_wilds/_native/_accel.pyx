# cython: boundscheck=False, wraparound=False, cdivision=True, language_level=3
"""Native (Cython) acceleration for mmd_to_wilds heavy loops.

Two hot paths are accelerated here:

1. ``max_shape_key_delta_sq(basis, kb, threshold)``
   Compute the maximum squared per-vertex displacement between two
   ``(n_verts, 3)`` float32 arrays. Used by ops.morphs.remove_empty_shape_keys
   to decide whether a shape key is effectively a no-op.
   Replaces a ~5M-iteration Python loop on a 100k-vertex face.

2. ``convolve2d_3x3(padded, kernel)``
   Tight 3x3 convolution over a float32 image (used for Sobel normal-map
   generation). Replaces the ~16M-iteration nested loop in
   texture_processor._convolve2d_simple on a 4k texture.

Both functions are nogil-friendly and unrolled where convenient.
Pure-Python fallbacks live in `_native/__init__.py`.
"""
import numpy as np
cimport numpy as cnp
cimport cython

cnp.import_array()


@cython.boundscheck(False)
@cython.wraparound(False)
def max_shape_key_delta_sq(cnp.ndarray[cnp.float32_t, ndim=2] basis,
                            cnp.ndarray[cnp.float32_t, ndim=2] kb,
                            float threshold=0.0):
    """Return max squared per-vertex displacement |kb - basis|^2.

    Both arrays MUST be shape (n_verts, 3), contiguous, float32.
    If ``threshold > 0`` the loop early-exits the moment a vertex exceeds
    threshold (returning that vertex's squared delta) — perfect for the
    `is_empty` check, which only needs to know if ANY delta is non-trivial.
    """
    cdef Py_ssize_t n = basis.shape[0]
    cdef Py_ssize_t i
    cdef float dx, dy, dz, d
    cdef float maxd = 0.0

    for i in range(n):
        dx = kb[i, 0] - basis[i, 0]
        dy = kb[i, 1] - basis[i, 1]
        dz = kb[i, 2] - basis[i, 2]
        d = dx * dx + dy * dy + dz * dz
        if threshold > 0.0 and d > threshold:
            return d
        if d > maxd:
            maxd = d
    return maxd


@cython.boundscheck(False)
@cython.wraparound(False)
def convolve2d_3x3(cnp.ndarray[cnp.float32_t, ndim=2] padded,
                    cnp.ndarray[cnp.float32_t, ndim=2] kernel):
    """3x3 convolution: padded is (h+2, w+2), kernel is (3, 3), returns (h, w).

    Caller is expected to pre-pad with edge-replicate; this keeps the
    inner loop tight and branchless.
    """
    cdef Py_ssize_t h = padded.shape[0] - 2
    cdef Py_ssize_t w = padded.shape[1] - 2
    cdef cnp.ndarray[cnp.float32_t, ndim=2] out = np.zeros((h, w), dtype=np.float32)
    cdef Py_ssize_t i, j

    cdef float k00 = kernel[0, 0]
    cdef float k01 = kernel[0, 1]
    cdef float k02 = kernel[0, 2]
    cdef float k10 = kernel[1, 0]
    cdef float k11 = kernel[1, 1]
    cdef float k12 = kernel[1, 2]
    cdef float k20 = kernel[2, 0]
    cdef float k21 = kernel[2, 1]
    cdef float k22 = kernel[2, 2]

    for i in range(h):
        for j in range(w):
            out[i, j] = (
                padded[i,     j] * k00 + padded[i,     j + 1] * k01 + padded[i,     j + 2] * k02
              + padded[i + 1, j] * k10 + padded[i + 1, j + 1] * k11 + padded[i + 1, j + 2] * k12
              + padded[i + 2, j] * k20 + padded[i + 2, j + 1] * k21 + padded[i + 2, j + 2] * k22
            )

    return out


@cython.boundscheck(False)
@cython.wraparound(False)
def normal_map_from_height(cnp.ndarray[cnp.float32_t, ndim=2] height,
                            float strength=1.0,
                            bint invert_y=False):
    """Generate a normalised (n_x, n_y, n_z) RGB normal map from a height map.

    Combines Sobel-X, Sobel-Y, normalize, and the 0..1 -> 0..255 conversion
    in a single pass — avoids three intermediate copies that
    texture_processor.generate_normal_map would otherwise allocate.

    Returns uint8 array (h, w, 3).
    """
    cdef Py_ssize_t h = height.shape[0]
    cdef Py_ssize_t w = height.shape[1]
    cdef cnp.ndarray[cnp.uint8_t, ndim=3] out = np.zeros((h, w, 3), dtype=np.uint8)
    cdef cnp.ndarray[cnp.float32_t, ndim=2] padded = np.pad(
        height, 1, mode='edge'
    ).astype(np.float32, copy=False)
    cdef Py_ssize_t i, j
    cdef float dx, dy, dz, inv_len
    cdef float h00, h01, h02, h10, h12, h20, h21, h22
    cdef float ysign = -1.0 if invert_y else 1.0

    for i in range(h):
        for j in range(w):
            h00 = padded[i,     j]
            h01 = padded[i,     j + 1]
            h02 = padded[i,     j + 2]
            h10 = padded[i + 1, j]
            # h11 (center) not used by Sobel
            h12 = padded[i + 1, j + 2]
            h20 = padded[i + 2, j]
            h21 = padded[i + 2, j + 1]
            h22 = padded[i + 2, j + 2]

            # Sobel X: [-1 0 1; -2 0 2; -1 0 1]
            dx = (h02 - h00) + 2.0 * (h12 - h10) + (h22 - h20)
            # Sobel Y: [-1 -2 -1; 0 0 0; 1 2 1]
            dy = (h20 - h00) + 2.0 * (h21 - h01) + (h22 - h02)
            dx *= strength
            dy *= strength * ysign
            dz = 1.0

            inv_len = 1.0 / ((dx * dx + dy * dy + dz * dz) ** 0.5)
            dx *= inv_len
            dy *= inv_len
            dz *= inv_len

            # (0..1) -> (0..255), centered at 128
            out[i, j, 0] = <unsigned char>((dx + 1.0) * 127.5)
            out[i, j, 1] = <unsigned char>((dy + 1.0) * 127.5)
            out[i, j, 2] = <unsigned char>((dz + 1.0) * 127.5)

    return out
