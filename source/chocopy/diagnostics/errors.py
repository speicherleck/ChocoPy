class ChocoPyError(Exception):
    """Base exception for the ChocoPy compiler."""


class IntegerOutOfRangeError(ChocoPyError, ValueError):
    """Raised when an integer literal does not fit the target type."""
