# SPDX-License-Identifier: Apache-2.0
"""Fit the Glenn Starlin courtyard walks, gateways and plantings."""

import argparse
from importlib import import_module
from pathlib import Path

import numpy as np
from scipy.interpolate import RegularGridInterpolator
from shapely import get_parts, segmentize, voronoi_polygons
from shapely.geometry import LineString, MultiPoint, Point, Polygon, box
from shapely.ops import unary_union
import trimesh

site = import_module("build-pioneer-cemetery-landscape-review")
PACKAGE = "glenn-starlin-courtyard-review"
GROUND = "glenn-starlin-walks"
GREEN = "glenn-starlin-planted-ground"
FRAME = "glenn-starlin-timber-gateways"
DETAIL = "glenn-starlin-courtyard-fixtures"
PLANT = "glenn-starlin-trees-and-understory"
GEOLOGY = "glenn-starlin-geology-exhibits"
FLAGSTONES = "glenn-starlin-meteorite-flagstones"
ERRATIC = "glenn-starlin-granite-erratic"
PETRIFIED_WOOD = "glenn-starlin-petrified-wood"
SPECIMEN_SIGNS = "glenn-starlin-geology-specimen-signs"
NORTH_FIXTURES = "glenn-starlin-north-entry-fixtures"
CROSSWALK = "glenn-starlin-fifteenth-crosswalk"
MUSEUM_SIGN = "glenn-starlin-museum-wayfinding"
NORTH_JOINTS = "glenn-starlin-north-sidewalk-joints"
UNTHANK_SOIL = "glenn-starlin-unthank-soil"
UNTHANK_BEDS = "glenn-starlin-unthank-planting"
UNTHANK_LAMPS = "glenn-starlin-unthank-lamps"
UNTHANK_TERRAIN = "glenn-starlin-unthank-terrain"
SPEC = site.root / "data/metadata/glenn-starlin-courtyard.json"


def walkway(spec):
    strips = [
        LineString(row["axis"]).buffer(row["width_m"] / 2, quad_segs=8)
        for row in spec["walks"]
    ]
    return unary_union([*strips, *(Polygon(row) for row in spec["landings"])])


def fifteenth_approach(spec):
    row = spec["fifteenth_frontage"]
    asphalt = Polygon(row["asphalt_enu_m"])
    north, south = (Polygon(row[f"{end}_landing_enu_m"]) for end in ("north", "south"))
    return asphalt, north.difference(asphalt), south.difference(asphalt)


def north_sidewalk(spec):
    return unary_union(
        [Polygon(row) for row in spec["north_sidewalk"]["walk_polygons"]]
    )


def route_coverage(spec):
    row = spec["fifteenth_frontage"]
    asphalt, north, south = fifteenth_approach(spec)
    crossing = LineString(row["crossing_axis_enu_m"])
    road_tie = row["road_tie_enu_m"]
    junction = next(
        point for point in row["crossing_axis_enu_m"] if point[1] == road_tie[1]
    )
    spur = LineString([junction, road_tie])
    travel = crossing.buffer(1.43).union(spur.buffer(0.59))
    return unary_union(
        [
            walkway(spec),
            north,
            south,
            asphalt.intersection(travel),
            north_sidewalk(spec),
        ]
    )


def fifteenth_crosswalk(walks, marks, field, spec, paved):
    row = spec["fifteenth_frontage"]
    asphalt, north, south = fifteenth_approach(spec)
    for shape, color, lift in [
        (asphalt, row["asphalt_rgb"], 0.078),
        (north, (171, 165, 148), 0.071),
        (south.difference(paved), (178, 167, 144), 0.071),
    ]:
        site.drape(walks, field, shape, color, lift, 0.48)
    west, east = row["paint_east_span_m"]
    bars = [
        box(west, n - width / 2, east, n + width / 2)
        for n, width in row["paint_north_and_width_m"]
    ]
    for bar in bars:
        assert asphalt.covers(bar), bar.bounds
        site.drape(marks, field, bar, (218, 217, 200), 0.089, 0.36)
    return asphalt.union(north).union(south), sum(bar.area for bar in bars)


def museum_sign(parts, field, row):
    first, last = np.asarray(row["uprights_enu_m"])
    span = np.linalg.norm(last - first)
    center = (first + last) / 2
    axis = (last - first) / span
    normal = np.array([-axis[1], axis[0]])
    base = site.ground_height(field, *center)
    top = base + row["panel_top_above_grade_m"]
    bottom = top - row["panel_height_m"]
    face_color, steel, letter_color = (36, 77, 57), (52, 82, 67), (224, 224, 204)

    def plan(left, right, half_depth):
        return Polygon(
            [
                center + axis * along + normal * offset
                for along, offset in [
                    (left, -half_depth),
                    (right, -half_depth),
                    (right, half_depth),
                    (left, half_depth),
                ]
            ]
        )

    for pos in (-span / 2, span / 2):
        z = site.ground_height(field, *(center + pos * axis))
        site.solid(parts, plan(pos - 0.041, pos + 0.041, 0.055), z - 0.07, top, steel)
    site.solid(parts, plan(-span / 2, span / 2, 0.028), bottom, top, face_color)
    site.solid(
        parts,
        plan(-span / 2 - 0.03, span / 2 + 0.03, 0.044),
        top - 0.025,
        top + 0.005,
        steel,
    )
    for face in (-1, 1):
        for label, width, height, lift in (
            ("UNIVERSITY OF OREGON", 0.024, 0.041, 0.337),
            ("MUSEUM OF NATURAL", 0.044, 0.078, 0.196),
            ("AND CULTURAL HISTORY", 0.043, 0.078, 0.085),
        ):
            site.text_strokes(
                parts,
                label,
                lambda u, v: (
                    *(center - face * axis * u + face * normal * 0.034),
                    bottom + lift + v,
                ),
                width,
                height,
                letter_color,
            )
    return box(*plan(-span / 2 - 0.06, span / 2 + 0.06, 0.068).bounds)


