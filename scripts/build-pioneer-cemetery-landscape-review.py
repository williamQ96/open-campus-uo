# SPDX-License-Identifier: Apache-2.0
"""Rebuild the documented paths and landmarks in Eugene Pioneer Cemetery."""

import argparse
from functools import partial
from hashlib import sha256
from importlib import import_module
import json
from pathlib import Path

import numpy as np
from shapely import constrained_delaunay_triangles
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
import trimesh

landscape = import_module("build-hamilton-dunes-review")
frontage = import_module("build-onyx-university-frontages-review")
fairmount = landscape.fairmount
geometry = landscape.geometry
beam = fairmount.beam
root, scene = fairmount.ROOT, fairmount.SCENE

PACKAGE = "pioneer-cemetery-landscape-review"
GROUND = "pioneer-cemetery-paving"
STAIR = "pioneer-cemetery-east-stairs"
WALK_SUPPORT = "pioneer-cemetery-walkable-support"
DETAILS = "pioneer-cemetery-monuments"
CANOPY = "pioneer-cemetery-canopy"
GAR_MONUMENT = "pioneer-gar-monument"
GAR_INSCRIPTIONS = "pioneer-gar-inscriptions"
GARRETT_ROSE = "pioneer-garrett-heritage-rose"
GARRETT_PLOT = "pioneer-garrett-plot-stonework"
SQUARE_LAWN = "pioneer-memorial-square-lawn-remnant"

GRAVEL = (166, 152, 119)
SHOULDER = (137, 135, 104)
CONCRETE = (179, 170, 148)
STONE = (137, 134, 120)
STONE_DARK = (104, 105, 92)
IRON = (81, 77, 65)
MARBLE = (162, 168, 160)
SOIL = (119, 103, 82)
GLYPHS = {
    "Z": (((0, 1), (1, 1), (0, 0), (1, 0)),),
    **frontage.GLYPHS,
    "0": frontage.GLYPHS["O"],
    "-": (((0.15, 0.45), (0.85, 0.45)),),
    "X": (((0, 0), (1, 1)), ((0, 1), (1, 0))),
    "A": (((0, 0), (0.50, 1), (1, 0)), ((0.23, 0.46), (0.77, 0.46))),
    "B": (
        ((0, 0), (0, 1), (0.77, 1), (0.98, 0.83), (0.71, 0.55), (0, 0.55)),
        ((0.71, 0.55), (1, 0.34), (0.86, 0), (0, 0)),
    ),
    "C": (
        (
            (0.92, 0.92),
            (0.71, 1),
            (0.24, 1),
            (0, 0.77),
            (0, 0.23),
            (0.25, 0),
            (0.75, 0),
            (1, 0.17),
        ),
    ),
    "D": (
        (
            (0, 0),
            (0, 1),
            (0.55, 1),
            (0.91, 0.80),
            (0.98, 0.52),
            (0.89, 0.19),
            (0.55, 0),
            (0, 0),
        ),
    ),
    "F": (((0, 0), (0, 1), (1, 1)), ((0, 0.53), (0.82, 0.53))),
    "G": (
        (
            (0.96, 0.86),
            (0.78, 1),
            (0.25, 1),
            (0, 0.77),
            (0, 0.24),
            (0.25, 0),
            (1, 0),
            (1, 0.44),
            (0.58, 0.44),
        ),
    ),
    "J": (((1, 1), (1, 0.24), (0.78, 0), (0.24, 0), (0, 0.24)),),
    "K": (((0, 0), (0, 1)), ((1, 1), (0, 0.45), (1, 0))),
    "L": (((0, 1), (0, 0), (1, 0)),),
    "M": (((0, 0), (0, 1), (0.5, 0.43), (1, 1), (1, 0)),),
    "P": (((0, 0), (0, 1), (0.78, 1), (1, 0.80), (0.78, 0.56), (0, 0.56)),),
    "Q": (
        (
            (0.32, 0),
            (0.09, 0.19),
            (0.01, 0.48),
            (0.09, 0.81),
            (0.32, 1),
            (0.69, 1),
            (0.91, 0.81),
            (0.99, 0.48),
            (0.91, 0.19),
            (0.69, 0),
            (0.32, 0),
        ),
        ((0.62, 0.25), (1, -0.04)),
    ),
    "V": (((0, 1), (0.50, 0), (1, 1)),),
    "W": (((0, 1), (0.22, 0), (0.50, 0.59), (0.78, 0), (1, 1)),),
    "2": (((0, 0.78), (0.20, 1), (0.79, 1), (1, 0.75), (0.86, 0.50), (0, 0), (1, 0)),),
    "4": (((0.73, 0), (0.73, 1), (0, 0.29), (1, 0.29)),),
    "5": (
        (
            (1, 1),
            (0.1, 1),
            (0.03, 0.53),
            (0.73, 0.53),
            (0.96, 0.38),
            (0.90, 0.15),
            (0.69, 0),
            (0.06, 0.05),
        ),
    ),
    "6": (
        (
            (0.84, 1),
            (0.27, 1),
            (0.06, 0.70),
            (0.06, 0.19),
            (0.27, 0),
            (0.76, 0),
            (0.94, 0.18),
            (0.94, 0.42),
            (0.76, 0.56),
            (0.27, 0.56),
            (0.06, 0.41),
        ),
    ),
    "7": (((0, 1), (1, 1), (0.32, 0)),),
    "8": (
        (
            (0.82, 0.5),
            (1, 0.70),
            (0.83, 1),
            (0.18, 1),
            (0, 0.70),
            (0.18, 0.5),
            (0.82, 0.5),
            (1, 0.30),
            (0.82, 0),
            (0.18, 0),
            (0, 0.30),
            (0.18, 0.5),
        ),
    ),
    ".": (((0.52, 0), (0.52, 0.085)),),
    ",": (((0.54, 0.08), (0.47, -0.08)),),
}


def read(path):
    return json.loads(path.read_bytes())


def pin(path):
    return sha256(path.read_bytes()).hexdigest()


def ground_height(field, e, n):
    return landscape.absolute_grade(field, e, n)


def solid(parts, shape, bottom, top, color):
    parts.append(landscape.cap(shape, bottom, top, color))


def flat_box(parts, e, n, width, depth, bottom, top, color):
    solid(
        parts,
        box(e - width / 2, n - depth / 2, e + width / 2, n + depth / 2),
        bottom,
        top,
        color,
    )


def drape(parts, field, shape, color, lift, cell):
    landscape.top_surface(
        parts, shape, lambda e, n: ground_height(field, e, n) + lift, color, cell=cell
    )


def terrain_height_function(mesh):
    cache = {}

    def top(e, n):
        key = (round(e / 0.28), round(n / 0.28))
        if key not in cache:
            se, sn = key[0] * 0.28, key[1] * 0.28
            loc, _, _ = mesh.ray.intersects_location(
                [(se, 100, -sn)], [(0, -1, 0)], multiple_hits=False
            )
            cache[key] = float(loc[0][1]) if len(loc) else None
        return cache[key]

    return top


def drape_above_terrain(parts, field, shape, color, terrain_top):
    def height(e, n):
        terrain = terrain_top(e, n)
        base = ground_height(field, e, n) + 0.082
        return max(base, terrain + 0.03) if terrain is not None else base

    landscape.top_surface(parts, shape, height, color, cell=0.56)


def named_path_footprints(spec):
    centerlines = [
        (LineString(row["centerline_enu_m"]), row["width_m"]) for row in spec["roads"]
    ]
    bases = [line.buffer(width / 2, cap_style="flat") for line, width in centerlines]
    roads = unary_union(bases)
    approach = Polygon(spec["northwest_refinement"]["west_approach_outline_enu_m"])
    return roads, approach


def memorial_square_surfaces(spec):
    info = spec["memorial_square_surfaces"]
    window = box(*info["survey_window_enu_m"])
    gravel = Polygon(info["gravel_enu_m"])
    assert gravel.is_valid
    concrete = LineString(info["maintenance_walk_centerline_enu_m"]).buffer(
        info["maintenance_walk_width_m"] / 2, cap_style="flat", join_style="mitre"
    )
    return window, gravel, concrete


def kelley_drive_footprint(info):
    w, e = info["survey_west_east_m"]
    controls = info["width_controls_north_west_east_m"]
    bounds = box(w, controls[-1][0], e, controls[0][0])
    road = Polygon(
        [(west, north) for north, west, _ in controls]
        + [(east, north) for north, _, east in reversed(controls)]
    )
    assert road.is_valid and bounds.covers(road)
    return bounds, road


def named_paths(parts, walkable, field, spec, terrain_top=None):
    roads, approach = named_path_footprints(spec)
    window, gravel, concrete = memorial_square_surfaces(spec)
    gar_window, gar_kelley = kelley_drive_footprint(spec["kelley_drive_gar_reach"])
    south_window, south_kelley = kelley_drive_footprint(spec["kelley_drive_south_reach"])
    north_window, north_kelley = kelley_drive_footprint(spec["kelley_drive_north_reach"])
    risdon_window, risdon_kelley = kelley_drive_footprint(spec["risdon_lane_north_reach"])
    ordinary = roads.difference(
        unary_union([window, gravel, gar_window, south_window, north_window, risdon_window])
    )
    square = gravel.union(concrete)
    local_roads = gravel.union(gar_kelley).union(south_kelley).union(north_kelley).union(risdon_kelley)
    paving = unary_union([ordinary, local_roads, concrete, approach])
    area = Polygon(spec["parcel"]["outline_enu_m"])
    shoulders = paving.buffer(0.43).difference(paving).intersection(area)
    drape(parts, field, ordinary.difference(approach), GRAVEL, 0.082, 2.0)
    drape(parts, field, approach, (146, 143, 132), 0.096, 1.10)
    drape(parts, field, shoulders, SHOULDER, 0.058, 2.0)
    drape(walkable, field, gravel.difference(concrete), GRAVEL, 0.082, 1.12)
    drape(walkable, field, gar_kelley, GRAVEL, 0.082, 1.12)
    drape(walkable, field, south_kelley, GRAVEL, 0.082, 1.12)
    if terrain_top is None:
        drape(walkable, field, north_kelley, GRAVEL, 0.082, 1.12)
        drape(walkable, field, risdon_kelley, GRAVEL, 0.082, 1.12)
    else:
        drape_above_terrain(walkable, field, north_kelley, GRAVEL, terrain_top)
        drape_above_terrain(walkable, field, risdon_kelley, GRAVEL, terrain_top)
    drape(walkable, field, concrete, (183, 177, 153), 0.087, 0.47)
    return paving, square, gar_kelley, south_kelley, north_kelley, risdon_kelley


def square_footing(parts, field, surface, terrain_top=None):
    west, south, east, north = surface.bounds

    def height(e, n):
        # Blend to the original standing datum at the four road tie-ins.
        distance = min(e - west, east - e, n - south, north - n)
        fraction = np.clip(distance / 1.6, 0, 1)
        base = ground_height(field, e, n) + 0.082 * fraction
        if terrain_top is not None:
            terrain = terrain_top(e, n)
            if terrain is not None:
                base = max(base, terrain + 0.03 * fraction)
        return base

    landscape.top_surface(parts, surface, height, GRAVEL, cell=0.46)


def rankin_frontage_footprint(spec):
    frontage = spec["rankin_fringe"]["sidewalk"]
    line = LineString(frontage["centerline_enu_m"])
    footprint = line.buffer(frontage["width_m"] / 2, cap_style="flat")
    walls = [
        LineString(row).buffer(0.20, cap_style="flat") for row in spec["southern_walls"]
    ]
    return footprint.difference(unary_union(walls)), walls


def rankin_frontage(parts, field, spec):
    footprint, walls = rankin_frontage_footprint(spec)
    drape(parts, field, footprint, (150, 147, 134), 0.097, 1.12)
    return footprint.area, [
        unary_union(walls[:2]).bounds,
        unary_union(walls[2:]).bounds,
    ]


def branch_lengths(registered, paths, paving, obstacles):
    available = set(map(tuple, registered))
    lengths = []
    for path in paths:
        assert tuple(path["anchor_enu_m"]) in available
        points = [path["anchor_enu_m"], *path["points_enu_m"]]
        if "end_enu_m" in path:
            assert tuple(path["end_enu_m"]) in available
            points.append(path["end_enu_m"])
        spans = np.linalg.norm(np.diff(points, axis=0), axis=1)
        assert all(0.05 < span < 20 for span in spans)
        line = LineString(points)
        assert line.distance(obstacles) > 0.56
        assert line.difference(paving.buffer(0.13)).length < 0.40
        lengths.append(round(line.length, 2))
        available.update(map(tuple, path["points_enu_m"]))
    return lengths


