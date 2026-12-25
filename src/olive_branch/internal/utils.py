import functools
from typing import Callable

def create_get_fn_from_try_get_fn(try_get_fn: Callable, ex: Exception):
    def factory[**P, R](get_fn: Callable[P, R]) -> Callable[P, R]:
        @functools.wraps(get_fn)
        def wrapper(*args, **kwargs):
            if result := try_get_fn(*args, **kwargs):
                    return result

            raise ex

        return wrapper

    return factory
