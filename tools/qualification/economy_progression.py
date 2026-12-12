"""Offline policy evaluator for ordered model observations, never a save writer."""
from dataclasses import dataclass, field
from bisect import bisect_right


def natural(n, minimum=0):
    if type(n) is not int or not minimum <= n <= 2**53 - 1:
        raise ValueError("invalid exact integer")
    return n


@dataclass(frozen=True)
class Goal:
    name: str
    level: int
    price: int = 0
    requires: tuple[str, ...] = ()
    capabilities: tuple[str, ...] = ()
    ingredients: tuple[str, ...] = ()

    def availability(self, level, wallet, owned, capabilities, mastered):
        unlocked = self.name in owned or level >= self.level and set(self.requires) <= owned
        usable = set(self.capabilities) <= capabilities and set(self.ingredients) <= mastered
        return unlocked, self.name in owned or wallet >= self.price, usable


def validate(curve, goals):
    if not curve or curve[0] != 0 or sorted(set(curve)) != list(curve):
        raise ValueError("threshold order")
    for n in curve:
        natural(n)
    names = {g.name for g in goals}
    if len(names) != len(goals) or {g.level for g in goals} != set(range(1, len(curve)+1)):
        raise ValueError("duplicate or empty milestone")
    levels = {g.name: g.level for g in goals}
    for g in goals:
        natural(g.price)
        natural(g.level, 1)
        if any(levels.get(key, g.level+1) > g.level for key in g.requires):
            raise ValueError("missing or later milestone prerequisite")
        if g.ingredients and g.level != 1:
            raise ValueError("recipe double gate")
    available = {g.name for g in goals if g.level == 1 and not (
        g.requires or g.price or g.capabilities or g.ingredients)}
    if "starter" not in available:
        raise ValueError("no free starter")
    while names != available:
        ready = {g.name for g in goals if set(g.requires) <= available} - available
        if not ready:
            raise ValueError("missing or circular prerequisite")
        available |= ready


@dataclass
class Progress:
    # Migration fence excludes historical IDs, including unpaid pre-policy orders.
    first_id: int
    xp: int = 0
    pending: dict[int, int] = field(default_factory=dict)
    seen: set[int] = field(default_factory=set)

    def __post_init__(self):
        natural(self.first_id, 1)
        natural(self.xp)
        for key in self.seen | self.pending.keys():
            natural(key, self.first_id)
        if not self.pending.keys() <= self.seen:
            raise ValueError("unknown snapshot")
        for reward in self.pending.values():
            natural(reward, 1)

    def observe_order(self, key, reward):
        natural(key, 1)
        natural(reward, 1)
        if key >= self.first_id and key not in self.seen:
            self.pending[key] = reward
            self.seen.add(key)

    def finish(self, key, event):
        natural(key, 1)
        if event == "cancel":
            self.pending.pop(key, None)
        if event != "meal_completed" or key not in self.pending:
            return 0
        self.xp = natural(self.xp + self.pending[key])
        return self.pending.pop(key)

    def level(self, curve):
        return bisect_right(curve, self.xp)

    def snapshot(self):
        return [self.first_id, self.xp, sorted(self.seen), sorted(self.pending.items())]

    @classmethod
    def restore(cls, data):
        fence, xp, seen, pending = data
        if len(set(seen)) != len(seen) or len(dict(pending)) != len(pending):
            raise ValueError("duplicate IDs")
        return cls(fence, xp, dict(pending), set(seen))
