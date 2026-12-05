import gc
import statistics
import time
from collections.abc import Callable
from functools import wraps
from typing import overload

from loguru import logger as log


def format_ns(ns: float) -> str:
    if ns >= 1e9:
        return f"{ns / 1e9:.3f} s"
    if ns >= 1e6:
        return f"{ns / 1e6:.3f} ms"
    if ns >= 1e3:
        return f"{ns / 1e3:.3f} µs"
    return f"{ns:.0f} ns"


@overload
def benchmark[**P, R](func: Callable[P, R], /) -> Callable[P, R]: ...


@overload
def benchmark[**P, R](
    func: None = None, /, *, warmup: int = 3, runs: int = 20
) -> Callable[[Callable[P, R]], Callable[P, R]]: ...


def benchmark[**P, R](
    func: Callable[P, R] | None = None,
    /,
    *,
    warmup: int = 3,
    runs: int = 20,
) -> Callable[P, R] | Callable[[Callable[P, R]], Callable[P, R]]:
    def decorator(fn: Callable[P, R]) -> Callable[P, R]:
        label = "Parsing" if fn.__name__ == "parse" else "Solving"

        @wraps(fn)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            start = time.perf_counter_ns()
            result = fn(*args, **kwargs)
            first = time.perf_counter_ns() - start

            if runs < 2:
                log.debug(f"{label} | {format_ns(first)}")
                return result

            for _ in range(warmup):
                fn(*args, **kwargs)

            gc.collect()
            gc_was_enabled = gc.isenabled()
            gc.disable()
            samples: list[int] = []
            try:
                for _ in range(runs):
                    start = time.perf_counter_ns()
                    fn(*args, **kwargs)
                    samples.append(time.perf_counter_ns() - start)
            finally:
                if gc_was_enabled:
                    gc.enable()

            mean = statistics.fmean(samples)
            stdev = statistics.stdev(samples)
            sem = stdev / runs**0.5

            log.debug(
                f"{label} | mean: {format_ns(mean)} ± {format_ns(sem)} | σ: {format_ns(stdev)}"
            )
            return result

        return wrapper

    if func is not None:
        return decorator(func)
    return decorator


def answer[**P, R](expected: R) -> Callable[[Callable[P, R]], Callable[P, R]]:
    def decorator(func: Callable[P, R]) -> Callable[P, R]:
        checked = False

        @wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            nonlocal checked
            result = func(*args, **kwargs)
            if not checked:
                checked = True
                if result != expected:
                    log.error(f"got {result!r}, expected {expected!r}")
            return result

        return wrapper

    return decorator
