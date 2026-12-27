#!/usr/bin/env python3
"""Independent re-enumeration for  sum 1/x_i - 1/prod x_i = 1,  x_1 < ... < x_k.

usage:  giuga_verify.py MODE K [REQ] [Nfile Ffile]
  MODE = pp   terms restricted to pairwise coprime prime powers (sieve based)
         int  terms are arbitrary pairwise coprime integers (use only for K <= 7)
  REQ  = r    (pp mode) require a proper prime power among the r smallest terms
  Nfile/Ffile optional: lines "N P d x1 x2 ..." and the matching output of
              GNU factor; every factorisation read is re-checked here.

Written independently of giuga_enum.c: prime powers come from a sieve, all
arithmetic is Python integer arithmetic, and no factorisation is trusted
without multiplying it out and proving every factor prime (deterministic
Miller-Rabin below 3.3e24, a Lucas n-1 proof above).
"""
import sys, subprocess
from bisect import bisect_left, bisect_right
from math import gcd, isqrt

BASES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53)
DET_LIMIT = 3317044064679887385961981          # 13 prime bases are deterministic below this


def is_prime(n):
    if n < 2:
        return False
    for p in BASES:
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in BASES:
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def factor_batch(nums):
    out = subprocess.run(["factor"], input="\n".join(map(str, nums)) + "\n",
                         capture_output=True, text=True, check=True).stdout
    res = {}
    for line in out.splitlines():
        head, fs = line.split(":")
        res[int(head)] = list(map(int, fs.split()))
    return res


