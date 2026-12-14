"""Clean-room Python reference implementation of SIMP topology optimisation."""

from .elements import assemble_stiffness, element_dofs, element_stiffness
from .filters import build_filter
from .mbb import mbb_setup, run_mbb_beam
from .optimizer import oc_update
from .render import ascii_art
from .solver import SIMPResult, solve_simp

__all__ = [
    "SIMPResult",
    "ascii_art",
    "assemble_stiffness",
    "build_filter",
    "element_dofs",
    "element_stiffness",
    "mbb_setup",
    "oc_update",
    "run_mbb_beam",
    "solve_simp",
]

__version__ = "0.2.0"
