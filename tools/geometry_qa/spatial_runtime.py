"""Independent fixture oracles for scoped logical, access and wall observations."""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from math import isfinite
from heapq import heappop, heappush

from .spatial import Rect, segment_distance, swept_disk_clearance

CAPTURE_KIND = "godot-production-spatial-api-v1"
CAPTURE_MARKER = "GEOMETRY_SPATIAL_OBSERVATIONS "
CAPTURE_OBSERVER = "tests/geometry_qa/capture_spatial.gd"

# The starter layout's approved logical footprint is 12 x 9. The first
# west-front plot adds a 3 x 3 region without installing flooring.
STARTER = frozenset((x, z) for x in range(12) for z in range(9))
FRONT_PLOT = frozenset((x, z) for x in range(3) for z in range(9, 12))
DINING = {
    "table_set": "chair",
    "table_set_cottage": "chair",
    "table_set_retro": "chair",
    "table_set_refined": "chair",
    "table_set_legacy_bench": "bench",
}
# Rotation zero faces south in the model's x/z grid. These are literal
# fixture locations about origin (4,4), independent of the placement code.
SEAT_CELLS = ((4, 5), (3, 4), (4, 3), (5, 4))
# Reviewed one-cell purchases only. Hidden components, the included register
# and unknown future catalog definitions do not inherit either contract.
SINGLE_TILES = ("stove", "beverage", "sink", "plant",
                "lamp", "bookshelf", "record_player", "divider")
TILE_CASES = {"GEO16": ("preview", "edge", "outside", "placed", "installed", "lookup", "free"),
              "GEO18": ("staff", "guest")}


def tile_reference(kind, turn):
    # Independent row-major 3 x 3 occupancy. Body probes measure center,
    # four edges, then two corner distances against the 0.30-cell disk.
    body = [False, False, True, True, False, True, False]
    free = [i != 4 for i in range(9)]
    reserves_post = kind in ("stove", "sink")
    if reserves_post:
        # Each appliance reserves its worker's tile while keeping a single body.
        # Probe samples the 3 x 3 square row-major; the literal south, west,
        # north, east offsets come from the reviewed fixture orientation.
        free[(7, 3, 1, 5)[turn]] = False
    return {"preview": [[kind, 4, 4, turn]], "installed": [[kind, 4, 4, turn]],
            "edge": not (reserves_post and turn == 0), "outside": False, "placed": True,
            "lookup": [""] * 4 + [kind] + [""] * 4, "free": free,
            "staff": body, "guest": body.copy()}


def _same_shape(actual, expected):
    if type(actual) is not type(expected):
        return False
    return not isinstance(expected, list) or (len(actual) == len(expected) and all(
        _same_shape(a, b) for a, b in zip(actual, expected)))


# Split the west edge at the door. A segment crossing the plane of the
# wall is legal only if it misses both finite solid spans.
WEST_SPANS = (((0, 0), (0, 5)), ((0, 6), (0, 9)))
WEST_PATHS = {
    "wall_cross": ((-2, 4.5), (2, 4.5)),
    "wall_cross_reverse": ((2, 4.5), (-2, 4.5)),
    "wall_ends_before_point": ((-2, 9.2), (2, 9.2)),
    "door_cross": ((-2, 5.5), (2, 5.5)),
    "door_diagonal_into_jamb": ((-2, 3.5), (2, 6.25)),
}
PLANT_TILE = Rect((6, 4), (7, 5))
STAFF_CENTERS = {
    "plant_body_penetration": (7.29, 4.5),
    "plant_body_clear": (7.31, 4.5),
    "plant_body_corner_clear": (7.22, 5.22),
}
DIRECTION_CONSTRAINTS = {
    "door_grid": ("GEO20", False),
    "wall_grid": ("GEO20", True),
    "wall_grid_reverse": ("GEO20", True),
    **{name: ("GEO18", any(segment_distance(*path, *span) == 0 for span in WEST_SPANS))
       for name, path in WEST_PATHS.items()},
}
CLEARANCE_CONSTRAINTS = {
    "dining_unowned_seat": ("GEO16", "dining:table_set", False),
    "dining_owned_seat": ("GEO16", "dining:table_set", True),
    "dining_occupied_seat": ("GEO18", "dining:table_set", False),
    "dining_free_seat": ("GEO18", "dining:table_set", True),
    **{name: ("GEO18", "furniture:plant", swept_disk_clearance(p, p, .30, PLANT_TILE) > 0)
       for name, p in STAFF_CENTERS.items()},
    "lamp_body_overlap": ("GEO18", "furniture:lamp", False),
}
_GROUND_EPSILON = 0.00001