def plot_curb(parts, field, line, material, *, elevation=None):
    elevation = elevation or partial(ground_height, field)
    points = list(line.coords)
    for a, b in zip(points, points[1:]):
        span = LineString([a, b])
        count = max(1, int(np.ceil(span.length / 1.4)))
        for i in range(count):
            part = LineString(
                [
                    span.interpolate(i / count, normalized=True),
                    span.interpolate((i + 1) / count, normalized=True),
                ]
            )
            mesh = landscape.cap(
                part.buffer(0.105, cap_style="flat"), -0.05, 0.14, material
            )
            mesh.vertices[:, 1] += [elevation(e, -z) for e, _, z in mesh.vertices]
            parts.append(mesh)


def internal_landscape(paving, details, field, spec, main_paths):
    curbs = []
    previous = spec["grave_plot_edges"]
    additions = [
        *spec["perimeter_refinement"]["grave_plot_edges"],
        *spec["northwest_refinement"]["grave_plot_edges"],
    ]
    for index, row in enumerate([*previous, *additions]):
        points = row["points_enu_m"]
        line = LineString([*points, points[0]] if row["closed"] else points)
        material = CONCRETE if row["material"] == "concrete" else STONE
        curb = line.buffer(0.105, cap_style="flat", join_style="mitre")
        assert not curb.intersects(main_paths)
        if index >= len(previous):
            assert all(curb.distance(existing) > 0.22 for existing in curbs)
        curbs.append(curb)
        plot_curb(details, field, line, material)
    alleys = []
    for row in spec["inner_alleys"]:
        center = LineString(row["centerline_enu_m"])
        strip = center.buffer(row["width_m"] / 2, cap_style="flat")
        alley = strip.difference(unary_union([main_paths, *curbs]).buffer(0.1))
        assert alley.area / strip.area >= 0.85
        drape(paving, field, alley, (147, 159, 112), 0.086, 1.15)
        alleys.append(alley)
    return unary_union(alleys), sum(edge.area for edge in curbs)


def northwest_planting(ground, field, spec, paving):
    info = spec["northwest_refinement"]
    trail = info["short_grass_track"]
    trace = LineString(trail["centerline_enu_m"])
    grass = trace.buffer(trail["width_m"] / 2, cap_style="flat").difference(
        paving.buffer(0.24)
    )
    drape(ground, field, grass, (152, 154, 112), 0.079, 0.84)
    ivy = []
    for outline in info["north_ivy_outlines_enu_m"]:
        patch = Polygon(outline).difference(paving.buffer(0.62))
        assert patch.is_valid and patch.area > 3
        drape(ground, field, patch, (105, 131, 76), 0.069, 0.64)
        ivy.append(patch)
    return {
        "west_approach_m2": round(Polygon(info["west_approach_outline_enu_m"]).area, 2),
        "grass_trace_m": round(trace.length, 2),
        "grass_trace_m2": round(grass.area, 2),
        "ivy_m2": round(sum(patch.area for patch in ivy), 2),
    }


def perimeter_landscape(ground, details, field, spec, paving, alleys):
    info = spec["perimeter_refinement"]
    parcel = Polygon(spec["parcel"]["outline_enu_m"])
    street = read(root / "data/metadata/university-south-axis.json")
    west = [(e, n) for n, e, _ in street["west_walk"]]
    east = [(e, n) for n, _, e in reversed(street["west_walk"])]
    sidewalk = Polygon([*west, *east])
    stair = spec["east_stair"]
    landing = box(
        stair["top_east_m"] - 0.78,
        stair["north_m"] - 1.38,
        stair["bottom_east_m"] + 0.16,
        stair["north_m"] + 1.38,
    )
    rankin = spec["rankin_fringe"]["sidewalk"]
    frontage = LineString(rankin["centerline_enu_m"]).buffer(
        rankin["width_m"] / 2, cap_style="flat"
    )
    clear = unary_union([paving.buffer(0.43), alleys, sidewalk, landing, frontage])
    keep_open = clear.union(
        unary_union([Polygon(x) for x in street["approach_paving"]])
    ).buffer(0.12)

    corner = info["corner_return"]
    width = corner["width_m"]
    wall_points = corner["points_enu_m"]
    wall = LineString(wall_points)
    wall_footprint = wall.buffer(width / 2 + 0.025)
    assert wall_footprint.distance(clear) > 0.21
    for a, b, rise in zip(wall_points, wall_points[1:], corner["rises_m"]):
        foot = landscape.rect_on(a, b, width)
        cap = LineString([a, b]).buffer(width / 2 + 0.025, cap_style="square")
        for shape, bottom, top, color in (
            (foot, -0.22, rise - 0.064, (176, 173, 161)),
            (cap, rise - 0.064, rise, (155, 153, 138)),
        ):
            mesh = landscape.cap(shape, bottom, top, color)
            mesh.vertices[:, 1] += [
                ground_height(field, e + 0.12, -z) for e, _, z in mesh.vertices
            ]
            details.append(mesh)

    grass = np.array([160, 183, 118])
    palettes = {
        "open": (168, 174, 117),
        "dry": (172, 169, 119),
        "grove": (153, 153, 109),
    }
    planted = Polygon()
    areas = {}
    for row in info["verge_zones"]:
        zone = (
            Polygon(row["outline_enu_m"])
            .intersection(parcel)
            .difference(keep_open.union(wall_footprint).union(planted))
        )
        assert zone.is_valid and zone.area > 10
        begin = len(ground)
        drape(ground, field, zone, grass, 0.068, 0.95)
        xy = ground[begin].vertices[:, [0, 2]]
        points = [Point(e, -z) for e, z in xy]
        strength = np.minimum([p.distance(zone.boundary) for p in points], 1.0)
        variation = np.sin(xy[:, 0] * 0.91 + xy[:, 1] * 0.63)[:, None] * 2.8
        delta = np.array(palettes[row["mood"]]) - grass
        ground[begin].visual.vertex_colors[:, :3] = np.rint(
            grass + strength[:, None] * (delta + variation)
        ).astype(np.uint8)
        planted = planted.union(zone)
        areas[row["id"]] = round(zone.area, 2)

    established = [
        Point(row["position_enu_m"])
        for row in [
            *spec["heritage_rose_positions"],
            *spec["charles_lawson_roses"]["placements"],
        ]
    ]
    leaves = (
        (91, 115, 68),
        (111, 128, 75),
        (94, 112, 69),
        (105, 123, 73),
        (113, 131, 80),
        (121, 135, 79),
    )
    for index, row in enumerate(info["low_planting"]):
        e, n = row["position_enu_m"]
        center = Point(e, n)
        radius, height = row["radius_m"], row["height_m"]
        assert keep_open.distance(center) > radius
        assert parcel.covers(center.buffer(radius))
        assert min(center.distance(p) for p in established) > radius + 1.0
        z = ground_height(field, e, n)
        for i, color in enumerate(leaves):
            angle = index * 1.37 + i * 2 * np.pi / 5
            offset = radius * 0.43 if i < 5 else 0.0
            x, y = e + offset * np.cos(angle), n + offset * np.sin(angle)
            top = height * (0.55 if i < 5 else 0.71)
            cylinder_between(
                details,
                (e, n, z - 0.03),
                (x, y, z + top),
                0.024,
                (100, 89, 71),
                sides=6,
            )
            orb(
                details,
                (x, y, z + top),
                (radius * 0.55, radius * 0.52, height * 0.29),
                color,
            )
    return {
        "verge_areas_m2": areas,
        "corner_return_length_m": round(wall.length, 2),
        "low_planting": len(info["low_planting"]),
    }


def support_structures(details, shelter_parts, field, spec):
    info = spec["support_structures"]
    maintenance = box(*info["maintenance_roof_bounds_enu_m"])
    shelter = box(*info["shelter_roof_bounds_enu_m"])
    wall = maintenance_building(details, field, maintenance, info)
    posts = caretaker_shelter(
        shelter_parts, field, shelter, info["shelter_roof_profile"]
    )
    return [list(shape.bounds) for shape in [wall, *posts]]


def maintenance_building(parts, field, outline, info):
    profile = info["maintenance_roof_profile"]
    tilt = profile["east_rise_per_m"]
    ridge = profile["ridge_z"] + 436 * tilt
    n = profile["ridge_north"]
    w, e = profile["ridge_west"], profile["ridge_east"]
    south, north, west, east = (
        profile[f"{side}_pitch"] for side in ("south", "north", "west", "east")
    )
    planes = np.array(
        [
            [tilt, south, ridge - south * n],
            [tilt, -north, ridge + north * n],
            [tilt + west, 0, ridge - west * w],
            [tilt - east, 0, ridge + east * e],
        ]
    )

    def roof(east_m, north_m):
        return float(np.min(planes @ [east_m, north_m, 1]))

    roof_cells = import_module("build-graduate-village-site-review").roof_cells
    roof_layer = import_module("build-longhouse-site-review").roof_layer
    for region, height in roof_cells(outline, planes):
        roof_layer(parts, region, height, 0.144, 0, (122, 118, 103), (146, 146, 130))

    # Broad eaves and a short ridge are visible in the nomination photographs.
    fascia = (125, 125, 111)
    for a, b in zip(outline.exterior.coords, list(outline.exterior.coords)[1:]):
        for i in range(16):
            p = np.array(a) + i / 16 * (np.array(b) - a)
            q = np.array(a) + (i + 1) / 16 * (np.array(b) - a)
            beam(parts, (*p, roof(*p) - 0.092), (*q, roof(*q) - 0.092), 0.092, fascia)
    for a, b in (
        ((w, n), (e, n)),
        ((outline.bounds[0], outline.bounds[1]), (w, n)),
        ((outline.bounds[0], outline.bounds[3]), (w, n)),
        ((outline.bounds[2], outline.bounds[1]), (e, n)),
        ((outline.bounds[2], outline.bounds[3]), (e, n)),
    ):
        line = np.linspace(a, b, 14)
        for x, y in zip(line, line[1:]):
            beam(
                parts,
                (*x, roof(*x) + 0.019),
                (*y, roof(*y) + 0.019),
                0.041,
                (155, 153, 136),
            )

    wall = outline.buffer(-info["maintenance_eave_inset_m"], join_style="mitre")
    west, south, east, north = wall.bounds
    edges = list(wall.exterior.coords)[:4]
    plinth = wall.buffer(0.029, join_style="mitre")
    grades = [ground_height(field, *pt) for pt in edges]
    base = min(grades) - 0.24
    top = min(roof(*pt) for pt in edges) - 0.021
    mortar = (143, 141, 127)
    solid(parts, wall, base, top, mortar)
    solid(parts, plinth, -0.29, 0.126, (151, 149, 135))
    vertices = parts[-1].vertices
    vertices[:, 1] += [ground_height(field, x, -z) for x, _, z in vertices]
    parts[-1].vertices = vertices

    # A running bond and closed exterior fittings preserve the masonry reading.
    walls = {
        "north": ((west, north), (east, north), (0, 1)),
        "south": ((west, south), (east, south), (0, -1)),
        "west": ((west, south), (west, north), (-1, 0)),
        "east": ((east, south), (east, north), (1, 0)),
    }
    palette = ((180, 176, 158), (176, 172, 154), (171, 169, 151), (182, 179, 160))
    for wall_index, (name, (a, b, normal)) in enumerate(walls.items()):
        anchor = np.array(a)
        direction = np.array(b) - anchor
        span = np.linalg.norm(direction)
        direction /= span
        normal = np.array(normal)
        openings = []
        for row in info["maintenance_openings"].get(name, []):
            x, width, h0, height, kind = row
            foot = ground_height(field, *(anchor + direction * x))
            openings.append(
                (x - width / 2, x + width / 2, foot + h0, foot + h0 + height, kind)
            )

        def xy(u, v):
            return anchor + direction * u + normal * v

        def add(left, right, inner, outer, low, high, color):
            solid(
                parts,
                Polygon(
                    [
                        xy(left, inner),
                        xy(right, inner),
                        xy(right, outer),
                        xy(left, outer),
                    ]
                ),
                low,
                high,
                color,
            )

        for row, z in enumerate(np.arange(base + 0.091, top - 0.012, 0.196)):
            height = min(top - 0.009, z + 0.183)
            for col, x in enumerate(np.arange(-0.197 * (row % 2), span, 0.396)):
                left, right = max(0.003, x + 0.004), min(span - 0.003, x + 0.391)
                if right - left < 0.025:
                    continue
                segment = [(left, right)]
                for u, v, lo, hi, _ in openings:
                    if lo < height and hi > z:
                        segment = [
                            piece
                            for x, y in segment
                            for piece in (
                                (x, min(y, u - 0.018)),
                                (max(x, v + 0.018), y),
                            )
                            if piece[1] - piece[0] > 0.028
                        ]
                for a0, a1 in segment:
                    grade = ground_height(field, *xy((a0 + a1) / 2, 0)) + 0.09
                    if height > grade:
                        add(
                            a0,
                            a1,
                            -0.003,
                            0.031,
                            max(z, grade),
                            height,
                            palette[(col + row * 7 + wall_index) % len(palette)],
                        )

        for left, right, low, high, kind in openings:
            surround = (119, 119, 105)
            infill = (74, 79, 71) if kind == "door" else (73, 91, 85)
            add(
                left - 0.038,
                right + 0.038,
                0.001,
                0.047,
                low - 0.030,
                high + 0.036,
                surround,
            )
            add(
                left + 0.022,
                right - 0.022,
                0.045,
                0.053,
                low + 0.022,
                high - 0.022,
                infill,
            )
            if kind == "door":
                add(
                    left - 0.035,
                    right + 0.035,
                    0.037,
                    0.076,
                    low - 0.031,
                    low + 0.020,
                    (158, 154, 136),
                )
                at = right - 0.13
                add(
                    at - 0.034,
                    at + 0.034,
                    0.054,
                    0.094,
                    low + 0.92,
                    low + 0.947,
                    (157, 146, 120),
                )
            else:
                mid = (left + right) / 2
                add(
                    mid - 0.019,
                    mid + 0.019,
                    0.051,
                    0.069,
                    low + 0.025,
                    high - 0.025,
                    surround,
                )
                add(
                    left - 0.071,
                    right + 0.071,
                    0.035,
                    0.097,
                    low - 0.05,
                    low - 0.018,
                    (178, 172, 148),
                )
    return wall


