# SPDX-License-Identifier: Apache-2.0
"""Rebuild the exterior stair and gated landing on Bean Hall's south frontage."""

import argparse
from importlib import import_module
from pathlib import Path

import numpy as np
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
import trimesh

site = import_module("build-pioneer-cemetery-landscape-review")
museum = import_module("build-knight-museum-stair")
starlin = import_module("build-glenn-starlin-courtyard")

PACKAGE = "bean-south-stair-review"
SPEC = site.root / "data/metadata/bean-south-stair.json"
PAVING = "bean-south-stair-paving"
TERRAIN = "bean-south-stair-terrain"
WALLS = "bean-south-stair-cheek-walls"
RAILS = "bean-south-stair-handrails"
GATE = "bean-south-stair-gate"
CONCRETE = (171, 165, 148)
WALL_COLOR = (169, 166, 150)
RAIL_COLOR = (151, 149, 136)
GATE_COLOR = (66, 57, 48)


def project_areas(spec):
    west, east = spec["stair_clear_east_m"]
    noses = spec["noses_north_m"]
    upper = Polygon(spec["upper_approach_enu_m"])
    stairs = box(west, noses[0], east, noses[-1])
    lower = box(west, noses[-1], east, spec["face_north_m"])
    return upper, stairs, lower


def route_coverage(spec):
    return unary_union(project_areas(spec))


def flight_profile(spec, grade):
    west, east = spec["stair_clear_east_m"]
    noses = spec["noses_north_m"]
    upper, lower = spec["platform_heights_m"]
    riser = (upper - lower) / len(noses)
    levels = [round(upper - (i + 1) * riser, 6) for i in range(len(noses))]
    assert 0.13 < riser < 0.18
    assert all(
        0.33 <= b - a <= 0.44 for a, b in zip(noses[:-1], noses[1:], strict=True)
    )

    def approach(e, n):
        u = float(
            np.clip(
                (n - spec["approach_blend_start_north_m"])
                / (noses[0] - spec["approach_blend_start_north_m"]),
                0,
                1,
            )
        )
        u = u * u * (3 - 2 * u)
        original = grade(e, n) + 0.071
        return original + u * (upper - original)

    def platform(_e, n):
        end = spec["face_north_m"]
        return lower - 0.032 * (n - noses[-1]) / (end - noses[-1])

    paving = []
    for a, b, y in zip(noses[:-1], noses[1:], levels[:-1], strict=True):
        site.solid(paving, box(west, a, east, b), lower - 0.20, y, CONCRETE)

    def substrate(e, n):
        if n <= noses[0] - 0.13:
            return approach(e, n)
        if n >= noses[-1] - 0.13:
            return platform(e, max(n, noses[-1]))
        return float(np.interp(n + 0.13, [noses[0] - 0.37, *noses], [upper, *levels]))

    return paving, approach, platform, substrate, riser


def face_to_face(parts, a, b, low, high, thickness, color):
    rail = LineString([a, b])
    site.solid(parts, rail.buffer(thickness / 2, cap_style="flat"), low, high, color)


def cheek_wall(out, section, bottom):
    west, east, south, north, y_south, y_north = section
    offsets = ((west, south), (east, south), (east, north), (west, north))
    vertices = [(e, bottom, -n) for e, n in offsets] + [
        (e, y, -n)
        for (e, n), y in zip(offsets, (y_south, y_south, y_north, y_north), strict=True)
    ]
    mesh = trimesh.Trimesh(
        vertices,
        [
            [0, 2, 1],
            [0, 3, 2],
            [4, 5, 6],
            [4, 6, 7],
            [0, 1, 5],
            [0, 5, 4],
            [1, 2, 6],
            [1, 6, 5],
            [2, 3, 7],
            [2, 7, 6],
            [3, 0, 4],
            [3, 4, 7],
        ],
        process=False,
    )
    mesh.fix_normals()
    mesh.visual.vertex_colors = (*WALL_COLOR, 255)
    out.append(mesh)
    return box(west, south, east, north)


