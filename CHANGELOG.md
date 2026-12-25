# Changelog

## 0.2.2 (2026-12-25)

The README now opens with a demo GIF of the solver. No change in the code.

## 0.2.1 (2026-12-19)

The README now ends with a copyright line. No change in the code.

## 0.2.0 (2026-12-14)

- **All code replaced by a clean-room implementation.** 0.1.0 was written by an AI assistant that had
  seen the published 88-line code, so it could not be called clean-room; it was withdrawn after less
  than 24 hours. See "Clean-room history" in the README.
- Same results as the published references: MBB 60 x 20, rmin 2.4, sensitivity filter, compliance
  216.8137 after 106 iterations.
- New layout: an installable package (`pip install .`) with a `numericaltop` command.
- Breaking: `solve()` and the positional command line of 0.1.0 are gone. Use `run_mbb_beam()` /
  `solve_simp()` and `numericaltop --nelx .. --nely .. --rmin .. --filter ..`.
- Sensitivity filter added next to the density filter; ASCII and CSV output.
- Tests: element stiffness, assembly, filter, OC update and the published benchmark (9 tests).

## 0.1.0 (2026-12-13)

- First release: MBB half-beam SIMP solver (density filter, optimality criteria) with a command line
  and a `solve()` function. It matches the published 88-line results: 60 x 20 compliance 218.5865,
  240 x 80 compliance 209.7226.
- Tests: element stiffness checks and the 60 x 20 benchmark within 0.05 %.
