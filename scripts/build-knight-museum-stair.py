# SPDX-License-Identifier: Apache-2.0
"""Fit the curved garden stair and join its two landings to the east garden path."""

import argparse
from importlib import import_module
from pathlib import Path

import numpy as np
from scipy.interpolate import PchipInterpolator, RegularGridInterpolator
from shapely.geometry import LineString, Point, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
import trimesh

terrace = import_module("build-knight-library-terrace")
paving_corridors = import_module("build-paving-corridors-l2")
site = terrace.site
PACKAGE = "knight-museum-stair-review"
METADATA = site.root / "data/metadata/knight-museum-stair.json"
SOUTH_METADATA = site.root / "data/metadata/knight-museum-south-walk.json"
GROUND = "knight-museum-stair-terrain"
WALK = "knight-museum-stair-walk"
DETAILS = "knight-museum-stair-stonework"
LAWN_REMAINDER = "knight-museum-stair-lawn-remainder"
CONCRETE = (167, 159, 144)
NOSING = (176, 167, 153)
STONE = (145, 141, 129)
COPING = (168, 160, 145)


def nose(spec, e, step):
    center, north = spec["crest_enu_m"]
    return (
        north - spec["curvature_per_m"] * (e - center) ** 2 - step * spec["tread_run_m"]
    )


def trace(spec, step, offset=0):
    last = spec["riser_count"] - 1
    west, east = [
        limits[0] + (limits[1] - limits[0]) * step / last
        for limits in (spec["west_easting_range_m"], spec["east_easting_range_m"])
    ]
    return [
        (float(e), nose(spec, float(e), step))
        for e in np.linspace(west + offset, east + offset, 33)
    ]


def outlines(spec):
    flight = spec["flight"]
    noses = [trace(flight, i) for i in range(flight["riser_count"])]
    treads = [Polygon(front + back[::-1]) for front, back in zip(noses, noses[1:])]
    lower = Polygon([*noses[0][::-1], *spec["north_apron_enu_m"]])
    upper = Polygon([*noses[-1], *spec["south_apron_enu_m"]])
    assert all(part.is_valid for part in (lower, upper, *treads))
    return lower, treads, upper, noses


def route_coverage(spec):
    lower, treads, upper, _ = outlines(spec)
    south = south_outlines(site.read(SOUTH_METADATA))
    return unary_union([lower, *treads, upper, south[0], *south[1], south[2]])


def south_toe(spec):
    north, east = np.array(spec["toe_trace_north_east_m"]).T
    return PchipInterpolator(
        north + spec["north_registration_m"], east + spec["east_registration_m"]
    )


def south_pitch(spec, north):
    # East-west spacing widens smoothly as the noses turn past the ends of
    # the flight. Do not turn small variations in the aerial trace into kinks.
    north_turn = np.maximum(0, (north + 218.7) / 3.4)
    south_turn = np.maximum(0, (-north - 220.7) / 2.7)
    return spec["nominal_run_m"] * (1 + 0.52 * north_turn**2 + 0.22 * south_turn**2)


def south_outlines(spec):
    flight = spec["flight"]
    toe = south_toe(flight)
    noses = []
    count = flight["riser_count"]
    for step in range(count):
        fraction = step / (count - 1)
        limits = [
            a + fraction * (b - a)
            for a, b in (flight["south_end_range_m"], flight["north_end_range_m"])
        ]
        n = np.linspace(*limits, 65)
        e = toe(n) - step * south_pitch(flight, n)
        noses.append(list(zip(e.tolist(), n.tolist(), strict=True)))
    treads = [Polygon(a + b[::-1]) for a, b in zip(noses, noses[1:])]
    lower = Polygon([*noses[0], *spec["lower_east_boundary_enu_m"]])
    upper = Polygon([*noses[-1], *spec["upper_west_boundary_enu_m"]])
    assert all(part.is_valid for part in (lower, upper, *treads))
    return lower, treads, upper, noses


