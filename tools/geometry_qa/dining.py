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


def _oak_contour():
    # Easing clips the four tips but leaves the straight runs on the tile edges.
    points = diamond(CURRENT["world_half_axes"], DINING["table"], 0)
    edge_fraction = DINING["oak_corner_ease"] / math.dist(points[0], points[1])
    contour = []
    for i, corner in enumerate(points):
        previous, following = points[i-1], points[(i+1) % 4]
        for step in range(6):
            t = step / 5
            contour.append([v + edge_fraction*((a-v)*(1-t)**2 + (b-v)*t*t)
                            for v, a, b in zip(corner, previous, following)])
    return contour


def _oak_seat(row, dx, dz, label):
    x, y = CURRENT["world_half_axes"]
    width, depth = DINING["oak_chair_top_tiles"]
    u, v = (width, depth) if dz else (depth, width)
    sx, sz = dx*DINING["oak_front_recess"]/2, dz*DINING["oak_front_recess"]/2
    _match(row["seat_center_shift"], [(sx-sz)*x, (sx+sz)*y], f"GEO16 oak lip {label}")
    return [[(a-b)*x, (a+b)*y-DINING["seat"]] for a, b in
            [(sx-u/2, sz-v/2), (sx+u/2, sz-v/2), (sx+u/2, sz+v/2), (sx-u/2, sz+v/2)]]


def square_pair(row):
    turn, top = row["turn"], row["observed_table"]
    label = f"{row['kind']}/{turn}"
    axes = CURRENT["world_half_axes"]
    local = CURRENT["furniture_half_axes"]
    height = DINING["table"]
    _match(DINING["square_tiles"], [1, 1], "approved square extent")
    oak = top["style"] == "basic"
    if oak != (row["kind"] == "table_set"):
        raise ValueError(f"Wrong square product {label}")
    corners = _oak_contour() if oak else diamond(axes, height, turn)
    _match(top["planes"], [corners], f"GEO06 drawn square {label}")
    _match(top["pick"], corners, f"GEO05 selection contour {label}")
    _match(row["service_plane_origin"], [0, -height], f"GEO02 surface {label}")
    dx, dz = [(0, 1), (-1, 0), (0, -1), (1, 0)][turn]
    if oak:
        side = DINING["oak_leg_center_tiles"]
        _match(top["oak_feet"], [[i*side, j*side] for i in (-1, 1) for j in (-1, 1)], f"GEO17 oak feet {label}")
        if "vase" in row:
            raise ValueError("Basic is served on a bare top")
        seat = _oak_seat(row, dx, dz, label)
    else:
        seat = diamond(DINING["chair_half_axes"], DINING["seat"], turn, DINING["chair_top_local"])
    _match(row["seat_top_polygon"], seat, f"GEO06 seat {label}")
    _match(row["dining_front"], [dx, dz], f"GEO16 chair {label}")
    pull = DINING["dock_tiles"]
    _match(row["dock_target_tiles"], [-dx*pull, -dz*pull], f"GEO16 dock {label}")
    margins = {}
    for item, (forward, side) in DINING["front_offsets_local"].items():
        if oak and item == "vase":
            continue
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


def dining_contract(payload, products):
    pending = {(key.split(":", 1)[1], turn) for key in products if key.startswith("dining:")
               for turn in range(4)}
    rows = []
    for row in payload["dining_planes"]:
        pair = row["kind"], row["turn"]
        if type(row["turn"]) is not int or pair not in pending:
            raise ValueError(f"Unexpected dining product or turn {pair}")
        pending.remove(pair)
        top = row["observed_table"]
        if (pair[0] == "table_set") != (top["style"] == "basic") or (
                (pair[0] == "table_set_legacy_bench") != (top["style"] == "legacy_bench")):
            raise ValueError(f"Dining variant mismatch {pair}")
        shape = DINING["style_shape"].get(top["style"])
        if shape == "square":
            rows.append(square_pair(row))
        elif shape == "round":
            _match(top["rims"][-1:], [[0, -DINING["table"], *DINING["round_radii_screen"]]], "round exemption")
        elif shape == "octagonal":
            if not any(len(face) == 8 for face in top["rounded"]):
                raise ValueError("Missing clipped corners")
        else:
            raise ValueError(f"Unclassified dining style {top['style']}")
    if pending or not rows:
        raise ValueError(f"Missing dining observations {sorted(pending)}")
    return rows
