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
percentile stands; it is taken over both readings together. When the two
disagree, J widens, and that is information rather than noise: the
comparables and the broker are then saying different things. The backtest
bears it out -- among the sales where the two readings spread widest, the
miss was twice that of the narrowest third -- and it is why J_low and J_high
stay percentiles rather than a fixed band around the median.

Five rules carry it:

- The asking-price reading takes no adjustment. Size, era, floor, condition,
  leasehold -- the broker has priced all of it into the asking price already,
  and applying an object factor on top would count it twice. The ratio needs
  no time factor either: both of its prices belong to the same sale.

- Half the weight each, chosen and not fitted. The two readings weigh the same
  in J however many values each holds: every comparable value is repeated as
  many times as there are asking values and the other way round, so the
  percentiles fall on a set where each reading carries half. Counting each
  value once instead gave the asking reading 25-45 % of the weight on the
  houses, since a registered deed carries no asking price, and the standing
  backtest (backtest.py in both repositories, 2026-10-07) found that too
  little: mean error 8.1 % against 6.8 % at half and half on 139 houses,
  8.5 % against 6.3 % on 744 flats. Two to one for the asking price came out
  a few tenths better still, and was not taken. A J that leans further on the
  asking price than on the comparables can no longer say that an asking price
  is low, and half and half is the point where neither reading can outvote the
  other. The backtest picked the side; it did not get to pick the figure.

- Too few local ratios borrow the market's. With fewer than MIN_RATIOS
  comparables carrying both prices, the overbid is read off pooled_ratios
  instead: what the caller's whole material went for over asking in the same
  window, across every submarket. It is a cruder figure than the local one --
  one overbid for districts that bid differently -- and the caller says in the
  report when it was used. It is still far better than none: on the sales
  where it applies, mean error 14.1 % fell to 6.7 % on 105 flats and 8.5 % to
  5.8 % on six houses.

- Without an asking price, or with too few ratios locally and pooled, J is
  the comparables' reading alone, and the caller flags it -- the same rule as
  for an association whose accounts have not been read: nothing is guessed in,
  and the gap is printed.

- A fixed price is not an asking price. A developer selling new production at
  a fixed price draws no bidding, and the price usually carries a premium for
  newness that the resale market does not pay back. Read through the resale
  comparables' overbids it would be counted as an underpriced asking price,
  which is close to the opposite of what it is. Ekedalsgatan 10 showed it
  (2026-10-16): 8 150 000 kr times a median overbid of 4.4 % lifted J's
  median by 1.2 Mkr and put J_high above the price the flat cannot be bid
  past. Reading the fixed price at a ratio of one instead would put half of J
  on the very figure J is meant to judge. So J is the comparables' reading
  alone -- what the property is likely to fetch on the resale market -- and
  the caller prints the fixed price beside it as the figure it is tested
  against. That also takes away the only channel through which the asking
  price carried what the comparables cannot see; for a new building valued
  against older ones the caller says so rather than corrects it.

- Weak in one market is not a reason to drop it in the other. On the houses
  the reading neither helped nor hurt when it was first measured (11.8 % mean
  error either way, on eight sales): overbids there run from -2 to +48 %, and
  a third of the comparables are registered deeds with no listing behind
  them. The mechanism is the same in both repositories so that the evidence
  can accumulate on one rule rather than on two -- and on the backtest, with
  a few hundred sales on each side, it now points the same way in both.

Shared with laegenhet-2026 / hus-2026 and changed only via common/mirror.py.
"""
from common.stats import percentiles

MIN_RATIOS = 3

# Why the asking-price reading was not used. The callers turn these into
# Swedish for the report.
NO_ASKING_PRICE = "no_asking_price"
TOO_FEW_RATIOS = "too_few_ratios"
FIXED_PRICE = "fixed_price"


def ratio(final_price, asking_price):
    """A comparable's final price over its asking price, or None."""
    if not final_price or not asking_price:
        return None
    return final_price / float(asking_price)


def balanced(comparable_values, asking_values):
    """The two readings as one list in which each weighs half.

    By replication rather than a weighted percentile, so that J is still taken
    with common.stats.percentiles and nothing else -- the same device as the
    flat analysis's same-building weight.
    """
    if not asking_values:
        return list(comparable_values)
    return (list(comparable_values) * len(asking_values)
            + list(asking_values) * len(comparable_values))


def combine(comparable_values, asking_price, ratios, min_ratios=MIN_RATIOS, pooled_ratios=None,
            fixed_price=False):
    """The comparables' readings and the asking-price readings as one set.

    comparable_values are the restated amounts exactly as the caller would
    otherwise take the percentiles of them, weights and all. ratios are the
    final/asking ratios of the comparables that carry both prices.
    pooled_ratios are the same ratios over the caller's whole material in the
    same window, read when the local ones are too few. fixed_price says that
    asking_price is a developer's fixed price, which is never read.

    Returns a dict:
      values             the set J is taken over, each reading weighing half
      comparable_values  the comparables' readings alone
      asking_values      the asking-price readings (empty when not used)
      used               whether the asking-price reading entered J
      pooled             whether it was read off pooled_ratios
      reason             None when used, otherwise NO_ASKING_PRICE / FIXED_PRICE /
                         TOO_FEW_RATIOS
      n_ratios           how many comparables carried both prices
      ratio_median       their median ratio, or None
      n_pooled           how many pooled ratios there were
      pooled_median      their median ratio, or None
      comparables        (P25, median, P75) of the comparables' reading alone
      asking             (P25, median, P75) of the asking-price reading alone, or None
    """
    ratios = [q for q in ratios if q]
    pooled_ratios = [q for q in (pooled_ratios or []) if q]
    out = dict(n_ratios=len(ratios),
               ratio_median=percentiles(ratios)[1] if ratios else None,
               n_pooled=len(pooled_ratios),
               pooled_median=percentiles(pooled_ratios)[1] if pooled_ratios else None,
               comparables=percentiles(comparable_values) if comparable_values else None,
               comparable_values=list(comparable_values),
               asking=None, asking_values=[], used=False, pooled=False, reason=None)
    if not asking_price:
        out["reason"] = NO_ASKING_PRICE
    elif fixed_price:
        out["reason"] = FIXED_PRICE
    elif len(ratios) >= min_ratios:
        out["asking_values"] = [asking_price * q for q in ratios]
        out["used"] = True
    elif len(pooled_ratios) >= min_ratios:
        out["asking_values"] = [asking_price * q for q in pooled_ratios]
        out["used"] = out["pooled"] = True
    else:
        out["reason"] = TOO_FEW_RATIOS
    if out["used"]:
        out["asking"] = percentiles(out["asking_values"])
    out["values"] = balanced(comparable_values, out["asking_values"])
    return out