def caretaker_shelter(parts, field, outline, profile):
    west, south, east, north = outline.bounds
    ridge_n = profile["ridge_north_m"]
    ridge_z = profile["ridge_height_m"]
    datum_east = profile["ridge_height_east_m"]
    south_pitch, north_pitch = profile["pitches"]
    rise_east = profile["east_rise_per_m"]
    finish = (129, 131, 120)
    fascia = (174, 154, 120)
    frame = (97, 79, 55)
    brace = (81, 76, 60)

    def roof(e, n):
        pitch = north_pitch if n >= ridge_n else south_pitch
        return ridge_z + rise_east * (e - datum_east) - pitch * abs(n - ridge_n)

    def sheet(region, floor, thickness, color):
        solid(parts, region, floor, floor + thickness, color)
        mesh = parts[-1]
        vertices = mesh.vertices
        vertices[:, 1] += [roof(e, -z) for e, _, z in vertices]
        mesh.vertices = vertices

    # Narrow closed sheet strips preserve the corrugated edges from underneath.
    stops = np.linspace(west, east, round((east - west) / 0.217) + 1)
    for x0, x1 in zip(stops, stops[1:]):
        x = [x0 + (x1 - x0) * v for v in (0, 0.22, 0.32, 0.57, 0.70, 1)]
        offset = (0, 0, 0.021, 0.021, 0, 0)
        for part, (a, b) in enumerate(zip(x, x[1:])):
            for c, d in ((south, ridge_n), (ridge_n, north)):
                sheet(box(a, c, b, d), -0.012, 0.012, finish)
                vertices = parts[-1].vertices
                vertices[:, 1] += np.interp(
                    vertices[:, 0], (a, b), offset[part : part + 2]
                )
                parts[-1].vertices = vertices
    for a, b in ((ridge_n - 0.093, ridge_n), (ridge_n, ridge_n + 0.093)):
        sheet(box(west - 0.019, a, east + 0.019, b), 0.022, 0.025, (151, 152, 138))

    for y in (south, north):
        a, b = (west, y), (east, y)
        beam(parts, (*a, roof(*a) - 0.070), (*b, roof(*b) - 0.070), 0.138, fascia)

    # Short corrugated gable boards enclose the roof triangle above the open bay.
    for x in (west + 0.047, east - 0.047):
        y_sections = tuple(np.linspace(south, ridge_n, 15)) + tuple(
            np.linspace(ridge_n, north, 15)[1:]
        )
        z0 = min(roof(x, south), roof(x, north)) - 0.031
        for i, (a, b) in enumerate(zip(y_sections, y_sections[1:])):
            poly = Polygon(
                [(a, -z0), (b, -z0), (b, -roof(x, b) + 0.022), (a, -roof(x, a) + 0.022)]
            )
            if poly.area < 0.001:
                continue
            depth = 0.097 + (0.014 if i % 2 else 0)
            panel = landscape.cap(poly, x - depth / 2, x + depth / 2, fascia)
            panel.vertices = panel.vertices[:, [1, 2, 0]] * [1, 1, -1]
            panel.fix_normals()
            parts.append(panel)
    # The photographic long-side band leaves the working opening below.
    north_wall = north - 0.30
    x_posts = np.linspace(west + 0.23, east - 0.24, 3)
    for start, end in zip(x_posts, x_posts[1:]):
        sections = np.linspace(start, end, round((end - start) / 0.164) + 1)
        for i, (a, b) in enumerate(zip(sections, sections[1:])):
            depth = 0.063 + (0.010 if i % 2 else 0)
            sheet(
                box(a, north_wall - depth, b, north_wall + depth), -0.67, 0.58, fascia
            )
    for x in x_posts:
        for y in (south + 0.30, north - 0.30):
            foot = ground_height(field, x, y)
            post = box(x - 0.084, y - 0.084, x + 0.084, y + 0.084)
            solid(parts, post, foot - 0.19, roof(x, y) - 0.074, frame)
            for inward in (-1, 1):
                dx = inward * 0.62
                if west + 0.16 < x + dx < east - 0.16:
                    beam(
                        parts,
                        (x, y, roof(x, y) - 0.76),
                        (x + dx, y, roof(x + dx, y) - 0.19),
                        0.085,
                        brace,
                    )
        # Across each bent, the raised tie and diagonal supports mark the open bay.
        a, b = south + 0.30, north - 0.30
        z0 = min(roof(x, a), roof(x, b)) - 0.237
        beam(parts, (x, a, z0), (x, b, z0), 0.138, brace)
        beam(
            parts,
            (x, ridge_n, z0),
            (x, ridge_n, roof(x, ridge_n) - 0.078),
            0.098,
            frame,
        )
        for y in (a, b):
            tip = y + 0.59 * (ridge_n - y)
            beam(parts, (x, y, roof(x, y) - 0.75), (x, tip, z0), 0.085, brace)
    for y in (south + 0.30, ridge_n, north - 0.30):
        beam(
            parts,
            (west, y, roof(west, y) - 0.156),
            (east, y, roof(east, y) - 0.156),
            0.113,
            brace,
        )

    return [
        box(x - 0.084, y - 0.084, x + 0.084, y + 0.084)
        for x in x_posts
        for y in (south + 0.30, north - 0.30)
    ]


def stairs(paved, parts, field, spec):
    center = spec["north_m"]
    stop, start = spec["top_east_m"], spec["bottom_east_m"]
    half = spec["width_m"] / 2
    taper = 0.05
    lower_profile = ground_height(field, start + 0.05, center) + 0.049
    upper_profile = ground_height(field, stop, center) + 0.082
    rise = (upper_profile - lower_profile) / spec["treads"]
    supports = []
    cuts = np.linspace(start, stop, spec["treads"] + 1)
    for i, (a, b) in enumerate(zip(cuts, cuts[1:])):
        land = box(b - 0.008, center - half, a + 0.004, center + half)
        z = max(lower_profile + (i + 1) * rise, ground_height(field, b, center) + taper)
        support = min(ground_height(field, a, center), z) - 0.30
        solid(paved, land, support, z, CONCRETE if i % 3 else (174, 166, 144))
        if i in (0, 3, 7, spec["treads"] - 1):
            supports.append((a, z))
    for e in (start, stop):
        land = box(
            e - 0.72 if e == stop else e,
            center - half,
            e if e == stop else e + 0.75,
            center + half,
        )
        drape(paved, field, land, CONCRETE, 0.10 if e == stop else 0.056, 0.50)
    for sign in (-1, 1):
        north = center + sign * (half - 0.06)
        post_caps = [(e, north, z + spec["rail_height_m"]) for e, z in supports]
        for cap, (_, height) in zip(post_caps, supports):
            beam(parts, (cap[0], cap[1], height - 0.025), cap, 0.025, IRON)
        for a, b in zip(post_caps, post_caps[1:]):
            beam(parts, a, b, 0.029, IRON)
            beam(
                parts, (a[0], a[1], a[2] - 0.30), (b[0], b[1], b[2] - 0.30), 0.017, IRON
            )
    return rise


def walls(parts, field, spans):
    colors = [STONE_DARK, (114, 113, 103), (125, 120, 107), (121, 120, 106)]
    for first, last in spans:
        a, b = np.asarray(first), np.asarray(last)
        vector = b - a
        length = np.linalg.norm(vector)
        unit = vector / length
        for i in range(int(np.ceil(length / 3.0))):
            here = a + unit * i * 3.0
            end = a + unit * min(length, (i + 1) * 3.0)
            ground = ground_height(field, *(0.5 * (here + end)))
            solid(
                parts,
                landscape.rect_on(here, end, 0.36),
                ground - 0.28,
                ground + 0.43,
                colors[(i + 1) % len(colors)],
            )
            for level in (0.10, 0.25, 0.40):
                normal = unit[::-1] * [1, -1] * 0.182
                start, finish = here + normal, end + normal
                beam(
                    parts,
                    (*start, ground + level),
                    (*finish, ground + level),
                    0.013,
                    (80, 81, 72),
                )
            solid(
                parts,
                landscape.rect_on(here, end, 0.397),
                ground + 0.425,
                ground + 0.51,
                (139, 137, 121),
            )


def text_strokes(parts, title, point, glyph_width, height, color):
    step = glyph_width * 1.23
    for i, letter in enumerate(title):
        at = (i - (len(title) - 1) / 2) * step - glyph_width / 2
        if letter == " ":
            continue
        for stroke in GLYPHS[letter]:
            points = [point(at + x * glyph_width, y * height) for x, y in stroke]
            for a, b in zip(points, points[1:]):
                beam(parts, a, b, height * 0.065, color)


def square_frame(center, bearing):
    angle = np.deg2rad(bearing)
    axis = np.array([np.sin(angle), np.cos(angle)])
    normal = np.array([-axis[1], axis[0]])

    def xy(e, n):
        return np.array(center) + e * axis + n * normal

    def plan(west, south, east, north):
        return Polygon(
            [xy(west, south), xy(east, south), xy(east, north), xy(west, north)]
        )

    return xy, plan, normal