def prove_primes(ps):
    """Lucas n-1 primality proofs for the primes in ps that are >= DET_LIMIT.

    For each p, p-1 is factored completely; every prime q | p-1 gets a witness
    a with a^(p-1) = 1 and a^((p-1)/q) != 1 (mod p).  Prime factors of p-1 above
    DET_LIMIT are proved recursively; smaller ones by deterministic Miller-Rabin.
    """
    todo = sorted(p for p in set(ps) if p >= DET_LIMIT)
    proved = 0
    while todo:
        facs = factor_batch([p - 1 for p in todo])
        nxt = set()
        for p in todo:
            fs = facs[p - 1]
            prod = 1
            for q in fs:
                prod *= q
            assert prod == p - 1
            for q in set(fs):
                if q >= DET_LIMIT:
                    nxt.add(q)
                else:
                    assert is_prime(q)
                a = 2
                while not (pow(a, p - 1, p) == 1 and pow(a, (p - 1) // q, p) != 1):
                    a += 1
                    assert a < 1000, ("no Lucas witness", p, q)
            proved += 1
        todo = sorted(nxt)
    return proved


def iroot(x, e):
    lo, hi = 1, 1 << (x.bit_length() // e + 1)
    while lo < hi:
        m = (lo + hi + 1) // 2
        if m ** e <= x:
            lo = m
        else:
            hi = m - 1
    return lo


def pp_type(x):
    """0: not a prime power, 1: prime, 2: proper prime power."""
    if is_prime(x):
        return 1
    for e in range(2, x.bit_length() + 1):
        r = iroot(x, e)
        if r > 1 and r ** e == x and is_prime(r):
            return 2
    return 0


def prime_powers_upto(L):
    sieve = bytearray([1]) * (L + 1)
    sieve[0:2] = b"\0\0"
    for i in range(2, isqrt(L) + 1):
        if sieve[i]:
            sieve[i * i::i] = bytearray(len(range(i * i, L + 1, i)))
    out = {}
    for p in range(2, L + 1):
        if sieve[p]:
            out[p] = 1
            q = p * p
            while q <= L:
                out[q] = 2
                q *= p
    xs = sorted(out)
    return xs, [out[x] for x in xs]


def main():
    mode, K = sys.argv[1], int(sys.argv[2])
    rest = sys.argv[3:]
    REQ = int(rest.pop(0)) if rest and rest[0].isdigit() else 0
    known = {}
    max_factor = 0
    if rest:
        for L, F in zip(open(rest[0]), open(rest[1])):
            N = int(L.split()[0])
            head, fs = F.split(":")
            assert int(head) == N
            fs = list(map(int, fs.split()))
            known[N] = fs
    CAP = 4000                      # a-ranges up to this length are enumerated directly
    SIEVE = 3_000_000
    if mode == "pp":
        PPS, PPT = prime_powers_upto(SIEVE)

    prefixes = []                   # (seq, P, d)
    seq = []

    def rec(P, d, m, has):
        last = seq[-1] if seq else 1
        if m == 2:
            prefixes.append((tuple(seq), P, d))
            return
        lo = max(last + 1, P // d + 1)
        hi = (m * P - 1) // d
        if hi < lo:
            return
        if mode == "pp":
            assert hi <= SIEVE, "sieve too small"
            i, j = bisect_left(PPS, lo), bisect_right(PPS, hi)
            cand = zip(PPS[i:j], PPT[i:j])
        else:
            cand = ((x, 1) for x in range(lo, hi + 1))
        for x, t in cand:
            if gcd(x, P) != 1:
                continue
            if REQ and not has and t != 2 and len(seq) + 1 >= REQ:
                continue
            seq.append(x)
            rec(P * x, d * x - P, m - 1, has or t == 2)
            seq.pop()

    rec(1, 1, K, False)

    # decide how each prefix is finished
    need = []
    for s, P, d in prefixes:
        lo = max(s[-1] + 1, P // d + 1)
        hi = (2 * P - 1) // d
        if hi - lo > CAP and (P * P - d) not in known:
            need.append(P * P - d)
    if need:
        known.update(factor_batch(need))

    n_direct = n_fact = 0
    big = set()
    sols = []
    for s, P, d in prefixes:
        lo = max(s[-1] + 1, P // d + 1)
        hi = (2 * P - 1) // d
        if hi < lo:
            continue
        N = P * P - d
        if hi - lo <= CAP:
            n_direct += 1
            for a in range(lo, hi + 1):
                u = d * a - P
                if (P * a - 1) % u == 0:
                    b = (P * a - 1) // u
                    if b > a:
                        sols.append(list(s) + [a, b])
        else:
            n_fact += 1
            fs = known[N]
            prod = 1
            for p in fs:
                prod *= p
                assert is_prime(p), ("factor not prime", N, p)
                max_factor = max(max_factor, p)
                if p >= DET_LIMIT:
                    big.add(p)
            assert prod == N, ("bad factorisation", N)
            divs = [1]
            for p in sorted(set(fs)):
                e = fs.count(p)
                divs = [x * p ** i for x in divs for i in range(e + 1)]
            for f in divs:
                g = N // f
                if f >= g or (f + P) % d or (g + P) % d:
                    continue
                a, b = (f + P) // d, (g + P) // d
                if a > s[-1] and b > a:
                    sols.append(list(s) + [a, b])

    # exact verification of every integer solution
    good = []
    for s in sols:
        n = 1
        for x in s:
            n *= x
        assert sum(n // x for x in s) - 1 == n, ("equation fails", s)
        if any(gcd(s[i], s[j]) != 1 for i in range(len(s)) for j in range(i)):
            continue
        good.append(s)
    nproved = prove_primes(big)
    what = "arbitrary pairwise coprime integers" if mode == "int" else "prime-power terms"
    if REQ:
        what += f", proper prime power among the {REQ} smallest"
    print(f"k = {K}  ({what})")
    print(f"  prefixes of length {K - 2} examined : {n_direct + n_fact}"
          f"  ({n_direct} by direct enumeration, {n_fact} by factoring)")
    if n_fact:
        print(f"  largest prime factor met       : {max_factor}")
        print(f"  Lucas primality proofs         : {nproved}")
    if mode == "int":
        print(f"  Giuga sequences found          : {len(good)}")
        return
    full, near = [], []
    for s in sorted(good):
        t = [pp_type(x) for x in s]
        if 0 not in t:
            full.append((s, 2 in t))
        elif 2 in t:
            near.append((s, [x for x, y in zip(s, t) if y == 0]))
    print(f"  integer solutions (last two terms unrestricted): {len(good)}")
    print(f"  prime-power solutions          : {len(full)}")
    for s, proper in full:
        n = 1
        for x in s:
            n *= x
        tag = "NOT SQUAREFREE" if proper else "squarefree"
        print(f"    {tag}: {s}  n = {n}")
    print(f"  NON-SQUAREFREE prime-power solutions: {sum(1 for _, p in full if p)}")
    if near:
        print(f"  near misses (contain a proper prime power; composite terms listed after '|'): {len(near)}")
        for s, bad in near:
            print(f"    {s} | {bad}")

main()
