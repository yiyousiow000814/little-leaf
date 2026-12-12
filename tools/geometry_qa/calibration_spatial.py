"""Independent functional clearance checks with observed geometry in named units."""
from __future__ import annotations

from collections.abc import Mapping
from math import acos, atan2, degrees, dist, hypot, sin, tau

from .anatomy import Band, JointLimit, joint_limit
from .anatomy_capture import CONTACT_PX, POSITION_PX, SOURCE_CONTACT, elbow_bend

from .kernel import point_in_polygon, signed_polygon_area
from .spatial_runtime import SpatialComparison, _finite

CAPTURE_KIND = "godot-spatial-functional-calibration-v1"
CAPTURE_MARKER = "GEOMETRY_SPATIAL_CALIBRATION "
CAPTURE_OBSERVER = "tests/geometry_qa/capture_calibration_spatial.gd"

# The starter-door contract is documented separately from legacy door widths.
DOOR_GRID_OPENING = ((0, 5), (0, 6), 0, 97)
JAMB_TESTS = {"low_touch": False, "low_clear": True, "center": True,
              "high_clear": True, "high_touch": False}
FACINGS = {"south": (False, True), "east": (False, False),
           "north": (True, False), "west": (True, True)}
FRONT_OFFSETS = ((0, 1), (-1, 0), (0, -1), (1, 0))
STATIONS = {"stove": False, "sink": False, "beverage": False,
            "counter": False, "register": True}
CONTRACTS = {
    "door": "tests/building/test_starter_door_grid.gd",
    "workface": "game/scripts/core/cafe_model.gd#workface_cell",
    "lintel": "docs/art-audio/art-scale-contact-011.md#historical-ratio-registry-observed-proposed-accepted",
}


def _group(value):
    return value if isinstance(value, Mapping) else {}


def _point(value):
    return isinstance(value, (list, tuple)) and len(value) == 2 and all(map(_finite, value))


def _bounds(ink, mirrored):
    """Conservatively bound submitted head shape against a sloped lintel line."""
    if not isinstance(ink, list) or not ink:
        return None
    # At x=0 in world coordinates, increasing z projects (-39,19.5).
    # The top of the door has screen slope -1/2 relative to its center.
    # Mirroring affects the x component of the head only.
    k = -0.5 if mirrored else 0.5
    top, lintel_support = [], []
    for feature in ink:
        if not isinstance(feature, list) or not feature:
            return None
        tag = feature[0]
        if tag == "contour" and len(feature) == 2:
            outline = feature[1]
            if not isinstance(outline, list) or len(outline) < 3 or not all(map(_point, outline)):
                return None
            # The rounded fill is bounded by the author's control polygon.
            top.append(min(y for _, y in outline))
            lintel_support.append(min(y + k * x for x, y in outline))
        elif tag == "ellipse" and len(feature) == 3 and all(map(_point, feature[1:])):
            (x, y), (rx, ry) = feature[1:]
            if min(rx, ry) <= 0:
                return None
            top.append(y - ry)
            lintel_support.append(y + k * x - hypot(ry, k * rx))
        elif tag == "stroke" and len(feature) == 4 and all(map(_point, feature[1:3])):
            (ax, ay), (bx, by), width = feature[1:]
            if not _finite(width) or width <= 0:
                return None
            top.append(min(ay, by) - width / 2)
            lintel_support.append(min(ay + k * ax, by + k * bx) - width * hypot(1, k) / 2)
        else:
            return None
    return min(top), min(lintel_support)


