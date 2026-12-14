"""Optimality-criteria update for the volume-constrained SIMP subproblem."""

from __future__ import annotations

import numpy as np


def oc_update(
    x: np.ndarray,
    dc: np.ndarray,
    dv: np.ndarray,
    volfrac: float,
    move: float = 0.2,
    tol: float = 1e-3,
    max_bisect: int = 200,
) -> np.ndarray:
    """One OC step.

    Bisects the Lagrange multiplier ``lmid`` so that the move-limited update

        x_new = max(0, max(x - move, min(1, min(x + move, x * sqrt(-dc / (dv * lmid))))))

    satisfies the linearised volume constraint ``sum(dv * x_new) = volfrac * n``.
    With the density filter ``dv`` is the derivative of the physical volume, so
    this is the constraint on the filtered field, as in the 88-line code.
    """
    target = volfrac * x.size
    l1, l2 = 1e-9, 1e9
    xnew = x.copy()
    for _ in range(max_bisect):
        lmid = 0.5 * (l1 + l2)
        ratio = np.sqrt(np.maximum(-dc / (dv * lmid), 0.0))
        candidate = np.minimum(1.0, np.minimum(x + move, x * ratio))
        xnew = np.maximum(x - move, np.maximum(0.0, candidate))
        if float(dv @ xnew) > target:
            l1 = lmid
        else:
            l2 = lmid
        if (l2 - l1) / (l1 + l2) < tol:
            break
    return xnew