def south_paving(parts, spec, north_coverage, north_upper):
    lower, treads, upper, noses = south_outlines(spec)
    flight = spec["flight"]
    toe = south_toe(flight)
    rise = flight["riser_m"]
    count = flight["riser_count"]
    e0, n0 = flight["grade_control_enu_m"]
    grade = flight["lower_grade_m"]
    low, high = [
        PchipInterpolator(*np.array(spec[key]).T)
        for key in (
            "lower_approach_profile_north_up_m",
            "upper_approach_profile_north_up_m",
        )
    ]

    def stair_base(e, n):
        return (
            grade
            + (n - n0) * flight["north_crossfall"]
            + (e - e0) * flight["east_grade"]
        )

    def lower_grade(e, n):
        blend = float(np.clip((n + 204.2) / 2, 0, 1))
        approach = float(low(n)) + 0.01 * (e - e0)
        front = float(np.clip((-n - 214.5) / 3.5, 0, 1))
        value = approach + front * (stair_base(e, n) - approach)
        return value + blend * (north_upper(e, n) - value)

    def upper_grade(e, n):
        terrace = float(high(n)) + 0.003 * (e - e0)
        front = float(np.clip((n + 224) / 2.4, 0, 1))
        return terrace + front * (stair_base(e, n) + count * rise - terrace)

    add_paving(parts, lower.difference(north_coverage), lower_grade, CONCRETE)
    add_paving(parts, upper, upper_grade, CONCRETE)
    for index, shape in enumerate(treads, 1):

        def tread(e, n):
            return stair_base(e, n) + index * rise

        parts.append(site.geometry.shell(orient(shape), 7.2, tread, STONE, NOSING))
    vertices = []
    for (e0_, n0_), (e1, n1) in zip(noses[-1], noses[-1][1:]):
        y0, y1 = upper_grade(e0_, n0_), upper_grade(e1, n1)
        a, b = (e0_, y0 - rise, -n0_), (e1, y1 - rise, -n1)
        c, d = (e0_, y0, -n0_), (e1, y1, -n1)
        vertices.extend((a, d, c, a, b, d))
    parts.append(
        terrace.mesh_with_colors(
            vertices,
            np.arange(len(vertices)).reshape(-1, 3),
            [(*STONE, 255)] * len(vertices),
        )
    )

    def terrain_ceiling(e, n):
        if n >= -202.22 and north_coverage.covers(Point(e, n)):
            return north_upper(e, n)
        if n < flight["south_end_range_m"][0] or upper.covers(Point(e, n)):
            return upper_grade(e, n)
        if n > flight["north_end_range_m"][0] or lower.covers(Point(e, n)):
            return lower_grade(e, n)
        along = (toe(n) - e) / south_pitch(flight, n)
        return stair_base(e, n) + float(np.clip(along + 0.45, 0, count)) * rise

    return unary_union([lower, *treads, upper]), terrain_ceiling


def foot_height(spec, e):
    return (
        spec["lower_grade_m"]
        + (e - spec["grade_control_enu_m"][0]) * spec["crossfall_per_m"]
    )


def paving_levels(spec, field):
    last = spec["riser_count"] - 1
    rise = spec["riser_m"]

    def terrace_grade(e, n):
        return site.ground_height(field, e, n) + terrace.plaza.APRON_LIFT

    def lower(e, n):
        depth = max(0, n - nose(spec, e, 0))
        weight = max(0, 1 - depth / 3.4) * np.clip((e + 496.1) / 4.6, 0, 1)
        original = terrace_grade(e, n)
        return float(original + weight * (foot_height(spec, e) - original))

    def upper(e, n):
        high = foot_height(spec, e) + (last + 1) * rise
        depth = max(0, nose(spec, e, last) - n)
        weight = np.clip((depth - 1.25) / 3.45, 0, 1)
        return float(high + weight * (terrace_grade(e, n) - high))

    return lower, upper


def add_paving(parts, region, height, tint):
    site.landscape.top_surface(parts, region, height, tint, cell=0.24)


