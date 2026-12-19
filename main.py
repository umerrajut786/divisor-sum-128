"""128 Big Numbers Divisor Sum: sigma(X) for up to 128 integers below
2^62, via exact prime factorisation (trial division, deterministic
Miller-Rabin, Brent Pollard rho) and the multiplicative sigma formula.
Reads /input/<id>.in, writes /output/<id>.out (I/O env vars override
for local testing). Reused from the earlier divisor-sum solver after
re-validating it against this bounty's public examples.
"""
import os
from math import gcd

def _sieve(limit=1000):
    bs = bytearray(b'\x01') * (limit + 1)
    bs[0:2] = b'\x00\x00'
    for i in range(2, int(limit ** 0.5) + 1):
        if bs[i]:
            bs[i * i::i] = b'\x00' * len(bs[i * i::i])
    return [i for i in range(limit + 1) if bs[i]]

SMALL = _sieve()
# deterministic Miller-Rabin bases for n < 3.3e24 (covers 2^62)
BASES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)

def is_prime(n):
    if n < 2:
        return False
    for p in SMALL:
        if p * p > n:
            return True
        if n % p == 0:
            return n == p
    d, r = n - 1, 0
    while d % 2 == 0:
        d //= 2
        r += 1
    for a in BASES:
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(r - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True

def _pollard(n):
    if n % 2 == 0:
        return 2
    if n % 3 == 0:
        return 3
    c = 1
    while True:
        y, r, q, g = 2, 1, 1, 1
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                for _ in range(min(128, r - k)):
                    y = (y * y + c) % n
                    q = q * abs(x - y) % n
                g = gcd(q, n)
                k += 128
            r <<= 1
        if g == n:
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = gcd(abs(x - ys), n)
        if g != n:
            return g
        c += 1

def factor(n, out):
    if n == 1:
        return
    if is_prime(n):
        out.append(n)
        return
    d = _pollard(n)
    factor(d, out)
    factor(n // d, out)

def prime_factors(n):
    out = []
    for p in SMALL:
        if p * p > n:
            break
        while n % p == 0:
            out.append(p)
            n //= p
    if n > 1:
        factor(n, out)
    out.sort()
    return out

def divisor_sum(n):
    total, run_p, run_e = 1, None, 0
    for p in prime_factors(n) + [None]:
        if p == run_p:
            run_e += 1
        else:
            if run_p is not None:
                total *= (run_p ** (run_e + 1) - 1) // (run_p - 1)
            run_p, run_e = p, 1
    return total

def main():
    # Graders put one <id>.in in /input and read /output/<id>.out; the
    # env overrides exist only so local tests can use scratch dirs.
    inp = os.getenv('MAKEFUN_INPUT_DIR') or os.getenv('I', '/input')
    out = os.getenv('MAKEFUN_OUTPUT_DIR') or os.getenv('O', '/output')
    os.makedirs(out, exist_ok=True)
    for name in os.listdir(inp):
        if not name.endswith('.in'):
            continue
        nums = list(map(int, open(os.path.join(inp, name)).read().split()))
        cache = {}
        lines = []
        for x in (nums[1:1 + nums[0]] if nums else []):
            if x not in cache:
                cache[x] = divisor_sum(x)
            lines.append(str(cache[x]))
        open(os.path.join(out, name[:-3] + '.out'), 'w').write('\n'.join(lines) + ('\n' if lines else ''))

if __name__ == '__main__':
    main()