def square_kiosk(parts, ground, field, info, ways):
    center = info["position_enu_m"]
    xy, plan, normal = square_frame(center, info["bearing_degrees"])
    base = ground_height(field, *center)
    width, depth = info["roof_width_m"] / 2, info["roof_depth_m"] / 2
    panel = info["board_width_m"] / 2
    eave = info["eave_m"]
    wood = (139, 86, 42)
    endgrain = (99, 62, 36)
    metal = (121, 112, 96)
    for side in (-1, 1):
        e = side * panel
        solid(
            parts,
            plan(e - 0.082, -0.074, e + 0.082, 0.074),
            base - 0.10,
            base + 2.49,
            wood,
        )
        for d in (-1, 1):
            beam(
                parts,
                (*xy(e, 0), base + 2.00),
                (*xy(e, d * depth * 0.71), base + eave - 0.018),
                0.087,
                endgrain,
            )
        for height in (0.99, 1.40, 1.90):
            cylinder_between(
                parts,
                (*xy(e, 0.069), base + height),
                (*xy(e, 0.091), base + height),
                0.021,
                (93, 97, 86),
                sides=8,
            )
    solid(parts, plan(-panel, -0.062, panel, 0.045), base + 0.89, base + 1.98, endgrain)
    for i in range(7):
        z = base + 0.90 + i * 0.154
        courses = ((145, 94, 49), (133, 82, 39), (121, 75, 38))
        solid(parts, plan(-panel, 0.042, panel, 0.073), z, z + 0.149, courses[i % 3])
    ridge = info["ridge_m"] - eave

    def roof_height(e, n):
        offset = float((np.asarray([e, n]) - center) @ normal)
        return base + eave + ridge * (1 - abs(offset) / depth)

    for offset in (-depth + 0.11, -0.05, depth - 0.11):
        a, b = xy(-width + 0.09, offset), xy(width - 0.09, offset)
        beam(
            parts,
            (*a, roof_height(*a) - 0.075),
            (*b, roof_height(*b) - 0.075),
            0.10,
            endgrain,
        )
    for e in (-width + 0.055, -panel, 0, panel, width - 0.055):
        ridge_pt = xy(e, 0)
        for off in (-depth, depth):
            pt = xy(e, off)
            beam(
                parts,
                (*ridge_pt, roof_height(*ridge_pt) - 0.041),
                (*pt, roof_height(*pt) - 0.041),
                0.096,
                wood,
            )

    # The metal sheets have trapezoidal ribs and open eaves over the timber frame.
    intervals = int(round(2 * width / 0.119))
    direction = xy(1, 0) - xy(0, 0)
    edges = np.linspace(-width, width, intervals + 1)
    for left, right in zip(edges, edges[1:]):
        steps = [left + (right - left) * f for f in (0, 0.22, 0.32, 0.60, 0.72, 1)]
        heights = (0, 0, 0.027, 0.027, 0, 0)
        for i, (a, b) in enumerate(zip(steps, steps[1:])):
            for south, north in ((-depth, 0), (0, depth)):
                solid(parts, plan(a, south, b, north), 0, 0.006, metal)
                vertices = parts[-1].vertices
                enu = vertices[:, [0, 2]] * [1, -1]
                along = (enu - center) @ direction
                vertices[:, 1] += [roof_height(e, n) for e, n in enu] + np.interp(
                    along, [a, b], heights[i : i + 2]
                )
                parts[-1].vertices = vertices
    for offset in (-0.054, 0.054):
        a, b = xy(-width, offset), xy(width, offset)
        beam(
            parts,
            (*a, roof_height(*a) + 0.037),
            (*b, roof_height(*b) + 0.037),
            0.036,
            (137, 123, 104),
        )

    # Rebuild the photographed layout with original, abstract notice content.
    for i, (e, z, w, h) in enumerate(
        [
            (0.64, 1.70, 0.26, 0.24),
            (0.63, 1.45, 0.28, 0.20),
            (0.60, 0.98, 0.33, 0.45),
            (0.24, 1.60, 0.28, 0.18),
            (0.25, 1.26, 0.28, 0.30),
            (0.25, 0.98, 0.28, 0.25),
            (-0.08, 1.54, 0.29, 0.30),
            (-0.09, 1.12, 0.34, 0.37),
            (-0.54, 1.28, 0.28, 0.29),
            (-0.88, 1.28, 0.28, 0.29),
        ]
    ):
        solid(
            parts, plan(e, 0.075, e + w, 0.088), base + z, base + z + h, (212, 210, 181)
        )
        if i >= 8:
            solid(
                parts,
                plan(e + 0.019, 0.088, e + w - 0.019, 0.091),
                base + z + 0.022,
                base + z + h - 0.022,
                (50, 72, 39),
            )
            for x, y, color in (
                (0.062, 0.097, (180, 102, 107)),
                (0.124, 0.17, (153, 84, 93)),
                (0.175, 0.21, (215, 142, 149)),
            ):
                pt = xy(e + x, 0.093)
                orb(parts, (*pt, base + z + y), (0.024, 0.006, 0.021), color, 0)
        else:
            for j in range(3 if h < 0.22 else 5):
                a, b = xy(e + 0.026, 0.094), xy(e + w - 0.026 - 0.011 * (j % 3), 0.094)
                hline = base + z + h * (0.72 - 0.105 * j)
                beam(parts, (*a, hline), (*b, hline), 0.005, (112, 116, 92))
    kiosk = plan(-panel - 0.083, -0.12, panel + 0.083, 0.12)
    assert kiosk.distance(ways) > 0.75
    drape(ground, field, plan(-1.44, -0.70, 1.44, 1.41), (154, 146, 120), 0.065, 0.77)
    return list(kiosk.bounds)


def square_information_sign(parts, field, info, ways):
    center = info["sign_position_enu_m"]
    xy, plan, _ = square_frame(center, info["sign_bearing_degrees"])
    base = ground_height(field, *center)
    wood = (124, 77, 45)
    for e in (-0.71, 0.71):
        solid(
            parts,
            plan(e - 0.049, -0.047, e + 0.049, 0.047),
            base - 0.10,
            base + 1.75,
            wood,
        )
        for h in (1.72, 1.75, 1.78):
            inset = (h - 1.72) * 0.62
            solid(
                parts,
                plan(
                    e - 0.049 + inset, -0.047 + inset, e + 0.049 - inset, 0.047 - inset
                ),
                base + h,
                base + h + 0.034,
                (150, 108, 72),
            )
    crest = [
        (-0.68, 1.63),
        (-0.49, 1.63),
        (-0.30, 1.71),
        (-0.13, 1.77),
        (0, 1.78),
        (0.13, 1.77),
        (0.30, 1.71),
        (0.49, 1.63),
        (0.68, 1.63),
        (0.68, 0.71),
        (-0.68, 0.71),
    ]
    # Build in a local width/height plane before standing the panel upright.
    panel = landscape.cap(Polygon([(e, -h) for e, h in crest]), -0.061, 0.069, wood)
    coordinates = np.asarray([(*xy(e, d), base + h) for e, d, h in panel.vertices])
    panel.vertices = coordinates[:, [0, 2, 1]] * [1, 1, -1]
    panel.fix_normals()
    parts.append(panel)
    solid(
        parts, plan(-0.65, 0.065, 0.65, 0.079), base + 0.756, base + 1.603, (35, 66, 46)
    )
    ink = (220, 218, 188)
    for title, z, w, h in [
        ("1872", 1.683, 0.028, 0.035),
        ("EUGENE PIONEER CEMETERY", 1.506, 0.042, 0.058),
        ("CIVIL WAR VETERANS PLOT", 0.961, 0.030, 0.041),
        ("MEMORIAL DAY CEREMONY", 0.899, 0.033, 0.044),
        ("PUBLIC INVITED", 0.797, 0.025, 0.033),
    ]:
        text_strokes(
            parts, title, lambda e, h: (*xy(-e, 0.084), base + z + h), w, h, ink
        )
    for i, w in enumerate((0.54, 0.51, 0.56, 0.48, 0.47, 0.53, 0.40, 0.54)):
        z = base + 1.411 - i * 0.053
        beam(parts, (*xy(-w, 0.083), z), (*xy(w, 0.083), z), 0.008, (153, 158, 124))
    banner = plan(-0.767, -0.077, 0.767, 0.084)
    assert banner.distance(ways) > 0.75
    return list(banner.bounds)


def square_benches(parts, ground, field, row, ways):
    center, bearing = row["position_enu_m"], row["bearing_degrees"]
    xy, plan, _ = square_frame(center, bearing)
    width, length = row["platform_size_m"]
    footprint = plan(-width / 2, -length / 2, width / 2, length / 2)
    assert footprint.distance(ways) > 0.75
    lift = row["platform_lift_m"]
    platform = (191, 187, 169)
    drape(ground, field, footprint, platform, lift, 0.44)
    # Drop each visible edge into the surrounding lawn while the top follows grade.
    for a, b in zip(footprint.exterior.coords, list(footprint.exterior.coords)[1:]):
        edge = np.asarray(a) + np.linspace(0, 1, 9)[:, None] * (np.asarray(b) - a)
        for c, d in zip(edge, edge[1:]):
            strip = landscape.rect_on(c, d, 0.002)
            solid(ground, strip, -0.074, lift - 0.002, (171, 166, 149))
            vertices = ground[-1].vertices
            vertices[:, 1] += [ground_height(field, e, -z) for e, _, z in vertices]
            ground[-1].vertices = vertices
    boxes = []
    green = (25, 75, 52)
    front = 0.285
    back = -0.295
    profile = [
        (front, 0.464),
        (0.254, 0.430),
        (0.153, 0.424),
        (-0.019, 0.431),
        (-0.163, 0.439),
        (-0.205, 0.483),
        (-0.224, 0.63),
        (-0.270, 0.802),
        (back, 0.857),
    ]
    frame_profile = [
        (-0.266, 0.012),
        (-0.236, 0.165),
        (-0.143, 0.321),
        (0.020, 0.385),
        (0.186, 0.247),
        (0.225, 0.108),
        (0.233, 0.012),
    ]
    arm_loop = [
        (-0.239, 0.457),
        (-0.274, 0.575),
        (-0.232, 0.659),
        (-0.11, 0.667),
        (0.145, 0.649),
        (0.209, 0.588),
        (0.172, 0.493),
        (0.067, 0.456),
        (-0.239, 0.457),
    ]
    for side in (-1, 1):
        n0 = side * row["bench_offset_m"]
        z0 = ground_height(field, *xy(0, n0)) + lift

        def point(e, n, h):
            return (*xy(e, n0 + side * n), z0 + h)

        def tubing(e, trace, thickness):
            for (a, ah), (b, bh) in zip(trace, trace[1:]):
                beam(parts, point(e, a, ah), point(e, b, bh), thickness, green)

        for e in (-0.91, 0.91):
            tubing(e, frame_profile, 0.041)
            tubing(e, arm_loop, 0.026)
            tubing(e, profile, 0.038)
            for foot in (frame_profile[0][0], frame_profile[-1][0]):
                er, nr = xy(e, n0 + side * foot)
                oz = ground_height(field, er, nr) + lift
                cylinder_between(
                    parts,
                    (er, nr, oz - 0.012),
                    point(e, foot, 0.035),
                    0.055,
                    green,
                    sides=10,
                )
        for e in np.linspace(-0.86, 0.86, 29):
            tubing(e, profile, 0.029)
        for n, h in ((0.194, 0.41), (-0.166, 0.415), (-0.284, 0.828), (-0.087, 0.323)):
            beam(parts, point(-0.94, n, h), point(0.94, n, h), 0.035, green)
        # Dividing the rotated bench keeps collision clear at the pad edges.
        segments = (-0.98, -0.32, 0.32, 0.98)
        boxes.extend(
            list(plan(a, n0 - 0.32, b, n0 + 0.32).bounds)
            for a, b in zip(segments, segments[1:])
        )
    return boxes, footprint


def smith_vault(parts, field, info, ways):
    west, south, east, north = info["bounds_enu_m"]
    footprint = box(west, south, east, north)
    center_e, center_n = footprint.centroid.coords[0]
    grade = ground_height(field, center_e, center_n)
    assert ways.distance(footprint) > 2
    eave = grade + info["wall_height_m"]
    ridge = eave + info["roof_rise_m"]
    plaster = (168, 190, 192)
    solid(parts, footprint, grade - 0.23, eave, plaster)
    hip = (north - south) / 2
    west_tip, east_tip = (west + hip, center_n), (east - hip, center_n)
    planes = (
        ([(west, south), (east, south), east_tip, west_tip], lambda x, y: y - south),
        ([(east, south), (east, north), east_tip], lambda x, y: east - x),
        ([(east, north), (west, north), west_tip, east_tip], lambda x, y: north - y),
        ([(west, north), (west, south), west_tip], lambda x, y: x - west),
    )
    for (corners, run), color in zip(
        planes, ((173, 195, 199), (160, 184, 190), (167, 189, 191), (158, 181, 185))
    ):
        landscape.top_surface(
            parts,
            Polygon(corners),
            lambda x, y: eave + (ridge - eave) * run(x, y) / hip,
            color,
            cell=0.95,
        )
    plaque = info["west_plaque"]
    plaque_bottom = grade + plaque["bottom_above_grade_m"]
    plaque_north = center_n + plaque["north_offset_from_center_m"]
    flat_box(
        parts,
        west - 0.009,
        plaque_north,
        0.024,
        plaque["width_m"],
        plaque_bottom,
        plaque_bottom + plaque["height_m"],
        (184, 176, 153),
    )
    for line in plaque["name_lines"]:
        baseline = plaque_bottom + line["baseline_above_plaque_bottom_m"]
        text_strokes(
            parts,
            line["text"],
            lambda x, y: (west - 0.023, plaque_north - x, baseline + y),
            line["glyph_width_m"],
            line["height_m"],
            (83, 81, 71),
        )
    return footprint.bounds


