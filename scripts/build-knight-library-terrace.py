# SPDX-License-Identifier: Apache-2.0
"""Build the complete Knight Library north terrace and its two doorways."""

import argparse
from importlib import import_module
import json
from math import cos, radians, sin, tau
from pathlib import Path

import numpy as np
from shapely import get_parts
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
import trimesh

plaza = import_module("build-knight-north-plaza")
site = plaza.site
furnishings = import_module("build-pilot-furnishings")
PACKAGE = "knight-library-terrace-review"
BUILDING = "roof-6684e091"
SHOULDERS = "knight-upper-terrace-side-returns"
DOORS = "knight-upper-terrace-bronze-doors"
LANTERNS = "knight-north-entry-lanterns"
UPPER_RAILS = "knight-upper-terrace-center-rails"
INSCRIPTIONS = "knight-north-entry-inscriptions"
PORTAL_FITTINGS = "knight-north-portal-bronze-fittings"
OPAL_GARDEN = "knight-opal-whiteley-garden"
EAST_GARDEN_FURNITURE = "knight-east-garden-furniture"
RAIL_HALF_WIDTH = 0.055
DOOR_CLEAR_HALF_WIDTH = 1.524


def footprint(flight):
    east, north = flight["center_enu_m"]
    half = flight["stair_width_m"] / 2
    return box(east - half, north - 0.055, east + half, flight["foot_north_m"])


def paving_footprint(spec, terrace):
    pieces = [plaza.paving_footprint(spec)]
    for flight, lower in zip(
        terrace["flights"], spec["lower_terrace_stairs"]["flights"], strict=True
    ):
        west, prior, east, _ = plaza.stair_footprint(lower).bounds
        foot = flight["foot_north_m"]
        if foot < prior:
            pieces.append(box(west, foot, east, prior))
        pieces.append(footprint(flight))
    lantern_piers = unary_union(
        [pier_outline(row) for row in terrace.get("entrance_lanterns", [])]
    )
    rail_envelopes = unary_union(
        [
            rail_outline(flight)
            for flight in terrace["flights"]
            if "center_rail" in flight
        ]
    )
    if garden := terrace.get("opal_whiteley_site"):
        pieces.append(opal_footprint(garden)[0])
    return unary_union(pieces).difference(lantern_piers.union(rail_envelopes))


def opal_footprint(spec):
    center = Point(*spec["center_enu_m"])
    bed = center.buffer(spec["bed_radius_m"], quad_segs=16)
    apron = center.buffer(spec["apron_radius_m"], quad_segs=16)
    paths = Polygon(spec["approach_outline_enu_m"]).union(apron).difference(bed)
    return paths, bed


def pier_outline(row):
    e, n = row["center_enu_m"]
    w, d = row["pier_size_m"]
    return box(e - w / 2, n - d / 2, e + w / 2, n + d / 2)


def rail_outline(flight):
    east = flight["center_enu_m"][0]
    rail = flight["center_rail"]
    return box(
        east - RAIL_HALF_WIDTH,
        flight["top_north_m"] - rail["landing_extension_m"] - rail["tube_radius_m"],
        east + RAIL_HALF_WIDTH,
        flight["foot_north_m"] + rail["toe_extension_m"] + rail["tube_radius_m"],
    )


def clip_plane(polygon, axis, split, sign):
    offsets = sign * (polygon[:, axis] - split)
    result = []
    for i, current in enumerate(polygon):
        previous = polygon[i - 1]
        a, b = offsets[i - 1], offsets[i]
        if (a < 0 < b) or (a > 0 > b):
            result.append(previous + (current - previous) * (a / (a - b)))
        if b >= 0:
            result.append(current)
    return np.asarray(result)


def subtract_opening(polygon, bounds):
    for axis, (lo, hi) in enumerate(zip(*bounds, strict=True)):
        for split, sign in ((lo, 1), (hi, -1)):
            outside = clip_plane(polygon, axis, split, -sign)
            for j in range(1, len(outside) - 1):
                face = outside[[0, j, j + 1]]
                a, b, c = face[:, :3]
                if np.linalg.norm(np.cross(b - a, c - a)) > 1e-9:
                    yield face
            polygon = clip_plane(polygon, axis, split, sign)
            if len(polygon) < 3:
                return


def mesh_with_colors(vertices, faces, colors, normals=None):
    mesh = trimesh.Trimesh(vertices, faces, vertex_normals=normals, process=False)
    mesh.visual.vertex_colors = colors
    return mesh


def source_colors(mesh):
    return mesh.visual.vertex_attributes["color"]