def fittings(spec, upper, lower):
    west, east = spec["stair_clear_east_m"]
    noses = spec["noses_north_m"]
    gate = spec["gate"]
    walls, rails, door = [], [], []
    blocks = [cheek_wall(walls, section, lower - 0.20) for section in spec["cheeks"]]
    for e in (west + 0.075, east - 0.075):
        rail_south, rail_north = noses[0] - 0.18, noses[-1] + 0.24
        cut = (noses[0] + noses[-1]) / 2
        heights = (
            (rail_south, upper + 0.87),
            (noses[0], upper + 0.87),
            (noses[-1], lower + 0.87),
            (rail_north, lower + 0.87),
        )
        points = [(e, n, y) for n, y in heights]
        for a, b in zip(points[:-1], points[1:], strict=True):
            site.cylinder_between(rails, a, b, 0.025, RAIL_COLOR)
        for n, foot in (
            (rail_south, upper),
            (cut, (upper + lower) / 2),
            (rail_north, lower),
        ):
            level = float(
                np.interp(n, [p[0] for p in heights], [p[1] for p in heights])
            )
            site.cylinder_between(
                rails, (e, n, foot - 0.03), (e, n, level), 0.020, RAIL_COLOR
            )
        for n, y in (heights[0], heights[-1]):
            site.cylinder_between(rails, (e, n, y - 0.11), (e, n, y), 0.025, RAIL_COLOR)

    center = (west + east) / 2
    ne, peak = gate["backing_north_m"], gate["head_z_m"]
    threshold = lower - 0.032
    face_to_face(door, (west, ne), (east, ne), threshold, peak, 0.016, (64, 54, 44))
    n = gate["bars_north_m"]
    for e in (west + 0.035, center - 0.028, center + 0.028, east - 0.035):
        site.flat_box(door, e, n, 0.048, 0.055, threshold, peak, GATE_COLOR)
    for y, h in (
        (threshold + 0.08, 0.07),
        (threshold + 0.83, 0.20),
        (peak - 0.07, 0.09),
    ):
        face_to_face(door, (west, n), (east, n), y, y + h, 0.056, GATE_COLOR)
    for e in np.linspace(west + 0.13, east - 0.13, gate["pickets"]):
        if abs(e - center) > 0.060:
            site.flat_box(
                door,
                float(e),
                n,
                0.026,
                0.025,
                threshold + 0.08,
                peak - 0.025,
                (82, 73, 61),
            )
    for x in (center - 0.095, center + 0.095):
        site.flat_box(
            door,
            x,
            n - 0.040,
            0.12,
            0.035,
            threshold + 0.98,
            threshold + 1.03,
            (143, 138, 117),
        )
    return walls, rails, door, blocks


def retained_lawn_faces(config, cells):
    region = unary_union([box(e, n, e + 5, n + 5) for e, n in cells])
    lawn_bounds = box(*region.bounds)
    assert region.equals(lawn_bounds)
    source = site.scene / config["asset_url"]
    assert site.pin(source) == config["asset_sha256"]
    expansion = trimesh.load_scene(source, process=False)
    transform, key = expansion.graph["campus-lawn-extension"]
    mesh = expansion.geometry[key].copy().apply_transform(transform)
    plan = mesh.triangles[:, :, [0, 2]] * (1, -1)
    lo = plan.min(axis=1)
    hi = plan.max(axis=1)
    a, b, c, d = region.bounds
    local = (hi[:, 0] > a) & (lo[:, 0] < c) & (hi[:, 1] > b) & (lo[:, 1] < d)
    polygons = [Polygon(t) for t in plan[local]]
    assert all(region.covers(p) or region.intersection(p).area < 1e-7 for p in polygons)
    selected = [p for p in polygons if region.covers(p)]
    return len(selected), unary_union(selected)