def identification_sign(parts, field, info):
    e, n = info["position_enu_m"]
    width, depth, height = (info[k] for k in ("width_m", "depth_m", "height_m"))
    z = ground_height(field, e, n) + info["footing_lift_m"]
    lo, hi = info["body_bottom_m"], info["body_top_m"]
    base_width, base_depth = width + 0.13, depth + 0.17
    flat_box(parts, e, n, base_width, base_depth, z - 0.107, z + lo, (140, 145, 141))
    flat_box(parts, e, n, width, depth, z + lo, z + hi, (101, 109, 107))

    def front_layer(shape, front, back, color):
        for piece in geometry.sections(shape):
            mesh = landscape.cap(piece, back, front, color)
            mesh.vertices = [(e + x, z - y, -n + d) for x, d, y in mesh.vertices]
            parts.append(mesh)

    front = depth / 2
    for i, row in enumerate(info["front_relief"]):
        block = Polygon(row["outline"])
        rim = 0.009 + 0.0012 * (i % 3)
        face = front + 0.031 + 0.004 * (i % 3)
        front_layer(block, face - 0.010, front - 0.001, row["rgb"])
        center = block.buffer(-rim, join_style="mitre")
        front_layer(center, face, face - 0.010, tuple(v + 5 for v in row["rgb"]))

    plaque = Polygon(info["plaque"])
    letters = unary_union(
        [Polygon(row["outline"], row["holes"]) for row in info["letter_cuts"]]
    )
    assert plaque.covers(letters)
    front_layer(
        plaque.difference(letters), front + 0.024, front + 0.013, (177, 183, 180)
    )
    front_layer(letters, front + 0.021, front + 0.013, (46, 51, 51))

    cap_width, cap_depth = width + 0.14, depth + 0.17
    rings = []
    for w, d, elevation in (
        (cap_width, cap_depth, hi),
        (cap_width, cap_depth, hi + 0.037),
        (cap_width - 0.122, cap_depth - 0.12, height),
    ):
        outline = box(e - w / 2, n - d / 2, e + w / 2, n + d / 2)
        rings.append(
            [(u, z + elevation, -v) for u, v in list(outline.exterior.coords)[:-1]]
        )
    marble_loft(parts, rings, (153, 160, 156))
    return box(
        e - base_width / 2, n - base_depth / 2, e + base_width / 2, n + base_depth / 2
    )


def cylinder_between(parts, a, b, radius, color, *, sides=11):
    start, end = np.asarray(a), np.asarray(b)
    # The common beam helper emits coordinates in the right GLB axes.
    mesh = trimesh.creation.cylinder(
        radius=radius, segment=[start, end], sections=sides
    )
    mesh.vertices = mesh.vertices[:, [0, 2, 1]] * [1, 1, -1]
    mesh.visual.vertex_colors = np.tile((*color, 255), (len(mesh.vertices), 1))
    parts.append(mesh)


def orb(parts, p, scales, color, subdivisions=1):
    mesh = trimesh.creation.icosphere(subdivisions=subdivisions, radius=1)
    mesh.vertices = mesh.vertices * np.asarray(scales)[[0, 2, 1]] + [p[0], p[2], -p[1]]
    mesh.visual.vertex_colors = np.tile((*color, 255), (len(mesh.vertices), 1))
    parts.append(mesh)


def marble_loft(parts, rings, color):
    """Close a set of equally sampled stone cross-sections."""
    sides = len(rings[0])
    last = (len(rings) - 1) * sides
    faces = [(0, i + 1, i) for i in range(1, sides - 1)]
    for offset in range(0, last, sides):
        for i in range(sides):
            a = offset + i
            b = offset + (i + 1) % sides
            faces.extend(((a, b, b + sides), (a, b + sides, a + sides)))
    faces.extend((last, last + i, last + i + 1) for i in range(1, sides - 1))
    mesh = trimesh.Trimesh(
        vertices=np.asarray(rings).reshape(-1, 3), faces=faces, process=False
    )
    mesh.fix_normals()
    mesh.visual.vertex_colors = (*color, 255)
    parts.append(mesh)


def covell_figure(parts, e, n, z, height):
    """Fit the long coat and the documented west-facing parade-rest silhouette."""
    scale = height / 2.54
    angles = np.arange(16) * (np.pi / 8)
    stone, fold_shade = (158, 163, 155), (145, 151, 143)

    def point(x, y, h):
        return e + x * scale, n + y * scale, z + h * scale

    def figure_rings(sections, color=stone, folds=0):
        rings = []
        for h, x, y, depth, width in sections:
            drape = 1 + folds * np.cos(6 * angles + h * 2)
            rings.append(
                [
                    (u, w, -v)
                    for u, v, w in (
                        point(x + depth * a, y + width * b, h)
                        for a, b in zip(
                            np.cos(angles) * drape, np.sin(angles) * drape, strict=True
                        )
                    )
                ]
            )
        marble_loft(parts, rings, color)

    for side, heel in ((-1, -0.055), (1, 0.025)):
        figure_rings(
            [
                (0.01, heel - 0.095, side * 0.161, 0.204, 0.105),
                (0.053, heel - 0.095, side * 0.161, 0.203, 0.105),
                (0.108, heel - 0.054, side * 0.158, 0.162, 0.098),
                (0.151, heel + 0.029, side * 0.153, 0.102, 0.088),
            ],
            fold_shade,
        )
        figure_rings(
            [
                (0.096, heel + 0.024, side * 0.154, 0.102, 0.089),
                (0.209, heel + 0.037, side * 0.150, 0.097, 0.093),
                (0.469, heel + 0.035, side * 0.143, 0.112, 0.105),
                (0.799, heel + 0.016, side * 0.136, 0.126, 0.117),
                (1.037, 0.020, side * 0.120, 0.126, 0.113),
            ],
            folds=0.035,
        )
    figure_rings(
        [
            (0.674, 0.032, 0.010, 0.260, 0.326),
            (0.763, 0.036, 0.008, 0.255, 0.326),
            (1.118, 0.050, 0.004, 0.219, 0.296),
            (1.404, 0.038, 0.000, 0.209, 0.250),
            (1.653, 0.019, 0.000, 0.214, 0.268),
            (1.882, 0.020, 0.000, 0.225, 0.310),
            (1.995, 0.016, 0.000, 0.203, 0.272),
            (2.075, 0.031, 0.000, 0.130, 0.161),
        ],
        folds=0.065,
    )
    for side, hand_h in ((-1, 1.415), (1, 1.733)):
        shoulder = point(-0.012, side * 0.247, 1.894)
        elbow = point(-0.235, side * 0.339, 1.493 if side == -1 else 1.590)
        cuff = point(-0.358, side * 0.119, hand_h - 0.024)
        cylinder_between(parts, shoulder, elbow, 0.108 * scale, stone)
        cylinder_between(parts, elbow, cuff, 0.090 * scale, stone)
        orb(parts, elbow, (0.09 * scale, 0.09 * scale, 0.10 * scale), stone)
        orb(
            parts,
            point(-0.404, side * 0.054, hand_h),
            (0.071 * scale, 0.061 * scale, 0.089 * scale),
            stone,
            1,
        )
        cylinder_between(
            parts,
            point(-0.175, side * 0.076, 2.041),
            point(-0.224, side * 0.233, 1.908),
            0.020 * scale,
            fold_shade,
        )
    # The slender held form is part of the carving and shares its stone finish.
    cylinder_between(
        parts,
        point(-0.426, -0.028, 0.044),
        point(-0.429, 0.006, 1.897),
        0.029 * scale,
        fold_shade,
        sides=9,
    )
    lower = point(-0.409, -0.027, 0.0)
    flat_box(
        parts,
        lower[0],
        lower[1],
        0.131 * scale,
        0.073 * scale,
        lower[2],
        lower[2] + 0.425 * scale,
        stone,
    )
    figure_rings(
        [
            (2.030, -0.004, 0.000, 0.098, 0.093),
            (2.140, -0.024, 0.001, 0.114, 0.105),
            (2.191, -0.050, 0.003, 0.141, 0.115),
            (2.307, -0.020, 0.003, 0.158, 0.131),
            (2.415, -0.007, 0.001, 0.153, 0.138),
        ]
    )
    figure_rings(
        [
            (2.389, -0.062, 0.0, 0.199, 0.151),
            (2.424, -0.051, 0.0, 0.197, 0.153),
            (2.442, 0.009, 0.0, 0.158, 0.151),
            (2.526, 0.015, 0.0, 0.121, 0.125),
            (2.540, 0.014, 0.0, 0.106, 0.117),
        ],
        (152, 158, 150),
    )


def memorial(parts, letters, field, info):
    e, n = info["position_enu_m"]
    z = ground_height(field, e, n)
    h = info["height_m"]
    datum = info["figure_base_height_m"]
    dark = (103, 110, 102)
    pale = (155, 162, 153)
    shadow = (126, 139, 131)
    base = (124, 130, 120)

    def course(levels, color):
        rings = []
        for rise, x, y, chamfer in levels:
            corners = (
                (-x + chamfer, -y),
                (x - chamfer, -y),
                (x, -y + chamfer),
                (x, y - chamfer),
                (x - chamfer, y),
                (-x + chamfer, y),
                (-x, y - chamfer),
                (-x, -y + chamfer),
            )
            rings.append([(e + dx, z + rise, -n - dy) for dx, dy in corners])
        marble_loft(parts, rings, color)

    course(
        (
            (-0.125, 1.32, 1.2276, 0.042),
            (0.72, 1.32, 1.2276, 0.042),
            (0.76, 1.284, 1.194, 0.039),
        ),
        dark,
    )
    course(
        (
            (0.75, 1.040, 0.998, 0.033),
            (1.090, 1.040, 0.998, 0.033),
            (1.129, 0.982, 0.940, 0.032),
        ),
        base,
    )
    splay = (
        (1.122, 0.916, 0.881, 0.025),
        (1.207, 0.916, 0.881, 0.025),
        (1.321, 0.806, 0.776, 0.024),
        (1.487, 0.689, 0.664, 0.021),
        (1.636, 0.666, 0.642, 0.020),
        (1.671, 0.643, 0.618, 0.020),
    )
    course(splay, pale)
    course(((1.667, 0.614, 0.604, 0.061), (4.095, 0.599, 0.591, 0.056)), pale)
    course(
        (
            (4.091, 0.596, 0.588, 0.034),
            (4.177, 0.686, 0.671, 0.034),
            (4.258, 0.800, 0.773, 0.035),
            (4.389, 0.801, 0.775, 0.035),
        ),
        shadow,
    )
    course(
        (
            (4.384, 0.640, 0.624, 0.025),
            (4.609, 0.635, 0.622, 0.026),
            (4.679, 0.619, 0.601, 0.022),
            (4.894, 0.585, 0.588, 0.022),
            (4.927, 0.527, 0.526, 0.024),
            (datum, 0.523, 0.524, 0.024),
        ),
        pale,
    )
    for side in (-1, 1):
        for along in np.linspace(-0.664, 0.664, 8):
            flat_box(
                parts,
                e + side * 0.704,
                n + along,
                0.197,
                0.101,
                z + 4.364,
                z + 4.513,
                shadow,
            )
            flat_box(
                parts,
                e + along,
                n + side * 0.679,
                0.101,
                0.194,
                z + 4.364,
                z + 4.513,
                shadow,
            )

    assert info["figure_facing_enu"] == [-1, 0]
    covell_figure(parts, e, n, z + datum, h - datum)
    for line_no, line in enumerate(info["west_inscription"]):
        level = 3.348 - line_no * 0.133 - (0.123 if line_no == 5 else 0)
        width = min(0.058, 0.915 / (len(line) * 1.23))
        face_e = e - np.interp(level, (1.667, 4.095), (0.614, 0.599)) - 0.002
        text_strokes(
            letters,
            line,
            lambda u, v: (face_e, n - u, z + level + v),
            width,
            0.070,
            (96, 105, 99),
        )

    splay_y = [row[0] for row in splay]
    splay_w = [row[1] for row in splay]

    def wreath_point(u, y):
        x = e - float(np.interp(y, splay_y, splay_w)) - 0.013
        return x, n - u, z + y

    ring = [
        wreath_point(0.157 * np.cos(t), 1.414 + 0.137 * np.sin(t))
        for t in np.linspace(0, 2 * np.pi, 25)
    ]
    for a, b in zip(ring[:-1], ring[1:], strict=True):
        cylinder_between(letters, a, b, 0.026, shadow, sides=7)
    for digits, along in (("61", -0.305), ("65", 0.306)):
        text_strokes(
            letters,
            digits,
            lambda u, v: wreath_point(along + u, 1.441 + v),
            0.075,
            0.102,
            (104, 114, 103),
        )