def replace_facade(mesh, flights, pilot, lanterns):
    original = np.ones(len(mesh.faces), dtype=bool)
    cut = next(cut for cut in pilot["cuts"] if cut["target"] == BUILDING)
    assert len(mesh.vertices) == cut["vertices"] and len(mesh.faces) == cut["triangles"]
    for slot, vertex, position in cut["anchors"]:
        assert mesh.faces.ravel()[slot] == vertex
        assert np.array_equal(mesh.vertices[vertex], position)
    for lo, hi in cut["spans"]:
        original[lo:hi] = False
    retired = int((~original).sum())

    triangles = mesh.triangles
    retired_lanterns = {}
    for row in lanterns:
        lo, hi = row["legacy_bounds_xyz_m"]
        mask = (triangles.min(axis=1) >= lo).all(axis=1)
        mask &= (triangles.max(axis=1) <= hi).all(axis=1)
        assert not (mask & ~original).any()
        count = int(mask.sum())
        assert count == row["legacy_triangles"], (row["id"], count)
        original[mask] = False
        retired_lanterns[row["id"]] = count
    retired_inscription_proxies = {}
    for flight in flights:
        plaque = flight.get("inscription")
        if plaque is None:
            continue
        e, n = flight["center_enu_m"]
        y = flight["threshold_y_m"]
        low, high = (e - 2.20, y + 3.55, -n - 0.72), (e + 2.0, y + 4.04, -n - 0.35)
        mask = (triangles.min(axis=1) >= low).all(axis=1)
        mask &= (triangles.max(axis=1) <= high).all(axis=1)
        count = int(mask.sum())
        assert count == plaque["legacy_proxy_triangles"] and original[mask].all()
        original[mask] = False
        retired_inscription_proxies[flight["id"]] = count
    colors = source_colors(mesh)
    normals = mesh.vertex_normals
    split = []
    for flight in flights:
        east, north = flight["center_enu_m"]
        y = flight["threshold_y_m"]
        low = np.array([east - 1.72, y - 0.015, -north - 0.82])
        high = np.array([east + 1.72, y + 3.20, -north + 0.22])
        change = original & (triangles.max(axis=1) >= low).all(axis=1)
        change &= (triangles.min(axis=1) <= high).all(axis=1)
        for i in np.flatnonzero(change):
            face = mesh.faces[i]
            attributes = np.column_stack([triangles[i], colors[face], normals[face]])
            split.extend(subtract_opening(attributes, (low, high)))
        original[change] = False
    faces = mesh.faces[original]
    split = np.asarray(split).reshape(-1, 10)
    vertices = np.vstack([mesh.vertices, split[:, :3]])
    split_faces = np.arange(len(mesh.vertices), len(vertices)).reshape(-1, 3)
    replacement = mesh_with_colors(
        vertices,
        np.vstack([faces, split_faces]),
        np.vstack([colors, split[:, 3:7].round().astype("uint8")]),
        np.vstack([normals, split[:, 7:]]),
    )
    return replacement, {
        "retired_source_stair_faces": retired,
        "retired_source_lantern_faces": retired_lanterns,
        "retired_inscription_proxies": retired_inscription_proxies,
        "retained_facade_faces": len(faces),
    }


def linearize(mesh):
    colors = mesh.visual.vertex_colors.copy()
    srgb = colors[:, :3] / 255
    linear = np.where(srgb <= 0.04045, srgb / 12.92, ((srgb + 0.055) / 1.055) ** 2.4)
    colors[:, :3] = (linear * 255).round().astype(np.uint8)
    mesh.visual.vertex_colors = colors
    return mesh


def upper_terrace(ground, shoulders, doors, rails, flight, lower, field):
    west, _, east, lower_n = plaza.stair_footprint(lower).bounds
    meeting_n = lower_n - lower["treads"] * lower["tread_depth_m"]
    foot = flight["foot_north_m"]
    top = flight["top_north_m"]
    door_e, door_n = flight["center_enu_m"]
    start, finish = flight["intermediate_y_m"], flight["threshold_y_m"]
    risers = flight["risers"]
    rise, pitch = (finish - start) / risers, (foot - top) / risers
    assert 0.13 <= rise <= 0.18 and 0.30 <= pitch <= 0.41
    x0, _, x1, _ = footprint(flight).bounds
    floor_depth = 5.3

    def lower_height(e):
        left = site.ground_height(field, west, lower_n) + plaza.APRON_LIFT
        right = site.ground_height(field, east, lower_n) + plaza.APRON_LIFT
        return (
            left
            + (right - left) * (e - west) / (east - west)
            + lower["treads"] * lower["riser_m"]
        )

    def middle_grade(e, n):
        phase = (meeting_n - n) / (meeting_n - foot)
        prior = lower_height(e)
        return prior + phase * (start - prior)

    site.landscape.top_surface(
        ground,
        box(west, foot, east, meeting_n),
        middle_grade,
        plaza.CONCRETE,
        cell=0.28,
    )
    for i in range(risers):
        leading = foot - i * pitch
        height = start + (i + 1) * rise
        site.solid(
            ground,
            box(x0, leading - pitch, x1, leading),
            floor_depth,
            height,
            plaza.STAIR_COPING,
        )
        for low, high in ((x0 - 0.23, x0), (x1, x1 + 0.23)):
            site.solid(
                shoulders,
                box(low, leading - pitch, high, leading),
                floor_depth,
                height + 0.18,
                plaza.COPING,
            )
    site.solid(
        ground, box(x0, door_n - 0.055, x1, top), floor_depth, finish, plaza.CONCRETE
    )

    setback = flight.get("portal_fitting", {}).get("leaf_setback_m", 0.0)
    trim_n = door_n + 0.12 - setback / 2
    trim_depth = 0.21 + setback
    for side in (-1, 1):
        x = door_e + side * (DOOR_CLEAR_HALF_WIDTH + 0.14)
        site.flat_box(
            doors, x, trim_n, 0.28, trim_depth, finish, finish + 3.22, plaza.COPING
        )
    site.flat_box(
        doors,
        door_e,
        trim_n,
        3.60,
        trim_depth,
        finish + 3.06,
        finish + 3.36,
        plaza.COPING,
    )
    if setback:
        # The stone recess floor meets the unchanged route landing at the façade.
        floor_front, floor_back = door_n - 0.055, door_n - setback - 0.023
        site.flat_box(
            doors,
            door_e,
            (floor_front + floor_back) / 2,
            2 * DOOR_CLEAR_HALF_WIDTH,
            floor_front - floor_back,
            finish - 0.035,
            finish,
            plaza.CONCRETE,
        )
    leaf_n = door_n - setback
    bronze = (83, 77, 60)
    for side in (-1, 1):
        x = door_e + side * 0.77
        site.flat_box(
            doors,
            x,
            leaf_n + 0.14,
            1.505,
            0.09,
            finish + 0.075,
            finish + 3.05,
            (52, 78, 66),
        )
        for dx in (-0.64, -0.29, 0, 0.29, 0.64):
            site.flat_box(
                doors,
                x + dx,
                leaf_n + 0.199,
                0.039,
                0.028,
                finish + 0.12,
                finish + 3,
                bronze,
            )
        for dy in (0.31, 1.12, 2.13, 2.89):
            site.flat_box(
                doors,
                x,
                leaf_n + 0.20,
                1.505,
                0.029,
                finish + dy,
                finish + dy + 0.045,
                bronze,
            )
    blockers = [
        box(x0 - 0.23, top, x0, foot).bounds,
        box(x1, top, x1 + 0.23, foot).bounds,
    ]
    if "center_rail" in flight:
        upper_rail(rails, flight, middle_grade)
        blockers.append(rail_outline(flight).bounds)
    return blockers


