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
from common.stats import median
from common import asking


def _rule(case, pooled=True):
    return asking.combine(case["values"], case["asking_price"], case["ratios"],
                          pooled_ratios=case.get("pooled_ratios") if pooled else None)


def _each_once(case):
    """Every value counted once in each reading, no pooled fallback.

    The rule before 2026-10-07, kept as the yardstick the present one replaced:
    where deed rows carry no asking price, it gives the asking reading well
    under half the weight.
    """
    u = _rule(case, pooled=False)
    return list(case["values"]) + u["asking_values"]


def _asking_2to1(case):
    u = _rule(case)
    return (list(case["values"]) * len(u["asking_values"])
            + u["asking_values"] * (2 * len(case["values"]))) if u["used"] else list(case["values"])


def _asking_only(case):
    return _rule(case)["asking_values"] or list(case["values"])


# name -> (what it is, values(case)). "rule" is the one in force; the others
# are the alternatives it is measured against.
VARIANTS = {
    "comparables": ("comparables only", lambda c: list(c["values"])),
    "each_once":   ("each value once in each reading, no pooled ratios", _each_once),
    "no_pooled":   ("the rule without pooled ratios", lambda c: _rule(c, pooled=False)["values"]),
    "rule":        ("the rule in force: half each, pooled when local are too few", lambda c: _rule(c)["values"]),
    "asking_2to1": ("2:1 to the asking reading, pooled when local are too few", _asking_2to1),
    "asking_only": ("asking reading only", _asking_only),
}


def local_ratios(case):
    return _rule(case, pooled=False)["used"]


def lacks_ratios(case):
    return _rule(case, pooled=False)["reason"] == asking.TOO_FEW_RATIOS


# Each section compares variants on the SAME cases -- a variant that only
# applies to some sales must not be scored against one that ran on all of them.
SECTIONS = [
    ("all priced sales", lambda c: True,
     ["comparables", "each_once", "rule"]),
    ("sales with enough local ratios", local_ratios,
     ["comparables", "each_once", "rule", "asking_2to1", "asking_only"]),
    ("sales with an asking price but too few local ratios", lacks_ratios,
     ["no_pooled", "rule", "asking_2to1"]),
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
        out("    %-62s %6s %7s %7s %9s %9s" % ("", "MAE", "bias", "P25-75", "50 % in", "80 % in"))
        for name in names:
            label, values_of = VARIANTS[name]
            s = score(sub, values_of, range_of)
            if not s:
                continue
            out("    %-62s %5.1f%% %+6.1f%% %6.0f%%   +/-%4.1f%%  +/-%4.1f%%"
                % (label, 100 * s["mae"], 100 * s["bias"], 100 * s["coverage"],
                   100 * s["half50"], 100 * s["half80"]))


# ------------------------------------------------------------ market drift
# The early warning that the market has turned (uppdragsgivarnas beslut
# 2026-12-05). The model's own test, run on the latest sales and looking back
# only -- each sale valued from sales made before it, as the report values a
# property today -- and averaged per period. On a steady market the average sits
# near zero (the flats' autumn 2026 read +0.6, +0.9, +0.7 %). When prices start
# to fall the measured index lags, J runs above what buyers pay, and the average
# turns negative before anything else in the report shows it: in a simulated
# fall of 1 % a month it read +0.2, -0.5 and -1.3 % over the first three months
# with the flats' two-month index.
#
# The caller values the sales and chooses the period (a month for the flats, a
# quarter for the houses, which sell too few for a month to mean anything) and
# the threshold. Positive means the sales went above J's median, the same sign
# as score() above.
def drift(pairs, period_of, min_n):
    """[(period, n, mean of actual / median - 1)] per period with at least min_n sales.

    pairs is an iterable of (key, actual, median); period_of(key) gives the period.
    """
    by = {}
    for key, actual, med in pairs:
        if med:
            by.setdefault(period_of(key), []).append(actual / float(med) - 1)
    return [(p, len(v), sum(v) / len(v)) for p, v in sorted(by.items()) if len(v) >= min_n]


def turned(periods, threshold):
    """The latest period, if its mean is below threshold (a negative fraction); else None."""
    if periods and periods[-1][2] < threshold:
        return periods[-1]
    return None


# ------------------------------------------------------------ simulated downturn
# The test every change to J or the maximum bid also takes (uppdragsgivarnas
# beslut 2026-12-05: buying too dear weighs heavier than being outbid). The
# material holds no falling market to test against, so one is made: every sale
# after the turn month is marked down by `fall` per month since the turn, the
# asking prices are left as the brokers set them -- so the overbids fall with
# the prices, as they do when a market turns -- and the latest sales are valued
# looking back only, as the report values a property today. On a model that
# reacts, the bias over the sales after the turn stays near zero; a negative
# bias is J standing above what buyers pay, which is the error that costs.
# Each repository's backtest.py --downturn runs it on its own model.
def shock(month, turn, fall):
    """The factor a price from `month` is marked down by: (1 - fall) per month after `turn`."""
    return (1 - fall) ** (month - turn) if month > turn else 1.0


def outcome(rows):
    """n, bias, MAE and how many fell above J_high / below J_low, over (actual, low, median, high)."""
    rows = [r for r in rows if r[2]]
    if not rows:
        return None
    errors = [a / float(m) - 1 for a, _l, m, _h in rows]
    return dict(n=len(rows), bias=sum(errors) / len(errors),
                mae=sum(abs(e) for e in errors) / len(errors),
                above=sum(1 for a, _l, _m, h in rows if a > h) / float(len(rows)),
                below=sum(1 for a, l, _m, _h in rows if a < l) / float(len(rows)))


def outcome_line(label, rows):
    """One printed line of outcome()."""
    s = outcome(rows)
    if not s:
        return "  %-34s (no sales)" % label
    return ("  %-34s n=%4d  bias %+5.1f %%  MAE %4.1f %%  above J_high %3.0f %%  below J_low %3.0f %%"
            % (label, s["n"], 100 * s["bias"], 100 * s["mae"], 100 * s["above"], 100 * s["below"]))
