# -*- coding: utf-8 -*-
"""The asking price as a second reading of every comparable.

Both reports value a property by restating each comparable sale onto it --
size, era, floor or plot, location, time -- and quoting the percentiles of the
restated amounts. That reading sees what the material records about a sale and
nothing else. It cannot see the light, the outlook, the condition or how the
property shows, and the sold properties said so: in the flat analysis the
largest misses were all underestimates, all of them flats graded for very
good or excellent light, most of them on the top floor, and they went 20-35 %
over their asking price. The broker had seen what the model could not. On the
same sold flats the asking price times the market's typical overbid came
closer to the final price than the restated comparables did (7.5 % mean error
against 11.4 % when it was first measured, 2026-10-02).

The asking price is not taken at face value, though. In both segments it is
set to draw people to the viewing, and what it says about the final price
depends on how far sales in the same market go over asking. That is read off
the comparables themselves. Every comparable that carries both an asking and a
final price gives a second reading of the property being valued:

    our asking price x (the comparable's final price / its asking price)

-- "with the competition that one drew, ours goes for this". It is the same
comparable read a second way, and the two readings go into one set whose
percentiles are J. The rule that J_low and J_high are the 25th and 75th
percentile of the restated comparables stands; there are simply two
restatements per comparable where there used to be one. When the two
disagree, J widens, and that is information rather than noise: the
comparables and the broker are then saying different things.

Four rules carry it:

- The asking-price reading takes no adjustment. Size, era, floor, condition,
  leasehold -- the broker has priced all of it into the asking price already,
  and applying an object factor on top would count it twice. The ratio needs
  no time factor either: both of its prices belong to the same sale.

- Equal weight, assumed and not estimated. Each comparable counts once in
  each reading. The backtest favoured more weight on the asking price, but a
  weight fitted on twenty sales is a weight fitted on the test that is meant
  to judge it, and a J that follows the asking price more closely than the
  comparables is a J that can no longer say an asking price is low. The
  backtest keeps its veto; it does not get to set the figure.

- Without an asking price, or with fewer than MIN_RATIOS comparables that
  carry both prices, J is the comparables' reading alone, and the caller
  flags it -- the same rule as for an association whose accounts have not been
  read: nothing is guessed in, and the gap is printed.

- Weak in one market is not a reason to drop it in the other. On the houses
  the reading neither helped nor hurt when it was first measured (11.8 % mean
  error either way, on eight sales): overbids there run from -2 to +48 %, and
  a third of the comparables are registered deeds with no listing behind
  them. The mechanism is the same in both repositories so that the evidence
  can accumulate on one rule rather than on two.

Shared with laegenhet-2026 / hus-2026 and changed only via common/mirror.py.
"""
from common.stats import percentiles

MIN_RATIOS = 3

# Why the asking-price reading was not used. The callers turn these into
# Swedish for the report.
NO_ASKING_PRICE = "no_asking_price"
TOO_FEW_RATIOS = "too_few_ratios"


def ratio(final_price, asking_price):
    """A comparable's final price over its asking price, or None."""
    if not final_price or not asking_price:
        return None
    return final_price / float(asking_price)


def combine(comparable_values, asking_price, ratios, min_ratios=MIN_RATIOS):
    """The comparables' readings and the asking-price readings as one set.

    comparable_values are the restated amounts exactly as the caller would
    otherwise take the percentiles of them, weights and all. ratios are the
    final/asking ratios of the comparables that carry both prices.

    Returns a dict:
      values         the set J is taken over
      asking_values  the asking-price readings (empty when not used)
      used           whether the asking-price reading entered J
      reason         None when used, otherwise NO_ASKING_PRICE / TOO_FEW_RATIOS
      n_ratios       how many comparables carried both prices
      ratio_median   their median ratio, or None
      comparables    (P25, median, P75) of the comparables' reading alone
      asking         (P25, median, P75) of the asking-price reading alone, or None
    """
    ratios = [q for q in ratios if q]
    out = dict(n_ratios=len(ratios),
               ratio_median=percentiles(ratios)[1] if ratios else None,
               comparables=percentiles(comparable_values) if comparable_values else None,
               asking=None, asking_values=[], used=False, reason=None)
    if not asking_price:
        out["reason"] = NO_ASKING_PRICE
    elif len(ratios) < min_ratios:
        out["reason"] = TOO_FEW_RATIOS
    else:
        out["asking_values"] = [asking_price * q for q in ratios]
        out["asking"] = percentiles(out["asking_values"])
        out["used"] = True
    out["values"] = list(comparable_values) + out["asking_values"]
    return out