def upper_rail(parts, flight, middle_grade):
    e = flight["center_enu_m"][0]
    rail = flight["center_rail"]
    foot, top = (flight[key] for key in ("foot_north_m", "top_north_m"))
    north_end = foot + rail["toe_extension_m"]
    south_end = top - rail["landing_extension_m"]
    first_support, last_support = north_end - 0.08, south_end + 0.08
    lower = middle_grade(e, first_support)
    upper = flight["threshold_y_m"]
    height, radius = rail["handrail_height_m"], rail["tube_radius_m"]
    low, high = lower + height, upper + height
    color = (52, 57, 55)
    tube = [
        (e, north_end, low - 0.05),
        (e, first_support, low),
        (e, foot, low),
        (e, top, high),
        (e, last_support, high),
        (e, south_end, high - 0.05),
    ]
    for a, b in zip(tube, tube[1:]):
        site.cylinder_between(parts, a, b, radius, color)
    for joint in tube:
        site.orb(parts, joint, (radius, radius, radius), color, subdivisions=1)
    for station, floor in ((first_support, lower), (last_support, upper)):
        site.cylinder_between(
            parts,
            (e, station, floor - 0.005),
            (e, station, floor + height),
            0.020,
            color,
        )
        site.flat_box(parts, e, station, 0.10, 0.10, floor, floor + 0.023, color)


def inscription_letters(spec, stroke_radius=0.008):
    strokes = []
    for line in spec["lines"]:
        title, width = line["text"], line["width_m"]
        glyph = width / (1 + (len(title) - 1) * 1.35)
        for i, letter in enumerate(title):
            if letter == " ":
                continue
            left = -width / 2 + i * glyph * 1.35
            for path in site.GLYPHS[letter]:
                stroke = LineString(
                    [
                        (
                            left + u * glyph,
                            line["baseline_m"] + v * spec["glyph_height_m"],
                        )
                        for u, v in path
                    ]
                )
                strokes.append(
                    stroke.buffer(stroke_radius, cap_style="flat", join_style="bevel")
                )
    return unary_union(strokes)


def entrance_inscription(parts, flight):
    spec = flight["inscription"]
    w, h = spec["width_m"] / 2, spec["height_m"] / 2
    plaque = box(-w, -h, w, h)
    face = plaque.buffer(-0.042, join_style="mitre")
    panel = face.buffer(-0.086, join_style="mitre")
    letters = inscription_letters(spec)
    assert panel.covers(letters)
    stone = (181, 150, 123)
    local = []
    site.solid(local, plaque, -0.045, 0.013, stone)
    site.solid(local, plaque.difference(face), 0.013, 0.037, (166, 133, 107))
    site.solid(local, face.difference(panel), 0.013, 0.030, (158, 123, 98))
    for shape in get_parts(panel.difference(letters)):
        site.solid(local, shape, 0.013, 0.043, (185, 155, 132))
    for shape in get_parts(letters):
        site.solid(local, shape, 0.013, 0.031, (103, 78, 64))
    for side in (-1, 1):
        for i in range(23):
            x = (i - 11) * (w - 0.19) / 11
            y = side * (h - 0.079)
            steps = LineString(
                [
                    (x - 0.055, y),
                    (x, y),
                    (x, y - 0.029 * side),
                    (x + 0.067, y - 0.029 * side),
                ]
            )
            site.solid(
                local,
                steps.buffer(0.009, cap_style="flat", join_style="mitre"),
                0.029,
                0.044,
                stone,
            )
        for i in (-1, 0, 1):
            x, y = side * (w - 0.078), i * 0.15
            steps = LineString(
                [
                    (x, y - 0.054),
                    (x, y),
                    (x - 0.029 * side, y),
                    (x - 0.029 * side, y + 0.063),
                ]
            )
            site.solid(
                local,
                steps.buffer(0.009, cap_style="flat", join_style="mitre"),
                0.029,
                0.044,
                stone,
            )
        if "rosette_offset_m" in spec:
            x = side * spec["rosette_offset_m"]
            petals = unary_union(
                [Point(x, 0).buffer(0.053, quad_segs=4)]
                + [
                    Point(x + dx, dy).buffer(0.046, quad_segs=4)
                    for dx, dy in ((0.063, 0), (0, 0.063), (-0.063, 0), (0, -0.063))
                ]
            )
            assert panel.covers(petals) and not petals.intersects(letters)
            site.solid(local, petals, 0.041, 0.054, (161, 129, 105))
            site.solid(
                local, Point(x, 0).buffer(0.026, quad_segs=5), 0.052, 0.065, stone
            )
    e, n = flight["center_enu_m"]
    y = flight["threshold_y_m"] + spec["bottom_above_threshold_m"] + h
    transform = np.array([[-1, 0, 0, e], [0, 0, -1, y], [0, -1, 0, -n], [0, 0, 0, 1]])
    for mesh in local:
        mesh.apply_transform(transform)
    parts.extend(local)