def unthank_grade(field, row):
    east, north = row["east_m"], row["north_m"]
    sample = RegularGridInterpolator((north, east), np.asarray(row["height_m"]))

    def height(e, n):
        current = site.ground_height(field, e, n)
        inset = min(e - east[0], east[-1] - e, n - north[0], north[-1] - n)
        if inset <= 0:
            return current
        u = min(inset / 3.1, 1.0)
        return current + (sample((n, e)).item() - current) * u * u * (3 - 2 * u)

    return height


def north_sidewalk_finish(walks, joints, soil, plants, lamps, grade, spec, previous):
    row = spec["north_sidewalk"]
    surface = north_sidewalk(spec)
    extension = surface.difference(previous)

    def pave(parts, shape, color, lift, cell):
        site.landscape.top_surface(
            parts, shape, lambda e, n: grade(e, n) + lift, color, cell=cell
        )

    pave(walks, extension, (171, 165, 148), 0.071, 0.49)
    apron, west, _, _, passage = (Polygon(outline) for outline in row["walk_polygons"])
    for e in np.arange(116.4, 247, 2.11):
        joint = box(e - 0.012, -239.0, e + 0.012, -231.0).intersection(apron)
        joint = joint.difference(previous)
        if not joint.is_empty:
            pave(joints, joint, (143, 137, 124), 0.08, 1.0)
    for axis, path in (
        (row["routes"][2]["axis"], west),
        (row["routes"][4]["axis"], passage),
    ):
        line = LineString(axis)
        for dist in np.arange(2.6, line.length - 0.8, 2.18):
            p = np.asarray(line.interpolate(dist).coords[0])
            heading = np.asarray(line.interpolate(dist + 0.1).coords[0]) - p
            normal = np.array([-heading[1], heading[0]]) / np.linalg.norm(heading)
            joint = LineString([p - normal * 2.7, p + normal * 2.7]).buffer(
                0.011, cap_style="flat"
            )
            shape = joint.intersection(path).difference(apron.union(previous))
            if not shape.is_empty:
                pave(joints, shape, (145, 139, 124), 0.08, 0.7)

    planted = unary_union([Polygon(outline) for outline in row["bed_polygons"]])
    planted = planted.difference(surface.union(previous).buffer(0.11))
    pave(soil, planted, (115, 107, 79), 0.073, 0.54)
    for i, (e, n, r, h) in enumerate(row["shrub_groups"]):
        assert planted.covers(Point(e, n).buffer(r * 0.50)), (e, n)
        for side in (-1, 0, 1):
            x = e + r * side * 0.37
            z = grade(x, n)
            color = [(99, 122, 72), (88, 113, 67), (116, 132, 79)][(i + side) % 3]
            site.orb(
                plants,
                (x, n, z + 0.1 + h * 0.30),
                (r * 0.56, r * 0.52, h * 0.61),
                color,
            )
    lamp_boxes = []
    for e, n in row["lamp_locations_enu_m"]:
        base = grade(e, n)
        street_green = (51, 79, 63)
        for bottom, top, radius in (
            (-0.02, 0.15, 0.119),
            (0.15, 0.32, 0.087),
            (0.32, 2.63, 0.046),
            (2.63, 2.8, 0.083),
        ):
            site.cylinder_between(
                lamps, (e, n, base + bottom), (e, n, base + top), radius, street_green
            )
        site.orb(
            lamps,
            (e, n, base + 2.86),
            (0.167, 0.167, 0.238),
            (216, 218, 204),
            subdivisions=2,
        )
        site.orb(
            lamps,
            (e, n, base + 3.084),
            (0.077, 0.077, 0.054),
            (206, 209, 196),
            subdivisions=1,
        )
        lamp_boxes.append(box(e - 0.13, n - 0.13, e + 0.13, n + 0.13))
    return surface, extension.area, planted, lamp_boxes


def post_base(parts, e, n, grade, top, post, timber):
    wood, shoe = post["timber_radius_m"], post["steel_radius_m"]
    lower = grade + 0.05
    shoulder = lower + post["steel_height_m"]
    site.cylinder_between(parts, (e, n, lower), (e, n, top), wood, timber, sides=16)
    site.cylinder_between(
        parts, (e, n, lower - 0.12), (e, n, lower), 0.219, (116, 109, 97), sides=16
    )
    site.cylinder_between(
        parts, (e, n, lower), (e, n, shoulder), shoe, (75, 76, 74), sides=16
    )