def add_treads(parts, shapes, upper, spec):
    # The next landing supplies the last riser's upper surface.
    for index, shape in enumerate(shapes):
        step = index + 1

        def top(e, n):
            return foot_height(spec, e) + step * spec["riser_m"]

        parts.append(site.geometry.shell(orient(shape), 6.4, top, STONE, NOSING))
    last = trace(spec, spec["riser_count"] - 1)
    vertices = []
    for (e0, n0), (e1, n1) in zip(last, last[1:]):
        y0, y1 = upper(e0, n0), upper(e1, n1)
        a, b = (e0, y0 - spec["riser_m"], -n0), (e1, y1 - spec["riser_m"], -n1)
        c, d = (e0, y0, -n0), (e1, y1, -n1)
        vertices.extend((a, c, d, a, d, b))
    parts.append(
        terrace.mesh_with_colors(
            vertices,
            np.arange(len(vertices)).reshape(-1, 3),
            [(*STONE, 255)] * len(vertices),
        )
    )


def wall_band(a, b, width):
    # Width is transverse to the walking direction at each measured nose endpoint.
    return Polygon([a, b, (b[0] + width, b[1]), (a[0] + width, a[1])])


def add_stonework(parts, spec, noses):
    boxes = []
    rise = spec["riser_m"]
    for side, at, width, height in (
        ("west", 0, -spec["west_wall_thickness_m"], 0.74),
        ("east", -1, spec["east_coping_thickness_m"], 0.24),
    ):
        line = [row[at] for row in noses]
        for i, (a, b) in enumerate(zip(line, line[1:])):
            shape = wall_band(a, b, width)
            # Form a continuous cap along the flight and darken the sidewall beneath it.
            centerline = LineString([a, b])

            def cap(e, n):
                t = centerline.project(Point(e - width / 2, n), normalized=True)
                return foot_height(spec, e) + (i + 1 + t) * rise + height

            parts.append(site.geometry.shell(orient(shape), 6.35, cap, STONE, COPING))
            boxes.append(shape.bounds)
        if side != "west":
            continue
        a = line[0]
        end = (a[0] - 0.55, a[1] + 1.26)
        wing = LineString([end, a])
        top = foot_height(spec, a[0]) + 0.75
        base = top - 0.78
        shape = wall_band(end, a, width)
        site.solid(parts, shape, base - 0.16, base + 0.24, STONE)
        site.solid(parts, shape, top - 0.10, top, COPING)
        for start, finish in ((0, 0.18), (0.265, 0.40), (0.485, 0.62), (0.705, 1)):
            span = wall_band(
                wing.interpolate(start, normalized=True).coords[0],
                wing.interpolate(finish, normalized=True).coords[0],
                width,
            )
            site.solid(parts, span, base + 0.23, top - 0.08, STONE)
        boxes.append(shape.bounds)
        post = Point(end[0] + width / 2, end[1]).buffer(0.215, quad_segs=6)
        site.solid(parts, post, base - 0.19, top + 0.10, STONE)
        site.solid(parts, post.buffer(0.018), top + 0.10, top + 0.17, COPING)
        boxes.append(post.bounds)
    return boxes


def grade_cells(parts, field, foundation, cells, coverage, walking_height):
    region = unary_union([box(e, n, e + 5, n + 5) for e, n in cells])
    (raw,) = trimesh.load_scene(foundation, process=False).geometry.values()
    rgb = raw.visual.vertex_attributes["color"]
    grid = tuple(
        field[f"min_{axis}_m"] + 5 * np.arange(field[size])
        for axis, size in (("north", "ny"), ("east", "nx"))
    )
    color = RegularGridInterpolator(grid, rgb.reshape(field["ny"], field["nx"], 3))
    boundary = region.boundary

    def elevation(e, n):
        original = site.ground_height(field, e, n) + 0.018
        point = Point(e, n)
        weight = min(1, point.distance(boundary) / 0.68) * max(
            0, 1 - point.distance(coverage) / 0.65
        )
        return original - weight * max(0, original - walking_height(e, n) + 0.105)

    for e, n in cells:
        add_paving(parts, box(e, n, e + 5, n + 5), elevation, CONCRETE)
    for mesh in parts:
        e, _, z = mesh.vertices.T
        mesh.visual.vertex_colors = np.rint(
            np.column_stack((color(np.column_stack((-z, e))), np.ones(len(e)))) * 255
        ).astype(np.uint8)
    return region


