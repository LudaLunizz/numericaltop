"""Checks for numericaltop. Run: python -m pytest  (or python test_numericaltop.py)."""
import numpy as np

from numericaltop import quad_stiffness, solve


def test_element_stiffness():
    k = quad_stiffness(0.3)
    assert np.allclose(k, k.T)
    assert np.allclose(k.sum(axis=1), 0)  # a rigid shift stores no energy
    assert np.isclose(k[0, 0], (3 - 0.3) / (6 * (1 - 0.3**2)))  # closed form for the unit square


def test_mbb_60x20_matches_published_result():
    # 88-line code (Andreassen et al. 2011), density filter, 200 iterations: compliance 218.587
    it, c, rho, _ = solve(60, 20, 0.5, 3.0, 1.5, 200)
    assert it == 200
    assert abs(c / 218.587 - 1) < 5e-4, c
    assert abs(rho.mean() - 0.5) < 1e-3
    assert rho.min() >= 0 and rho.max() <= 1


if __name__ == "__main__":
    test_element_stiffness()
    test_mbb_60x20_matches_published_result()
    print("ok")
