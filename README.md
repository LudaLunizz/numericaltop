# numericaltop

A small, readable topology-optimisation reference solver in Python (NumPy + SciPy), MIT licensed.

It solves the classic **MBB half beam**, the standard benchmark of density-based topology optimisation.
It uses the SIMP method with a density filter and an optimality-criteria update, and lands on the
results published for the well-known 88-line code. Use it to check your own solver against a known
answer, or to read how the method works.

<!-- results table: compliance after the given number of iterations, volume 0.5, penalty 3 -->
| Grid | Filter radius | Iterations | numericaltop compliance | Published 88-line result | Difference |
|---|---|---|---|---|---|
| 60 x 20 | 1.5 | 200 | 218.5865 | 218.587 | < 0.001 % |
| 240 x 80 | 4 | 100 | 209.7226 | 209.7226 | 0 % |

## Run it

```bash
pip install -r requirements.txt
python numericaltop.py 60 20 0.5 3 1.5 200 density.txt
```

Arguments: `NX NY VOLUME PENALTY RMIN ITERATIONS OUT.txt`. `ITERATIONS = 0` runs until no density moves
by more than 0.01. `OUT.txt` gets the filtered density as `NY` rows of `NX` numbers, top row first.
It prints the iteration count, the final compliance, the volume and the last change.

From Python:

```python
from numericaltop import solve
iterations, compliance, density, change = solve(60, 20, 0.5, 3.0, 1.5, 200)
```

## What it does

- **Elements:** square bilinear plane-stress quads, E = 1, ν = 0.3. The element stiffness is computed
  by 2 x 2 Gauss quadrature.
- **Material model:** SIMP, E(x) = Emin + x^p (E0 − Emin) with Emin = 1e-9.
- **Filter:** linear cone density filter of radius `RMIN`, applied as a convolution. The sensitivities
  go back through it by the chain rule.
- **Update:** optimality criteria with move limit 0.2 and a bisection on the volume multiplier.
- **Problem:** the half beam, with the symmetry line on the left edge, a roller at the bottom right
  corner and a unit load down at the top left corner.

The direct sparse solve keeps it simple and exact; it is a reference, not a fast solver.

## Test

```bash
python -m pytest   # or: python test_numericaltop.py
```

## Background and credit

numericaltop is written from the method as described in the literature. It contains no code from these
papers' published programs:

- M. P. Bendsøe, O. Sigmund, *Topology Optimization: Theory, Methods and Applications*, Springer, 2003.
- O. Sigmund, "A 99 line topology optimization code written in Matlab", *Struct. Multidisc. Optim.* 21,
  120–127 (2001).
- E. Andreassen, A. Clausen, M. Schevenels, B. S. Lazarov, O. Sigmund, "Efficient topology optimization
  in MATLAB using 88 lines of code", *Struct. Multidisc. Optim.* 43, 1–16 (2011),
  doi [10.1007/s00158-010-0594-7](https://doi.org/10.1007/s00158-010-0594-7).

## Licence

MIT, see [LICENSE](LICENSE).