@dataclass(frozen=True)
class SpatialComparison:
    asset_id: str
    rule: str
    case: str
    status: str
    measured: object
    expected: object
    tolerance: float
    source_revision: str
    observation: str


def _group(value):
    return value if isinstance(value, Mapping) else {}


def _cell(cell, *, width=2):
    return (
        isinstance(cell, (list, tuple))
        and len(cell) == width
        and all(type(coordinate) is int for coordinate in cell)
    )


def _cell_array(value, *, width=2):
    return isinstance(value, list) and all(_cell(cell, width=width) for cell in value)


def _part_array(value):
    return isinstance(value, list) and all(
        isinstance(row, (list, tuple)) and len(row) == 4
        and type(row[0]) is str and _cell(row[1:], width=3)
        for row in value
    )


def _finite(value):
    try:
        return type(value) in (int, float) and isfinite(value)
    except OverflowError:
        return False


def _aperture_array(value):
    return isinstance(value, list) and all(
        isinstance(row, (tuple, list)) and len(row) == 8
        and type(row[0]) is str and all(map(_finite, row[1:]))
        for row in value
    )


def _same_apertures(observed, expected):
    return len(observed) == len(expected) and all(
        actual[0] == reference[0]
        and all(abs(a - b) <= _GROUND_EPSILON for a, b in zip(actual[1:], reference[1:]))
        for actual, reference in zip(observed, expected)
    )


def _cell_set_matches(observed, expected):
    return len(observed) == len(expected) and set(map(tuple, observed)) == set(expected)


def _route_constraint(observed, start, finish, blocked_edges):
    walkable = STARTER - {(3, 2)}
    barriers = {frozenset(edge) for edge in blocked_edges}

    def clear(a, b):
        return b in walkable and frozenset((a, b)) not in barriers

    def edges(a):
        x, y = a
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                b = x + dx, y + dy
                if b == a or not clear(a, b):
                    continue
                if dx and dy:
                    if all(clear(a, p) and clear(p, b) for p in ((x, b[1]), (b[0], y))):
                        yield b, 14
                else:
                    yield b, 10

    # Independent Dijkstra oracle. A legal tie need not choose the same parents.
    queue = [(0, start)]
    costs = {start: 0}
    while queue:
        cost, here = heappop(queue)
        if cost != costs[here]:
            continue
        if here == finish:
            break
        for there, weight in edges(here):
            if cost + weight < costs.get(there, float("inf")):
                costs[there] = cost + weight
                heappush(queue, (cost + weight, there))
    shortest = costs.get(finish)
    expectation = {"start": start, "finish": finish, "shortest_cost": shortest,
                   "both_diagonal_paths_clear": True}
    cells = list(map(tuple, observed))
    if not cells or shortest is None:
        return not cells and shortest is None, expectation
    weights = [dict(edges(a)).get(b) for a, b in zip(cells, cells[1:])]
    return (cells[0] == start and cells[-1] == finish and None not in weights
            and sum(weights) == shortest), expectation


