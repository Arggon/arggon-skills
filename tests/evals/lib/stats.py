#!/usr/bin/env python3
"""Estadística para evals SOTA (stdlib)."""
from __future__ import annotations
import math, random

def mean(xs):
    xs = list(xs)
    return sum(xs) / len(xs) if xs else float("nan")

def stdev(xs):
    xs = list(xs)
    if len(xs) < 2:
        return 0.0
    m = mean(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))

def sem(xs):
    xs = list(xs)
    return stdev(xs) / math.sqrt(len(xs)) if len(xs) >= 2 else 0.0

def _comb(n, k):
    if k < 0 or k > n:
        return 0
    return math.comb(n, k)

def wilson(k, n, z=1.96):
    """95% Wilson score interval for a proportion k/n."""
    if n == 0:
        return (float("nan"), float("nan"))
    phat = k / n
    denom = 1 + z * z / n
    center = (phat + z * z / (2 * n)) / denom
    half = (z * math.sqrt(phat * (1 - phat) / n + z * z / (4 * n * n))) / denom
    return (max(0.0, center - half), min(1.0, center + half))

def pass_at_k(n, c, k):
    """P(al menos 1 éxito en k), estimador Chen et al. n=intentos, c=éxitos."""
    if n <= 0 or k <= 0:
        return float("nan")
    k = min(k, n)
    return 1.0 - (_comb(n - c, k) / _comb(n, k)) if _comb(n, k) else float("nan")

def pass_pow_k(n, c, k):
    """P(todos k éxitos), estimador C(c,k)/C(n,k)."""
    if n < k or _comb(n, k) == 0:
        return float("nan")
    return _comb(c, k) / _comb(n, k)

def paired_bootstrap(a, b, iters=10000, seed=0, z=1.96):
    """CI 95% bootstrap emparejado para mean(a-b). a,b listas emparejadas."""
    a = list(a); b = list(b)
    if len(a) != len(b) or not a:
        return {"delta": float("nan"), "ci_low": float("nan"), "ci_high": float("nan"), "n": len(a)}
    diffs = [x - y for x, y in zip(a, b)]
    delta = mean(diffs)
    rng = random.Random(seed)
    n = len(diffs)
    samples = []
    for _ in range(iters):
        s = [diffs[rng.randrange(n)] for _ in range(n)]
        samples.append(mean(s))
    samples.sort()
    lo = samples[int(0.025 * iters)]
    hi = samples[int(0.975 * iters) - 1] if iters > 1 else samples[0]
    return {"delta": delta, "ci_low": lo, "ci_high": hi, "n": n, "sem": sem(diffs)}

def summary_stats(xs):
    xs = list(xs)
    return {"n": len(xs), "mean": mean(xs), "stddev": stdev(xs), "min": min(xs) if xs else float("nan"),
            "max": max(xs) if xs else float("nan"), "sem": sem(xs)}

def flip_rate(trials_bool):
    t = list(trials_bool)
    if len(t) < 2:
        return 0.0
    flips = sum(1 for i in range(1, len(t)) if t[i] != t[i - 1])
    return flips / (len(t) - 1)
