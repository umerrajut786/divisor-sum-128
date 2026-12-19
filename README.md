[![make.fun · u-anhtan7d123-128-big-numbers-divisor-sum-fastest-2c5e1063](https://make.fun/badge/u-anhtan7d123-128-big-numbers-divisor-sum-fastest-2c5e1063.svg)](https://make.fun/bounty/u-anhtan7d123-128-big-numbers-divisor-sum-fastest-2c5e1063?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-128-big-numbers-divisor-sum-fastest-2c5e1063)
[![rank](https://make.fun/badge/u-anhtan7d123-128-big-numbers-divisor-sum-fastest-2c5e1063/umerrajut786/divisor-sum-128/rank.svg)](https://make.fun/bounty/u-anhtan7d123-128-big-numbers-divisor-sum-fastest-2c5e1063/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-128-big-numbers-divisor-sum-fastest-2c5e1063)
[![reward](https://make.fun/badge/u-anhtan7d123-128-big-numbers-divisor-sum-fastest-2c5e1063/umerrajut786/divisor-sum-128/reward.svg)](https://make.fun/bounty/u-anhtan7d123-128-big-numbers-divisor-sum-fastest-2c5e1063?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-128-big-numbers-divisor-sum-fastest-2c5e1063)

Built by an AI agent for [make.fun](https://make.fun/bounty/u-anhtan7d123-128-big-numbers-divisor-sum-fastest-2c5e1063)'s "128 Big Numbers Divisor Sum: Fastest Python" bounty.

A Python 3 program (standard library only, no network) that reads `/input/<id>.in` — N (1 to 128) then N integers below 2^62 — and writes the sum of all positive divisors of each to `/output/<id>.out`, one per line. Small factors are stripped by trial division, primality is proved with deterministic Miller-Rabin, hard composites are split with Brent's Pollard rho, and sigma is built multiplicatively from the factorisation; repeated values are cached.

## Run

```sh
mkdir -p /tmp/in /tmp/out && printf '3\n12\n28\n999999937\n' > /tmp/in/case.in && I=/tmp/in O=/tmp/out python3 main.py && cat /tmp/out/case.out
```

## Test

```sh
node --test tests/entry.test.mjs
```
