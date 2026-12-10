# Number theory and integer helpers for common puzzle maths.
import math
from math import comb, isqrt

# Re-export the standard library versions so callers can keep importing from here.
gcd = math.gcd
lcm = math.lcm
factorial = math.factorial


def ceil_div(a: int, b: int) -> int:
    """Ceiling division, exact for integers of any size.

    Args:
        a (int): Dividend.
        b (int): Divisor, must be non-zero.

    Returns:
        int: The smallest integer greater than or equal to a / b.
    """
    return -(-a // b)


def is_square(n: int) -> bool:
    """Check whether a number is a perfect square.

    Args:
        n (int): Number to test.

    Returns:
        bool: True if n is the square of an integer.
    """
    return n >= 0 and isqrt(n) ** 2 == n


def square_root(n: int) -> int:
    """Floor square root.

    Args:
        n (int): Non-negative number.

    Returns:
        int: The largest integer whose square is at most n.
    """
    return isqrt(n)


def digits(n: int) -> int:
    """Count the decimal digits of a number, ignoring the sign.

    Args:
        n (int): Number to measure.

    Returns:
        int: Number of decimal digits (1 for zero).
    """
    return len(str(abs(n)))


def reverse_digits(n: int) -> int:
    """Reverse the decimal digits of a non-negative number.

    Args:
        n (int): Non-negative number.

    Returns:
        int: The number with its digits reversed, dropping leading zeros.
    """
    return int(str(n)[::-1])


def digit_sum(n: int) -> int:
    """Sum the decimal digits of a number, ignoring the sign.

    Args:
        n (int): Number to sum.

    Returns:
        int: Sum of its digits.
    """
    return sum(map(int, str(abs(n))))


def is_prime(n: int) -> bool:
    """Check whether a number is prime, by trial division over 6k +/- 1.

    Args:
        n (int): Number to test.

    Returns:
        bool: True if n is prime.
    """
    if n < 4:
        return n >= 2
    if n % 2 == 0 or n % 3 == 0:
        return False
    # Every prime above 3 is one away from a multiple of 6.
    return all(n % d and n % (d + 2) for d in range(5, isqrt(n) + 1, 6))


def prime_factors(n: int) -> list[int]:
    """Factorise a number into primes.

    Args:
        n (int): Number to factorise.

    Returns:
        list[int]: Prime factors in ascending order, repeated by multiplicity. Empty for n < 2.
    """
    factors: list[int] = []
    # Strip twos first so the main loop only needs odd candidates.
    while n % 2 == 0 and n > 1:
        factors.append(2)
        n //= 2
    p = 3
    # Stop once p^2 exceeds what is left, since any remainder must then be prime.
    while p * p <= n:
        while n % p == 0:
            factors.append(p)
            n //= p
        p += 2
    if n > 1:
        factors.append(n)
    return factors


def divisors(n: int) -> list[int]:
    """List every positive divisor of a number.

    Args:
        n (int): Positive number.

    Returns:
        list[int]: All divisors in ascending order, including 1 and n.
    """
    small = [d for d in range(1, isqrt(n) + 1) if n % d == 0]
    # Pair each small divisor with its cofactor, skipping the square root twice.
    return small + [n // d for d in reversed(small) if d * d != n]


def divisor_count(n: int) -> int:
    """Count the positive divisors of a number.

    Args:
        n (int): Positive number.

    Returns:
        int: Number of divisors, including 1 and n.
    """
    return len(divisors(n))


def proper_divisor_sum(n: int) -> int:
    """Sum the positive divisors of a number, excluding the number itself.

    Args:
        n (int): Positive number.

    Returns:
        int: Sum of divisors smaller than n.
    """
    return sum(divisors(n)) - n


def totient(n: int) -> int:
    """Euler's totient function.

    Args:
        n (int): Positive number.

    Returns:
        int: How many of 1..n are coprime to n.
    """
    result = n
    for p in set(prime_factors(n)):
        result -= result // p
    return result


def triangular(n: int) -> int:
    """Nth triangular number, 1 + 2 + ... + n.

    Args:
        n (int): Index of the number.

    Returns:
        int: The triangular number.
    """
    return comb(n + 1, 2)


def triangular_root(k: int) -> int:
    """Inverse of triangular, rounded down.

    Args:
        k (int): Non-negative target.

    Returns:
        int: The largest n where triangular(n) <= k.
    """
    return (isqrt(8 * k + 1) - 1) // 2


def fibonacci(n: int) -> int:
    """Nth Fibonacci number, with F(0) = 0 and F(1) = 1.

    Args:
        n (int): Non-negative index.

    Returns:
        int: The Fibonacci number.
    """
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def catalan(n: int) -> int:
    """Nth Catalan number.

    Args:
        n (int): Non-negative index.

    Returns:
        int: The Catalan number.
    """
    return comb(2 * n, n) // (n + 1)


def pentagonal(n: int) -> int:
    """Nth pentagonal number.

    Args:
        n (int): Index of the number.

    Returns:
        int: The pentagonal number.
    """
    return n * (3 * n - 1) // 2


def hexagonal(n: int) -> int:
    """Nth hexagonal number.

    Args:
        n (int): Index of the number.

    Returns:
        int: The hexagonal number.
    """
    return n * (2 * n - 1)


def is_triangular(k: int) -> bool:
    """Check whether a number is triangular.

    Args:
        k (int): Number to test.

    Returns:
        bool: True if k equals triangular(n) for some n >= 0.
    """
    return k >= 0 and is_square(8 * k + 1)


def is_pentagonal(k: int) -> bool:
    """Check whether a number is pentagonal.

    Args:
        k (int): Number to test.

    Returns:
        bool: True if k equals pentagonal(n) for some n >= 0.
    """
    return k >= 0 and is_square(24 * k + 1) and (isqrt(24 * k + 1) + 1) % 6 == 0


def is_hexagonal(k: int) -> bool:
    """Check whether a number is hexagonal.

    Args:
        k (int): Number to test.

    Returns:
        bool: True if k equals hexagonal(n) for some n >= 0.
    """
    return k >= 0 and is_square(8 * k + 1) and (isqrt(8 * k + 1) + 1) % 4 == 0


def mod_inverse(a: int, m: int) -> int:
    """Modular multiplicative inverse.

    Args:
        a (int): Number to invert.
        m (int): Modulus.

    Returns:
        int: x such that a * x = 1 (mod m).

    Raises:
        ValueError: If a and m are not coprime.
    """
    return pow(a, -1, m)


def mod_power(a: int, b: int, m: int) -> int:
    """Modular exponentiation.

    Args:
        a (int): Base.
        b (int): Exponent, negative values use the modular inverse.
        m (int): Modulus.

    Returns:
        int: a^b mod m.
    """
    return pow(a, b, m)


def chinese_remainder(a: int, m: int, b: int, n: int) -> int:
    """Solve a pair of congruences with coprime moduli.

    Args:
        a (int): Remainder for the first congruence.
        m (int): Modulus of the first congruence.
        b (int): Remainder for the second congruence.
        n (int): Modulus of the second congruence, coprime to m.

    Returns:
        int: The unique x in [0, m * n) with x = a (mod m) and x = b (mod n).
    """
    return (a + m * ((b - a) * pow(m, -1, n) % n)) % (m * n)


def collatz(n: int) -> int:
    """Next term of the Collatz sequence.

    Args:
        n (int): Current term.

    Returns:
        int: n / 2 if n is even, otherwise 3n + 1.
    """
    return n // 2 if n % 2 == 0 else 3 * n + 1


def digital_root(n: int) -> int:
    """Repeated digit sum until one digit remains.

    Args:
        n (int): Non-negative number.

    Returns:
        int: A single digit from 0 to 9.
    """
    return 0 if n == 0 else 1 + (n - 1) % 9


def hamming_distance(a: int, b: int) -> int:
    """Count the bits that differ between two numbers.

    Args:
        a (int): First number.
        b (int): Second number.

    Returns:
        int: Number of differing bits.
    """
    return (a ^ b).bit_count()


def popcount(n: int) -> int:
    """Count the set bits of a number.

    Args:
        n (int): Number to count.

    Returns:
        int: Number of 1 bits in the absolute value of n.
    """
    return n.bit_count()


def integer_log(n: int, base: int) -> int:
    """Floor logarithm, without floating point.

    Args:
        n (int): Positive number.
        base (int): Base of the logarithm, at least 2.

    Returns:
        int: The largest k where base^k <= n.
    """
    result = 0
    while n >= base:
        n //= base
        result += 1
    return result


def is_palindrome(n: int) -> bool:
    """Check whether a number reads the same backwards in decimal.

    Args:
        n (int): Number to test.

    Returns:
        bool: True if its decimal representation is a palindrome.
    """
    s = str(n)
    return s == s[::-1]
