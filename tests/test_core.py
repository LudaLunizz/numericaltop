"""Unit and regression tests for the SIMP reference solver."""

import unittest

import numpy as np

from numericaltop import (
    assemble_stiffness,
    build_filter,
    element_dofs,
    element_stiffness,
    mbb_setup,
    oc_update,
    run_mbb_beam,
    solve_simp,
)

NU = 0.3


class ElementStiffnessTest(unittest.TestCase):
    def test_symmetric_with_three_rigid_modes(self):
        ke = element_stiffness(NU)
        np.testing.assert_allclose(ke, ke.T, atol=1e-12)
        eigenvalues = np.linalg.eigvalsh(ke)
        np.testing.assert_allclose(eigenvalues[:3], 0.0, atol=1e-12)
        self.assertTrue(np.all(eigenvalues[3:] > 0.0))

    def test_known_diagonal_entry(self):
        # (1/2 - nu/6) / (1 - nu^2) for the ux-ux entry of the first node
        ke = element_stiffness(NU)
        self.assertAlmostEqual(ke[0, 0], (0.5 - NU / 6) / (1 - NU**2), places=12)


class AssemblyTest(unittest.TestCase):
    def test_rigid_body_modes_are_stress_free(self):
        nelx, nely = 4, 3
        ndof = 2 * (nelx + 1) * (nely + 1)
        k = assemble_stiffness(
            element_dofs(nelx, nely), np.ones(nelx * nely), element_stiffness(NU), ndof
        )
        self.assertAlmostEqual(abs(k - k.T).max(), 0.0, places=12)
        coords = np.array(
            [(iy, ix) for iy in range(nely + 1) for ix in range(nelx + 1)], dtype=float
        )
        x, y = coords[:, 1], coords[:, 0]
        for field in (np.stack([np.ones_like(x), np.zeros_like(y)], 1),
                      np.stack([np.zeros_like(x), np.ones_like(y)], 1),
                      np.stack([-y, x], 1)):
            self.assertLess(np.abs(k @ field.ravel()).max(), 1e-12)


class FilterTest(unittest.TestCase):
    def test_partition_of_unity_and_symmetry(self):
        h, hs = build_filter(7, 5, 1.5)
        self.assertAlmostEqual(abs(h - h.T).max(), 0.0, places=12)
        np.testing.assert_allclose(h @ np.ones(35) / hs, np.ones(35), atol=1e-12)
        self.assertTrue(np.all(hs > 0))


class OptimizationCriteriaTest(unittest.TestCase):
    def test_respects_volume_and_move_limit(self):
        rng = np.random.default_rng(0)
        n, volfrac, move = 500, 0.4, 0.2
        x = rng.uniform(0.05, 0.95, n)
        dc = -rng.uniform(0.1, 2.0, n)
        dv = rng.uniform(0.5, 1.5, n)
        xnew = oc_update(x, dc, dv, volfrac, move=move)
        # finite bisection on the multiplier: the reference code has the same
        # ~2e-4 relative volume error
        self.assertAlmostEqual(float(dv @ xnew), volfrac * n, delta=0.2)
        self.assertTrue(np.all(xnew >= 0.0) and np.all(xnew <= 1.0))
        self.assertLessEqual(np.abs(xnew - x).max(), move + 1e-12)

    def test_unweighted_volume_with_unit_dv(self):
        rng = np.random.default_rng(1)
        n = 200
        x = rng.uniform(0.1, 0.9, n)
        dc = -rng.uniform(0.1, 1.0, n)
        xnew = oc_update(x, dc, np.ones(n), 0.5)
        self.assertAlmostEqual(float(xnew.sum()), 0.5 * n, delta=0.05)


class MBBBeamTest(unittest.TestCase):
    def test_setup(self):
        fixed, load = mbb_setup(2, 1)
        # symmetry: ux on x = 0 (2 nodes: dofs 0 and 6), roller: uy at the
        # bottom-right corner (dof 5); load: downward uy at the top-left (dof 7)
        np.testing.assert_array_equal(fixed, [0, 5, 6])
        self.assertEqual(load, {7: -1.0})

    def test_short_run(self):
        result = run_mbb_beam(20, 8, maxiter=3, verbose=False)
        self.assertTrue(np.all(result.density >= 0.0) and np.all(result.density <= 1.0))
        self.assertEqual(result.density.shape, (8, 20))
        self.assertAlmostEqual(result.volume_history[-1], 0.5, delta=1e-3)
        self.assertTrue(np.isfinite(result.compliance))

    def test_published_benchmark(self):
        # MBB 60x20, volfrac 0.5, penal 3, rmin 2.4, sensitivity filter.
        # Reference: unmodified top88.m (Andreassen et al. 2011) run in GNU
        # Octave, compliance 216.8137 after 106 iterations.
        result = run_mbb_beam(
            60, 20, rmin=2.4, filter_type="sensitivity", verbose=False
        )
        self.assertEqual(result.iterations, 106)
        self.assertAlmostEqual(result.compliance, 216.8136631187199, delta=1e-6)
        self.assertAlmostEqual(result.volume_history[-1], 0.49986834770290595, delta=1e-9)


if __name__ == "__main__":
    unittest.main()