def gateway(parts, field, entry):
    e, n = entry["center"]
    hw, hd = np.asarray(entry["roof_width_depth_m"]) / 2
    clear, ridge = entry["east_eave_rise_m"], entry["ridge_rise_m"]
    base = site.ground_height(field, e, n)
    oak, underside = (118, 83, 56), (101, 72, 50)
    supports = []
    post_e = (e - hw + 0.44, e + hw - 0.44)
    for y in (n - hd + 0.40, n + hd - 0.40):
        for x in post_e:
            foot = box(x - 0.23, y - 0.23, x + 0.23, y + 0.23)
            z = site.ground_height(field, x, y)
            if post := entry.get("sleeved_post"):
                post_base(parts, x, y, z, base + clear, post, oak)
            else:
                site.solid(parts, foot, z - 0.12, z + 0.11, (119, 112, 93))
                site.flat_box(parts, x, y, 0.32, 0.35, z + 0.085, base + clear, oak)
            inward = 0.49 if x < e else -0.49
            site.cylinder_between(
                parts,
                (x, y, base + clear - 0.63),
                (x + inward, y, base + clear - 0.19),
                0.09,
                underside,
                sides=4,
            )
            supports.append(foot)
        site.flat_box(
            parts,
            e,
            y,
            post_e[1] - post_e[0] + 0.57,
            0.28,
            base + clear - 0.26,
            base + clear,
            oak,
        )
    for x in post_e:
        site.flat_box(
            parts,
            x,
            n,
            0.23,
            2 * hd - 0.22,
            base + clear - 0.17,
            base + clear + 0.05,
            oak,
        )

    def level(x):
        return base + ridge - abs(x - e) * (ridge - clear) / hw

    for x0, x1, color in ((e - hw, e, (117, 111, 98)), (e, e + hw, (128, 120, 105))):
        panel = box(x0, n - hd, x1, n + hd)
        site.landscape.top_surface(parts, panel, lambda x, _: level(x), color, cell=1.5)
        lining = []
        site.landscape.top_surface(
            lining, panel, lambda x, _: level(x) - 0.055, underside, cell=1.5
        )
        for slab in lining:
            slab.invert()
        parts.extend(lining)
        for y in np.linspace(n - hd + 0.035, n + hd - 0.035, 13):
            site.cylinder_between(
                parts,
                (x0, y, level(x0) - 0.06),
                (x1, y, level(x1) - 0.06),
                0.064,
                underside,
                sides=4,
            )
    for y in (n - hd, n + hd):
        for x in (e - hw, e + hw):
            site.cylinder_between(
                parts,
                (e, y, level(e) - 0.08),
                (x, y, level(x) - 0.08),
                0.09,
                oak,
                sides=4,
            )
    site.cylinder_between(
        parts,
        (e, n - hd - 0.08, level(e)),
        (e, n + hd + 0.08, level(e)),
        0.085,
        (96, 89, 78),
        sides=6,
    )
    return supports


def globe_lamp(parts, field, e, n, lamp):
    grade = site.ground_height(field, e, n)
    z = grade + lamp["center_height_m"]
    r, h = lamp["globe_radius_m"], lamp["globe_half_height_m"]
    metal = (86, 94, 90)
    site.cylinder_between(
        parts, (e, n, grade - 0.02), (e, n, grade + 0.18), 0.102, metal
    )
    site.cylinder_between(
        parts, (e, n, grade + 0.15), (e, n, z - h + 0.025), 0.062, metal
    )
    # The lower cage follows the equator and meets the socket beneath the globe.
    site.orb(parts, (e, n, z), (r, r, h), (217, 219, 205), subdivisions=2)
    angles = np.linspace(0, 2 * np.pi, 17)
    ring = [(e + r * np.cos(a), n + r * np.sin(a), z) for a in angles]
    for a, b in zip(ring[:-1], ring[1:], strict=True):
        site.cylinder_between(parts, a, b, 0.009, metal, sides=6)
    for bearing in angles[::4][:-1]:
        ribs = [
            (
                e + r * np.cos(bearing) * np.sin(a),
                n + r * np.sin(bearing) * np.sin(a),
                z - h * np.cos(a),
            )
            for a in np.linspace(0, np.pi / 2, 5)
        ]
        for a, b in zip(ribs[:-1], ribs[1:], strict=True):
            site.cylinder_between(parts, a, b, 0.009, metal, sides=6)
    return box(e - 0.11, n - 0.11, e + 0.11, n + 0.11)


def north_bench(parts, field, row):
    e, n = row["enu_m"]
    w, depth = row["width_depth_m"]
    z = site.ground_height(field, e, n)
    frame, slat = (126, 96, 69), (150, 116, 84)
    for end in (e - w / 2 + 0.065, e + w / 2 - 0.065):
        for offset, height in ((-0.22, 0.62), (0.22, 0.91)):
            site.flat_box(
                parts, end, n + offset, 0.084, 0.089, z - 0.015, z + height, frame
            )
        site.flat_box(parts, end, n, 0.092, depth, z + 0.60, z + 0.655, frame)
        site.flat_box(parts, end, n, 0.075, 0.54, z + 0.37, z + 0.43, frame)
    for offset in np.linspace(-0.19, 0.19, 6):
        site.flat_box(parts, e, n + offset, w - 0.14, 0.062, z + 0.42, z + 0.463, slat)
    site.flat_box(parts, e, n + 0.22, w, 0.07, z + 0.86, z + 0.927, frame)
    site.flat_box(parts, e, n + 0.22, w, 0.065, z + 0.48, z + 0.55, frame)
    for x in np.linspace(e - w / 2 + 0.16, e + w / 2 - 0.16, 12):
        site.flat_box(parts, x, n + 0.22, 0.042, 0.035, z + 0.53, z + 0.879, slat)
    return box(e - w / 2, n - depth / 2, e + w / 2, n + depth / 2)


