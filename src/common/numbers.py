# -*- coding: utf-8 -*-
"""Percentile and median over small samples, without a dependency.

Both reports quote a price as P25 / median / P75 over a handful of adjusted
comparable sales -- often five, sometimes three. At that size the choice of
percentile definition is not a detail: the linear interpolation used here is
the same one numpy calls 'linear' and Excel calls PERCENTILE.INC, and it is
what the written method describes.

Kept here rather than taken from statistics.quantiles() because that function
has its own definition ('exclusive' by default) and the numbers in the report
would move if a Python upgrade changed which one we got.
"""


def percentiles(values):
    """(P25, median, P75) by linear interpolation. Does not assume sorted input."""
    q = sorted(values)

    def p(x):
        i = (len(q) - 1) * x
        lo = int(i)
        hi = min(lo + 1, len(q) - 1)
        f = i - lo
        return q[lo] * (1 - f) + q[hi] * f

    return p(0.25), p(0.50), p(0.75)


def median(values):
    """Median, averaging the middle pair for an even count."""
    q = sorted(values)
    n = len(q)
    return q[n // 2] if n % 2 else (q[n // 2 - 1] + q[n // 2]) / 2.0
