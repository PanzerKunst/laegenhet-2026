# -*- coding: utf-8 -*-
"""Scoring a valuation rule against sales it did not see.

Both reports are judged, in the end, by the properties that sell: the model
said J, the hammer said something else. That test is the right one and it is
far too small -- fifteen houses, a dozen flats -- to choose between two rules
with. A miss of 17 % on one house is as likely to be the house as the rule,
and a rule tuned on fifteen sales is a rule fitted to the test that is meant
to judge it. On 2026-10-06 dropping the house model's size adjustment cut the
error on the fifteen sold houses from 11.7 % to 8.4 %; priced the same way
across 328 comparables it raised it from 11.8 % to 15.9 %. The fifteen had
been noise.

The comparables themselves are the larger test. Each one is a sale with a
known final price, and the model can price it from the others in its table
exactly as it prices our own properties -- same selection, same adjustments,
same time factor, the answer left out. That gives each repository a few
hundred out-of-sample cases instead of a dozen.

This module is the half of that test which does not know what a house or a
flat is. The caller builds one case per priced sale:

    actual         the sale's final price
    values         the restated comparables, exactly the list J would be taken
                   over -- weights by replication included
    asking_price   the sale's own asking price, or None
    ratios         final/asking of the comparables in its selection
    pooled_ratios  final/asking over the whole material in the same window,
                   or None -- what a pooled fallback would read

and range_of(values) -> (low, median, high), the caller's own percentile rule
with its thin fallback. Everything below is about how J is formed out of those
pieces, which is the part common/asking.py owns and the part the open
questions are about: how much weight the asking-price reading should carry,
whether a property with too few local ratios should borrow pooled ones, and
how wide a range has to be to catch what it claims.

The error is actual / median - 1, so a positive bias means the model is low --
the same sign the report's calibration note uses.

Nothing here is a rule. The variants are candidates, and asking.py says what
the backtest is allowed to do with them: it keeps a veto, it does not get to
set the figure on its own.

Shared with laegenhet-2026 / hus-2026 and changed only via common/mirror.py.
"""
from common.stats import percentiles, median
from common import asking


def _balanced(values, asking_values, w_values, w_asking):
    """The two readings as one list in which they weigh w_values : w_asking.

    By replication rather than a weighted percentile, so that J is still taken
    with common.stats.percentiles and nothing else -- the same device as the
    flat analysis's same-building weight.
    """
    if not asking_values:
        return list(values)
    return (list(values) * (len(asking_values) * w_values)
            + list(asking_values) * (len(values) * w_asking))


def _rule(case):
    return asking.combine(case["values"], case["asking_price"], case["ratios"])


def _weighted(w_values, w_asking):
    def f(case):
        u = _rule(case)
        return _balanced(case["values"], u["asking_values"], w_values, w_asking)
    return f


def _asking_only(case):
    u = _rule(case)
    return u["asking_values"] or list(case["values"])


def _pooled_fallback(w_values, w_asking):
    """The rule in force, but with pooled ratios where the local ones are too few."""
    def f(case):
        u = _rule(case)
        if u["used"]:
            return u["values"]
        if u["reason"] != asking.TOO_FEW_RATIOS:
            return u["values"]
        pooled = [q for q in (case.get("pooled_ratios") or []) if q]
        if len(pooled) < asking.MIN_RATIOS:
            return u["values"]
        return _balanced(case["values"], [case["asking_price"] * q for q in pooled],
                         w_values, w_asking)
    return f


# name -> (what it is, values(case)). "rule" is the one in force; the others
# are the alternatives on the table.
VARIANTS = {
    "comparables":     ("comparables only", lambda c: list(c["values"])),
    "rule":            ("the rule in force: each comparable once in each reading", lambda c: _rule(c)["values"]),
    "balanced":        ("both readings, 50/50", _weighted(1, 1)),
    "asking_2to1":     ("both readings, 2:1 to the asking reading", _weighted(1, 2)),
    "asking_only":     ("asking reading only", _asking_only),
    "pooled_balanced": ("rule, pooled ratios when local are too few, 50/50", _pooled_fallback(1, 1)),
    "pooled_2to1":     ("rule, pooled ratios when local are too few, 2:1", _pooled_fallback(1, 2)),
}


def _uses_asking(case):
    return _rule(case)["used"]


def _lacks_ratios(case):
    return _rule(case)["reason"] == asking.TOO_FEW_RATIOS


# Each section compares variants on the SAME cases -- a variant that only
# applies to some sales must not be scored against one that ran on all of them.
SECTIONS = [
    ("all priced sales", lambda c: True,
     ["comparables", "rule", "pooled_balanced", "pooled_2to1"]),
    ("sales where the rule uses the asking price", _uses_asking,
     ["comparables", "rule", "balanced", "asking_2to1", "asking_only"]),
    ("sales with an asking price but too few local ratios", _lacks_ratios,
     ["rule", "pooled_balanced", "pooled_2to1"]),
]


def score(cases, values_of, range_of):
    """MAE, bias and coverage of one variant over the cases.

    half50 and half80 are the empirical ranges: the half-width around the
    median that would have caught half, or four in five, of the final prices.
    The P25-P75 of a well-calibrated J catches half; coverage says how near the
    current range comes to that.
    """
    errors, inside = [], 0
    for c in cases:
        lo, med, hi = range_of(values_of(c))
        if not med:
            continue
        errors.append(c["actual"] / float(med) - 1)
        inside += lo <= c["actual"] <= hi
    if not errors:
        return None
    a = sorted(abs(e) for e in errors)
    return dict(n=len(errors), mae=sum(a) / len(a),
                bias=sum(errors) / len(errors), coverage=inside / float(len(errors)),
                half50=median(a), half80=a[min(len(a) - 1, int(round(0.8 * (len(a) - 1))))])


def report(cases, range_of, out=print):
    """Every section, every variant in it, as a table."""
    for title, member, names in SECTIONS:
        sub = [c for c in cases if member(c)]
        out("")
        out("  %s (n = %d)" % (title, len(sub)))
        if not sub:
            continue
        out("    %-56s %6s %7s %7s %9s %9s" % ("", "MAE", "bias", "P25-75", "50 % in", "80 % in"))
        for name in names:
            label, values_of = VARIANTS[name]
            s = score(sub, values_of, range_of)
            if not s:
                continue
            out("    %-56s %5.1f%% %+6.1f%% %6.0f%%   +/-%4.1f%%  +/-%4.1f%%"
                % (label, 100 * s["mae"], 100 * s["bias"], 100 * s["coverage"],
                   100 * s["half50"], 100 * s["half80"]))
