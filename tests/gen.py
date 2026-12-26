"""Seeded test lines in the nine shapes the bounty's rules describe, plus a one-pair line.

lines() returns {name: [(letter, count), ...]}; encode() and expected() turn pairs into bytes.
"""
import random

AZ = "abcdefghijklmnopqrstuvwxyz"
CAP = 1_000_000


def letters(rng, n):
    out = []
    last = ""
    for _ in range(n):
        c = rng.choice(AZ)
        while c == last:
            c = rng.choice(AZ)
        out.append(c)
        last = c
    return out


def sprinkle(rng, counts, few, lo, hi):
    for i in rng.sample(range(len(counts)), few):
        counts[i] = rng.randint(lo, hi)
    return counts


def fit(pairs):
    """Drop pairs off the end until the line decodes to at most CAP letters."""
    total = sum(k for _, k in pairs)
    while total > CAP:
        total -= pairs.pop()[1]
    return pairs


def lines(seed=1, n=100_000):
    rng = random.Random(seed)
    r = rng.randint
    out = {"one pair": [("q", 7)]}

    ks = [1 if rng.random() < 0.9 else r(2, 60) for _ in range(n)]
    out["mostly ones"] = fit(list(zip(letters(rng, n), sprinkle(rng, ks, 40, 100, 5000))))

    ks = [r(1, 9) for _ in range(n)]
    out["one digit"] = fit(list(zip(letters(rng, n), sprinkle(rng, ks, 50, 10, 3000))))

    m = n * 85 // 100
    ks = [r(1, 9) if rng.random() < 0.05 else r(10, 13) for _ in range(m)]
    out["two digits"] = fit(list(zip(letters(rng, m), sprinkle(rng, ks, 30, 100, 3000))))

    ks = [min(20000, int(1 / (1 - rng.random()))) for _ in range(m)]
    out["long tail"] = fit(list(zip(letters(rng, m), ks)))

    ls = letters(rng, n)
    for i in range(1, n):
        if rng.random() < 0.5:
            ls[i] = ls[i - 1]
    ks = [r(1, 6) for _ in range(n)]
    out["repeated letters"] = fit(list(zip(ls, sprinkle(rng, ks, 60, 10, 5000))))

    ls = [rng.choice("etq") if rng.random() < 0.98 else rng.choice(AZ) for _ in range(n)]
    ks = [r(1, 12) for _ in range(n)]
    out["few letters"] = fit(list(zip(ls, sprinkle(rng, ks, 60, 100, 5000))))

    zeros = [k for k in range(10, 501) if "0" in str(k)]
    ks = [rng.choice(zeros) if rng.random() < 0.05 else r(1, 9) for _ in range(n)]
    for i in rng.sample(range(n), 10):
        ks[i] = 1000 * r(1, 5)
    out["zeros"] = fit(list(zip(letters(rng, n), ks)))

    ks = []
    while len(ks) < n:
        ks += [r(1, 3) for _ in range(r(500, 4000))]
        ks += [r(20, 400) for _ in range(r(20, 120))]
    out["stretches"] = fit(list(zip(letters(rng, n), ks[:n])))

    ks = [r(1, 9) for _ in range(n)]
    big = rng.sample(range(n), 300)
    missing = CAP - sum(ks)
    cuts = sorted(rng.sample(range(1, missing), 299))
    for i, a, b in zip(big, [0] + cuts, cuts + [missing]):
        ks[i] += b - a
    out["both caps"] = list(zip(letters(rng, n), ks))
    return out


def encode(pairs):
    return "".join([c + str(k) for c, k in pairs]).encode() + b"\n"


def expected(pairs):
    return "".join([c * k for c, k in pairs]).encode() + b"\n"