def compare_calibration_spatial(receipt: Mapping, *, expected_source_revision: str) -> tuple[SpatialComparison, ...]:
    """Compare scoped door and workface evidence with no new clearance standard."""
    claim = _group(receipt)
    valid_source = (claim.get("capture_kind") == CAPTURE_KIND
                    and claim.get("source_revision") == expected_source_revision
                    and isinstance(claim.get("godot"), str) and bool(claim.get("godot")))
    raw = claim if valid_source else {}
    results = []

    def emit(asset, rule, case, actual, expected, passes, source):
        status = "UNKNOWN" if passes is None else "PASS" if passes else "FAIL"
        evidence = f"{case} / {source}" if valid_source else "missing or mismatched capture provenance"
        results.append(SpatialComparison(asset, rule, case, status, actual, expected, 0,
                                         expected_source_revision, evidence))

    door = _group(raw.get("door"))
    a, b, bottom, lintel = (door.get(field) for field in ("a", "b", "bottom", "top"))
    aperture_known = _point(a) and _point(b) and _finite(bottom) and _finite(lintel)
    geom = (tuple(a), tuple(b), bottom, lintel) if aperture_known else None
    count = door.get("door_count")
    aperture_match = (
        False if type(count) is int and count != 1 else
        geom == DOOR_GRID_OPENING if aperture_known and count == 1 else None
    )
    emit("opening:door", "GEO17", "calibration/door/aperture",
         {"count": count, "opening_tiles_and_projected_px": geom},
         {"count": 1, "opening_tiles_and_projected_px": DOOR_GRID_OPENING},
         aperture_match, CONTRACTS["door"])
    observed_jamb = _group(door.get("clearance"))
    for name, expected in JAMB_TESTS.items():
        actual = observed_jamb.get(name)
        emit("opening:door", "GEO20", f"calibration/door/{name}", actual, expected,
             actual == expected if type(actual) is bool else None, CONTRACTS["door"])

    heads = _group(raw.get("heads"))
    for species in range(3):
        for facing, (rear, mirror) in FACINGS.items():
            for role in ("neutral", "chef"):
                case = f"{species}/{facing}/{role}"
                head = _group(heads.get(case))
                bounds = _bounds(head.get("ink"), mirror)
                mode = (head.get("rear"), head.get("mirrored"))
                right_mode = mode == (rear, mirror) if all(type(value) is bool for value in mode) else None
                margin = lintel + bounds[1] if bounds is not None and aperture_known else None
                measured = {"rear_and_mirror": mode, "authored_top_y_px": bounds[0] if bounds else None,
                            "projected_lintel_clearance_px": margin}
                expected = {"rear_and_mirror": (rear, mirror), "above_ground": True,
                            "minimum_projected_lintel_clearance_px": 0}
                passes = right_mode and bounds[0] < 0 and margin >= 0 if margin is not None else None
                emit(f"species:{species}", "GEO14", f"calibration/lintel/{case}", measured, expected,
                     passes, CONTRACTS["lintel"])

    station_rows = _group(raw.get("work"))
    for station, reverse in STATIONS.items():
        for turn in range(4):
            case = f"{station}/{turn}"
            row = _group(station_rows.get(case))
            dx, dz = FRONT_OFFSETS[(turn + 2 * reverse) % 4]
            expected_cell = (4 + dx, 4 + dz)
            cell, center, target, offset = (row.get(k) for k in ("cell", "center", "target", "offset"))
            center_known = all(map(_point, (cell, center, target)))
            yaw_match = (tuple(cell) == expected_cell and tuple(center) == (4.5 + dx, 4.5 + dz)
                         and tuple(target) == (4.5, 4.5)) if center_known else None
            stays = row.get("accessible")
            occupied = row.get("accessible_when_blocked")
            access_known = type(stays) is bool and type(occupied) is bool
            measured = {"cell": cell, "workface_center_tiles": center, "station_center_tiles": target,
                        "accessible": stays, "accessible_when_blocked": occupied}
            expected = {"cell": expected_cell, "workface_center_tiles": (4.5 + dx, 4.5 + dz),
                        "station_center_tiles": (4.5, 4.5), "accessible": True, "accessible_when_blocked": False}
            emit(f"furniture:{station}", "GEO20", f"calibration/workface/{case}", measured, expected,
                 yaw_match and stays and not occupied if access_known and yaw_match is not None else None,
                 CONTRACTS["workface"])

            # This is a display anchor relation. The legal/occupied placement
            # radius is not an extra margin around a stylized display docking.
            # Keep the logical work cell while moving toward its target.
            inward = -(offset[0] * dx + offset[1] * dz) if _point(offset) else None
            lateral = abs(offset[0] * dz - offset[1] * dx) if inward is not None else None
            remaining = 1 - inward if yaw_match and inward is not None else None
            passes = yaw_match and 0 < inward < 0.5 and lateral == 0 if inward is not None and yaw_match is not None else None
            emit(f"furniture:{station}", "GEO14", f"calibration/docking/{case}",
                 {"offset_tiles": offset, "distance_center_to_target_tiles": remaining,
                  "lateral_shift_tiles": lateral},
                 {"same_work_cell": True, "moves_toward_station": True},
                 passes, CONTRACTS["workface"])
        if station == "stove":
            _compare_grips(station_rows, emit)
    _compare_other_elbows(station_rows, emit)
    _compare_wash_coverage(station_rows, heads, emit)
    _compare_fallback(_group(raw.get("fallback")), emit)
    return tuple(results)


