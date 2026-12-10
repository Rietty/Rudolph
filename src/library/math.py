from math import comb, isqrt


def ceil_div(a: int, b: int) -> int:
    """Ceiling division."""
    return -(-a // b)


def is_square(n: int) -> bool:
    """Whether n is a perfect square."""
    return n >= 0 and isqrt(n) ** 2 == n


def square_root(n: int) -> int:
    """Floor square root."""
    return isqrt(n)


def digits(n: int) -> int:
    """Number of decimal digits."""
    return len(str(abs(n)))


def reverse_digits(n: int) -> int:
    """Reverse decimal digits."""
    return int(str(n)[::-1])


def digit_sum(n: int) -> int:
    """Sum of decimal digits."""
    return sum(map(int, str(abs(n))))


def gcd(a: int, b: int) -> int:
    """Greatest common divisor."""
    while b:
        a, b = b, a % b
    return abs(a)


def lcm(a: int, b: int) -> int:
    """Least common multiple."""
    return abs(a * b) // gcd(a, b) if a and b else 0


def is_prime(n: int) -> bool:
    """Whether n is prime."""
    if n < 2:
        return False
    return all(n % d for d in range(2, isqrt(n) + 1))


def prime_factors(n: int) -> list[int]:
    """Prime factors, including duplicates."""
    factors = []
    for p in range(2, isqrt(n) + 1):
        while n % p == 0:
            factors.append(p)
            n //= p
    if n > 1:
        factors.append(n)
    return factors


def divisors(n: int) -> list[int]:
    """All positive divisors."""
    small = [d for d in range(1, isqrt(n) + 1) if n % d == 0]
    return small + [n // d for d in reversed(small) if d * d != n]


def divisor_count(n: int) -> int:
    """Number of positive divisors."""
    return len(divisors(n))


def proper_divisor_sum(n: int) -> int:
    """Sum of positive divisors excluding n."""
    return sum(divisors(n)) - n


def totient(n: int) -> int:
    """Euler's totient function."""
    result = n
    for p in set(prime_factors(n)):
        result -= result // p
    return result


def triangular(n: int) -> int:
    """1 + 2 + ... + n."""
    return comb(n + 1, 2)


def triangular_root(k: int) -> int:
    """Largest n where triangular(n) <= k."""
    return (isqrt(8 * k + 1) - 1) // 2


def factorial(n: int) -> int:
    """n!."""
    result = 1
    for i in range(2, n + 1):
        result *= i
    return result


def fibonacci(n: int) -> int:
    """Nth Fibonacci number (F(0) = 0)."""
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def catalan(n: int) -> int:
    """Nth Catalan number."""
    return comb(2 * n, n) // (n + 1)


def pentagonal(n: int) -> int:
    """Nth pentagonal number."""
    return n * (3 * n - 1) // 2


def hexagonal(n: int) -> int:
    """Nth hexagonal number."""
    return n * (2 * n - 1)


def is_triangular(k: int) -> bool:
    return k >= 0 and is_square(8 * k + 1)


def is_pentagonal(k: int) -> bool:
    return k >= 0 and is_square(24 * k + 1) and (isqrt(24 * k + 1) + 1) % 6 == 0


def is_hexagonal(k: int) -> bool:
    return k >= 0 and is_square(8 * k + 1) and (isqrt(8 * k + 1) + 1) % 4 == 0


def mod_inverse(a: int, m: int) -> int:
    """Modular multiplicative inverse."""
    return pow(a, -1, m)


def mod_power(a: int, b: int, m: int) -> int:
    """Modular exponentiation."""
    return pow(a, b, m)


def chinese_remainder(a: int, m: int, b: int, n: int) -> int:
    """Solve x = a (mod m), x = b (mod n), for coprime m and n."""
    return (a + m * ((b - a) * pow(m, -1, n) % n)) % (m * n)


def collatz(n: int) -> int:
    """Next Collatz number."""
    return n // 2 if n % 2 == 0 else 3 * n + 1


def digital_root(n: int) -> int:
    """Repeated digit sum until one digit remains."""
    return 0 if n == 0 else 1 + (n - 1) % 9


def hamming_distance(a: int, b: int) -> int:
    """Number of differing bits."""
    return (a ^ b).bit_count()


def popcount(n: int) -> int:
    """Number of set bits."""
    return n.bit_count()


def integer_log(n: int, base: int) -> int:
    """Floor logarithm, without floating point."""
    result = 0
    while n >= base:
        n //= base
        result += 1
    return result


def is_palindrome(n: int) -> bool:
    """Whether decimal representation is palindromic."""
    s = str(n)
    return s == s[::-1]