def portal_fitting(parts, flight):
    spec = flight["portal_fitting"]
    w, h = spec["width_m"] / 2, spec["height_m"] / 2
    bronze, patina = (110, 96, 72), (66, 70, 62)
    letter_color = (160, 140, 104)
    casing = box(-w, -h, w, h)
    local = []
    site.solid(local, casing, -0.010, 0.008, patina)
    site.solid(
        local,
        casing.difference(casing.buffer(-0.019, join_style="mitre")),
        0.007,
        0.018,
        bronze,
    )
    # The inset carries a replaceable schedule. Its fixed frame is the feature.
    window = box(-w + 0.033, -0.079, w - 0.033, 0.066)
    site.solid(
        local,
        window.buffer(0.009, join_style="mitre").difference(window),
        0.007,
        0.017,
        bronze,
    )
    site.solid(local, window, 0.007, 0.012, (123, 122, 104))
    hatch = box(-0.097, -h + 0.022, 0.097, -0.099)
    site.solid(local, hatch, 0.007, 0.014, (77, 75, 61))
    for y, width in ((0.073, 0.011), (-0.092, 0.012)):
        site.solid(
            local,
            box(-w + 0.017, y - width / 2, w - 0.017, y + width / 2),
            0.007,
            0.020,
            bronze,
        )
    captions = {
        "glyph_height_m": 0.019,
        "lines": [
            {"text": "UNIVERSITY OF", "width_m": 0.30, "baseline_m": 0.194},
            {"text": "OREGON", "width_m": 0.164, "baseline_m": 0.153},
            {"text": "LIBRARY", "width_m": 0.133, "baseline_m": 0.111},
            {"text": "HOURS", "width_m": 0.094, "baseline_m": 0.086},
            {"text": "BOOK", "width_m": 0.077, "baseline_m": -0.193},
            {"text": "DEPOSIT", "width_m": 0.117, "baseline_m": -0.226},
        ],
    }
    letters = inscription_letters(captions, stroke_radius=0.00135)
    for shape in get_parts(letters):
        base = 0.013 if shape.centroid.y < 0 else 0.007
        site.solid(local, shape, base, base + 0.0045, letter_color)
    arrow = Polygon(
        [
            (-0.007, -0.163),
            (0.007, -0.163),
            (0.007, -0.145),
            (0.016, -0.145),
            (0, -0.128),
            (-0.016, -0.145),
            (-0.007, -0.145),
        ]
    )
    site.solid(local, arrow, 0.013, 0.018, bronze)
    site.cylinder_between(
        local, (-0.089, -0.103, 0.024), (0.089, -0.103, 0.024), 0.009, bronze
    )
    for side in (-1, 1):
        x = side * 0.083
        site.solid(
            local, box(x - 0.008, -0.112, x + 0.008, -0.094), 0.013, 0.025, bronze
        )
        for offset in (-0.013, 0, 0.013):
            x = side * 0.143 + offset
            site.solid(
                local, Point(x, 0.099).buffer(0.016, quad_segs=5), 0.010, 0.030, bronze
            )
            strokes = LineString(
                [
                    (x + 0.0028 * np.sin(i * np.pi / 3), -0.112 - i * 0.016)
                    for i in range(10)
                ]
            )
            site.solid(
                local,
                strokes.buffer(0.0017, cap_style="flat", join_style="bevel"),
                0.007,
                0.014,
                bronze,
            )
        for y in (-h + 0.011, 0, h - 0.011):
            site.solid(
                local,
                Point(side * (w - 0.010), y).buffer(0.005, quad_segs=2),
                0.017,
                0.022,
                letter_color,
            )
    e, n = flight["center_enu_m"]
    y = flight["threshold_y_m"] + spec["center_above_threshold_m"]
    side = 1 if spec["reveal_side"] == "east" else -1
    center_x = e + side * DOOR_CLEAR_HALF_WIDTH
    center_z = -n + spec["center_behind_wall_m"]
    transform = np.array(
        [[0, -side, 0, center_x], [0, 0, -1, y], [side, 0, 0, center_z], [0, 0, 0, 1]]
    )
    for mesh in local:
        mesh.apply_transform(transform)
    parts.extend(local)