def _compare_grips(stations, emit):
    """Measure pre-transform pose coordinates, without approving joint limits."""
    for turn, (dx, dz) in enumerate(FRONT_OFFSETS):
        stove = _group(stations.get(f"stove/{turn}"))
        offset = stove.get("offset")
        samples = stove.get("grips")
        # Unmirror the painter hand into the same art plane as the pot tip.
        mirror = 1 if dz > dx else -1
        side = "near" if dx + dz > 0 else "far"
        for species in range(3):
            rest = {}
            for index, seconds in enumerate((0, .65, 1.3, 1.95, 2.6)):
                case = f"calibration/cooking/{species}/turn-{turn}/{seconds}s"
                asset = f"species:{species}"
                row = _group(samples[5 * species + index]) if isinstance(samples, list) and len(samples) == 15 else {}
                required = ("shoulder", "elbow", "hand", "solver_hand", "tip",
                            "near_hip", "near_foot", "far_hip", "far_foot")
                valid = (type(row.get("species")) is int and row["species"] == species
                         and _finite(row.get("seconds")) and row["seconds"] == seconds
                         and _point(offset) and all(_point(row.get(k)) for k in required))
                if not valid or (index and not rest):
                    emit(asset, "GEO24", case, None, "Complete ordered pose sample and rest anchors",
                         None, CAPTURE_OBSERVER)
                    continue
                shoulder, elbow, hand = (row[k] for k in ("shoulder", "elbow", "hand"))
                if not index:
                    rest = row
                passed, measured, constraint = elbow_bend(row, "cooking", side, mirror)
                emit(asset, "GEO23", case + "/bend", measured, constraint,
                     False if row.get("side") != side else passed, CAPTURE_OBSERVER)
                lengths = {"upper": dist(shoulder, elbow), "forearm": dist(elbow, hand)}
                for leg in ("near", "far"):
                    lengths[leg] = dist(row[leg + "_hip"], row[leg + "_foot"])
                expected = {"upper": 5.5, "forearm": 6.5, "near": 9.5, "far": 9.5}
                ux, uy = shoulder[0] - elbow[0], shoulder[1] - elbow[1]
                vx, vy = hand[0] - elbow[0], hand[1] - elbow[1]
                angle = degrees(atan2(abs(ux * vy - uy * vx), ux * vx + uy * vy))
                emit(asset, "GEO24", case + "/links",
                     {"lengths_px": lengths, "observed_elbow_deg": angle},
                     {"lengths_px": expected, "tolerance_px": POSITION_PX},
                     all(abs(lengths[k] - target) <= POSITION_PX for k, target in expected.items()), SOURCE_CONTACT)
                drift = max(dist(row[k], rest[k]) for k in ("near_foot", "far_foot"))
                emit(asset, "GEO28", case + "/planted", drift, {"maximum_foot_drift_px": POSITION_PX},
                     drift <= POSITION_PX, CAPTURE_OBSERVER)
                x, z = dx + offset[0], dz + offset[1]
                target = (mirror * (row["tip"][0] - 39 * (x - z)), row["tip"][1] - 19.5 * (x + z))
                radius = dist(shoulder, target)
                emit(asset, "GEO26", case + "/reach", radius,
                     {"radius_px": [1, 12], "tolerance_px": CONTACT_PX},
                     1 - CONTACT_PX <= radius <= 12 + CONTACT_PX, SOURCE_CONTACT)
                _angle(asset, case, row, (5.5, 6.5), radius, CONTACT_PX, emit)
                error = dist(hand, target)
                residual = dist(hand, row["solver_hand"])
                emit(asset, "GEO27", case + "/handle",
                     {"side": row.get("side"), "tip_error_px": error, "solver_error_px": residual},
                     {"side": side, "tip_error_below_px": CONTACT_PX, "max_solver_error_px": POSITION_PX},
                     row.get("side") == side and error < CONTACT_PX and residual <= POSITION_PX, SOURCE_CONTACT)