def build(stage, audit):
    spec = site.read(SPEC)
    config = site.read(site.scene / "presentation.json")
    manifest = site.read(site.scene / "manifest.json")
    descriptor = site.scene / "bean-unthank-review/site.json"
    northwalk = site.scene / starlin.PACKAGE / "site.json"
    foundation = site.scene / config["landcover_l2"]["url"]
    nav = site.scene / "navigation.json"
    heightfield = site.scene / manifest["heightfield_url"]
    assert spec["pins"] == dict(
        residence=site.pin(descriptor),
        northwalk=site.pin(northwalk),
        foundation=site.pin(foundation),
        navigation=site.pin(nav),
        heightfield=site.pin(heightfield),
    )
    assert config["glenn_starlin_courtyard_site"]["sha256"] == spec["pins"]["northwalk"]
    (residence,) = [
        row for row in site.read(descriptor)["buildings"] if row["campus_id"] == "068"
    ]
    field = site.read(heightfield)
    northwalk_spec = site.read(starlin.SPEC)
    grade = starlin.unthank_grade(
        field, northwalk_spec["north_sidewalk"]["grade_patch"]
    )
    previous = starlin.north_sidewalk(northwalk_spec)
    upper_area, flight_area, lower_area = project_areas(spec)
    route_area = route_coverage(spec).union(previous)
    modelled = unary_union([upper_area.difference(previous), flight_area, lower_area])
    walk, approach, lower, substrate, riser = flight_profile(spec, grade)
    site.landscape.top_surface(
        walk, upper_area.difference(previous), approach, CONCRETE, cell=0.21
    )
    site.landscape.top_surface(walk, lower_area, lower, CONCRETE, cell=0.19)
    walls, rails, gate, obstacles = fittings(spec, *spec["platform_heights_m"])
    facade = Polygon(residence["footprint_enu_m"])
    assert facade.distance(lower_area) < 0.09 and facade.disjoint(modelled)
    ground = []
    cells = spec["terrain_cells_enu_m"]
    count, old_lawn = retained_lawn_faces(config, cells)
    assert count == spec["lawn_source_faces"]
    assert not set(map(tuple, cells)) & set(
        map(tuple, site.read(northwalk)["terrain_grid_cut"]["cells_enu_m"])
    )
    cut = museum.grade_cells(
        ground, field, foundation, cells, modelled, substrate, cell=0.16
    )
    for mesh in ground:
        colors = mesh.visual.vertex_colors.copy()
        # The source foundation stores linear values. The site exporter expects sRGB.
        linear = colors[:, :3] / 255
        srgb = np.where(
            linear <= 0.0031308,
            12.92 * linear,
            1.055 * np.power(linear, 1 / 2.4) - 0.055,
        )
        colors[:, :3] = np.rint(srgb * 255).astype(np.uint8)
        points = [Point(e, -z) for e, _, z in mesh.vertices]
        lawn = np.array([old_lawn.covers(p) for p in points])
        colors[lawn] = (*spec["lawn_rgb"], 255)
        # Preserve the original lawn's 22 mm lift beyond the cut apron.
        mesh.vertices[lawn, 1] += [
            0.022 * min(1.0, p.distance(modelled) / 0.65)
            for p, has_lawn in zip(points, lawn, strict=True)
            if has_lawn
        ]
        mesh.visual.vertex_colors = colors

    route = spec["route_axis_enu_m"]
    axis = LineString(route)
    assert route_area.covers(axis.buffer(0.48))
    assert min(axis.distance(shape) for shape in obstacles) > 0.80
    assert facade.distance(Point(route[-1])) > 0.56
    assert cut.covers(modelled.buffer(0.65))
    assert any(
        route[0] in p["points_enu_m"]
        for p in site.read(northwalk)["walkable_ground"]["paths"]
    )
    stage.mkdir(parents=True, exist_ok=True)
    model = stage / "site.glb"
    target = stage / "site.json"
    faces = site.export(
        model,
        (PAVING, walk, "landscape-surface"),
        (TERRAIN, ground, "landscape-surface"),
        (WALLS, walls, "landscape-detail"),
        (RAILS, rails, "landscape-detail"),
        (GATE, gate, "landscape-detail"),
        surface_layer=PAVING,
    )
    bounds = list(route_coverage(spec).bounds)
    site.fairmount.write_json(
        target,
        dict(
            source_presentation_sha256=config["asset_sha256"],
            source_base_model_sha256=manifest["model"]["sha256"],
            source_heightfield_sha256=spec["pins"]["heightfield"],
            source_navigation_sha256=spec["pins"]["navigation"],
            prerequisite_site_sha256=spec["pins"]["northwalk"],
            url=f"{PACKAGE}/site.glb",
            sha256=site.pin(model),
            ground_node=TERRAIN,
            terrain_grid_cut=dict(
                cells_enu_m=cells,
                source_foundation_sha256=spec["pins"]["foundation"],
                cut_lawn_extension=True,
                lawn_face_count=count,
            ),
            buildings=[],
            closed_site_boxes_enu_m=[list(p.bounds) for p in obstacles],
            walkable_ground=dict(
                bounds_enu_m=[bounds],
                paths=[dict(anchor_enu_m=route[0], points_enu_m=route[1:])],
            ),
        ),
        compact=True,
    )
    stats = dict(
        risers=len(spec["noses_north_m"]),
        rise_m=round(riser, 4),
        total_drop_m=round(riser * len(spec["noses_north_m"]), 3),
        new_paving_m2=round(modelled.area, 3),
        terrain_cells=len(cells),
        clipped_lawn_faces=count,
        route_edges=len(route) - 1,
        east_west_clear_width_m=round(flight_area.bounds[2] - flight_area.bounds[0], 3),
        faces=faces,
        asset_sha256=site.pin(model),
        descriptor_sha256=site.pin(target),
    )
    site.fairmount.write_json(audit, stats)
    print(stats)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", type=Path, required=True)
    parser.add_argument("--audit", type=Path, required=True)
    args = parser.parse_args()
    build(args.stage, args.audit)
