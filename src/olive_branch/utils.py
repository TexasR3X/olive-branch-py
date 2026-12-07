from typing import Callable, ParamSpec, TypeVar
import functools

P = ParamSpec("P")
R = TypeVar("R")

def add_exception_functionality(fn: Callable[P, R]) -> Callable[P, R]:
    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        ex: Exception | None = kwargs.pop("ex", None)

        if (result := fn(*args, **kwargs)) or ex is None:
            return result

        raise ex

    return wrapper
