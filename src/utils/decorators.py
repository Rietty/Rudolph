import functools
import gc
import statistics
import time
from collections.abc import Callable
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

        @functools.wraps(fn)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            start = time.perf_counter_ns()
            result = fn(*args, **kwargs)

            for _ in range(warmup):
                result = fn(*args, **kwargs)

            gc.collect()
            gc_was_enabled = gc.isenabled()
            gc.disable()
            samples: list[int] = []
            try:
                for _ in range(runs):
                    start = time.perf_counter_ns()
                    result = fn(*args, **kwargs)
                    samples.append(time.perf_counter_ns() - start)
            finally:
                if gc_was_enabled:
                    gc.enable()

            mean = statistics.fmean(samples)
            median = statistics.median(samples)
            stdev = statistics.stdev(samples) if runs > 1 else 0.0
            sem = stdev / runs**0.5

            log.debug(
                f"{label} | min: {format_ns(min(samples))} | "
                f"median: {format_ns(median)} | mean: {format_ns(mean)} ± {format_ns(sem)} | "
                f"σ: {format_ns(stdev)}"
            )
            return result

        return wrapper

    if func is not None:
        return decorator(func)
    return decorator
