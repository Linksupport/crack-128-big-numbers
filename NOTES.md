# Crack 128 Big Numbers — Notes

## Algorithm design (initial)
- Lean startup: only `sys`, `os`, and `math.gcd/isqrt`; no test hooks in `main.py`.
- Read the single `/input/*.in` as bytes, split, parse N and the N integers with `int`.
- Sieve small primes up to 1000 once (168 primes). For each X, trial-divide sequentially;
  break early when `p*p > remaining` and append the remaining prime. This clears primes,
  prime powers, smooth numbers, and small-factor products cheaply.
- Any residual `>1` goes to a stack-based splitter (`split`):
  - deterministic Miller-Rabin for 64-bit with bases
    `2, 325, 9375, 28178, 450775, 9780504, 1795265022` (proven deterministic for <2^64,
    covering 2^62); base handled mod n;
  - exact perfect-power checks first for squares (`isqrt`), cubes, and fifth powers
    (leftover factors are >1000, so prime exponents are at most 6: 2,3,5 suffice; 4/6
    reduce to squares/cubes);
  - otherwise Brent-Pollard rho with batched modular products (`m=128`), restarting with a
    new polynomial constant if a factor recovery lands on `n` or fails.
- Sort all factors and join as decimal strings. Cache the formatted output string per X so
  duplicate inputs cost one dict lookup.
- Write `/output/<same-id>.out` as N newline-terminated lines.

## Verification plan
`verify.py` will discover example input/reference pairs at runtime (never read by hand),
run a temp-copied `main.py` with `/input` and `/output` rewritten to temp dirs, and
byte-compare outputs. It will also batch at least 2000 generated cases (small numbers vs
trial division, semiprimes with factors up to 2^31, prime powers, primes near 2^62,
Carmichael numbers), checking factor products, sorted order, and primality with an
independent 12-base Miller-Rabin. It will time p1-practice and p2-full as best wall time
of 5 subprocess runs including startup.

## Practice timings
Baseline (initial `main.py`), verify.py best-of-5 wall incl. startup:
- p1-practice: 0.1364s (runs: 0.1779, 0.1477, 0.1734, 0.1364, 0.1809)
- p2-full: 0.1173s (runs: 0.1603, 0.1248, 0.1220, 0.1547, 0.1173)
- ex1-brief: 0.0430s, ex2-edges: 0.0849s
All 4 examples byte-matched; 2090 random cases cross-checked OK.

Pass 1 (primorial gcd pre-check + lean primality with no per-call small-prime trial loop):
- p1-practice: 0.1042s (runs: 0.1042, 0.1091, 0.1182, 0.1052, 0.1060)
- p2-full: 0.0806s (runs: 0.0853, 0.0819, 0.0806, 0.0811, 0.1118)
- ex1-brief: 0.0418s, ex2-edges: 0.0559s
All 4 examples byte-matched; 2090 random cases cross-checked OK.

Pass 2 (memoized primality, square/cube/fifth checks before rho, list(map(...)) parsing):
- p1-practice: 0.1050s (runs: 0.1050, 0.1081, 0.1066, 0.1151, 0.1104)
- p2-full: 0.0831s (runs: 0.0908, 0.0841, 0.0831, 0.0856, 0.1233)
- ex1-brief: 0.0417s, ex2-edges: 0.0567s
All 4 examples byte-matched; 2090 random cases cross-checked OK.

Pass 3 (sieve B=3000, factorization memo on residual, restores small-rem fast path):
- p1-practice: 0.1059s (runs: 0.1059, 0.1067, 0.1069, 0.1102, 0.1094)
- p2-full: 0.0824s (runs: 0.0941, 0.0860, 0.0824, 0.0829, 0.0851)
- ex1-brief: 0.0432s, ex2-edges: 0.0572s
All 4 examples byte-matched; 2090 random cases cross-checked OK.

Pass 4 (B=1000 lean sieve/primorial, primality checked before perfect-power split):
- p1-practice: 0.1066s (runs: 0.1066, 0.1078, 0.1163, 0.1092, 0.1075)
- p2-full: 0.0815s (runs: 0.0963, 0.0919, 0.0815, 0.0830, 0.0831)
- ex1-brief: 0.0413s, ex2-edges: 0.0559s
All 4 examples byte-matched; 2090 random cases cross-checked OK.
Notes: profiling showed ~25 ms Python startup and ~19 ms per hard 31-bit-factor
semiprime in Brent rho; SQUFOF measured slower (~48 ms), rho micro-variants were
within noise, and batching gcd via products was slower than per-step mod batching.

## Final verification
- All 4 example inputs byte-matched: ex1-brief 0.0435s, ex2-edges 0.0563s,
  p1-practice 0.1072s, p2-full 0.0806s (single run).
- 2090 randomized cases cross-checked OK.
- Best-of-5 wall incl. startup: p1-practice 0.1052s, p2-full 0.0813s;
  ex1-brief 0.0420s, ex2-edges 0.0549s.
- `verify.py` printed `ALL VERIFICATION PASSED`.
