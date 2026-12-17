"""Dining family gates against approved plan geometry and retained seat references."""
import math

from .master import CURRENT, _match

DINING = CURRENT["dining"]


def diamond(axes, height, turn, side=1):
    x, y = (unit * side for unit in axes)
    vertices = [[0, -y-height], [x, -height], [0, y-height], [-x, -height]]
    return vertices[turn:] + vertices[:turn]


def support_margin(center, radii):
    """Minimum slack to a tile edge in tiles, including the entire projected ellipse."""
    x, y = CURRENT["world_half_axes"]
    u, v = center[0]/x, (center[1]+DINING["table"])/y
    radius = math.hypot(radii[0]/x, radii[1]/y)/2
    return .5 - max(abs(u+v), abs(v-u))/2 - radius


def square_pair(row):
    turn, top = row["turn"], row["observed_table"]
    label = f"{row['kind']}/{turn}"
    axes = CURRENT["world_half_axes"]
    local = CURRENT["furniture_half_axes"]
    height = DINING["table"]
    _match(DINING["square_tiles"], [1, 1], "approved square extent")
    corners = diamond(axes, height, turn)
    _match(top["planes"], [corners], f"GEO06 drawn square {label}")
    _match(top["pick"], corners, f"GEO05 selection contour {label}")
    _match(row["service_plane_origin"], [0, -height], f"GEO02 surface {label}")
    seat = diamond(DINING["chair_half_axes"], DINING["seat"], turn, DINING["chair_top_local"])
    _match(row["seat_top_polygon"], seat, f"GEO06 seat {label}")
    dx, dz = [(0, 1), (-1, 0), (0, -1), (1, 0)][turn]
    _match(row["dining_front"], [dx, dz], f"GEO16 chair {label}")
    pull = DINING["dock_tiles"]
    _match(row["dock_target_tiles"], [-dx*pull, -dz*pull], f"GEO16 dock {label}")
    margins = {}
    for item, (forward, side) in DINING["front_offsets_local"].items():
        x, z = forward*dx-side*dz, forward*dz+side*dx
        _match(row[item], [(x-z)*local[0], (x+z)*local[1]-height], f"GEO05 {item} {label}")
        margins[item] = support_margin(row[item], DINING["support_radii_screen"][item])
        if margins[item] <= 0:
            raise ValueError(f"Unsupported {item} on {label}")

    # The old apron and legs stay inset. Do not turn a projected gap into a knee-volume pass.
    evidence = dict(kind=row["kind"], variant=top["variant"], turn=turn,
                    top=corners, seat=seat, margins_tiles=margins,
                    anchors={name:row[name] for name in margins}, knee_clearance="UNKNOWN")
    if top["style"] == "cottage":
        scale = (height-1)/(DINING["table_height_source"]-1)
        apron_bottom, apron_top = [1+(h-1)*scale for h in DINING["apron_source"]]
        apron = diamond(local, apron_top, turn, DINING["cottage_apron_side_local"])
        if len(top["rounded"]) < 3:
            raise ValueError(f"Missing apron {label}")
        _match(top["rounded"][2], apron, f"GEO17 inset apron {label}")
        feet = [start for start, _, width in top["supports"] if math.isclose(width, 3.8, abs_tol=1e-5)]
        expected = diamond(local, 1, turn, 2*DINING["cottage_legs_abs_local"])
        _match(feet, [expected[i] for i in (0, 1, 3, 2)], f"GEO17 inset legs {label}")
        evidence.update(apron=apron, feet=feet, apron_seat_height_delta=apron_bottom-DINING["seat"])
    return evidence



EXPECTED_TABLE_STYLE = {
    "table_set": ("oak_single", "basic"),
    "table_set_cottage": ("cottage_single", "cottage"),
    "table_set_retro": ("retro_single", "retro"),
    "table_set_refined": ("refined_single", "refined"),
    "table_set_legacy_bench": ("legacy_bench", "basic"),
}


def world_extents(points, height):
    if len(points) < 4:
        raise ValueError("Missing tabletop outline")
    x, y = CURRENT["world_half_axes"]
    coords = [((a / x + (b + height) / y) * .5, ((b + height) / y - a / x) * .5)
              for a, b in points]
    return [min(q[0] for q in coords), max(q[0] for q in coords),
            min(q[1] for q in coords), max(q[1] for q in coords)]


def square_tabletop(row):
    """Validate the independent painted outline and existing shared contact at the service plane."""
    top = row["observed_table"]
    label = f"{row['kind']}/{row['turn']}"
    identity = EXPECTED_TABLE_STYLE[row["kind"]]
    if (top["variant"], top["style"]) != identity:
        raise ValueError(f"Unexpected table identity {label}: {(top['variant'], top['style'])}")
    if any(rim[1] < -4 for rim in top["rims"]):
        raise ValueError(f"Elevated round tabletop on {label}")
    height = DINING["table"]
    _match(row["service_plane_origin"], [0, -height], f"Service plane {label}")
    expected = [-.5, .5, -.5, .5]
    shape = DINING["style_shape"].get(top["style"])
    if shape == "eased_square":
        if len(top["planes"]) != 1 or len(top["planes"][0]) != 24:
            raise ValueError(f"Missing eased four-sided oak outline {label}")
        outline = top["planes"][0]
        _match(outline, top["pick"], f"Paint and square support outline {label}")
    elif shape == "square":
        outline = diamond(CURRENT["world_half_axes"], height, row["turn"])
        _match(top["planes"], [outline], f"Drawn square {label}")
        _match(top["pick"], outline, f"Square support outline {label}")
    elif shape == "chamfered_square":
        candidates = [face for face in top["rounded"] if len(face) == 8 and
                      all(abs(a-b) < .0001 for a,b in zip(world_extents(face, height), expected))]
        if not candidates:
            raise ValueError(f"Missing full-cell chamfered square {label}")
        outline = candidates[0]
    else:
        raise ValueError(f"Unclassified square table style {label}")
    _match(world_extents(outline, height), expected, f"Painted one-cell extent {label}")
    _match(world_extents(top["pick"], height), expected, f"Contact one-cell extent {label}")
    for item in ("plate", "cup"):
        if support_margin(row[item], DINING["support_radii_screen"][item]) <= 0:
            raise ValueError(f"Unsupported {item} on {label}")


def dining_contract(payload, products):
    pending = {(key.split(":", 1)[1], turn) for key in products if key.startswith("dining:")
               for turn in range(4)}
    rows = []
    for row in payload["dining_planes"]:
        pair = row["kind"], row["turn"]
        if type(row["turn"]) is not int or pair not in pending:
            raise ValueError(f"Unexpected dining product or turn {pair}")
        pending.remove(pair)
        square_tabletop(row)
        # Retain the existing Cottage-specific service/seat/leg scope and
        # evidence count. The other checks above qualify tabletop shape only.
        if row["kind"] == "table_set_cottage":
            rows.append(square_pair(row))
    if pending or not rows:
        raise ValueError(f"Missing dining observations {sorted(pending)}")
    return rows
