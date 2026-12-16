# -*- coding: utf-8 -*-
"""The time factor as a price index measured from the sales themselves.

Both analyses used to bring an older comparable forward with a fixed monthly
rate written into the code: 0.6 % a month for the flats, 0.55 % for the houses,
both read once off Svensk Maklarstatistik. Such a rate can only push up. It
went on lifting every old sale by the same amount whatever the market did, so
the day prices turned it would have kept J -- and with it the maximum bid --
above what the market pays, and the further back a comparable lay, the
further above. Measured by the clients' own test (2026-12-05): in a simulated
turn from +0.5 to -1 % a month, the fixed rate left the flats' J 1.1 % over
the market on average and 2.3 % over after three months.

This module turns the material into an index instead. Each caller hands it one
point per sale -- the month of the sale and how far the sale's price sat from
its submarket's own level, on a log scale -- and gets back the level of the
market month by month: the median of every point in a trailing window of
months. A comparable is then brought to the valuation month by the change in
that level between the two months, which falls when the market falls.

Three rules carry it:

- No extrapolation. The level at a month nobody has observed is the level of
  the latest measured month before it, so a valuation made after the material
  ends stands on the last level the material shows, not on a trend projected
  over months that do not exist. The same rule fills a month with too few
  sales in the middle of the series: it takes the level before it. Before the
  first measured month it takes the first.
- A month must hold its own share. A window is a level only if it has min_n
  points and its own month at least min_n / window of them. Without the
  second condition the material's latest month -- usually only begun, two days
  of December when this was written -- made a window that was in fact the
  months before it with the oldest dropped, and the houses' level jumped 3.2 %
  on one sale.
- The window and the minimum count are the caller's. A trailing window is a
  trade between noise and lag: one month of flats moved the level by 1.5
  points from month to month for no market reason, three months registered
  barely half of a simulated fall after a quarter, and two months took three
  quarters of it at a third of the noise. The houses sell a twentieth as many
  and need three. What the caller passes as the point is also the caller's:
  for the flats the price per square metre against its pool's median is
  enough, while for the houses that measured the mix of what sold (price per
  square metre falls steeply with size and plot) and the caller passes the
  model's own residual instead.
- No smoothing beyond the window, no fitted trend. The index says what the
  material says, month by month; a level that jumps is noise the caller has
  chosen to live with in exchange for speed.

Shared with laegenhet-2026 / hus-2026 and changed only via common/mirror.py.
"""
import math

from common.stats import median


def month_of(iso):
    """'2026-10-14' -> a running month number (year * 12 + month)."""
    y, m = int(iso[:4]), int(iso[5:7])
    return y * 12 + m


def month_text(month):
    """A running month number back to '2026-10'."""
    return "%d-%02d" % ((month - 1) // 12, (month - 1) % 12 + 1)


def build(points, window, min_n):
    """{month: level} for every month with at least min_n points in its window.

    points is an iterable of (month, value), value a log-scale deviation from the
    sale's own submarket. The window is trailing: the month itself and the
    window - 1 before it. A month also needs min_n / window points of its own.
    Months that fail either are left out; level_at() fills them.
    """
    by_month = {}
    for month, value in points:
        by_month.setdefault(month, []).append(value)
    if not by_month:
        return {}
    out = {}
    for month in range(min(by_month), max(by_month) + 1):
        values = [v for m in range(month - window + 1, month + 1) for v in by_month.get(m, [])]
        if len(values) >= min_n and len(by_month.get(month, [])) * window >= min_n:
            out[month] = median(values)
    return out


def level_at(index, month):
    """The measured level at month, or the latest measured before it, or the first after it."""
    if not index:
        return None
    if month in index:
        return index[month]
    before = [m for m in index if m < month]
    return index[max(before)] if before else index[min(index)]


def factor(index, from_month, to_month):
    """How much a price from from_month is worth in to_month: exp(level change), 1.0 without an index."""
    a, b = level_at(index, from_month), level_at(index, to_month)
    if a is None or b is None:
        return 1.0
    return math.exp(b - a)


def latest(index):
    """The latest measured month, or None."""
    return max(index) if index else None
