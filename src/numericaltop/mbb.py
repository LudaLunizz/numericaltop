"""Classic MBB half-beam benchmark.

x = 0 is the symmetry edge (ux = 0), the load hangs from the top-left corner
and a roller supports the bottom-right corner, as in the half model of a beam
supported at both bottom corners and loaded at the middle of the top edge.
"""

from __future__ import annotations

import numpy as np

from .solver import SIMPResult, solve_simp


def mbb_setup(nelx: int, nely: int) -> tuple[np.ndarray, dict[int, float]]:
    """Constrained dofs and load entries for the half MBB beam."""
    fixed = [2 * (iy * (nelx + 1)) for iy in range(nely + 1)]  # symmetry: ux = 0 at x = 0
    fixed.append(2 * nelx + 1)  # roller: uy = 0 at the bottom-right corner
    load = {2 * (nely * (nelx + 1)) + 1: -1.0}  # downward unit load at the top-left corner
    return np.array(sorted(fixed), dtype=int), load


def run_mbb_beam(nelx: int = 60, nely: int = 20, **kwargs) -> SIMPResult:
    """Solve the MBB beam benchmark; extra keyword arguments go to solve_simp."""
    fixed, load = mbb_setup(nelx, nely)
    return solve_simp(nelx, nely, fixed, load, **kwargs)
