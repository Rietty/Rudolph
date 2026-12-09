from math import comb, isqrt


def triangular(n: int) -> int:
    """The nth triangular number, 1 + 2 + ... + n."""
    return comb(n + 1, 2)


def triangular_root(k: int) -> int:
    """The largest n with triangular(n) <= k."""
    return (isqrt(8 * k + 1) - 1) // 2