def rose(parts, field, row, index):
    e, n = row["position_enu_m"]
    r = row["radius_m"]
    z = ground_height(field, e, n)
    rng = np.random.default_rng(492 + index)
    foliage = [(76, 107, 63), (93, 119, 77), (115, 134, 83)]
    for i in range(12):
        angle = i * 2.39996
        distance = r * (rng.uniform(0.29, 0.89))
        x, y = e + distance * np.cos(angle), n + distance * np.sin(angle)
        top = z + (r - 0.42 * distance) * rng.uniform(0.84, 1.16)
        cylinder_between(
            parts, (e, n, z + 0.06), (x, y, top - 0.12), 0.018, (99, 101, 64), sides=5
        )
        orb(parts, (x, y, top), (0.255, 0.235, 0.205), foliage[i % 3])
        if i % 3 == 1:
            orb(
                parts,
                (x - 0.035, y, top + 0.17),
                (0.056, 0.05, 0.044),
                row["flower_color"],
            )


def folded_plant_surface(parts, center, axis, length, width, relief, color):
    across = np.array([-axis[1], axis[0], 0])
    vertices = np.array(
        [
            center - axis * length,
            center + across * width,
            center + axis * length,
            center - across * width,
            center + [0, 0, relief],
            center - [0, 0, relief * 0.25],
        ]
    )
    rim = [(i, (i + 1) % 4) for i in range(4)]
    faces = [(b, a, 4) for a, b in rim] + [(a, b, 5) for a, b in rim]
    mesh = trimesh.Trimesh(
        vertices=vertices[:, [0, 2, 1]] * [1, 1, -1], faces=faces, process=False
    )
    mesh.visual.vertex_colors = np.tile((*color, 255), (len(vertices), 1))
    parts.append(mesh)


def rounded_rose_petal(parts, center, axis, length, color):
    # Rounded outer edge and an inward curl at the base of each petal.
    across = np.array([-axis[1], axis[0], 0])
    rim = (
        (-0.89, -0.22, -0.16),
        (-0.48, -0.62, -0.10),
        (0.20, -0.89, 0.08),
        (0.79, -0.63, 0.32),
        (1.0, 0.05, 0.40),
        (0.74, 0.66, 0.27),
        (0.12, 0.86, 0.05),
        (-0.52, 0.55, -0.11),
    )
    vertices = [
        center + length * (axis * x + across * y + [0, 0, z]) for x, y, z in rim
    ]
    vertices.extend((center + [0, 0, length * 0.16], center - [0, 0, length * 0.06]))
    pairs = ((i, (i + 1) % len(rim)) for i in range(len(rim)))
    faces = [face for a, b in pairs for face in ((a, b, 8), (b, a, 9))]
    vertices = np.asarray(vertices)
    petal = trimesh.Trimesh(
        vertices=vertices[:, [0, 2, 1]] * [1, 1, -1], faces=faces, process=False
    )
    petal.visual.vertex_colors = np.tile((*color, 255), (len(vertices), 1))
    parts.append(petal)


def ruffled_heritage_rose(parts, row, elevation):
    e, n = row["position_enu_m"]
    z = elevation(e, n)
    radius, height = row["radius_m"], row["height_m"]
    rng = np.random.default_rng(row["tour_stop"])
    leaf_colors = ((61, 88, 49), (79, 104, 60), (98, 120, 67))
    cane_color = (94, 91, 57)
    profile = row.get("flower_profile", "ruffled")
    # Each ring gives petal count, radial offset, half-length and vertical lift.
    rings, flower_tilt, stamen_height = {
        "ruffled": (((7, 0.044, 0.038, 0.008), (5, 0.025, 0.029, 0.024)), 0.5, 0.042),
        "open": (((8, 0.020, 0.019, 0.003), (5, 0.011, 0.013, 0.009)), 0.26, 0.016),
        "cupped": (((7, 0.026, 0.026, 0.024), (6, 0.014, 0.017, 0.013)), 0.72, 0.023),
        "clustered-white": (
            ((7, 0.027, 0.025, 0.013), (6, 0.014, 0.018, 0.015)),
            0.48,
            0.022,
        ),
    }[profile]
    for i in range(row.get("canes", 27)):
        angle = i * 2.39996
        forward = np.array([np.cos(angle), np.sin(angle), 0])
        side = np.array([-forward[1], forward[0], 0])
        high = height * rng.uniform(0.43, 0.99)
        spread = radius * rng.uniform(0.35, 0.92)
        root = np.array([e, n, z - 0.055]) + forward * 0.09
        shoulder = root + forward * (spread * 0.65) + [0, 0, high]
        tip = root + forward * spread + [0, 0, high * row["cane_tip_height_ratio"]]
        fork = root + forward * (spread * 0.27) + [0, 0, high * 0.55]
        for a, b, width in (
            (root, fork, 0.012),
            (fork, shoulder, 0.008),
            (shoulder, tip, 0.005),
        ):
            cylinder_between(parts, tuple(a), tuple(b), width, cane_color, sides=5)
        for j, point in enumerate(
            (fork, (fork + shoulder) / 2, shoulder, (shoulder + tip) / 2, tip)
        ):
            leaf_stem = side * rng.uniform(0.095, 0.19) * (-1 if j % 2 else 1)
            end = point + leaf_stem + forward * 0.055 - [0, 0, 0.02]
            cylinder_between(
                parts, tuple(point), tuple(end), 0.004, cane_color, sides=4
            )
            for k in range(3):
                leaf = (
                    point
                    + (end - point) * (0.65 + 0.26 * k)
                    - forward * (k - 1) * 0.042
                )
                folded_plant_surface(
                    parts,
                    leaf,
                    (forward if k == 1 else side) + [0, 0, rng.uniform(-0.64, 0.54)],
                    0.124,
                    0.075,
                    0.036,
                    leaf_colors[(i + j + k) % 3],
                )
        if i % 5 == 0:
            continue
        for j in range(row["flowers_per_cluster"]):
            stem = (shoulder + tip) / 2 if j == 0 else tip
            if profile == "ruffled":
                offset = side * ((j - 0.8) * 0.113)
            else:
                if profile == "clustered-white" and j >= 2:
                    stem = tip * 0.72 + fork * 0.28
                # Spread flowers around each cane tip. Short inward spurs fill the crown.
                azimuth = j * 2.39996
                offset = (forward * np.cos(azimuth) + side * np.sin(azimuth)) * (
                    0.065 + 0.030 * j
                )
                if profile == "clustered-white":
                    offset += forward * 0.12
                elif profile == "open":
                    offset += forward * 0.065
            bloom = stem + offset + [0, 0, rng.uniform(0.055, 0.13)]
            cylinder_between(
                parts, tuple(stem), tuple(bloom), 0.003, cane_color, sides=4
            )
            color = row["flower_color"] if (i + j) % 3 else row["light_flower_color"]
            for count, ring, size, lift in rings:
                for k in range(count):
                    theta = angle + k * np.pi * 2 / count
                    direction = np.array([np.cos(theta), np.sin(theta), 0])
                    tilt = flower_tilt * float(direction @ forward)
                    petal = bloom + direction * ring + [0, 0, lift + tilt * ring]
                    petal_axis = direction + [0, 0, tilt]
                    if profile == "ruffled":
                        folded_plant_surface(
                            parts,
                            petal,
                            petal_axis,
                            size,
                            size * 0.86,
                            size * 0.53,
                            color,
                        )
                    else:
                        rounded_rose_petal(parts, petal, petal_axis, size, color)
            center_size = (
                (0.016, 0.018, 0.015) if profile == "ruffled" else (0.009, 0.010, 0.007)
            )
            orb(parts, bloom + [0, 0, stamen_height], center_size, (229, 172, 62), 0)


def garrett_rose(parts, row, elevation):
    e, n = row["position_enu_m"]
    radius, height = row["radius_m"], row["height_m"]
    z = elevation(e, n)
    rng = np.random.default_rng(44)
    greens = ((54, 81, 49), (67, 96, 58), (88, 110, 66))
    flowers = ((240, 206, 202), (244, 222, 211), (246, 240, 226))
    for i in range(19):
        angle = i * 2.39996
        lateral = radius * rng.uniform(0.37, 0.91)
        direction = np.array([np.cos(angle), np.sin(angle)])
        spread = direction * lateral
        high = height * rng.uniform(0.62, 0.96)
        root = (e + direction[0] * 0.13, n + direction[1] * 0.15, z - 0.06)
        fork = (e + spread[0] * 0.25, n + spread[1] * 0.25, z + high * 0.52)
        shoulder = (e + spread[0] * 0.67, n + spread[1] * 0.67, z + high)
        tip = (e + spread[0], n + spread[1], z + high * 0.93)
        for a, b, thickness in (
            (root, fork, 0.013),
            (fork, shoulder, 0.010),
            (shoulder, tip, 0.006),
        ):
            cylinder_between(parts, a, b, thickness, (95, 96, 65), sides=5)
        across = np.array([-direction[1], direction[0]])
        for j, along in enumerate((0.37, 0.63, 0.87, 1.0)):
            branch = np.interp(along, [0, 1], [fork[2], shoulder[2]])
            mid = np.array(fork[:2]) * (1 - along) + np.array(shoulder[:2]) * along
            side = across * rng.uniform(0.095, 0.29) * (-1 if j % 2 else 1)
            end = (*mid + side, branch - rng.uniform(0.015, 0.12))
            cylinder_between(parts, (*mid, branch), end, 0.004, (73, 91, 52), sides=4)
            for k in range(3):
                leaf = (*mid + side * (0.62 + 0.24 * k), end[2] - 0.023 * k)
                orb(parts, leaf, (0.095, 0.069, 0.033), greens[(i + j + k) % 3], 0)
        leaf = (tip[0], tip[1], tip[2] - 0.05)
        orb(parts, leaf, (0.13, 0.105, 0.05), greens[i % 3], 0)
        if i % 4 != 0:
            color = flowers[i % 3]
            flower = (*np.array(tip[:2]) + direction * 0.052, tip[2] + 0.067)
            cylinder_between(parts, tip, flower, 0.004, (73, 91, 52), sides=4)
            for j in range(5):
                theta = angle + j * np.pi * 0.4
                petal = (
                    flower[0] + 0.028 * np.cos(theta),
                    flower[1] + 0.028 * np.sin(theta),
                    flower[2] + 0.009 * np.sin(theta),
                )
                orb(parts, petal, (0.039, 0.034, 0.031), color, 0)
            orb(
                parts,
                (flower[0], flower[1], flower[2] + 0.018),
                (0.029, 0.027, 0.026),
                (235, 207, 194),
                0,
            )


def garrett_stonework(parts, field, row, paving, elevation):
    curb = LineString(row["curb_enu_m"])
    assert curb.buffer(0.30).disjoint(paving)
    plot_curb(parts, field, curb, (100, 102, 91), elevation=elevation)
    e, n = row["curb_enu_m"][-1]
    grade = elevation(e, n)
    flat_box(parts, e, n, 0.36, 0.40, grade - 0.07, grade + 0.24, (119, 120, 112))
    for tablet in row["tablets"]:
        e, n = tablet["position_enu_m"]
        width, depth = tablet["size_m"]
        low, high = tablet["rises_m"]
        assert Point(e, n).distance(curb) > width / 2 + 0.105
        shape = box(e - width / 2, n - depth / 2, e + width / 2, n + depth / 2)
        assert shape.disjoint(paving)
        grade = elevation(e, n)
        color = tablet["color"]
        parts.append(
            geometry.shell(
                shape,
                grade - 0.045,
                lambda x, _: grade + low + (high - low) * ((x - e) / width + 0.5),
                color,
                color,
            )
        )
    marker = row["stepped_marker"]
    e, n = marker["position_enu_m"]
    grade = elevation(e, n)
    w, d = marker["footing_size_m"]
    footing = box(e - w / 2, n - d / 2, e + w / 2, n + d / 2)
    assert footing.disjoint(paving)
    pedestal = grade + marker["footing_height_m"]
    solid(parts, footing, grade - 0.06, pedestal - 0.055, (114, 115, 105))
    solid(
        parts,
        footing.buffer(-0.042, join_style="mitre"),
        pedestal - 0.055,
        pedestal,
        (123, 122, 112),
    )
    w, d = marker["body_size_m"]
    flat_box(
        parts, e, n, w, d, pedestal, grade + marker["height_m"] - 0.055, (144, 117, 101)
    )
    flat_box(
        parts,
        e,
        n,
        w - 0.030,
        d - 0.030,
        grade + marker["height_m"] - 0.055,
        grade + marker["height_m"],
        (154, 126, 108),
    )
    return footing.bounds


