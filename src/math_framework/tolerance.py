import math

DEFAULT_ABS_TOL = 1e-9
DEFAULT_REL_TOL = 1e-9


def is_close(
    a: float,
    b: float,
    *,
    rel_tol: float = DEFAULT_REL_TOL,
    abs_tol: float = DEFAULT_ABS_TOL,
) -> bool:
    """Return True if two finite numbers agree within relative or absolute tolerance."""
    return math.isclose(a, b, rel_tol=rel_tol, abs_tol=abs_tol)


def is_zero(value: float, *, abs_tol: float = DEFAULT_ABS_TOL) -> bool:
    """Return True if a value is effectively zero."""
    return math.isclose(value, 0.0, abs_tol=abs_tol)


def is_less_or_equal(
    a: float,
    b: float,
    *,
    rel_tol: float = DEFAULT_REL_TOL,
    abs_tol: float = DEFAULT_ABS_TOL,
) -> bool:
    """Return True if a <= b allowing for floating-point rounding."""
    return a < b or is_close(a, b, rel_tol=rel_tol, abs_tol=abs_tol)