def entrance_lantern(parts, row, field):
    e, n = row["center_enu_m"]
    cap = row["coping_top_y_m"]
    pier = pier_outline(row)
    brick = (126, 79, 58)
    joint = (167, 130, 106)
    stone = (165, 143, 121)
    bronze = (65, 65, 53)
    bronze_edge = (105, 96, 75)
    glass = (188, 211, 191)
    footing = (
        min(site.ground_height(field, x, y) for x, y in pier.exterior.coords) - 0.08
    )
    site.solid(parts, pier, footing, cap - 0.20, brick)
    band = pier.buffer(0.0015, join_style="mitre").difference(
        pier.buffer(-0.004, join_style="mitre")
    )
    for height in np.arange(cap - 0.265, footing + 0.03, -0.083):
        site.solid(parts, band, height, height + 0.008, joint)
    site.solid(
        parts, pier.buffer(0.018, join_style="mitre"), cap - 0.20, cap - 0.14, stone
    )
    site.solid(
        parts,
        pier.buffer(0.025, join_style="mitre"),
        cap - 0.14,
        cap - 0.036,
        (178, 152, 125),
    )
    site.solid(parts, pier, cap - 0.036, cap, plaza.COPING)

    site.flat_box(parts, e, n, 0.58, 0.51, cap, cap + 0.055, bronze)
    site.flat_box(parts, e, n, 0.52, 0.46, cap + 0.055, cap + 0.13, bronze_edge)
    for side in (-1, 1):
        site.flat_box(
            parts, e, n + side * 0.218, 0.405, 0.031, cap + 0.18, cap + 0.75, glass
        )
        site.flat_box(
            parts, e + side * 0.244, n, 0.031, 0.36, cap + 0.18, cap + 0.75, glass
        )
        for offset in (-0.231, 0.231):
            site.flat_box(
                parts,
                e + offset,
                n + side * 0.191,
                0.054,
                0.076,
                cap + 0.12,
                cap + 0.82,
                bronze,
            )
            site.flat_box(
                parts,
                e + side * 0.258,
                n + offset * 0.83,
                0.018,
                0.048,
                cap + 0.17,
                cap + 0.79,
                bronze_edge,
            )

    for low, high, width, depth in (
        (0.13, 0.18, 0.53, 0.47),
        (0.75, 0.83, 0.53, 0.47),
        (0.83, 0.875, 0.57, 0.51),
        (0.875, 0.91, 0.51, 0.45),
        (0.91, 0.955, 0.40, 0.36),
        (0.955, 0.978, 0.31, 0.28),
    ):
        site.flat_box(parts, e, n, width, depth, cap + low, cap + high, bronze)
    for dx in (-0.13, -0.084, -0.04, 0, 0.04, 0.084, 0.13):
        site.flat_box(
            parts, e + dx, n, 0.013, 0.31, cap + 0.922, cap + 0.974, bronze_edge
        )
    return pier.bounds


def retain_ground(mesh, lower_flights):
    keep = np.ones(len(mesh.faces), dtype=bool)
    coords = mesh.triangles[:, :, [0, 2]].copy()
    coords[:, :, 1] *= -1
    for flight in lower_flights:
        west, south, east, north = plaza.stair_footprint(flight).bounds
        north -= flight["treads"] * flight["tread_depth_m"]
        inside = (coords >= [west - 0.0001, south - 0.0001]).all(axis=(1, 2))
        inside &= (coords <= [east + 0.0001, north + 0.0001]).all(axis=(1, 2))
        assert inside.any()
        keep &= ~inside
    return mesh_with_colors(
        mesh.vertices, mesh.faces[keep], source_colors(mesh), mesh.vertex_normals
    )


def append_routes(routes, flights):
    alternatives = []
    for path, flight in zip(routes[-2:], flights, strict=True):
        e, n = flight["center_enu_m"]
        aisle = e + 0.95
        foot, top = flight["foot_north_m"], flight["top_north_m"]
        terminal = [e, round(n + flight["approach_distance_m"], 3)]
        exit_n = top - 0.25
        if "center_rail" in flight:
            hub = [round(aisle, 3), round(foot + 1.27, 3)]
            path["points_enu_m"].insert(-1, hub)
            # Cross at the door approach, beyond the rail's expanded collision box.
            exit_n = terminal[1]
            left = round(e - 0.95, 3)
            alternatives.append(
                {
                    "anchor_enu_m": hub,
                    "points_enu_m": [
                        [left, hub[1]],
                        [left, round(foot - 0.22, 3)],
                        [left, round(exit_n, 3)],
                    ],
                    "end_enu_m": terminal,
                }
            )
        path["points_enu_m"].extend(
            [
                [round(aisle, 3), round(foot - 0.22, 3)],
                [round(aisle, 3), round(exit_n, 3)],
                terminal,
            ]
        )
    routes.extend(alternatives)


