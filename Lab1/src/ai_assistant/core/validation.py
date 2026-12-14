"""Shared input validation helpers for interactive CLI prompts."""

import math
from typing import Callable, Optional


def parse_finite_float(raw: str) -> Optional[float]:
    """Parse a string into a finite float, returning None if invalid."""
    try:
        value = float(raw.strip())
    except (ValueError, AttributeError):
        return None
    if not math.isfinite(value):
        return None
    return value


def validate_float_range(
    min_val: float,
    max_val: Optional[float] = None,
    *,
    inclusive_min: bool = True,
    inclusive_max: bool = True,
) -> Callable[[str], bool]:
    """Return a validator checking that input is a finite float within bounds."""

    def _validate(raw: str) -> bool:
        val = parse_finite_float(raw)
        if val is None:
            return False
        if inclusive_min and val < min_val:
            return False
        if not inclusive_min and val <= min_val:
            return False
        if max_val is not None:
            if inclusive_max and val > max_val:
                return False
            if not inclusive_max and val >= max_val:
                return False
        return True

    return _validate


def validate_int_range(min_val: int, max_val: Optional[int] = None) -> Callable[[str], bool]:
    """Return a validator checking that input is an integer within [min_val, max_val]."""

    def _validate(raw: str) -> bool:
        try:
            val = int(raw.strip())
        except (ValueError, AttributeError):
            return False
        if val < min_val:
            return False
        if max_val is not None and val > max_val:
            return False
        return True

    return _validate


def validate_non_empty(raw: str) -> bool:
    """Return True if the stripped input string is non-empty."""
    return bool(raw and raw.strip())
