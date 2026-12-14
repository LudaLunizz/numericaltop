"""Command line entry point: solve the MBB beam and print the density field."""

from __future__ import annotations

import argparse

import numpy as np

from .mbb import run_mbb_beam
from .render import ascii_art
from .solver import FILTER_TYPES


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="numericaltop",
        description="SIMP topology optimisation of the MBB beam (clean-room reference solver).",
    )
    parser.add_argument("--nelx", type=int, default=60, help="elements along x (default 60)")
    parser.add_argument("--nely", type=int, default=20, help="elements along y (default 20)")
    parser.add_argument("--volfrac", type=float, default=0.5, help="volume fraction (default 0.5)")
    parser.add_argument("--penal", type=float, default=3.0, help="SIMP penalty (default 3.0)")
    parser.add_argument("--rmin", type=float, default=1.5, help="filter radius (default 1.5)")
    parser.add_argument(
        "--filter", choices=FILTER_TYPES, default="sensitivity", help="filter type"
    )
    parser.add_argument("--move", type=float, default=0.2, help="OC move limit (default 0.2)")
    parser.add_argument("--tol", type=float, default=1e-2, help="design change tolerance")
    parser.add_argument("--maxiter", type=int, default=200, help="maximum iterations")
    parser.add_argument("--save", metavar="CSV", help="write the density field to a CSV file")
    parser.add_argument("--quiet", action="store_true", help="no per-iteration output")
    parser.add_argument("--no-ascii", action="store_true", help="do not print the density field")
    args = parser.parse_args(argv)

    result = run_mbb_beam(
        args.nelx,
        args.nely,
        volfrac=args.volfrac,
        penal=args.penal,
        rmin=args.rmin,
        filter_type=args.filter,
        move=args.move,
        tol=args.tol,
        maxiter=args.maxiter,
        verbose=not args.quiet,
    )
    status = "converged" if result.converged else "stopped at maxiter"
    print(
        f"MBB {args.nelx}x{args.nely}  filter={args.filter}  rmin={args.rmin}  "
        f"volfrac={args.volfrac}  penal={args.penal}"
    )
    print(
        f"final compliance {result.compliance:.4f}  "
        f"volume {result.volume_history[-1]:.4f}  "
        f"iterations {result.iterations} ({status})"
    )
    if not args.no_ascii:
        print(ascii_art(result.density))
    if args.save:
        np.savetxt(args.save, result.density, delimiter=",", fmt="%.6f")
        print(f"density field written to {args.save}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
