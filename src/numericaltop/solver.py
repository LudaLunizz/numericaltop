"""SIMP driver: densities per element, filtering, OC update, sparse FE solve."""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import scipy.sparse.linalg as spla

from .elements import assemble_stiffness, element_dofs, element_stiffness
from .filters import build_filter
from .optimizer import oc_update

FILTER_TYPES = ("sensitivity", "density", "none")


@dataclass
class SIMPResult:
    """Outcome of :func:`solve_simp`."""

    density: np.ndarray  # shape (nely, nelx), row 0 is the bottom row
    compliance: float
    compliance_history: list[float] = field(default_factory=list)
    volume_history: list[float] = field(default_factory=list)
    iterations: int = 0
    converged: bool = False


def solve_simp(
    nelx: int,
    nely: int,
    fixed_dofs: np.ndarray,
    load: dict[int, float],
    *,
    volfrac: float = 0.5,
    penal: float = 3.0,
    rmin: float = 1.5,
    filter_type: str = "sensitivity",
    nu: float = 0.3,
    young: float = 1.0,
    young_min: float = 1e-9,
    move: float = 0.2,
    tol: float = 1e-2,
    maxiter: int = 200,
    verbose: bool = True,
) -> SIMPResult:
    """Minimise compliance of a Q4 plane-stress mesh under a volume constraint.

    ``fixed_dofs`` are constrained dofs and ``load`` maps dof -> value. The
    element stiffness is ``young_min + xphys**penal * (young - young_min)``.
    """
    if filter_type not in FILTER_TYPES:
        raise ValueError(f"filter_type must be one of {FILTER_TYPES}, got {filter_type!r}")
    ndof = 2 * (nelx + 1) * (nely + 1)
    nele = nelx * nely
    f = np.zeros(ndof)
    for dof, value in load.items():
        f[dof] += value
    fixed = np.asarray(sorted(fixed_dofs), dtype=int)
    free = np.setdiff1d(np.arange(ndof), fixed)

    ke = element_stiffness(nu)
    edofs = element_dofs(nelx, nely)
    if filter_type == "none":
        h = hs = None
    else:
        h, hs = build_filter(nelx, nely, rmin)

    x = np.full(nele, volfrac)
    result = SIMPResult(density=x.reshape(nely, nelx).copy(), compliance=float("nan"))
    compliance = float("nan")
    for iteration in range(1, maxiter + 1):
        xphys = h @ x / hs if filter_type == "density" else x
        stiffness = young_min + xphys**penal * (young - young_min)
        k = assemble_stiffness(edofs, stiffness, ke, ndof)
        u = np.zeros(ndof)
        u[free] = spla.spsolve(k[free][:, free], f[free])
        ue = u[edofs]
        strain_energy = np.einsum("ei,ij,ej->e", ue, ke, ue)
        compliance = float(np.sum(stiffness * strain_energy))

        dc = -penal * xphys ** (penal - 1) * (young - young_min) * strain_energy
        if filter_type == "density":
            dc = h.T @ dc / hs
            dv = h.T @ np.ones(nele) / hs
        elif filter_type == "sensitivity":
            dc = h @ (x * dc) / hs / np.maximum(1e-3, x)
            dv = np.ones(nele)
        else:
            dv = np.ones(nele)

        xnew = oc_update(x, dc, dv, volfrac, move=move)
        change = float(np.max(np.abs(xnew - x)))

        result.compliance_history.append(compliance)
        result.volume_history.append(float(xphys.mean()))
        if verbose:
            print(
                f"it {iteration:4d}  compliance {compliance:10.4f}  "
                f"volume {xphys.mean():.4f}  change {change:.4f}"
            )

        if change < tol:
            result.iterations = iteration
            result.converged = True
            result.density = xphys.reshape(nely, nelx).copy()
            result.compliance = compliance
            return result

        x = xnew

    xphys = h @ x / hs if filter_type == "density" else x
    result.iterations = maxiter
    result.density = xphys.reshape(nely, nelx).copy()
    result.compliance = compliance
    return result
