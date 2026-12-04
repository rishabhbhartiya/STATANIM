"""Helpers for renaming public API without breaking existing code."""

from __future__ import annotations

import functools
import warnings
from typing import Callable

__all__ = ["renamed_kwargs"]


def renamed_kwargs(**old_to_new: str) -> Callable:
    """Decorator: accept deprecated keyword names and forward them to the new ones.

    >>> @renamed_kwargs(lo="x_min", hi="x_max")
    ... def shade(x_min, x_max): ...
    >>> shade(lo=1, hi=2)      # works, emits a DeprecationWarning
    """

    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            for old, new in old_to_new.items():
                if old in kwargs:
                    if new in kwargs:
                        raise TypeError(f"{func.__qualname__}() got both '{old}' (deprecated) and '{new}'")
                    warnings.warn(
                        f"{func.__qualname__}(): keyword '{old}' was renamed to '{new}'; "
                        "the old name will be removed in a future release.",
                        DeprecationWarning, stacklevel=2)
                    kwargs[new] = kwargs.pop(old)
            return func(*args, **kwargs)

        wrapper.__deprecated_kwargs__ = dict(old_to_new)
        return wrapper

    return decorator