def charles_lawson_rose(parts, field, row):
    e, n = row["position_enu_m"]
    radius = row["radius_m"]
    height = row["height_m"]
    base = ground_height(field, e, n)
    rng = np.random.default_rng(row["block"])
    foliage = [(70, 98, 58), (82, 113, 64), (101, 122, 72)]
    outer, inner = row.get("flower_colors", ((173, 92, 134), (207, 136, 172)))
    for cane in range(11):
        angle = cane * 2.39996
        outward = radius * rng.uniform(0.32, 0.78)
        de, dn = np.cos(angle) * outward, np.sin(angle) * outward
        shoulder = base + height * rng.uniform(0.53, 0.79)
        tip = (e + de, n + dn, shoulder)
        fork = (e + de * 0.58, n + dn * 0.58, shoulder - height * 0.14)
        cylinder_between(
            parts, (e, n, base - 0.035), fork, 0.013, (106, 105, 68), sides=5
        )
        cylinder_between(parts, fork, tip, 0.009, (93, 106, 56), sides=5)
        orb(parts, fork, (0.19, 0.16, 0.14), foliage[(cane + 1) % 3])
        orb(parts, tip, (0.20, 0.17, 0.13), foliage[cane % 3])
        if cane % 3 != 0:
            for flower in range(3):
                phase = angle + flower * 2.1
                x = tip[0] + 0.058 * np.cos(phase)
                y = tip[1] + 0.058 * np.sin(phase)
                z = shoulder + 0.118 + 0.008 * flower
                orb(parts, (x, y, z), (0.038, 0.036, 0.023), outer, 0)
                orb(parts, (x, y, z + 0.013), (0.025, 0.022, 0.018), inner, 0)


def marker(parts, field, row, index):
    e, n = row["position_enu_m"]
    width, depth, height = (row[key] for key in ("width_m", "depth_m", "height_m"))
    z = ground_height(field, e, n)
    stone = ((169, 165, 149), (185, 182, 164), (137, 140, 131), (161, 157, 143))[
        index % 4
    ]
    flat_box(parts, e, n, width * 1.16, depth * 1.1, z - 0.11, z + 0.13, STONE_DARK)
    if row["silhouette"] == "low":
        slab = box(
            e - depth * 0.37, n - width * 0.43, e + depth * 0.37, n + width * 0.43
        )
        tilt = 0.11 / max(depth, 0.19)
        parts.append(
            geometry.shell(
                slab, z + 0.125, lambda x, _: z + height + tilt * (x - e), stone, stone
            )
        )
        return
    _, _, _, _, _, face = fairmount.chapter.setup_face(
        parts, (e, n - width / 2), (e, n + width / 2)
    )
    profile = Polygon(
        [
            (width * x, z + y * height)
            for x, y in (
                (0.08, 0.13),
                (0.92, 0.13),
                (0.92, 0.83),
                (0.79, 0.96),
                (0.50, 1),
                (0.21, 0.96),
                (0.08, 0.83),
            )
        ]
    )
    face(profile, -depth * 0.34, depth * 0.34, stone)


def canopy(parts, field, tree, index):
    e, n = tree["position_enu_m"]
    h = tree["height_m"]
    r = tree["crown_radius_m"]
    z = ground_height(field, e, n)
    phase = index * 2.399963
    bark = (91, 78, 64)
    foliage = ((72, 91, 67), (89, 107, 76), (101, 117, 80), (78, 98, 76))
    if tree["form"] == "rounded":
        cylinder_between(
            parts, (e, n, z - 0.08), (e, n, z + h * 0.73), r * 0.071, bark, sides=8
        )
        for i, height in enumerate((0.69, 0.70, 0.74, 0.77, 0.87)):
            reach = 0.44 * r if i < 4 else 0.075 * r
            x = e + reach * np.cos(phase + i * 1.57)
            y = n + reach * np.sin(phase + i * 1.57)
            cylinder_between(
                parts,
                (e, n, z + h * 0.38),
                (x, y, z + h * height),
                r * 0.036,
                bark,
                sides=6,
            )
            orb(
                parts,
                (x, y, z + h * height),
                (r * 0.66, r * 0.62, h * 0.12),
                foliage[i % 4],
            )
        return
    cylinder_between(
        parts, (e, n, z - 0.11), (e, n, z + h * 0.92), r * 0.091, bark, sides=8
    )
    vertices, faces, colors = [], [], []
    # Broad lower whorls and shorter upper branches give the canopy its taper.
    for i, (low, high, extent) in enumerate(
        (
            (0.31, 0.70, 1),
            (0.44, 0.79, 0.88),
            (0.56, 0.89, 0.71),
            (0.68, 0.96, 0.53),
            (0.80, 1, 0.36),
        )
    ):
        pattern = phase + i * 0.49
        for j in range(10):
            a, b = pattern + j * np.pi / 5, pattern + (j + 1) * np.pi / 5
            x = e + extent * r * np.cos(a) * (0.88 if j % 2 else 1)
            y = n + extent * r * np.sin(a) * (0.88 if j % 2 else 1)
            u = e + extent * r * np.cos(b) * (1 if j % 2 else 0.88)
            v = n + extent * r * np.sin(b) * (1 if j % 2 else 0.88)
            base = len(vertices)
            vertices.extend(
                (
                    (x, z + h * low, -y),
                    (u, z + h * low, -v),
                    (e, z + h * high, -n),
                    (e, z + h * (low - 0.045), -n),
                )
            )
            faces.extend(((base, base + 1, base + 2), (base + 1, base, base + 3)))
            shade = foliage[(i + (index + j) % 3) % 4]
            colors.extend([(*shade, 255)] * 4)
    mesh = trimesh.Trimesh(vertices=vertices, faces=faces, process=False)
    mesh.visual.vertex_colors = np.asarray(colors, dtype=np.uint8)
    parts.append(mesh)


def export(
    path,
    *items,
    surface_layer=GROUND,
    translucent_nodes=(),
    context_haze_weight=None,
    lawn_remainder=None,
):
    model = trimesh.Scene()
    for name, parts, kind in items:
        mesh = landscape.ordered_mesh(trimesh.util.concatenate(parts))
        colors = mesh.visual.vertex_colors.copy()
        srgb = colors[:, :3] / 255
        linear = np.where(
            srgb <= 0.04045, srgb / 12.92, ((srgb + 0.055) / 1.055) ** 2.4
        )
        colors[:, :3] = (linear * 255).round().astype(np.uint8)
        mesh.visual.vertex_colors = colors
        mesh.metadata.update(asset_id=name, asset_kind=kind)
        if context_haze_weight is not None:
            mesh.metadata["context_haze_weight"] = context_haze_weight
        if name == surface_layer:
            mesh.metadata["surface_layer"] = surface_layer
        model.add_geometry(mesh, node_name=name, geom_name=name)
    if lawn_remainder is not None:
        model.add_geometry(lawn_remainder, node_name=SQUARE_LAWN, geom_name=SQUARE_LAWN)

    def style(tree):
        tree["asset"]["copyright"] = (
            "Open Campus contributors. Original geometry CC BY 4.0."
        )
        tree["materials"] = [
            {"pbrMetallicRoughness": {"metallicFactor": 0.012, "roughnessFactor": 0.93}}
        ]
        if translucent_nodes:
            tree["materials"].append(
                {
                    "alphaMode": "BLEND",
                    "doubleSided": True,
                    "pbrMetallicRoughness": {
                        "metallicFactor": 0.0,
                        "roughnessFactor": 0.18,
                    },
                }
            )
        for mesh in tree["meshes"]:
            mesh["primitives"][0]["material"] = int(mesh["name"] in translucent_nodes)

    path.write_bytes(
        trimesh.exchange.gltf.export_glb(
            model, include_normals=True, tree_postprocessor=style
        )
    )
    return {name: len(obj.faces) for name, obj in model.geometry.items()}