def furnishings(parts, field, spec):
    occupied = []
    for e, n, angle in spec["benches"]:
        grade = site.ground_height(field, e, n)
        stand = []
        for x in (-0.72, 0.72):
            site.flat_box(stand, x, 0, 0.096, 0.45, 0, 0.42, (78, 80, 71))
            site.flat_box(stand, x, 0.17, 0.085, 0.085, 0.40, 0.88, (78, 80, 71))
        for y in (-0.15, 0, 0.15):
            site.flat_box(stand, 0, y, 1.80, 0.137, 0.41, 0.47, (130, 100, 70))
        for level in (0.66, 0.81):
            site.flat_box(
                stand,
                0,
                0.17,
                1.80,
                0.079,
                level - 0.067,
                level + 0.067,
                (130, 100, 70),
            )
        spin = trimesh.transformations.rotation_matrix(np.deg2rad(angle), (0, 1, 0))
        for mesh in stand:
            mesh.apply_transform(spin)
            mesh.apply_translation((e, grade, -n))
            parts.append(mesh)
        footprint = trimesh.util.concatenate(stand).bounds[:, [0, 2]]
        occupied.append(
            box(footprint[0, 0], -footprint[1, 1], footprint[1, 0], -footprint[0, 1])
        )
    for e, n in spec["lamps"]:
        z = site.ground_height(field, e, n)
        site.cylinder_between(
            parts, (e, n, z - 0.04), (e, n, z + 2.68), 0.066, (75, 85, 72)
        )
        site.orb(parts, (e, n, z + 2.77), (0.16, 0.16, 0.19), (221, 219, 195), 1)
        occupied.append(box(e - 0.11, n - 0.11, e + 0.11, n + 0.11))
    for e, n, radius, height in spec["exposed_rocks"]:
        z = site.ground_height(field, e, n)
        site.orb(
            parts,
            (e, n, z + height * 0.32),
            (radius, 0.80 * radius, height * 0.68),
            (137, 127, 105),
            0,
        )
        occupied.append(
            box(
                e - radius * 0.77,
                n - radius * 0.59,
                e + radius * 0.77,
                n + radius * 0.59,
            )
        )
    return occupied


def meteorite_study(parts, field, row):
    e, n = row["center_enu_m"]
    length, depth, height = row["length_width_height_m"]
    low = row["bottom_above_grade_m"]
    base = site.ground_height(field, e, n)
    angle = np.deg2rad(row["axis_north_of_east_deg"])
    east, north = np.cos(angle), np.sin(angle)
    mesh = trimesh.creation.icosphere(subdivisions=4)
    across, up, along = mesh.vertices.T.copy()
    shell = (
        1 + 0.070 * np.sin(9 * up + 3 * along) + 0.049 * np.cos(10 * along - 5 * across)
    )
    relief = np.zeros(len(across))
    for u, v, size_u, size_v, reach in (
        (-0.58, 0.35, 0.21, 0.18, 0.27),
        (-0.25, 0.03, 0.22, 0.24, 0.34),
        (-0.39, -0.40, 0.24, 0.20, 0.25),
        (0.15, 0.52, 0.23, 0.21, 0.27),
        (0.21, 0.02, 0.18, 0.27, 0.38),
        (0.37, -0.46, 0.26, 0.18, 0.29),
        (0.60, 0.14, 0.19, 0.22, 0.32),
    ):
        relief += reach * np.exp(
            -(((along - u) / size_u) ** 2) - ((up - v) / size_v) ** 2
        )
    relief *= np.clip(-across * 5, 0, 1)
    lr = along * shell * length / 2
    fb = across * shell * depth / 2 + relief
    z = up * (1 + 0.09 * along) * shell + 0.13 * along
    z = low + height * (z - z.min()) / np.ptp(z)
    mesh.vertices = np.column_stack(
        (e + east * lr + north * fb, base + z, -n - north * lr + east * fb)
    )
    mesh.invert()
    mottling = np.sin(17 * along + 6 * up) * np.cos(12 * up - 9 * across)
    tint = np.clip(0.35 + 0.18 * mottling - 0.78 * relief, 0, 1)
    colors = np.array([65, 73, 78]) + tint[:, None] * np.array([52, 32, 24])
    mesh.visual.vertex_colors = (
        np.c_[colors, np.full(len(colors), 255)].round().astype(np.uint8)
    )
    parts.append(mesh)
    for offset in (-row["support_spacing_m"] / 2, row["support_spacing_m"] / 2):
        x, y = e + east * offset, n + north * offset
        site.cylinder_between(
            parts, (x, y, base - 0.07), (x, y, base + low + 0.20), 0.036, (58, 59, 57)
        )
    vertices = mesh.vertices
    return box(
        vertices[:, 0].min(),
        -vertices[:, 2].max(),
        vertices[:, 0].max(),
        -vertices[:, 2].min(),
    )


