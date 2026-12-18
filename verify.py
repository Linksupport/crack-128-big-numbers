import os, sys, random, shutil, subprocess, tempfile, time
from math import isqrt, gcd

HERE = os.path.dirname(os.path.abspath(__file__))
MAIN = os.path.join(HERE, 'main.py')
EX = os.path.join(HERE, 'examples')
TMP = tempfile.mkdtemp(prefix='crack128_')
IN = os.path.join(TMP, 'in')
OUT = os.path.join(TMP, 'out')
os.makedirs(IN, exist_ok=True)
os.makedirs(OUT, exist_ok=True)

src = open(MAIN).read().replace('/input', IN).replace('/output', OUT)
RUN = os.path.join(TMP, 'main_run.py')
open(RUN, 'w').write(src)

def run_case(inp):
    for d in (IN, OUT):
        for f in os.listdir(d):
            os.remove(os.path.join(d, f))
    open(os.path.join(IN, 'case.in'), 'w').write(inp)
    t = time.perf_counter()
    r = subprocess.run([sys.executable, RUN], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    dt = time.perf_counter() - t
    if r.returncode:
        raise RuntimeError(r.stderr.decode())
    return open(os.path.join(OUT, 'case.out'), 'rb').read(), dt

# ---- independent primality (deterministic for <2^64) ----
BASES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
def is_prime(n):
    if n < 2: return False
    for p in (2,3,5,7,11,13,17,19,23,29,31,37):
        if n % p == 0: return n == p
    d = n - 1; s = 0
    while d % 2 == 0: d //= 2; s += 1
    for a in BASES:
        x = pow(a, d, n)
        if x in (1, n - 1): continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1: break
        else: return False
    return True

def factor_trial(n):
    out = []
    p = 2
    while p*p <= n:
        while n % p == 0:
            out.append(p); n //= p
        p += 1 if p == 2 else 2
    if n > 1: out.append(n)
    return out

def rnd_prime(rng, lo, hi):
    while True:
        x = rng.randrange(lo, hi) | 1
        if is_prime(x): return x

def gen_cases(rng):
    cases = []  # (x, expected_or_None, tag)
    # small vs trial division
    for _ in range(600):
        x = rng.randint(2, 10**6)
        cases.append((x, factor_trial(x), 'small'))
    # semiprimes factors up to 2^31
    for _ in range(500):
        p = rnd_prime(rng, 1 << 20, 1 << 31)
        q = rnd_prime(rng, 1 << 20, 1 << 31)
        if p * q >= (1 << 62): q = rnd_prime(rng, 1 << 20, (1 << 62) // p)
        cases.append((p*q, None, 'semiprime'))
    # prime powers
    for _ in range(300):
        p = rnd_prime(rng, 3, 1 << (rng.choice([8, 12, 16, 20])))
        k = rng.choice([2, 3, 4, 5, 6, 7])
        x = p ** k
        if x < (1 << 62): cases.append((x, None, 'power'))
    # primes near 2^62
    for _ in range(300):
        cases.append((rnd_prime(rng, (1 << 61), (1 << 62) - 1), None, 'bigprime'))
    # Carmichael numbers: Chernick form (6k+1)(12k+1)(18k+1), plus fixed known ones
    carm = [561, 1105, 1729, 2465, 2821, 6601, 8911, 41041, 62745, 63973,
            75361, 101101, 126217, 172081, 188461, 278545, 340561, 449065,
            552721, 656601, 658801, 670033, 748657, 825265, 838201, 852841,
            997633, 1024651, 1033669, 1050985, 1082809, 1152271, 1193221,
            1461241, 1569457, 1615681, 1773289, 1857241, 1909001, 2100901]
    cases += [(c, None, 'carmichael') for c in carm]
    for _ in range(200):
        k = rng.randrange(1, 5000)
        a, b, c = 6*k+1, 12*k+1, 18*k+1
        if is_prime(a) and is_prime(b) and is_prime(c) and a*b*c < (1 << 62):
            cases.append((a*b*c, None, 'carmichael'))
    # small factor * big prime and smooth
    for _ in range(250):
        p = rnd_prime(rng, 3, 100000)
        q = rnd_prime(rng, 1 << 30, (1 << 62) // p - 1)
        cases.append((p*q, None, 'smallbig'))
    for _ in range(200):
        x = 1
        for _ in range(rng.randint(3, 12)):
            p = rnd_prime(rng, 2, 5000)
            if x * p >= (1 << 62): break
            x *= p
        cases.append((x, None, 'smooth'))
    return cases

def check_factors(x, outs):
    prod = 1
    for f in outs:
        if f < 2 or not is_prime(f):
            raise AssertionError(f'non-prime factor {f} of {x}')
        prod *= f
    if prod != x:
        raise AssertionError(f'product mismatch for {x}: {outs}')
    if outs != sorted(outs):
        raise AssertionError(f'unsorted factors for {x}: {outs}')

# ---- 1. examples ----
example_pairs = []
if os.path.isdir(EX):
    allfiles = []
    for root, _, files in os.walk(EX):
        for fn in files:
            allfiles.append(os.path.join(root, fn))
    print('example tree:', [os.path.relpath(fp, HERE) for fp in sorted(allfiles)])
    by_stem = {}
    for fp in allfiles:
        if fp.endswith('.in'):
            continue
        stem = os.path.splitext(os.path.basename(fp))[0]
        by_stem.setdefault(stem, fp)
        # also match path-like pairs e.g. input/foo.in vs output/foo.out
    for ip in sorted(f for f in allfiles if f.endswith('.in')):
        stem = os.path.basename(ip)[:-3]
        ref = by_stem.get(stem)
        example_pairs.append((ip, ref))
print('examples found:', [(os.path.relpath(a, HERE), os.path.relpath(b, HERE) if b else None) for a, b in example_pairs])

example_times = {}
for ip, ref in example_pairs:
    inp = open(ip, 'r').read()
    out, dt = run_case(inp)
    if ref:
        exp = open(ref, 'rb').read()
        if out != exp:
            # tolerate trailing newline difference? require byte compare per brief
            raise AssertionError(f'example mismatch {ip}: got {out[:200]!r} expected {exp[:200]!r}')
    example_times[os.path.basename(ip)] = dt
    print(f'OK example {os.path.basename(ip)} {dt:.4f}s')

# ---- 2. random cross-check >= 2000 ----
rng = random.Random(128128)
cases = gen_cases(rng)
print('generated cases:', len(cases), 'tags:', {t: sum(1 for c in cases if c[2] == t) for t in sorted({c[2] for c in cases})})
assert len(cases) >= 2000
# batch in groups of 128
for start in range(0, len(cases), 128):
    batch = cases[start:start+128]
    inp = str(len(batch)) + '\n' + '\n'.join(str(x) for x, _, _ in batch) + '\n'
    out, _ = run_case(inp)
    lines = out.decode().splitlines()
    if len(lines) != len(batch):
        raise AssertionError(f'line count {len(lines)} != {len(batch)}')
    for (x, exp, tag), line in zip(batch, lines):
        fs = [int(v) for v in line.split()]
        if exp is not None:
            if fs != exp:
                raise AssertionError(f'{tag} x={x}: got {fs} expected {exp}')
        check_factors(x, fs)
print('random cross-check OK:', len(cases), 'cases')

# ---- 3. timing best of 5 ----
def best5(ip):
    inp = open(ip).read()
    ts = []
    for _ in range(5):
        _, dt = run_case(inp)
        ts.append(dt)
    return min(ts), ts

if example_pairs:
    print('timing (best of 5, wall incl startup):')
    for ip, ref in example_pairs:
        b, ts = best5(ip)
        print(f'  {os.path.relpath(ip, HERE)}: best={b:.4f}s all={[round(t,4) for t in ts]}')
shutil.rmtree(TMP, ignore_errors=True)
print('ALL VERIFICATION PASSED')
