# numericaltop

Clean-room Python reference implementation of SIMP (Solid Isotropic Material
with Penalisation) topology optimisation for plane-stress continua, with the
classic MBB half-beam benchmark. MIT licensed: free for anyone to use, also
commercially.

<img src="docs/demo.gif" width="860" alt="numericaltop solving the MBB beam: the density field forming over the SIMP iterations">

The solver minimises compliance subject to a volume fraction constraint using:

- bilinear plane-stress Q4 elements, element stiffness by 2x2 Gauss quadrature
  of `B^T D B det(J)` (exact for rectangles),
- sparse assembly and a sparse direct solve (`scipy.sparse.linalg.spsolve`),
- SIMP interpolation `E(x) = Emin + x^p (E0 - Emin)`,
- cone density filter or the classic sensitivity filter,
- an optimality-criteria update with move limits and a bisection on the
  Lagrange multiplier so the volume constraint is met.

## Install

```bash
python3 -m venv .venv
.venv/bin/pip install -e .
```

or simply `pip install .` (numpy and scipy are the only dependencies).

## Usage

Command line (solves the MBB beam and prints an ASCII density field):

```bash
numericaltop --nelx 60 --nely 20 --volfrac 0.5 --rmin 1.5 --filter sensitivity
```

As a library:

```python
from numericaltop import ascii_art, run_mbb_beam

result = run_mbb_beam(60, 20, volfrac=0.5, penal=3.0, rmin=1.5,
                      filter_type="sensitivity", verbose=False)
print(result.compliance, result.iterations, result.converged)
print(result.density)  # shape (nely, nelx), row 0 is the bottom row
```

Useful options of `solve_simp` / the CLI: `--filter sensitivity|density|none`,
`--move` (OC move limit, default 0.2), `--tol` (stop when the largest design
change is below this), `--maxiter`, `--save field.csv`.

## MBB beam setup

Half model of the beam: `ux = 0` along the left symmetry edge, `uy = 0` at the
bottom-right corner, a unit downward load at the top-left corner. Unit element
size, unit thickness, `E0 = 1`, `Emin = 1e-9`, `nu = 0.3`.

## Results

MBB beam, 60 x 20 elements, volfrac 0.5, penal 3, `E0 = 1`, `Emin = 1e-9`,
`nu = 0.3`, OC move limit 0.2, stop when the largest design change is <= 0.01:

| filter      | rmin | compliance | iterations |
|-------------|------|-----------:|-----------:|
| sensitivity | 2.4  |   216.8137 |        106 |
| density     | 2.4  |   235.2132 |        106 |
| sensitivity | 1.5  |   203.1925 |         94 |
| density     | 1.5  |   219.1494 |        163 |

The `rmin = 2.4` case is the setting of Figure 3 in the 88-line paper
(`rmin = 0.04` times the design-domain width). The paper prints figures and
timing tables rather than compliance values, so the reference used here is a
published third-party replay of the unmodified 88-line code
([stabileo.com](https://stabileo.com/en/research/optimization/andreassen-2011/)):
**compliance 216.8137 after 106 iterations** for sensitivity filtering. This
solver reproduces those numbers (see
`tests/test_core.py::MBBBeamTest::test_published_benchmark`).

The finite-element part is checked independently against a cantilever
(200 x 20 unit elements, tip point load): tip deflection 4020.1 versus the
Timoshenko estimate `PL^3/(3EI) + PL/(kGA)` = 4031.2 (-0.27 %).

## Tests

```bash
pip install -e . pytest
python -m pytest -q
```

## Clean-room history: why the code was replaced in 0.2.0

**numericaltop 0.1.0 (13 Dec 2026) was withdrawn after less than 24 hours and
all of its code was replaced.** The reason:

- 0.1.0 was written by an AI coding assistant that had, earlier in its working
  session, seen the published 88-line MATLAB code. Even though the aim was our
  own Python implementation, code written by someone (or something) that has
  read the original cannot honestly be called clean-room.
- It was never the intention to copy, steal or misuse anyone's code. When we
  noticed, we stopped using it. The 0.1.0 code was only in use for under 24
  hours.
- 0.2.0 is a full rewrite, done in a separate sandbox that was set up for
  exactly this kind of work: a fresh agent with no access to the 0.1.0 code or
  to the 88-line program, working only from the published method descriptions
  and the finite-element mathematics. Every source file was written before any
  web lookup; the web was then used only to find published result numbers to
  check against (one fix to the density-filter volume constraint followed from
  the method as described in the 88-line paper).
- The result matches the published reference numbers (table above), so 0.2.0
  is a drop-in replacement in what it computes. Its Python interface is new
  (see the CHANGELOG).

Remarks:

- Algorithms and mathematical methods as such are not protected by copyright;
  a particular program's text is. A clean-room rewrite keeps the two apart.
- Credit for the method goes to the papers below. numericaltop contains no
  code from their published programs.
- General information, not legal advice: for a publication or a commercial
  product, have your own situation reviewed.

## Background and credit

- M. P. Bendsøe, O. Sigmund, *Topology Optimization: Theory, Methods and Applications*, Springer, 2003.
- O. Sigmund, "A 99 line topology optimization code written in Matlab", *Struct. Multidisc. Optim.* 21,
  120–127 (2001).
- E. Andreassen, A. Clausen, M. Schevenels, B. S. Lazarov, O. Sigmund, "Efficient topology optimization
  in MATLAB using 88 lines of code", *Struct. Multidisc. Optim.* 43, 1–16 (2011),
  doi [10.1007/s00158-010-0594-7](https://doi.org/10.1007/s00158-010-0594-7).

## Licence

Copyright © 2026 LudaLunizz.

MIT, see [LICENSE](LICENSE). Anyone may use, change and redistribute it, also
commercially.

Contact: hello@ludalunizz.com.