def geology_panel(parts, field, row):
    e, n = row["center_enu_m"]
    width, depth = row["width_m"], row["depth_m"]
    foot = site.ground_height(field, e, n)
    rise = row["low_edge_height_m"]
    tilt = np.deg2rad(26)
    base = foot + rise + np.sin(tilt) * depth / 2
    panel = trimesh.creation.box(extents=[depth, 0.033, width])
    panel.apply_transform(trimesh.transformations.rotation_matrix(tilt, [0, 0, 1]))
    panel.apply_translation([e, base, -n])
    panel.visual.vertex_colors = [72, 88, 101, 255]
    parts.append(panel)
    for offset in (-width * 0.33, width * 0.33):
        site.flat_box(
            parts, e, n + offset, 0.048, 0.051, foot - 0.05, base, (61, 68, 67)
        )

    def front(u, v):
        return e + v * np.cos(tilt) - 0.008, n - u, base + v * np.sin(tilt) + 0.017

    for title, y, glyph, height in (
        ("TOMANOWOS", 0.106, 0.037, 0.039),
        ("WILLAMETTE METEORITE", 0.038, 0.021, 0.027),
    ):
        site.text_strokes(
            parts, title, lambda u, v: front(u, v + y), glyph, height, (222, 194, 145)
        )
    for j, length in enumerate((0.49, 0.52, 0.42, 0.46)):
        y = -0.035 - 0.027 * j
        site.beam(
            parts, front(-length / 2, y), front(length / 2, y), 0.003, (163, 176, 181)
        )
    return box(e - depth / 2, n - width / 2, e + depth / 2, n + width / 2)


def geology_exhibits(parts, stones, field, spec, beds, paved):
    replica = meteorite_study(parts, field, spec["replica"])
    panel = geology_panel(parts, field, spec["tomanowos_panel"])
    row = spec["basalt"]
    e, n = row["center_enu_m"]
    width, depth, height = row["width_depth_height_m"]
    z = site.ground_height(field, e, n)
    angles = np.deg2rad([13, 68, 133, 184, 255, 312])
    outline = [(e + width / 2 * np.cos(a), n + depth / 2 * np.sin(a)) for a in angles]
    column = Polygon(outline)
    vertices = [(x, z - 0.06, -y) for x, y in outline]
    vertices.extend(
        (x + 0.016, z + height + 0.17 * (x - e), -y + 0.010) for x, y in outline
    )
    basalt = trimesh.convex.convex_hull(vertices)
    basalt.visual.vertex_colors = [88, 89, 84, 255]
    parts.append(basalt)
    basalt_box = box(*column.buffer(0.021).bounds)
    occupied = [replica, panel, basalt_box]
    assert all(
        beds.buffer(0.015).covers(shape) and paved.distance(shape) > 0.26
        for shape in occupied
    )
    assert all(a.disjoint(b) for i, a in enumerate(occupied) for b in occupied[:i])

    pad = Polygon(spec["flagstone_setting_enu_m"])
    assert pad.is_valid and pad.intersection(paved).area < 0.10
    assert pad.distance(paved) < 0.14
    min_e, min_n, _, _ = pad.bounds
    seeds = MultiPoint(
        [
            (min_e + 0.12 + 0.30 * i + 0.07 * (j % 2), min_n + 0.19 + 0.39 * j)
            for i in range(4)
            for j in range(6)
        ]
    )
    site.drape(stones, field, pad, (111, 107, 93), 0.077, 0.31)
    cells = sorted(
        get_parts(voronoi_polygons(seeds, extend_to=pad.envelope)),
        key=lambda p: p.bounds,
    )
    for i, cell in enumerate(cells):
        slab = cell.intersection(pad).buffer(-0.01)
        if slab.area > 0.004:
            tint = 145 + (i * 17) % 30
            site.drape(stones, field, slab, (tint, tint - 1, tint - 7), 0.091, 0.24)
    return occupied, pad.area


def stone_specimen(parts, field, row, petrified_wood):
    """Form two field specimens from irregular sections and original vertex colors."""
    e, n = row["center_enu_m"]
    width, depth, height = row["width_depth_height_m"]
    grade = site.ground_height(field, e, n) + 0.059
    bearing = np.deg2rad(row["bearing_north_of_east_deg"])
    rng = np.random.default_rng(43 if petrified_wood else 38)
    sides = 19
    angles = np.arange(sides) * (2 * np.pi / sides)
    rim = rng.uniform(0.89, 1.08, sides)
    tint = rng.uniform(-12, 12, sides)
    # The top of the fossil is an oblique fractured section with nested strata.
    if petrified_wood:
        sections = (
            (-0.06, 0.79),
            (0.12, 0.93),
            (0.42, 1),
            (0.72, 0.91),
            (0.79, 0.72),
            (0.82, 0.52),
            (0.86, 0.31),
            (0.90, 0.09),
        )
    else:
        sections = (
            (-0.06, 0.57),
            (0.16, 0.90),
            (0.43, 1),
            (0.72, 0.87),
            (0.91, 0.63),
            (0.98, 0.32),
            (0.99, 0.12),
        )
    vertices, colors, faces = [], [], []
    for i, (level, scale) in enumerate(sections):
        for j, angle in enumerate(angles):
            a = angle + (0.023 * np.sin(i + j * 2.51))
            u = np.cos(a) * scale * rim[j]
            v = np.sin(a) * scale * rim[j]
            shift = (
                0.30 * u + 0.06 * np.sin(a * 3) * scale
                if petrified_wood and i >= 3
                else 0
            )
            ripple = rng.uniform(-0.052, 0.063) * scale
            dx = u * width / 2
            dy = v * depth / 2
            x = e + dx * np.cos(bearing) - dy * np.sin(bearing)
            y = n + dx * np.sin(bearing) + dy * np.cos(bearing)
            vertices.append((x, grade + height * (level + shift + ripple), -y))
            if petrified_wood:
                base = (113, 102, 93) if i < 4 else (156, 148, 137)
                trace = (i % 2) * 10 + 7 * np.cos(5 * a + 0.9 * i)
            else:
                moss = i >= 3 and np.cos(2 * a + 0.4 * i) > 0.12
                base = (113, 121, 96) if moss else (138, 139, 129)
                trace = -15 if i < 2 else 0
            color = np.clip(
                np.array(base) + tint[j] + trace + rng.uniform(-9, 9), 0, 255
            )
            colors.append((*np.round(color).astype(np.uint8), 255))
    for i in range(len(sections) - 1):
        for j in range(sides):
            a, b = i * sides + j, i * sides + (j + 1) % sides
            faces.extend(((a, b, b + sides), (a, b + sides, a + sides)))
    last = (len(sections) - 1) * sides
    faces += [(0, j + 1, j) for j in range(1, sides - 1)]
    faces += [(last, last + j, last + j + 1) for j in range(1, sides - 1)]
    mesh = trimesh.Trimesh(vertices=vertices, faces=faces, process=False)
    mesh.fix_normals()
    mesh.visual.vertex_colors = colors
    parts.append(mesh)
    b = mesh.bounds
    return box(b[0, 0], -b[1, 2], b[1, 0], -b[0, 2])