def opal_garden(ground, details, field, spec, plaza_spec):
    paths, bed = opal_footprint(spec)
    added = paths.difference(plaza.paving_footprint(plaza_spec))
    site.drape(ground, field, added, plaza.CONCRETE, plaza.APRON_LIFT, 0.36)
    inner = bed.buffer(-spec["rim_width_m"])
    soil_lift = plaza.APRON_LIFT + 0.066
    plaza.ground_relative(
        details,
        field,
        bed.difference(inner),
        plaza.APRON_LIFT - 0.025,
        plaza.APRON_LIFT + spec["rim_height_m"],
        plaza.CONCRETE,
    )
    site.drape(details, field, inner, (94, 73, 53), soil_lift, 0.30)
    east, north = spec["center_enu_m"]
    footing = site.ground_height(field, east, north) + soil_lift
    cap = footing + spec["plinth_height_m"]
    pedestal = Point(east, north).buffer(spec["plinth_radius_m"], quad_segs=12)
    site.solid(details, pedestal, footing - 0.07, cap - 0.018, (152, 143, 125))
    site.solid(details, pedestal.buffer(-0.011), cap - 0.018, cap, plaza.COPING)

    for de, dn in spec["spotlight_offsets_enu_m"]:
        e, n = east + de, north + dn
        y = site.ground_height(field, e, n) + soil_lift
        assert inner.covers(Point(e, n).buffer(0.14))
        site.flat_box(details, e, n, 0.145, 0.125, y - 0.009, y + 0.033, (61, 60, 56))
        body = (e - de * 0.043, n - dn * 0.043, y + 0.102)
        front = (e - de * 0.118, n - dn * 0.118, y + 0.146)
        face = (e - de * 0.127, n - dn * 0.127, y + 0.151)
        site.cylinder_between(details, (e, n, y + 0.031), body, 0.022, (54, 55, 54))
        site.cylinder_between(details, body, front, 0.064, (51, 54, 53), sides=12)
        site.cylinder_between(details, front, face, 0.054, (147, 150, 132), sides=12)

    rng = np.random.default_rng(182)
    vertices, faces, colors = [], [], []
    for i in range(9):
        angle = i * tau / 9 + 0.24
        e, n = east + cos(angle) * 0.79, north + sin(angle) * 0.79
        if any(
            np.hypot(e - east - de, n - north - dn) < 0.23
            for de, dn in spec["spotlight_offsets_enu_m"]
        ):
            continue
        y = site.ground_height(field, e, n) + soil_lift - 0.005
        for _ in range(15):
            theta = float(rng.uniform(0, tau))
            de, dn = cos(theta), sin(theta)
            radius = float(rng.uniform(0.11, 0.27))
            rise = float(rng.uniform(0.10, 0.29))
            start = len(vertices)
            vertices.extend(
                (
                    (e, y, -n),
                    (
                        e + de * radius * 0.48 + dn * 0.013,
                        y + rise * 0.72,
                        -(n + dn * radius * 0.48 - de * 0.013),
                    ),
                    (e + de * radius, y + rise, -(n + dn * radius)),
                    (
                        e + de * radius * 0.48 - dn * 0.013,
                        y + rise * 0.72,
                        -(n + dn * radius * 0.48 + de * 0.013),
                    ),
                )
            )
            for a, b, c in ((0, 1, 3), (1, 2, 3)):
                faces.append((start + a, start + b, start + c))
            shade = int(rng.integers(-9, 10))
            colors.extend([(96 + shade, 118 + shade, 62 + shade, 255)] * 4)
    front = np.asarray(faces)
    details.append(
        mesh_with_colors(
            vertices * 2,
            np.vstack((front, front[:, ::-1] + len(vertices))),
            colors * 2,
        )
    )
    return bed.bounds, round(added.area, 3)