def graded_terrain(parts, field, foundation, cells, coverage, spec, levels):
    lower, upper = levels
    last, rise = spec["riser_count"] - 1, spec["riser_m"]

    def walking_height(e, n):
        along = (nose(spec, e, 0) - n) / spec["tread_run_m"]
        if along <= 0:
            return lower(e, n)
        if along >= last:
            return upper(e, n)
        return foot_height(spec, e) + (along + 0.40) * rise

    return grade_cells(parts, field, foundation, cells, coverage, walking_height)


def cut_legacy_lawn(coverage, presentation_sha):
    config = site.read(site.scene / "presentation.json")
    model = site.scene / config["asset_url"]
    assert site.pin(model) == presentation_sha
    document, binary = paving_corridors.gltf(model)
    border, cut = paving_corridors.quad_cut(
        document, binary, "landscape-lawn", coverage
    )
    _, triangles = paving_corridors.source.mesh_arrays(
        document, binary, paving_corridors.locate(document, "landscape-lawn")
    )
    removed = [face for start, end in cut["remove"] for face in range(start, end)]
    quad_pin = config["paving_corridors_l2"]
    quad_source = site.scene / quad_pin["url"]
    assert site.pin(quad_source) == quad_pin["sha256"]
    quad = next(
        row for row in site.read(quad_source)["quad_cuts"] if row["name"] == cut["name"]
    )
    assert not any(
        start <= face < end for face in removed for start, end in quad["remove"]
    )
    border.metadata.update(asset_id=LAWN_REMAINDER, asset_kind="landscape-surface")
    return border, {
        "source_vertices": cut["vertices"],
        "source_triangles": cut["triangles"],
        "faces": [[face, triangles[face].tolist()] for face in removed],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", type=Path, required=True)
    parser.add_argument("--audit", type=Path, required=True)
    args = parser.parse_args()
    args.stage.mkdir(parents=True, exist_ok=True)
    spec = site.read(METADATA)
    south_spec = site.read(SOUTH_METADATA)
    flight = spec["flight"]
    predecessor = site.scene / terrace.PACKAGE / "site.json"
    foundation = site.scene / "landcover-l2/ground.glb"
    assert site.pin(predecessor) == spec["source_terrace_sha256"]
    assert site.pin(foundation) == spec["foundation_sha256"]
    prior = site.read(predecessor)
    source = site.read(site.root / "data/metadata/knight-north-plaza.json")
    _, field, graph = terrace.plaza.green.east.pinned_site(site.scene, source)
    old_paving = terrace.paving_footprint(
        source, site.read(site.root / "data/metadata/knight-library-terrace.json")
    )
    lower, treads, upper, noses = outlines(spec)
    north_coverage = unary_union([lower, *treads, upper])
    new_lower = lower.difference(old_paving)
    route = spec["route"]
    south_route = south_spec["route"]
    paths = [*prior["walkable_ground"]["paths"], route, south_route]
    terrain, paving, fittings = [], [], []
    levels = paving_levels(flight, field)
    add_paving(paving, new_lower, levels[0], CONCRETE)
    add_treads(paving, treads, levels[1], flight)
    add_paving(paving, upper, levels[1], CONCRETE)
    boxes = add_stonework(fittings, flight, noses)
    terrain_region = graded_terrain(
        terrain,
        field,
        foundation,
        spec["terrain_cells_enu_m"],
        north_coverage,
        flight,
        levels,
    )
    south_coverage, terrain_ceiling = south_paving(
        paving, south_spec, north_coverage, levels[1]
    )
    coverage = north_coverage.union(south_coverage)
    w, s, e, n = south_coverage.bounds
    occupied = {tuple(point) for point in spec["terrain_cells_enu_m"]}
    south_cells = [
        (e0, n0)
        for e0 in range(5 * int(np.floor(w / 5)), 5 * int(np.ceil(e / 5)), 5)
        for n0 in range(5 * int(np.floor(s / 5)), 5 * int(np.ceil(n / 5)), 5)
        if (e0, n0) not in occupied
        and south_coverage.intersection(box(e0, n0, e0 + 5, n0 + 5)).area > 0.1
    ]
    south_terrain = []
    terrain_region = terrain_region.union(
        grade_cells(
            south_terrain, field, foundation, south_cells, coverage, terrain_ceiling
        )
    )
    terrain.extend(south_terrain)
    clearance = LineString([route["anchor_enu_m"], *route["points_enu_m"]]).distance(
        unary_union([box(*b) for b in boxes])
    )
    assert clearance > 0.75
    terrace.plaza.green.west.check_routes(
        graph,
        paths,
        old_paving.union(coverage),
        unary_union([box(*b) for b in (*prior["closed_site_boxes_enu_m"], *boxes)]),
    )
    scene = trimesh.Scene()
    triangles = {}
    for name, parts, kind in (
        (GROUND, terrain, "landscape-surface"),
        (WALK, paving, "landscape-surface"),
        (DETAILS, fittings, "landscape-detail"),
    ):
        geometry = site.landscape.ordered_mesh(trimesh.util.concatenate(parts))
        if name != GROUND:
            geometry = terrace.linearize(geometry)
        geometry.metadata.update(asset_id=name, asset_kind=kind, surface_layer=name)
        scene.add_geometry(geometry, node_name=name, geom_name=name)
        triangles[name] = len(geometry.faces)
    border, lawn_cut = cut_legacy_lawn(coverage, prior["source_presentation_sha256"])
    scene.add_geometry(border, node_name=LAWN_REMAINDER, geom_name=LAWN_REMAINDER)
    model = args.stage / "site.glb"
    model.write_bytes(trimesh.exchange.gltf.export_glb(scene, include_normals=True))
    payload = {
        **{
            key: prior[key]
            for key in (
                "source_presentation_sha256",
                "source_base_model_sha256",
                "source_heightfield_sha256",
                "source_navigation_sha256",
            )
        },
        "ground_node": GROUND,
        "url": f"{PACKAGE}/site.glb",
        "sha256": site.pin(model),
        "buildings": [],
        "walkable_ground": {
            "bounds_enu_m": [list(coverage.bounds)],
            "paths": [route, south_route],
        },
        "terrain_grid_cut": {
            "cells_enu_m": [*spec["terrain_cells_enu_m"], *south_cells],
            "source_foundation_sha256": spec["foundation_sha256"],
        },
        "pilot_lawn_cut": lawn_cut,
        "closed_site_boxes_enu_m": boxes,
    }
    site.fairmount.write_json(args.stage / "site.json", payload, compact=True)
    result = dict(
        risers=flight["riser_count"],
        rise_m=flight["riser_count"] * flight["riser_m"],
        paving_m2=round(coverage.difference(old_paving).area, 3),
        terrain_m2=terrain_region.area,
        route_edges=len(route["points_enu_m"]) + len(south_route["points_enu_m"]),
        south_risers=south_spec["flight"]["riser_count"],
        south_rise_m=south_spec["flight"]["riser_count"]
        * south_spec["flight"]["riser_m"],
        minimum_route_clearance_m=clearance,
        collision_boxes=len(boxes),
        clipped_lawn_faces=len(lawn_cut["faces"]),
        retained_lawn_faces=len(border.faces),
        triangles=triangles,
        model_sha256=site.pin(model),
    )
    site.fairmount.write_json(args.audit, result)
    print(result)


if __name__ == "__main__":
    main()