def specimen_sign(parts, field, row):
    e, n = row["center_enu_m"]
    width, height = row["width_m"], row["height_m"]
    ground = site.ground_height(field, e, n) + 0.059
    angle = np.deg2rad(72)
    z = ground + row["low_edge_height_m"] + np.sin(angle) * height / 2
    board = trimesh.creation.box(extents=(height, 0.016, width))
    board.apply_transform(trimesh.transformations.rotation_matrix(angle, (0, 0, 1)))
    board.apply_translation((e, z, -n))
    board.visual.vertex_colors = (51, 63, 68, 255)
    parts.append(board)
    site.flat_box(
        parts, e + 0.037, n, 0.046, 0.058, ground - 0.047, z + 0.025, (65, 65, 61)
    )

    def face(u, v):
        return e + v * np.cos(angle) - 0.010, n - u, z + v * np.sin(angle) + 0.003

    site.text_strokes(
        parts,
        row["title"],
        lambda u, v: face(u, v + 0.058),
        0.019,
        0.023,
        (226, 222, 202),
    )
    for i, length in enumerate((0.285, 0.273, 0.29, 0.25, 0.163)):
        y = 0.019 - i * 0.020
        site.beam(
            parts, face(-length / 2, y), face(length / 2, y), 0.0017, (163, 168, 164)
        )
    return box(e - 0.057, n - width / 2, e + 0.072, n + width / 2)


def planting(parts, field, spec, paving):
    occupied = []
    for i, (e, n, h, r, form) in enumerate(spec["trees"]):
        site.canopy(
            parts,
            field,
            dict(position_enu_m=[e, n], height_m=h, crown_radius_m=r, form=form),
            i + 20,
        )
        radius = r * (0.071 if form == "rounded" else 0.091)
        occupied.append(box(e - radius, n - radius, e + radius, n + radius))
    for i, (e, n, r, h) in enumerate(spec["shrubs"]):
        assert paving.distance(Point(e, n)) > r * 0.50
        for side in (-1, 0, 1):
            x, y = e + r * 0.37 * side, n + (abs(side) - 0.5) * r * 0.2
            z = site.ground_height(field, x, y)
            site.orb(
                parts,
                (x, y, z + h * 0.38),
                (r * 0.55, r * 0.58, h * 0.57),
                [(77, 100, 62), (101, 113, 67), (87, 108, 70)][(i + side) % 3],
                1,
            )
    return occupied


def paths(spec, paving, occupied, grade):
    branches = []
    for walk in spec["walks"]:
        line = LineString(walk["axis"])
        assert paving.covers(line.buffer(0.57, cap_style="flat"))
        assert min(line.distance(poly) for poly in occupied) > 0.52
        points = [list(p) for p in segmentize(line, 4.1).coords]
        grades = [grade(*p) for p in points]
        assert (
            max(abs(b - a) for a, b in zip(grades[:-1], grades[1:], strict=True)) < 0.27
        )
        attach = walk.get("connect_end", False)
        branch = dict(
            anchor_enu_m=points[0], points_enu_m=points[1:-1] if attach else points[1:]
        )
        if attach:
            branch["end_enu_m"] = points[-1]
        branches.append(branch)
    return branches


