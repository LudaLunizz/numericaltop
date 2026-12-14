"""Text rendering of density fields."""

from __future__ import annotations

import numpy as np

_LEVELS = " .:-=+*#%@"


def ascii_art(density: np.ndarray) -> str:
    """Render a density field as text, top row first."""
    indices = np.clip(np.round(density * (len(_LEVELS) - 1)), 0, len(_LEVELS) - 1)
    return "\n".join("".join(_LEVELS[int(i)] for i in row) for row in indices[::-1])