def clip_expansion_lawn(expansion, wet, *, name, prior_faces=()):
    transform, key = expansion.graph["campus-lawn-extension"]
    assert np.array_equal(transform, np.eye(4))
    source = expansion.geometry[key]
    plan = source.triangles[:, :, [0, 2]] * (1, -1)
    west, south, east, north = wet.bounds
    low, high = plan.min(axis=1), plan.max(axis=1)
    candidates = np.flatnonzero(
        (low[:, 0] < east)
        & (high[:, 0] > west)
        & (low[:, 1] < north)
        & (high[:, 1] > south)
    )
    removed, vertices, colors, normals = [], [], [], []
    prior = {tuple(face) for face in prior_faces}
    removed_area = retained_area = 0.0
    for index in candidates:
        face = source.faces[index]
        if tuple(face) in prior:
            continue
        polygon = Polygon(plan[index])
        dry = polygon.difference(wet)
        if polygon.area - dry.area < 1e-7:
            continue
        removed.append(face.tolist())
        removed_area += polygon.area - dry.area
        retained_area += dry.area
        if dry.is_empty:
            continue
        basis = np.vstack((plan[index].T, np.ones(3)))
        for triangle in constrained_delaunay_triangles(dry).geoms:
            coords = np.array(triangle.exterior.coords[:3])
            weights = np.linalg.solve(basis, np.column_stack((coords, np.ones(3))).T).T
            if np.linalg.det(weights) < 0:
                weights = weights[[0, 2, 1]]
            vertices.extend(weights @ source.vertices[face])
            colors.extend(weights @ source.visual.vertex_attributes["color"][face])
            normals.extend(weights @ source.vertex_normals[face])
    if not removed:
        return None, removed, removed_area, retained_area
    mesh = trimesh.Trimesh(
        vertices=vertices,
        faces=np.arange(len(vertices)).reshape(-1, 3),
        vertex_normals=trimesh.unitize(normals),
        process=False,
    )
    mesh.visual.vertex_colors = np.rint(np.clip(colors, 0, 1) * 255).astype(np.uint8)
    mesh.metadata.update(asset_id=name, asset_kind="landscape-surface")
    return mesh, removed, removed_area, retained_area


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", required=True, type=Path)
    parser.add_argument("--audit", required=True, type=Path)
    args = parser.parse_args()
    spec = read(root / f"data/metadata/{PACKAGE}.json")
    manifest = read(scene / "manifest.json")
    config = read(scene / "presentation.json")
    field_path = scene / manifest["heightfield_url"]
    field = read(field_path)
    pinned = spec["pinned_sources"]
    assert (
        config["asset_sha256"],
        manifest["model"]["sha256"],
        pin(field_path),
        pin(scene / "navigation.json"),
    ) == tuple(
        pinned[k] for k in ("presentation", "campus", "heightfield", "navigation")
    )
    nav = read(scene / "navigation.json")
    route = spec["walkable_ground"]
    assert route["anchor_enu_m"] in nav["nodes_enu_m"]
    assert all(
        0.05 < a < 20
        for a in np.linalg.norm(
            np.diff([route["anchor_enu_m"], *route["points_enu_m"]], axis=0), axis=1
        )
    )
    ground, details, treads, trees, support, kiosk = [], [], [], [], [], []
    gar, gar_letters = [], []
    square_walk = []
    terrain_scene = trimesh.load_scene(scene / "landcover-l2/ground.glb", process=False)
    terrain_mesh = terrain_scene.geometry.get("Open inferred ground cover") or max(
        terrain_scene.geometry.values(), key=lambda geometry: len(geometry.faces)
    )
    terrain_top = terrain_height_function(terrain_mesh)
    site, square_surface, gar_kelley, south_kelley, north_kelley, risdon_kelley = named_paths(
        ground, square_walk, field, spec, terrain_top
    )
    frontage_area, wall_boxes = rankin_frontage(ground, field, spec)
    alleys, curb_area = internal_landscape(ground, details, field, spec, site)
    shelter_parts = []
    support_boxes = support_structures(support, shelter_parts, field, spec)
    square = spec["memorial_square_kiosk"]
    square_sign, benches = [], []
    kiosk_box = square_kiosk(kiosk, ground, field, square, site)
    banner_box = square_information_sign(square_sign, field, square, site)
    bench_boxes, bench_platform = square_benches(
        benches, ground, field, square["bench_platform"], site
    )
    expansion_path = scene / config["asset_url"]
    assert pin(expansion_path) == pinned["presentation"]
    expansion = trimesh.load_scene(expansion_path, process=False)
    lawn_remnant, removed_lawn, clipped_area, _ = clip_expansion_lawn(
        expansion,
        unary_union([bench_platform, square_surface, gar_kelley, south_kelley, north_kelley, risdon_kelley]),
        name=SQUARE_LAWN,
    )
    assert lawn_remnant is not None and clipped_area >= bench_platform.area - 0.01
    kiosk_boxes = [kiosk_box, banner_box, *bench_boxes]
    rise = stairs(treads, details, field, spec["east_stair"])
    local_footing = []
    square_footing(local_footing, field, square_surface)
    square_footing(local_footing, field, gar_kelley)
    square_footing(local_footing, field, south_kelley)
    square_footing(local_footing, field, north_kelley, terrain_top)
    square_footing(local_footing, field, risdon_kelley, terrain_top)
    walls(details, field, spec["southern_walls"])
    southeast_sign = []
    sign_footing = identification_sign(southeast_sign, field, spec["southeast_sign"])
    memorial(gar, gar_letters, field, spec["gar_monument"])
    vault_box = smith_vault(details, field, spec["smith_vault"], site)
    rankin_paths = spec["rankin_fringe"]["paths"]
    obstacles = unary_union(
        [box(*b) for b in [*support_boxes, *kiosk_boxes, vault_box, *wall_boxes]]
    )
    rankin_lengths = branch_lengths(
        route["points_enu_m"], rankin_paths, site, obstacles
    )
    local_path = spec["memorial_square_surfaces"]["maintenance_approach_route"]
    local_length = branch_lengths(
        route["points_enu_m"], [local_path], square_surface, obstacles
    )[0]
    northwest = spec["northwest_refinement"]
    northwest_lengths = branch_lengths(
        [
            *route["points_enu_m"],
            *(p for row in rankin_paths for p in row["points_enu_m"]),
        ],
        northwest["paths"],
        site,
        obstacles,
    )
    garrett_plant, garrett_stones = [], []
    garrett_plot = spec["garrett_plot"]
    foundation = scene / "landcover-l2/ground.glb"
    assert pin(foundation) == garrett_plot["ground_source_sha256"]
    ground_mesh = trimesh.load(foundation, force="mesh", process=False)

    def planting_grade(e, n):
        hits, _, _ = ground_mesh.ray.intersects_location([(e, 100, -n)], [(0, -1, 0)])
        assert len(hits), (e, n)
        return float(hits[:, 1].max())

    heritage_planting = []
    for i, row in enumerate(spec["heritage_rose_positions"]):
        if row["name"] == "Garrett":
            garrett_rose(garrett_plant, row, planting_grade)
        elif "node" in row:
            center = Point(row["position_enu_m"])
            assert not center.buffer(row["radius_m"] + 0.25).intersects(site)
            parts = []
            ruffled_heritage_rose(parts, row, planting_grade)
            heritage_planting.append((row["node"], parts, "landscape-vegetation"))
        else:
            rose(details, field, row, i)
    garrett_footing = garrett_stonework(
        garrett_stones, field, garrett_plot, site, planting_grade
    )
    perimeter = spec["perimeter_refinement"]
    old_markers = spec["marker_estimates"]
    marker_centers = []
    marker_rows = [
        *old_markers,
        *perimeter["marker_estimates"],
        *northwest["marker_estimates"],
    ]
    for i, row in enumerate(marker_rows):
        center = Point(row["position_enu_m"])
        if i >= len(old_markers):
            assert all(center.distance(existing) > 0.82 for existing in marker_centers)
            assert alleys.distance(center) > 0.3
        marker_centers.append(center)
        if not row.get("superseded_by"):
            marker(details, field, row, i)
        assert site.distance(center) > 0.6
    lawson_roses = spec["charles_lawson_roses"]["placements"]
    for row in lawson_roses:
        center = Point(row["position_enu_m"])
        spread = center.buffer(row["radius_m"] + 0.15)
        assert box(*row["block_bounds_enu_m"]).covers(spread)
        assert not spread.intersects(site)
        charles_lawson_rose(details, field, row)
    for i, row in enumerate(spec["canopy_estimates"]):
        if row.get("superseded_by"):
            assert row["superseded_by"] in {node for node, _, _ in heritage_planting}
            continue
        canopy(trees, field, row, i)
        assert site.distance(Point(row["position_enu_m"])) >= 1.1
    assert not site.intersects(sign_footing)
    for row in spec["heritage_rose_positions"]:
        assert not site.contains(Point(row["position_enu_m"]))
    perimeter_audit = perimeter_landscape(ground, details, field, spec, site, alleys)
    northwest_audit = northwest_planting(ground, field, spec, site)
    args.stage.mkdir(parents=True, exist_ok=True)
    asset = args.stage / "site.glb"
    faces = export(
        asset,
        (GROUND, ground, "landscape-surface"),
        (STAIR, [*treads, *square_walk], "landscape-surface"),
        (WALK_SUPPORT, [*treads, *local_footing], "landscape-surface"),
        (DETAILS, details, "landscape-detail"),
        ("pioneer-southeast-identification-sign", southeast_sign, "landscape-detail"),
        (GAR_MONUMENT, gar, "landscape-detail"),
        (GAR_INSCRIPTIONS, gar_letters, "landscape-detail"),
        (GARRETT_ROSE, garrett_plant, "landscape-vegetation"),
        *heritage_planting,
        (GARRETT_PLOT, garrett_stones, "landscape-detail"),
        (CANOPY, trees, "landscape-vegetation"),
        ("pioneer-cemetery-support", support, "landscape-detail"),
        ("pioneer-caretaker-shelter", shelter_parts, "landscape-detail"),
        ("pioneer-cemetery-kiosk", kiosk, "landscape-detail"),
        ("pioneer-memorial-square-sign", square_sign, "landscape-detail"),
        ("pioneer-memorial-square-benches", benches, "landscape-detail"),
        lawn_remainder=lawn_remnant,
    )
    stair = spec["east_stair"]
    rail_boxes = []
    for side in (-1, 1):
        n = stair["north_m"] + side * (stair["width_m"] / 2 - 0.06)
        rail_boxes.append(
            [
                stair["top_east_m"] - 0.01,
                n - 0.037,
                stair["bottom_east_m"] + 0.01,
                n + 0.037,
            ]
        )
    e, n = spec["gar_monument"]["position_enu_m"]
    landmarks = [
        box(e - 1.30, n - 1.30, e + 1.30, n + 1.30).bounds,
        sign_footing.bounds,
    ]
    payload = {
        "source_presentation_sha256": pinned["presentation"],
        "source_base_model_sha256": pinned["campus"],
        "source_heightfield_sha256": pinned["heightfield"],
        "source_navigation_sha256": pinned["navigation"],
        "ground_node": GROUND,
        "url": f"{PACKAGE}/site.glb",
        "sha256": pin(asset),
        "buildings": [],
        "walkable_ground": {
            "bounds_enu_m": [
                *route["bounds_enu_m"],
                list(square_surface.bounds),
                list(gar_kelley.bounds),
                list(south_kelley.intersection(box(-1000, -538, 1000, 1000)).bounds),
                list(south_kelley.intersection(box(-1000, -1000, 1000, -538)).bounds),
                list(north_kelley.bounds),
                list(risdon_kelley.intersection(box(-1000, -341, 1000, 1000)).bounds),
                list(risdon_kelley.intersection(box(-1000, -1000, 1000, -341)).bounds),
            ],
            "paths": [
                {key: route[key] for key in ("anchor_enu_m", "points_enu_m")},
                *rankin_paths,
                *northwest["paths"],
                local_path,
            ],
        },
        "context_trees": spec["procedural_context_trees_to_remove"],
        "expansion_lawn_cut": {"faces": removed_lawn, "remainder_node": SQUARE_LAWN},
        "closed_site_boxes_enu_m": [
            *rail_boxes,
            *landmarks,
            *support_boxes,
            *kiosk_boxes,
            vault_box,
            *wall_boxes,
            garrett_footing,
        ],
    }
    descriptor = args.stage / "site.json"
    fairmount.write_json(descriptor, payload, compact=True)
    audit = {
        "path_count": len(spec["roads"]),
        "path_area_m2": round(site.area, 2),
        "path_centerline_m": round(
            sum(LineString(x["centerline_enu_m"]).length for x in spec["roads"]), 2
        ),
        "southeast_sign_footprint_m2": round(sign_footing.area, 3),
        "southeast_sign_path_clearance_m": round(site.distance(sign_footing), 3),
        "southeast_sign_incised_area_m2": round(
            sum(
                Polygon(x["outline"], x["holes"]).area
                for x in spec["southeast_sign"]["letter_cuts"]
            ),
            6,
        ),
        "stair_treads": stair["treads"],
        "nominal_rise_m": round(rise, 4),
        "registered_rose_clusters": len(spec["heritage_rose_positions"]),
        "refitted_heritage_rose_nodes": [node for node, _, _ in heritage_planting],
        "garrett_plot": {
            "lot": spec["garrett_plot"]["lot"],
            "curb_length_m": round(
                LineString(spec["garrett_plot"]["curb_enu_m"]).length, 3
            ),
            "low_tablets": len(spec["garrett_plot"]["tablets"]),
            "stepped_marker_footing": garrett_footing,
        },
        "charles_lawson_rose_clusters": len(lawson_roses),
        "registered_canopy_estimates": sum(
            not row.get("superseded_by") for row in spec["canopy_estimates"]
        ),
        "aerial_marker_estimates": len(marker_centers),
        "rankin_frontage_area_m2": round(frontage_area, 2),
        "rankin_new_route_edges": sum(
            len(path["points_enu_m"]) for path in rankin_paths
        ),
        "rankin_route_lengths_m": rankin_lengths,
        "inner_alleys": len(spec["inner_alleys"]),
        "inner_alley_area_m2": round(alleys.area, 2),
        "grave_plot_edges": len(spec["grave_plot_edges"])
        + len(perimeter["grave_plot_edges"])
        + len(northwest["grave_plot_edges"]),
        "grave_plot_curb_area_m2": round(curb_area, 2),
        "support_structures": 2,
        "caretaker_shelter_posts": len(support_boxes) - 1,
        "memorial_square_kiosk_and_sign": 2,
        "memorial_square_benches": 2,
        "memorial_square_bench_platform_m2": round(bench_platform.area, 3),
        "memorial_square_lawn_faces_cut": len(removed_lawn),
        "smith_vault_bounds_enu_m": vault_box,
        "smith_vault_height_m": spec["smith_vault"]["wall_height_m"]
        + spec["smith_vault"]["roof_rise_m"],
        "memorial_square_surface_m2": round(square_surface.area, 3),
        "kelley_gar_reach_m2": round(gar_kelley.area, 3),
        "kelley_gar_reach_span_m": round(gar_kelley.bounds[3] - gar_kelley.bounds[1], 3),
        "kelley_south_reach_m2": round(south_kelley.area, 3),
        "kelley_south_reach_span_m": round(south_kelley.bounds[3] - south_kelley.bounds[1], 3),
        "kelley_north_reach_m2": round(north_kelley.area, 3),
        "kelley_north_reach_span_m": round(north_kelley.bounds[3] - north_kelley.bounds[1], 3),
        "risdon_north_reach_m2": round(risdon_kelley.area, 3),
        "risdon_north_reach_span_m": round(risdon_kelley.bounds[3] - risdon_kelley.bounds[1], 3),
        "memorial_square_old_lawn_cut_m2": round(
            clipped_area
            - bench_platform.area
            - gar_kelley.area
            - south_kelley.area
            - north_kelley.area
            - risdon_kelley.area,
            3,
        ),
        "memorial_square_approach_length_m": local_length,
        "memorial_square_approach_edges": len(local_path["points_enu_m"]),
        "removed_procedural_tree_indices": [
            x["index"] for x in payload["context_trees"]
        ],
        "perimeter": {
            **perimeter_audit,
            "grave_plot_edges": len(perimeter["grave_plot_edges"]),
            "marker_estimates": len(perimeter["marker_estimates"]),
        },
        "northwest": {
            **northwest_audit,
            "grave_plot_edges": len(northwest["grave_plot_edges"]),
            "marker_estimates": len(northwest["marker_estimates"]),
            "route_edges": sum(
                len(row["points_enu_m"]) + ("end_enu_m" in row)
                for row in northwest["paths"]
            ),
            "route_lengths_m": northwest_lengths,
        },
        "faces": faces,
        "asset_sha256": pin(asset),
        "descriptor_sha256": pin(descriptor),
    }
    fairmount.write_json(args.audit, audit)
    print(audit)


if __name__ == "__main__":
    main()
