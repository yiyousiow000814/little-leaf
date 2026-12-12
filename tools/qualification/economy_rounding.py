"""Exact rational merchandise quotes. Never call this on a receipt or balance."""
from dataclasses import dataclass
from fractions import Fraction
from math import ceil, floor

from .economy_progression import natural


@dataclass(frozen=True)
class Window:
    minimum: int = 1
    maximum: int = 10**9

    def accepts(self, price):
        return natural(self.minimum, 1) <= price <= natural(self.maximum, 1)


def denomination(value):
    if type(value) not in (int, Fraction) or not 0 < value <= 10**9:
        raise ValueError("invalid merchandise quote")
    for stop, step in ((100, 5), (1000, 50), (10000, 100), (100000, 500)):
        if value < stop:
            return step
    return 1000


def neighbors(value):
    step = denomination(value)
    units = Fraction(value, step)
    return sorted({max(1, n)*step for n in (floor(units), ceil(units))})


def retail(value, window=Window()):
    options = [p for p in neighbors(value) if window.accepts(p)]
    if not options:
        raise ValueError("no neighboring denomination meets economic constraints")
    # A tie favors a simpler decimal, then the more affordable choice.
    return min(options, key=lambda p: (abs(value-p), -len(str(p)) + len(str(p).rstrip("0")), p))


def seat_window(starters, five_hour_pairs, reserve=500, minutes=10):
    ceilings = [max([r["start"]] + [s[4] for s in r["samples"][:minutes]]) - reserve
                for r in starters]
    lifts = []
    for before, after in five_hour_pairs:
        if len(before["samples"]) != 300 or len(after["samples"]) != 300:
            raise ValueError("need paired five-hour controls")
        if any(before[k] != after[k] for k in ("seed", "revision")):
            raise ValueError("unmatched controls")
        def net(r):
            _, gross, paid, debt, *_ = r["samples"][-1]
            return gross - paid - debt
        lifts.append(Fraction(net(after) - net(before), 300))
    if min(lifts) <= 0:
        raise ValueError("no positive marginal return")
    return Window(ceil(max(lifts)*minutes), min(min(ceilings), floor(min(lifts)*300)))
