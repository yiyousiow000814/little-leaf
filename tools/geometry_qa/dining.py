"""Dining family gates against approved plan geometry and retained seat references."""
import math

from .assembly_runtime import DINING_KINDS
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


def rotate_bench(p, turn):
    x, z = p
    for _ in range(turn):
        x, z = -z, x
    return x, z


def square_pair(row):
    turn, top = row["turn"], row["observed_table"]
    label = f"{row['kind']}/{turn}"
    axes = CURRENT["world_half_axes"]
    local = CURRENT["furniture_half_axes"]
    height = DINING["table"]
    _match(DINING["square_tiles"], [1, 1], "approved square extent")
    corners = diamond(axes, height, turn)
    if top["style"] == "basic":
        _match(top["rounded"], [[[-40, -50], [40, 22], [1280, 1152]]], f"GEO06 oak frame {label}")
    else:
        _match(top["planes"], [corners], f"GEO06 drawn square {label}")
    _match(top["pick"], diamond(axes, height, 0) if top["style"] in ("basic", "retro") else corners, f"GEO05 selection contour {label}")
    _match(row["service_plane_origin"], [0, -height], f"GEO02 surface {label}")
    seat = diamond(DINING["chair_half_axes"], DINING["seat"], turn, DINING["chair_top_local"])
    if top["style"] == "basic":
        if row["seat_basis"] == "chair":
            # The oak cushion rests .05 tile behind the pivot, independent
            # of the guest's .13-tile stance offset and the .15-tile pull.
            x, z = rotate_bench((0, .05), turn)
            ox, oy = (x-z)*axes[0], (x+z)*axes[1]
            seat = [[ox-24, oy-31], [ox+24, oy+17], [768, 768]]
        else:
            seat = [[(x-z)*34, (x+z)*17-19] for x,z in
                    (rotate_bench(p, turn) for p in ((-.435,-.275),(.435,-.275),(.435,.275),(-.435,.275)))]
    _match(row["seat_top_polygon"], seat, f"GEO06 seat {label}")
    dx, dz = [(0, 1), (-1, 0), (0, -1), (1, 0)][turn]
    _match(row["dining_front"], [dx, dz], f"GEO16 chair {label}")
    pull = .15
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


def dining_contract(payload, products):
    pending = {(key.split(":", 1)[1], turn) for key in products if key.startswith("dining:")
               for turn in range(4)}
    rows = []
    for row in payload["dining_planes"]:
        pair = row["kind"], row["turn"]
        if type(row["turn"]) is not int or pair not in pending or row["kind"] not in DINING_KINDS:
            raise ValueError(f"Unexpected dining product or turn {pair}")
        pending.remove(pair)
        top = row["observed_table"]
        variant = DINING_KINDS[row["kind"]][0]
        style = "basic" if variant in ("oak_single", "legacy_bench") else variant.removesuffix("_single")
        if (top.get("variant"), top.get("style")) != (variant, style):
            raise ValueError(f"Dining identity mismatch {pair}: expected {variant}/{style}")
        shape = "square" if style in ("basic", "retro") else DINING["style_shape"].get(style)
        if shape == "square":
            rows.append(square_pair(row))
        elif shape == "round":
            _match(top["rims"][-1:], [[0, -DINING["table"], *DINING["oak_radii_screen"]]], "round exemption")
        elif shape == "octagonal":
            if not any(len(face) == 8 for face in top["rounded"]):
                raise ValueError("Missing clipped corners")
        else:
            raise ValueError(f"Unclassified dining style {top['style']}")
    if pending or not rows:
        raise ValueError(f"Missing dining observations {sorted(pending)}")
    return rows
