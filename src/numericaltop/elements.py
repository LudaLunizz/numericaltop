"""Plane-stress Q4 elements: local stiffness, connectivity and sparse assembly."""

from __future__ import annotations

import numpy as np
import scipy.sparse as sp

# Unit square reference element, nodes in counter-clockwise order.
_NODES = np.array([[0.0, 0.0], [1.0, 0.0], [1.0, 1.0], [0.0, 1.0]])
_GAUSS = 1.0 / np.sqrt(3.0)
_POINTS = [
    (-_GAUSS, -_GAUSS),
    (_GAUSS, -_GAUSS),
    (_GAUSS, _GAUSS),
    (-_GAUSS, _GAUSS),
]


def element_stiffness(nu: float = 0.3) -> np.ndarray:
    """8x8 stiffness matrix of a unit-square plane-stress Q4 element with E = 1.

    Computed by 2x2 Gauss quadrature of B^T D B det(J); the quadrature is exact
    for the bilinear element on a rectangle.
    """
    plane_stress = np.array(
        [[1.0, nu, 0.0], [nu, 1.0, 0.0], [0.0, 0.0, 0.5 * (1.0 - nu)]]
    ) / (1.0 - nu * nu)
    ke = np.zeros((8, 8))
    for xi, eta in _POINTS:
        dxi = 0.25 * np.array([-(1.0 - eta), 1.0 - eta, 1.0 + eta, -(1.0 + eta)])
        deta = 0.25 * np.array([-(1.0 - xi), -(1.0 + xi), 1.0 + xi, 1.0 - xi])
        jacobian = np.array([dxi @ _NODES, deta @ _NODES])
        inv_jacobian = np.linalg.inv(jacobian)
        det_jacobian = np.linalg.det(jacobian)
        d_dx = inv_jacobian[0, 0] * dxi + inv_jacobian[0, 1] * deta
        d_dy = inv_jacobian[1, 0] * dxi + inv_jacobian[1, 1] * deta
        b = np.zeros((3, 8))
        b[0, 0::2] = d_dx
        b[1, 1::2] = d_dy
        b[2, 0::2] = d_dy
        b[2, 1::2] = d_dx
        ke += b.T @ plane_stress @ b * det_jacobian
    return ke


def element_dofs(nelx: int, nely: int) -> np.ndarray:
    """(nelx*nely, 8) global dof numbers; element id = ey*nelx + ex, node id = iy*(nelx+1) + ix."""
    ex, ey = np.meshgrid(np.arange(nelx), np.arange(nely), indexing="xy")
    ex = ex.ravel()
    ey = ey.ravel()
    first = ey * (nelx + 1) + ex
    corners = np.stack(
        [first, first + 1, first + 1 + (nelx + 1), first + (nelx + 1)], axis=1
    )
    dofs = np.empty((nelx * nely, 8), dtype=int)
    dofs[:, 0::2] = 2 * corners
    dofs[:, 1::2] = 2 * corners + 1
    return dofs


def assemble_stiffness(
    edofs: np.ndarray, scales: np.ndarray, ke: np.ndarray, ndof: int
) -> sp.csr_matrix:
    """Assemble K = sum_e scales[e] * (element matrix ke scattered at edofs[e])."""
    nele, edim = edofs.shape
    rows = np.repeat(edofs, edim, axis=1).ravel()
    cols = np.tile(edofs, (1, edim)).ravel()
    vals = (scales[:, None] * ke.ravel()[None, :]).ravel()
    return sp.coo_matrix((vals, (rows, cols)), shape=(ndof, ndof)).tocsr()
