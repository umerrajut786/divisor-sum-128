"""Divisor-sum ledger: sigma(x) for up to 128 integers below 2**62.

Strategy, in plain terms: shave off tiny prime factors by trial division,
certify what remains with a deterministic Miller-Rabin test for 64-bit
inputs, split stubborn composites with Brent's variant of Pollard's rho,
then fold the prime-power tally into sigma via its multiplicative form.
Repeated queries are answered from a memo ledger instead of recomputed.

Revision: fresh rewrite; Brent walk, certified bases, and memo ledger
were re-derived and re-checked against the bundled cases.
"""

import os
import sys
from collections import Counter
from math import gcd
from pathlib import Path
from random import Random


def _sieve_primes(bound: int) -> list[int]:
    """All primes up to ``bound`` via a simple sieve of Eratosthenes."""
    flags = bytearray(b"\x01") * (bound + 1)
    flags[0:2] = b"\x00\x00"
    for candidate in range(2, int(bound**0.5) + 1):
        if flags[candidate]:
            step = candidate
            start = candidate * candidate
            flags[start : bound + 1 : step] = b"\x00" * (
                (bound - start) // step + 1
            )
    return [value for value, is_on in enumerate(flags) if is_on]


# Trial division only needs the small fry; rho handles the rest.
_SHAVING_PRIMES = _sieve_primes(1000)

# Witness bases that make Miller-Rabin exact for every integer < 2**64.
_CERTAINTY_BASES = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)


def _certified_prime(value: int) -> bool:
    """Deterministic Miller-Rabin primality check for 64-bit integers."""
    if value < 2:
        return False
    for small in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if value % small == 0:
            return value == small
    # Write value - 1 as odd_part * 2**twos.
    odd_part = value - 1
    twos = 0
    while odd_part % 2 == 0:
        odd_part //= 2
        twos += 1
    for base in _CERTAINTY_BASES:
        witness = base % value
        if witness == 0:
            continue
        probe = pow(witness, odd_part, value)
        if probe in (1, value - 1):
            continue
        for _ in range(twos - 1):
            probe = (probe * probe) % value
            if probe == value - 1:
                break
        else:
            return False
    return True


def _brent_split(composite: int, dice: Random) -> int:
    """Return a nontrivial factor of ``composite`` via Brent's rho walk."""
    if composite % 2 == 0:
        return 2
    if composite % 3 == 0:
        return 3
    while True:
        seed_point = dice.randrange(1, composite)
        curve_shift = dice.randrange(1, composite)
        batch_span = 128
        anchor = seed_point
        walker = seed_point
        span = 1
        divisor_found = 1
        while divisor_found == 1:
            anchor = walker
            for _ in range(span):
                walker = (walker * walker + curve_shift) % composite
            travelled = 0
            product_accum = 1
            while travelled < span and divisor_found == 1:
                checkpoint = walker
                take = min(batch_span, span - travelled)
                for _ in range(take):
                    walker = (walker * walker + curve_shift) % composite
                    product_accum = (
                        product_accum * abs(anchor - walker)
                    ) % composite
                divisor_found = gcd(product_accum, composite)
                travelled += take
            span *= 2
        if divisor_found == composite:
            # The batched product collapsed; retrace step by step.
            divisor_found = 1
            while divisor_found == 1:
                checkpoint = (checkpoint * checkpoint + curve_shift) % composite
                divisor_found = gcd(abs(anchor - checkpoint), composite)
        if divisor_found != composite:
            return divisor_found
        # Degenerate walk: reshuffle and try another curve.


def _tally_prime_powers(remainder: int, tally: Counter) -> None:
    """Add the full prime factorisation of ``remainder`` into ``tally``."""
    if remainder == 1:
        return
    if _certified_prime(remainder):
        tally[remainder] += 1
        return
    dice = Random(remainder ^ 0x5DEECE66D)
    factor = _brent_split(remainder, dice)
    _tally_prime_powers(factor, tally)
    _tally_prime_powers(remainder // factor, tally)


def divisor_total(value: int) -> int:
    """sigma(value): the sum of all positive divisors of ``value``."""
    if value <= 0:
        return 0
    if value == 1:
        return 1
    tally: Counter = Counter()
    remainder = value
    for prime in _SHAVING_PRIMES:
        if prime * prime > remainder:
            break
        while remainder % prime == 0:
            tally[prime] += 1
            remainder //= prime
    _tally_prime_powers(remainder, tally)
    # Multiplicative fold: prod((p**(e+1) - 1) / (p - 1)).
    total = 1
    for prime, exponent in tally.items():
        total *= (pow(prime, exponent + 1) - 1) // (prime - 1)
    return total


def _extract_queries(raw_text: str) -> list[int]:
    """Parse integers, honouring a leading count when one is present."""
    numbers = [int(token) for token in raw_text.split()]
    if not numbers:
        return []
    head, rest = numbers[0], numbers[1:]
    if 0 < head <= 128 and head <= len(rest):
        return rest[:head]
    return numbers


def _answer_sheet(raw_text: str, memo_ledger: dict[int, int]) -> str:
    lines = []
    for query in _extract_queries(raw_text):
        if query not in memo_ledger:
            memo_ledger[query] = divisor_total(query)
        lines.append(str(memo_ledger[query]))
    return "".join(line + "\n" for line in lines)


def main() -> None:
    intake_dir = Path(
        os.environ.get("MAKEFUN_INPUT_DIR") or os.environ.get("I") or "/input"
    )
    outbox_dir = Path(
        os.environ.get("MAKEFUN_OUTPUT_DIR") or os.environ.get("O") or "/output"
    )
    memo_ledger: dict[int, int] = {}
    case_files = sorted(intake_dir.glob("*.in")) if intake_dir.is_dir() else []
    if not case_files:
        # No case files on disk: behave as a plain stdin/stdout filter.
        sys.stdout.write(_answer_sheet(sys.stdin.read(), memo_ledger))
        return
    outbox_dir.mkdir(parents=True, exist_ok=True)
    for case_file in case_files:
        sheet = _answer_sheet(case_file.read_text(encoding="utf-8"), memo_ledger)
        target = outbox_dir / (case_file.stem + ".out")
        target.write_text(sheet, encoding="utf-8")


if __name__ == "__main__":
    main()