def east_garden_bench(parts, field, row):
    east, north = row["center_enu_m"]
    width, depth, height = row["size_m"]
    angle = radians(row["long_axis_bearing_deg"])
    sa, ca = sin(angle), cos(angle)
    stone, molding, recess = (121, 123, 112), (143, 141, 126), (104, 108, 100)

    def plan(x, z):
        return east + sa * x + ca * z, north + ca * x - sa * z

    def terrain(x, z):
        return site.ground_height(field, *plan(x, z))

    # Local x runs along the casting. Negative z opens the bench toward the lawn.
    footprint = Polygon(
        [
            plan(x * width, z * depth)
            for x, z in ((-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5))
        ]
    )
    footing = max(
        terrain(x * width, z * depth) for x in (-0.47, 0.47) for z in (-0.43, 0.43)
    )
    local = []

    def slab(outline, bottom, top, color):
        site.solid(
            local,
            Polygon([(x * width, -z * depth) for x, z in outline]),
            bottom * height,
            top * height,
            color,
        )

    def cast_profile(outline, left, right, color):
        site.solid(
            local,
            Polygon([(z * depth, -y * height) for z, y in outline]),
            left * width,
            right * width,
            color,
        )
        local[-1].vertices = local[-1].vertices[:, [1, 2, 0]]

    # The cast back is higher at the center and leans behind the seat.
    def shape_back(first):
        for mesh in local[first:]:
            vertices = mesh.vertices.copy()
            across = vertices[:, 0] / (0.44 * width)
            rise = vertices[:, 1] - 0.46 * height
            vertices[:, 1] -= rise * 0.14 * across**2
            vertices[:, 2] += 0.13 * depth * rise / height
            mesh.vertices = vertices

    seat = [
        (-0.49, -0.44),
        (0.49, -0.44),
        (0.50, -0.34),
        (0.47, 0.28),
        (0.37, 0.39),
        (-0.37, 0.39),
        (-0.47, 0.28),
        (-0.50, -0.34),
    ]
    slab([(x * 0.974, z * 0.95) for x, z in seat], 0.367, 0.414, recess)
    slab(seat, 0.414, 0.445, stone)
    slab([(x * 0.997, z * 0.98) for x, z in seat], 0.445, 0.470, molding)
    start_back = len(local)
    stations = np.linspace(-0.44, 0.44, 13)
    fronts = 0.247 - 0.101 * (stations / 0.44) ** 2
    back_front = list(zip(stations, fronts, strict=True))
    back = back_front + [(x, z + 0.127) for x, z in reversed(back_front)]
    slab(back, 0.46, 0.975, stone)
    cap = [(x, z - 0.019) for x, z in back_front]
    cap.extend((x, z + 0.14) for x, z in reversed(back_front))
    slab(cap, 0.975, 0.991, stone)
    slab(cap, 0.991, 1, molding)
    panel_front = [(x, z - 0.014) for x, z in back_front if -0.37 <= x <= 0.37]
    panel = panel_front + [(x, z + 0.025) for x, z in reversed(panel_front)]
    slab(panel, 0.535, 0.908, recess)
    for trim in ((0.510, 0.535), (0.908, 0.929)):
        slab(panel, *trim, stone)
    for x in (-0.277, 0.277):
        z = 0.247 - 0.101 * (x / 0.44) ** 2
        edge = [
            (x - 0.017, z - 0.025),
            (x + 0.017, z - 0.025),
            (x + 0.017, z + 0.022),
            (x - 0.017, z + 0.022),
        ]
        slab(edge, 0.528, 0.919, stone)
    shape_back(start_back)
    arm = [
        (-0.44, 0.45),
        (0.26, 0.45),
        (0.38, 0.91),
        (0.23, 0.91),
        (0.15, 0.85),
        (0.06, 0.79),
        (-0.03, 0.757),
        (-0.115, 0.744),
        (-0.196, 0.756),
        (-0.267, 0.79),
        (-0.332, 0.869),
        (-0.40, 0.896),
        (-0.451, 0.87),
        (-0.484, 0.82),
        (-0.451, 0.77),
        (-0.391, 0.68),
    ]
    # Rounded stone consoles carry the broad molded seat edge.
    foot = [
        (-0.33, 0.045),
        (0.27, 0.045),
        (0.32, 0.091),
        (0.30, 0.146),
        (0.24, 0.20),
        (0.24, 0.248),
        (0.30, 0.302),
        (0.36, 0.331),
        (0.36, 0.382),
        (-0.40, 0.382),
        (-0.431, 0.349),
        (-0.426, 0.315),
        (-0.364, 0.282),
        (-0.321, 0.238),
        (-0.338, 0.191),
        (-0.395, 0.155),
        (-0.416, 0.115),
        (-0.386, 0.072),
    ]
    for sign in (-1, 1):
        center = sign * 0.405 * width
        low = min(
            terrain(center + dx, z * depth)
            for dx in (-0.09 * width, 0.09 * width)
            for z in (-0.40, 0.34)
        )
        site.flat_box(
            local,
            center,
            0,
            0.18 * width,
            0.82 * depth,
            low - footing - 0.025,
            0.061 * height,
            recess,
        )
        cast_profile(foot, *sorted((sign * 0.339, sign * 0.471)), stone)
        heel = local[-1].vertices.copy()
        scale = 0.83 + 0.17 * abs(2 * heel[:, 1] / (0.382 * height) - 1)
        heel[:, 0] = center + (heel[:, 0] - center) * scale
        local[-1].vertices = heel
        cast_profile(arm, *sorted((sign * 0.32, sign * 0.47)), stone)
        sides = local[-1].vertices.copy()
        lean = np.clip((sides[:, 1] / height - 0.45) / 0.46, 0, 1)
        sides[:, 0] += sign * width * 0.028 * lean
        local[-1].vertices = sides
        for outer, inner, radius, color in (
            (0.499, 0.344, 0.068, molding),
            (0.505, 0.48, 0.039, recess),
            (0.509, 0.502, 0.017, molding),
        ):
            # cylinder_between takes east, north, height, with north inverted in world Z.
            n = 0.382 * depth
            y = 0.849 * height
            site.cylinder_between(
                local,
                (sign * inner * width, n, y),
                (sign * outer * width, n, y),
                radius * height,
                color,
                sides=16,
            )
    transform = np.array(
        [
            [sa, 0, ca, east],
            [0, 1, 0, footing],
            [-ca, 0, sa, -north],
            [0, 0, 0, 1],
        ]
    )
    for mesh in local:
        parts.append(mesh.apply_transform(transform))
    return footprint.bounds