def _compare_other_elbows(stations, emit):
    for action, station in (("collecting_plate", "stove"), ("washing", "sink"), ("dropping_dishes", "sink")):
        for turn, (dx, dz) in enumerate(FRONT_OFFSETS):
            samples = _group(_group(stations.get(f"{station}/{turn}")).get(action))
            mirror = 1 if dz > dx else -1
            back = dx + dz > 0
            slots = ("selected",) if station == "stove" else ("near", "far")
            for species in range(3):
                for index in range(21):
                    for slot in slots:
                        key = f"{species}/{index}/{slot}"
                        row = _group(samples.get(key))
                        side = ("near" if back else "far") if slot == "selected" else slot
                        case = f"calibration/{action}/turn-{turn}/{key}/bend"
                        points = {k: row[k] for k in ("shoulder", "elbow", "hand") if _point(row.get(k))}
                        passed, measured, expected = elbow_bend(points, action, side, mirror)
                        if row and (row.get("side") != side or row.get("mirror") != mirror
                                    or row.get("back") is not back):
                            measured = {"pose": measured, "captured": dict(row)}
                            expected["back"] = back
                            passed = False
                        emit(f"species:{species}", "GEO23", case, measured, expected, passed, CAPTURE_OBSERVER)
                        asset = f"species:{species}"
                        prefix = case.removesuffix("/bend")
                        links = (5.5, 6.5) if station == "stove" else (5.25, 5.25)
                        _links(asset, prefix, points, links, emit)
                        if action == "collecting_plate" and index == 13:  # Ownership phase .65
                            _contact(asset, prefix, row, "grip", links, emit)
                        if action == "washing" and 3 <= index <= 17 and side == ("near" if back else "far"):
                            # Active scrub and rinse (.8–18.7 s), before lowering starts.
                            _contact(asset, prefix, row, "scrub", links, emit)


def _angle(asset, case, row, links, radius, allowance, emit):
    """Law of cosines from a separate action target, never the observed elbow.

    These are projected kinematic limits, not approval of anatomical proportions.
    Widen in distance space first, especially near full extension.
    """
    expected = {"target_radius_px": radius, "allowance_px": allowance, "links_px": links}
    if radius is None or not all(_point(row.get(k)) for k in ("shoulder", "elbow", "hand")):
        emit(asset, "GEO23", case + "/angle", None, expected, None, CAPTURE_OBSERVER)
        return
    a, b = links
    low = max(abs(a - b), radius - allowance)
    high = min(a + b, radius + allowance)
    if low > high:
        emit(asset, "GEO23", case + "/angle", "unreachable target", expected, False, CAPTURE_OBSERVER)
        return

    def angle(r):
        return acos(max(-1, min(1, (a*a + b*b - r*r) / (2*a*b))))

    band = Band(angle(low), angle(high))
    expected["angle_rad"] = [band.minimum, band.maximum]
    check = joint_limit(row, JointLimit("shoulder", "elbow", "hand", band),
                        length_tolerance=POSITION_PX, angle_tolerance=1e-6)
    emit(asset, "GEO23", case + "/angle", check.measured, expected, check.passed, CAPTURE_OBSERVER)


def _links(asset, case, points, links, emit):
    lengths = None
    if all(_point(points.get(k)) for k in ("shoulder", "elbow", "hand")):
        lengths = (dist(points["shoulder"], points["elbow"]), dist(points["elbow"], points["hand"]))
    emit(asset, "GEO24", case + "/links", lengths, {"links_px": links, "tolerance_px": POSITION_PX},
         None if lengths is None else all(abs(a - b) <= POSITION_PX for a, b in zip(lengths, links)),
         CAPTURE_OBSERVER)


def _contact(asset, case, row, target, links, emit):
    # Compare with the furniture or dish trajectory supplied to the painter.
    pairs = [("hand", target)]
    if target == "grip":
        pairs.append(("plate", "plate_target"))
    errors = {end: dist(row[end], row[aim]) for end, aim in pairs
              if _point(row.get(end)) and _point(row.get(aim))}
    emit(asset, "GEO27", case + "/" + target, errors, {"maximum_error_px": POSITION_PX},
         None if len(errors) != len(pairs) else max(errors.values()) <= POSITION_PX, CAPTURE_OBSERVER)
    radius = dist(row["shoulder"], row[target]) if all(_point(row.get(k)) for k in ("shoulder", target)) else None
    _angle(asset, case, row, links, radius, POSITION_PX, emit)


