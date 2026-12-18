import sys, os
from math import gcd, isqrt

def main():
    ind = sys.argv[1] if len(sys.argv) > 1 else '/input'
    outd = sys.argv[2] if len(sys.argv) > 2 else '/output'
    f = [x for x in os.listdir(ind) if x.endswith('.in')][0]
    data = open(os.path.join(ind, f), 'rb').read().split()
    n = int(data[0])
    xs = list(map(int, data[1:1+n]))

    B = 1000
    sieve = bytearray(b'\x01') * (B + 1)
    sieve[0:2] = b'\x00\x00'
    i = 2
    while i*i <= B:
        if sieve[i]:
            sieve[i*i:B+1:i] = b'\x00' * (((B - i*i)//i) + 1)
        i += 1
    primes = [i for i in range(2, B + 1) if sieve[i]]
    P = 1
    for p in primes:
        P *= p

    MB = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)
    pcc = {}

    def is_prime(n):
        if n < 2 or not (n & 1):
            return n == 2
        v = pcc.get(n)
        if v is not None:
            return v
        d = n - 1
        s = 0
        while not (d & 1):
            d >>= 1
            s += 1
        res = True
        for a in MB:
            a %= n
            if a == 0:
                continue
            x = pow(a, d, n)
            if x == 1 or x == n - 1:
                continue
            for _ in range(s - 1):
                x = x * x % n
                if x == n - 1:
                    break
            else:
                res = False
                break
        pcc[n] = res
        return res

    def rho(n):
        c = 1
        while True:
            y = 2 + c
            r = 1
            q = 1
            g = 1
            while g == 1:
                x = y
                for _ in range(r):
                    y = (y*y + c) % n
                k = 0
                while k < r and g == 1:
                    ys = y
                    lim = 128 if 128 < r - k else r - k
                    for _ in range(lim):
                        y = (y*y + c) % n
                        q = q * (x - y) % n
                    g = gcd(q, n)
                    k += lim
                r <<= 1
            if g == n:
                while True:
                    ys = (ys*ys + c) % n
                    g = gcd(x - ys, n)
                    if g > 1:
                        break
            if g != n:
                return g
            c += 1

    def perfect_split(n):
        r = isqrt(n)
        if r*r == n:
            return r
        c = round(n ** (1.0/3.0))
        for t in (c-1, c, c+1):
            if t > 1 and t*t*t == n:
                return t
        f = round(n ** 0.2)
        for t in (f-1, f, f+1):
            if t > 1 and t**5 == n:
                return t
        return 0

    fcache = {}

    def split(n):
        v = fcache.get(n)
        if v is not None:
            return v
        res = []
        st = [n]
        while st:
            m = st.pop()
            if is_prime(m):
                res.append(m)
                continue
            p = perfect_split(m)
            if p:
                st.append(p)
                st.append(m//p)
                continue
            d = rho(m)
            st.append(d)
            st.append(m//d)
        res.sort()
        fcache[n] = res
        return res

    cache = {}
    lines = []
    for x in xs:
        v = cache.get(x)
        if v is None:
            rem = x
            fs = []
            if gcd(rem, P) > 1:
                for p in primes:
                    if p*p > rem:
                        break
                    if rem % p == 0:
                        while rem % p == 0:
                            fs.append(p)
                            rem //= p
            if rem > 1:
                if rem < B * B or is_prime(rem):
                    fs.append(rem)
                else:
                    fs.extend(split(rem))
            fs.sort()
            v = ' '.join(map(str, fs))
            cache[x] = v
        lines.append(v)
    open(os.path.join(outd, f[:-3] + '.out'), 'w').write('\n'.join(lines) + '\n')

if __name__ == '__main__':
    main()