def east_garden_furniture(parts, field, spec):
    boxes = [east_garden_bench(parts, field, row) for row in spec["benches"]]
    east, north = spec["lamp"]["center_enu_m"]
    supports = []
    for de, dn in ((-0.18, -0.18), (-0.18, 0.18), (0.18, -0.18), (0.18, 0.18)):
        grade = site.ground_height(field, east + de, north + dn)
        supports.append({"surface_z_m": grade, "terrain_z_m": grade})
    lamp = {**spec["lamp"], "supports": supports, "memorial_quad_registration": True}
    materials = [], [], []
    furnishings.build_lamp(lamp, materials)
    for mesh in (*materials[1], *materials[2]):
        parts.append(mesh.apply_translation((east, 0, -north)))
    boxes.append((east - 0.14, north - 0.14, east + 0.14, north + 0.14))
    return boxes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", type=Path, required=True)
    parser.add_argument("--audit", type=Path, required=True)
    args = parser.parse_args()
    args.stage.mkdir(parents=True, exist_ok=True)
    spec = site.read(site.root / "data/metadata/knight-north-plaza.json")
    terrace = site.read(site.root / "data/metadata/knight-library-terrace.json")
    _, field, graph = plaza.green.east.pinned_site(site.scene, spec)
    for package, sha in terrace["source_descriptors"].items():
        assert site.pin(site.scene / package / "site.json") == sha
    pilot_path = site.scene / "pilot-hardscape-review/site.json"
    assert site.pin(pilot_path) == terrace["source_pilot_hardscape"]
    old_plaza = site.read(site.scene / plaza.PACKAGE / "site.json")
    old_library = site.read(site.scene / "knight-library-review/site.json")
    lib_model, plaza_model = [
        site.scene / source["url"] for source in (old_library, old_plaza)
    ]
    for source, model in ((old_library, lib_model), (old_plaza, plaza_model)):
        assert site.pin(model) == source["sha256"]

    flights = terrace["flights"]
    lower = spec["lower_terrace_stairs"]["flights"]
    library_mesh = trimesh.load(lib_model, process=False).geometry[BUILDING]
    lanterns = terrace.get("entrance_lanterns", [])
    library_mesh, facade_audit = replace_facade(
        library_mesh, flights, site.read(pilot_path), lanterns
    )
    previous = trimesh.load(plaza_model, process=False).geometry
    ground, shoulders, doors, rails = [], [], [], []
    boxes = list(old_plaza["closed_site_boxes_enu_m"])
    for upper, lower_flight in zip(flights, lower, strict=True):
        boxes.extend(
            upper_terrace(ground, shoulders, doors, rails, upper, lower_flight, field)
        )
    lamp_parts = []
    boxes.extend(entrance_lantern(lamp_parts, row, field) for row in lanterns)
    inscription_parts = []
    fitting_parts = []
    for flight in flights:
        if "inscription" in flight:
            entrance_inscription(inscription_parts, flight)
        if "portal_fitting" in flight:
            portal_fitting(fitting_parts, flight)
    garden = terrace.get("opal_whiteley_site")
    opal_parts = []
    routes = old_plaza["walkable_ground"]["paths"]
    bounds = [[-582, -202.40, -510, -174]]
    append_routes(routes, flights)
    if garden:
        barrier, garden_area = opal_garden(ground, opal_parts, field, garden, spec)
        boxes.append(barrier)
        routes.append(garden["route"])
        bounds.append(list(opal_footprint(garden)[0].bounds))
        facade_audit["opal_added_paving_m2"] = garden_area
    furniture_parts = []
    if furniture := terrace.get("east_garden_furniture"):
        boxes.extend(east_garden_furniture(furniture_parts, field, furniture))
    paving = paving_footprint(spec, terrace)
    route_edges, _ = plaza.green.west.check_routes(
        graph, routes, paving, unary_union([box(*b) for b in boxes])
    )
    for path in routes:
        line = LineString(
            [
                path["anchor_enu_m"],
                *path["points_enu_m"],
                *([path["end_enu_m"]] if "end_enu_m" in path else []),
            ]
        )
        assert line.difference(paving.buffer(0.13)).length < 0.001, line.wkt

    stage = trimesh.Scene()
    library_mesh.metadata.update(asset_id=BUILDING, asset_kind="building")
    stage.add_geometry(library_mesh, node_name=BUILDING, geom_name=BUILDING)
    for name, mesh in previous.items():
        if name == plaza.GROUND:
            mesh = trimesh.util.concatenate(
                [
                    retain_ground(mesh, lower),
                    linearize(
                        site.landscape.ordered_mesh(trimesh.util.concatenate(ground))
                    ),
                ]
            )
            mesh.metadata.update(
                asset_id=name, asset_kind="landscape-surface", surface_layer=name
            )
        stage.add_geometry(mesh, node_name=name, geom_name=name)
    for name, parts in (
        (SHOULDERS, shoulders),
        (DOORS, doors),
        (LANTERNS, lamp_parts),
        (UPPER_RAILS, rails),
        (INSCRIPTIONS, inscription_parts),
        (PORTAL_FITTINGS, fitting_parts),
        (OPAL_GARDEN, opal_parts),
        (EAST_GARDEN_FURNITURE, furniture_parts),
    ):
        if not parts:
            continue
        mesh = linearize(site.landscape.ordered_mesh(trimesh.util.concatenate(parts)))
        mesh.metadata.update(asset_id=name, asset_kind="landscape-detail")
        stage.add_geometry(mesh, node_name=name, geom_name=name)

    def materials(tree):
        tree["asset"]["copyright"] = (
            "Open Campus contributors. Original geometry CC BY 4.0."
        )
        tree["materials"] = [
            {
                "pbrMetallicRoughness": {
                    "metallicFactor": 0.012,
                    "roughnessFactor": 0.93,
                }
            },
            {"pbrMetallicRoughness": {"metallicFactor": 0.02, "roughnessFactor": 0.88}},
        ]
        for mesh in tree["meshes"]:
            mesh["primitives"][0]["material"] = int(mesh["name"] == BUILDING)

    model = args.stage / "site.glb"
    model.write_bytes(
        trimesh.exchange.gltf.export_glb(
            stage, include_normals=True, tree_postprocessor=materials
        )
    )
    building = old_library["building"]
    building["entrances"] = [
        {
            "gate": row["gate"],
            "position_enu_m": row["center_enu_m"],
            "threshold_z_m": row["threshold_y_m"],
            "approach_distance_m": row["approach_distance_m"],
            "outward_degrees": 0,
            "estimated": True,
            "snap_to_facade": False,
        }
        for row in flights
    ]
    descriptor = args.stage / "site.json"
    payload = {
        **{
            key: value
            for key, value in old_plaza.items()
            if key not in ("prerequisite_site_sha256", "buildings")
        },
        "url": f"{PACKAGE}/site.glb",
        "sha256": site.pin(model),
        "walkable_ground": {"bounds_enu_m": bounds, "paths": routes},
        "closed_site_boxes_enu_m": boxes,
        "buildings": [building],
    }
    site.fairmount.write_json(descriptor, payload, compact=True)
    report = {
        **facade_audit,
        "route_edges": route_edges,
        "closed_site_boxes": len(boxes),
        "triangles": {name: len(mesh.faces) for name, mesh in stage.geometry.items()},
        "sha256": site.pin(model),
    }
    args.audit.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()