def _compare_fallback(samples, emit):
    # Independent trajectory from the 2.6 s gentle stroke contract. The
    # shoulder-hand chord oscillates +/- .20 around two distinct rest reaches.
    for facing, (back, mirrored) in FACINGS.items():
        mirror = -1 if mirrored else 1
        for mode, reach, pan_y in (("untargeted", 8.5, -28), ("default", 10.5, -36)):
            for species in range(3):
                asset = f"species:{species}"
                for index in range(21):
                    key = f"{facing}/{mode}/{species}/{index}"
                    case = f"calibration/cooking_fallback/{key}"
                    row = _group(samples.get(key))
                    seconds = 2.6 * index / 20
                    x = min(1, seconds / .4)
                    wave = sin(tau * index / 20) * x*x * (3 - 2*x)
                    points = {k: row[k] for k in ("shoulder", "elbow", "hand") if _point(row.get(k))}
                    passed, measured, expected = elbow_bend(points, "cooking_fallback", "near", mirror)
                    expected.update(back=back, seconds=seconds)
                    if row and (row.get("mirror") != mirror or row.get("back") is not back
                                or row.get("side") != "near" or not _finite(row.get("seconds"))
                                or abs(row["seconds"] - seconds) > 1e-6):
                        measured = {"pose": measured, "captured": dict(row)}
                        passed = False
                    emit(asset, "GEO23", case + "/bend", measured, expected, passed, CAPTURE_OBSERVER)
                    _links(asset, case, points, (5.5, 6.5), emit)
                    _angle(asset, case, points, (5.5, 6.5), reach + .20 * wave, POSITION_PX, emit)
                    tip_y = pan_y + .45 + .28 * wave
                    errors = None
                    if len(points) == 3 and _point(row.get("contact")) and _point(row.get("wrist")):
                        hand, elbow = row["hand"], row["elbow"]
                        wrist = [h + (e - h) * 2 / 6.5 for h, e in zip(hand, elbow)]
                        errors = {"wrist_px": dist(wrist, row["wrist"]), "tip_y_px": abs(row["contact"][1] - tip_y)}
                    emit(asset, "GEO27", case + "/spatula", errors, {"maximum_error_px": POSITION_PX},
                         None if errors is None else max(errors.values()) <= POSITION_PX, CAPTURE_OBSERVER)


def _compare_wash_coverage(stations, heads, emit):
    # #536. The raised plate is stationary until lowering starts. Check paw
    # centers against the independently painted rim. Head proximity is an
    # observation only: overlap in projection says nothing about pixel order.
    for turn, facing in enumerate(("north", "east", "south", "west")):
        station = _group(stations.get(f"sink/{turn}"))
        rim = station.get("lifted_rim")
        samples = _group(station.get("washing"))
        valid = (isinstance(rim, list) and len(rim) >= 3 and all(map(_point, rim))
                 and abs(signed_polygon_area(rim)) > POSITION_PX)
        for species in range(3):
            ink = _group(heads.get(f"{species}/{facing}/neutral")).get("ink")
            ellipses = [] if _bounds(ink, FACINGS[facing][1]) is None else [
                (shape[1], shape[2]) for shape in ink if shape[0] == "ellipse" and min(shape[2]) > 0
            ]
            hands = [_group(samples.get(f"{species}/{index}/{side}")).get("hand")
                     for index in range(3, 18) for side in ("near", "far")]
            result = passed = None
            if valid and ellipses and all(map(_point, hands)):
                (cx, cy), (rx, ry) = max(ellipses, key=lambda pair: pair[1][0] * pair[1][1])
                outside = [i for i, p in enumerate(hands) if not point_in_polygon(p, rim)]
                result = {
                    "outside_hand_indices_near_then_far": outside,
                    "rim_vertices": len(rim),
                    "observed_rim_vertices_inside_primary_head_ellipse": sum(
                        ((x - cx)/rx)**2 + ((y - cy)/ry)**2 <= 1 for x, y in rim),
                }
                passed = not outside
            emit(f"species:{species}", "GEO27", f"calibration/washing/turn-{turn}/{species}/lifted-rim",
                 result, {"hand_centers_inside_rim": 30, "head_overlap": "visual review only"},
                 passed, CAPTURE_OBSERVER)
