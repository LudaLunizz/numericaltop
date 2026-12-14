"""Cone filters over the element density field."""

from __future__ import annotations

import numpy as np
import scipy.sparse as sp


def build_filter(
    nelx: int, nely: int, rmin: float
) -> tuple[sp.csr_matrix, np.ndarray]:
    """Cone weight matrix H and its row sums Hs.

    H[i, j] = max(0, rmin - |c_i - c_j|) between element centres, element id =
    ey*nelx + ex. ``Hs`` equals ``H @ ones``; a filtered field is ``H @ f / Hs``.
    """
    rows: list[int] = []
    cols: list[int] = []
    vals: list[float] = []
    reach = int(np.ceil(rmin)) - 1
    for ey in range(nely):
        for ex in range(nelx):
            i = ey * nelx + ex
            for jy in range(max(0, ey - reach), min(nely, ey + reach + 1)):
                for jx in range(max(0, ex - reach), min(nelx, ex + reach + 1)):
                    dist = float(np.hypot(ex - jx, ey - jy))
                    if dist <= rmin:
                        rows.append(i)
                        cols.append(jy * nelx + jx)
                        vals.append(rmin - dist)
    h = sp.coo_matrix((vals, (rows, cols)), shape=(nelx * nely, nelx * nely)).tocsr()
    hs = np.asarray(h.sum(axis=1)).ravel()
    return h, hs