def compare_spatial(receipt: Mapping, *, expected_source_revision: str) -> tuple[SpatialComparison, ...]:
    """Compare a pinned capture; missing or malformed evidence remains UNKNOWN."""
    claim = _group(receipt)
    source_valid = (
        claim.get("capture_kind") == CAPTURE_KIND
        and claim.get("source_revision") == expected_source_revision
        and isinstance(claim.get("godot"), str)
        and bool(claim.get("godot"))
    )
    raw = claim if source_valid else {}
    comparisons = []

    def record(asset, rule, name, value, expected, verdict, *, tolerance=0):
        status = "UNKNOWN" if verdict is None else "PASS" if verdict else "FAIL"
        comparisons.append(SpatialComparison(
            asset, rule, name, status, value, expected, tolerance, expected_source_revision,
            name if source_valid else "missing or mismatched capture provenance",
        ))

    def binary(asset, rule, name, value, expected):
        record(asset, rule, name, value, expected, value == expected if type(value) is bool else None)

    floor = _group(raw.get("floor"))
    for name, cells in (("initial_owned", STARTER), ("expanded_owned", STARTER | FRONT_PLOT)):
        observed = floor.get(name)
        expected = sorted(cells)
        valid = _cell_set_matches(observed, expected) if _cell_array(observed) else None
        record("floor:warm_oak", "GEO16", f"floor/{name}", observed, expected, valid)
    for name in ("initial_finishes", "expanded_finishes"):
        observed = floor.get(name)
        expected = sorted(f"{x},{z}" for x, z in STARTER)
        valid = None
        if isinstance(observed, list) and all(type(value) is str for value in observed):
            valid = sorted(observed) == expected
        record("floor:warm_oak", "GEO16", f"floor/{name}", observed, expected, valid)
    binary("floor:warm_oak", "GEO16", "floor/buy_front", floor.get("buy_front"), True)

    dining = _group(raw.get("dining"))
    for kind, seat in DINING.items():
        asset = f"dining:{kind}"
        for turn, (x, z) in enumerate(SEAT_CELLS):
            key = f"{kind}/{turn}"
            row = _group(dining.get(key))
            binary(asset, "GEO16", f"dining/{key}/owned_clear", row.get("owned_clear"), True)
            fields = ("preview",)
            if seat != "bench":
                binary(asset, "GEO16", f"dining/{key}/placed", row.get("placed"), True)
                fields += ("installed",)
            for field in fields:
                observed = row.get(field)
                expected = [("table", 4, 4, turn), (seat, x, z, turn)]
                valid = list(map(tuple, observed)) == expected if _part_array(observed) else None
                record(asset, "GEO16", f"dining/{key}/{field}", observed, expected, valid)

    singles = _group(raw.get("singles"))
    for kind in SINGLE_TILES:
        for turn in range(4):
            key = f"{kind}/{turn}"
            row = _group(singles.get(key))
            reference = tile_reference(kind, turn)
            for rule, fields in TILE_CASES.items():
                for field in fields:
                    actual, expected = row.get(field), reference[field]
                    verdict = actual == expected if _same_shape(actual, expected) else None
                    record(f"furniture:{kind}", rule, f"tile/{key}/{field}", actual, expected, verdict)

    clearance = _group(raw.get("clearance"))
    for name, (rule, asset, expected) in CLEARANCE_CONSTRAINTS.items():
        binary(asset, rule, f"clearance/{name}", clearance.get(name), expected)

    door = _group(raw.get("door"))
    apertures = door.get("apertures")
    expected_apertures = [("door", 0, 5, 0, 6, 0, 120, 1)]
    valid = _same_apertures(apertures, expected_apertures) if _aperture_array(apertures) else None
    record("opening:door", "GEO17", "door/apertures", apertures, expected_apertures, valid,
           tolerance=_GROUND_EPSILON)
    entrances = door.get("entrances")
    expected_entrances = [(0, 5, -1, 5)]
    valid = _cell_set_matches(entrances, expected_entrances) if _cell_array(entrances, width=4) else None
    record("opening:door", "GEO20", "door/entrances", entrances, expected_entrances, valid)
    for name, (rule, expected) in DIRECTION_CONSTRAINTS.items():
        binary("opening:door", rule, f"door/{name}", door.get(name), expected)

    routes = _group(raw.get("routes"))
    surface = routes.get("surface")
    record("floor:warm_oak", "GEO20", "routes/surface", surface, "warm_oak",
           surface == "warm_oak" if isinstance(surface, str) and surface else None)
    partition = tuple(((3, z), (4, z)) for z in range(9))
    open_partition = partition[:3] + partition[4:]
    for name, finish, walls in (
        ("detour", (7, 2), ()),
        ("blocked_target", (3, 2), ()),
        ("floor_target", (6, 2), ()),
        ("outside_target", (12, 2), ()),
        ("closed_partition", (7, 2), partition),
        ("open_partition", (7, 2), open_partition),
    ):
        observed = routes.get(name)
        measured = _cell_array(observed)
        verdict, expected = _route_constraint(observed if measured else [], (2, 2), finish, walls)
        record("floor:warm_oak", "GEO20", f"routes/{name}", observed, expected, verdict if measured else None)

    return tuple(comparisons)