def build(stage, audit):
    spec = site.read(SPEC)
    config = site.read(site.scene / "presentation.json")
    manifest = site.read(site.scene / "manifest.json")
    field_file = site.scene / manifest["heightfield_url"]
    graph_file = site.scene / "navigation.json"
    pins = spec["pins"]
    assert pins == dict(
        presentation=config["asset_sha256"],
        model=manifest["model"]["sha256"],
        heightfield=site.pin(field_file),
        navigation=site.pin(graph_file),
    )
    field, graph = site.read(field_file), site.read(graph_file)

    paved = walkway(spec)
    beds = unary_union([Polygon(row) for row in spec["planting_beds"]]).difference(
        paved
    )
    lawn = Polygon(spec["lawn"]).difference(paved.union(beds))
    walks, ground, frame, details, trees = [], [], [], [], []
    site.drape(walks, field, paved, (178, 167, 144), 0.071, 0.46)
    site.drape(ground, field, lawn, (118, 145, 83), 0.057, 0.62)
    site.drape(ground, field, beds, (111, 102, 73), 0.059, 0.51)
    exhibits, flagstones = [], []
    geology_boxes, flagstone_area = geology_exhibits(
        exhibits, flagstones, field, spec["geology_exhibits"], beds, paved
    )
    supports = [
        poly for door in spec["gateways"] for poly in gateway(frame, field, door)
    ]
    fixtures = furnishings(details, field, spec)
    assert all(
        not geology.intersects(fixture)
        for geology in geology_boxes
        for fixture in fixtures
    )
    erratic, wood, signs = [], [], []
    specimens = spec["geology_exhibits"]["specimens"]
    specimen_boxes = []
    for name, parts, is_wood in (
        ("granite_erratic", erratic, False),
        ("petrified_wood", wood, True),
    ):
        row = specimens[name]
        specimen_boxes.append(stone_specimen(parts, field, row, is_wood))
        specimen_boxes.append(specimen_sign(signs, field, row["panel"]))
    occupied = supports + fixtures + planting(trees, field, spec, paved) + geology_boxes
    for shape in specimen_boxes:
        assert beds.covers(shape) and paved.distance(shape) > 0.26
        assert all(shape.disjoint(existing) for existing in occupied)
        occupied.append(shape)
    north_parts = []
    north = spec["north_entry_furnishings"]
    lamp = north["globe_lamps"]
    new_fixtures = [globe_lamp(north_parts, field, *xy, lamp) for xy in lamp["enu_m"]]
    new_fixtures.append(north_bench(north_parts, field, north["bench"]))
    for shape in new_fixtures:
        assert paved.distance(shape) > 0.12, shape.bounds
        assert all(shape.disjoint(existing) for existing in occupied), (
            shape.bounds,
            [existing.bounds for existing in occupied if shape.intersects(existing)],
        )
        occupied.append(shape)
    paint, wayfinding = [], []
    frontage = spec["fifteenth_frontage"]
    frontage_surface, paint_area = fifteenth_crosswalk(walks, paint, field, spec, paved)
    sign_box = museum_sign(wayfinding, field, frontage["museum_sign"])
    assert frontage_surface.distance(sign_box) > 0.64
    assert all(sign_box.disjoint(existing) for existing in occupied)
    occupied.append(sign_box)
    branches = paths(
        spec, paved, occupied, lambda e, n: site.ground_height(field, e, n)
    )
    old_edges = {
        frozenset((a, b)) for a, b, _, kind in graph["edges"] if kind == "path"
    }
    retired = []
    for a, b in zip(spec["old_spine"][:-1], spec["old_spine"][1:], strict=True):
        if frozenset([a, b]) in old_edges:
            retired.append([graph["nodes_enu_m"][i] for i in (a, b)])
    assert len(retired) == len(spec["old_spine"]) - 2
    assert branches[0]["anchor_enu_m"] == graph["nodes_enu_m"][spec["old_spine"][0]]
    assert branches[0]["end_enu_m"] == graph["nodes_enu_m"][spec["old_spine"][-1]]
    court_anchor, road_anchor = frontage["court_anchor"], frontage["road_anchor"]
    assert frozenset((court_anchor, road_anchor)) in old_edges
    court, road = (graph["nodes_enu_m"][i] for i in (court_anchor, road_anchor))
    axis = frontage["crossing_axis_enu_m"]
    assert axis[0] == court == branches[0]["anchor_enu_m"]
    assert road == frontage["road_tie_enu_m"]
    (junction,) = [point for point in axis if point[1] == road[1]]
    shoulder = [round((junction[0] + road[0]) / 2, 3), road[1]]
    lines = [LineString(axis), LineString([junction, shoulder, road])]
    for line in lines:
        assert frontage_surface.union(paved).covers(line.buffer(0.42))
        assert all(line.distance(shape) > 0.82 for shape in occupied)
    branches.extend(
        [
            dict(anchor_enu_m=court, points_enu_m=axis[1:]),
            dict(anchor_enu_m=junction, points_enu_m=[shoulder], end_enu_m=road),
        ]
    )
    retired.append([court, road])
    joints, north_soil, north_beds, north_lamps, north_terrain = [], [], [], [], []
    previous = paved.union(frontage_surface)
    authored = spec["north_sidewalk"]
    patch = authored["grade_patch"]
    grade = unthank_grade(field, patch)
    north, north_area, outer_beds, lamp_boxes = north_sidewalk_finish(
        walks, joints, north_soil, north_beds, north_lamps, grade, spec, previous
    )
    foundation = site.scene / config["landcover_l2"]["url"]
    assert site.pin(foundation) == patch["source_foundation_sha256"]
    museum = import_module("build-knight-museum-stair")
    museum.grade_cells(
        north_terrain,
        field,
        foundation,
        patch["trim_cells_enu_m"],
        north.union(outer_beds),
        lambda e, n: grade(e, n) + 0.07,
        cell=0.5,
    )
    for mesh in north_terrain:
        mesh.visual.vertex_colors = (*patch["retained_lawn_rgb"], 255)
    residence = site.scene / "bean-unthank-review/site.json"
    assert site.pin(residence) == authored["residential_descriptor_sha256"]
    facades = unary_union(
        [Polygon(item["footprint_enu_m"]) for item in site.read(residence)["buildings"]]
    )
    assert north.distance(facades) > 0.32, north.distance(facades)
    for shape in lamp_boxes:
        assert north.distance(shape) > 0.11, (shape.bounds, north.distance(shape))
        assert shape.disjoint(previous) and all(
            shape.disjoint(existing) for existing in occupied
        )
        occupied.append(shape)
    assert all(
        LineString(row["axis"]).distance(facades) > 0.78 for row in authored["routes"]
    )
    north_edges = paths(
        {"walks": authored["routes"]}, north.union(previous), occupied, grade
    )
    branches.extend(north_edges)
    stage.mkdir(parents=True, exist_ok=True)
    model, descriptor = stage / "site.glb", stage / "site.json"
    faces = site.export(
        model,
        (GROUND, walks, "landscape-surface"),
        (GREEN, ground, "landscape-surface"),
        (FRAME, frame, "landscape-detail"),
        (DETAIL, details, "landscape-detail"),
        (PLANT, trees, "landscape-vegetation"),
        (GEOLOGY, exhibits, "landscape-detail"),
        (FLAGSTONES, flagstones, "landscape-surface"),
        (ERRATIC, erratic, "landscape-detail"),
        (PETRIFIED_WOOD, wood, "landscape-detail"),
        (SPECIMEN_SIGNS, signs, "landscape-detail"),
        (NORTH_FIXTURES, north_parts, "landscape-detail"),
        (CROSSWALK, paint, "landscape-surface"),
        (MUSEUM_SIGN, wayfinding, "landscape-detail"),
        (NORTH_JOINTS, joints, "landscape-surface"),
        (UNTHANK_SOIL, north_soil, "landscape-surface"),
        (UNTHANK_BEDS, north_beds, "landscape-vegetation"),
        (UNTHANK_LAMPS, north_lamps, "landscape-detail"),
        (UNTHANK_TERRAIN, north_terrain, "landscape-surface"),
        surface_layer=GROUND,
    )
    site.fairmount.write_json(
        descriptor,
        dict(
            source_presentation_sha256=pins["presentation"],
            source_base_model_sha256=pins["model"],
            source_heightfield_sha256=pins["heightfield"],
            source_navigation_sha256=pins["navigation"],
            url=f"{PACKAGE}/site.glb",
            sha256=site.pin(model),
            ground_node=UNTHANK_TERRAIN,
            terrain_grid_cut=dict(
                cells_enu_m=patch["trim_cells_enu_m"],
                source_foundation_sha256=patch["source_foundation_sha256"],
                cut_lawn_extension=True,
            ),
            buildings=[],
            closed_site_boxes_enu_m=[list(poly.bounds) for poly in occupied],
            walkable_ground=dict(
                bounds_enu_m=[list(previous.bounds), *authored["bounds_enu_m"]],
                paths=branches,
                retired_path_edges_enu_m=retired,
            ),
        ),
        compact=True,
    )
    stats = dict(
        paving_area_m2=round(paved.area, 3),
        planting_area_m2=round(beds.area, 3),
        lawn_area_m2=round(lawn.area, 3),
        route_lengths_m=[
            round(LineString(row["axis"]).length, 3) for row in spec["walks"]
        ],
        route_edges=[
            len(row["points_enu_m"]) + int("end_enu_m" in row) for row in branches
        ],
        retired_path_edges=len(retired),
        frontage_surface_area_m2=round(frontage_surface.area, 3),
        crosswalk_paint_m2=round(paint_area, 3),
        crossing_length_m=round(lines[0].length, 3),
        crossing_paint_bars=len(frontage["paint_north_and_width_m"]),
        north_sidewalk_addition_m2=round(north_area, 3),
        unthank_planting_m2=round(outer_beds.area, 3),
        unthank_terrain_cells=len(patch["trim_cells_enu_m"]),
        north_sidewalk_lengths_m=[
            round(LineString(row["axis"]).length, 3) for row in authored["routes"]
        ],
        unthank_lamps=len(lamp_boxes),
        unthank_shrub_groups=len(authored["shrub_groups"]),
        sign_clearance_m=round(frontage_surface.distance(sign_box), 3),
        gate_posts=len(supports),
        sleeved_north_gate_posts=4,
        added_north_lamps=len(lamp["enu_m"]),
        added_north_benches=1,
        north_fixture_walk_clearance_m=round(
            min(paved.distance(shape) for shape in new_fixtures), 3
        ),
        collision_boxes=len(occupied),
        geology_collision_boxes=len(geology_boxes) + len(specimen_boxes),
        specimen_walk_clearance_m=round(
            min(paved.distance(b) for b in specimen_boxes), 3
        ),
        flagstone_area_m2=round(flagstone_area, 3),
        faces=faces,
        asset_sha256=site.pin(model),
        descriptor_sha256=site.pin(descriptor),
    )
    site.fairmount.write_json(audit, stats)
    print(stats)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", required=True, type=Path)
    parser.add_argument("--audit", required=True, type=Path)
    args = parser.parse_args()
    build(args.stage, args.audit)
