# SPDX-License-Identifier: Apache-2.0
"""Build Knight Library's north forecourt and the Bailey fountain."""

import argparse
from importlib import import_module
from math import cos, radians, sin
from pathlib import Path

from shapely import get_parts
from shapely.affinity import translate
from shapely.geometry import LineString, Point, box
from shapely.ops import unary_union

green = import_module("build-southwest-campus-green")
site = green.site
PACKAGE = "knight-north-plaza-review"
GROUND = "knight-north-plaza-paving"
DETAIL = "knight-bailey-fountain"
PLANTING = "knight-north-plaza-planting"
TERRACE = "knight-class-1969-terrace-seating"
DRINKING_BASINS = "knight-terrace-bronze-drinking-basins"
STAIR_DETAILS = "knight-lower-terrace-stair-walls-and-rails"
CONCRETE = (174, 169, 155)
CAST_STONE = (166, 144, 120)
BRICK = (117, 77, 57)
BRONZE = (69, 102, 88)
COPING = (182, 165, 141)
STAIR_COPING = (162, 148, 125)
RAIL = (58, 61, 59)
APRON_LIFT = 0.151
STAIR_APPROACH_RUN = 1.35


def drinking_basin_footprints(east, north):
    return (
        box(east - 0.79, north - 0.53, east + 0.79, north + 0.026),
        box(east - 0.286, north, east + 0.286, north + 0.29),
    )


def stair_footprint(flight):
    west, east = flight["east_limits_m"]
    return box(west, flight["landing_south_m"], east, flight["foot_north_m"])


def stair_approach(flight):
    west, _, east, north = stair_footprint(flight).bounds
    return box(west, north, east, north + STAIR_APPROACH_RUN)


def stair_blockers(flight):
    west, south, east, north = stair_footprint(flight).bounds
    center = (west + east) / 2
    rail_end = north - flight["treads"] * flight["tread_depth_m"] - 0.38
    return (
        box(west - 0.31, south + 0.41, west, north + 0.16),
        box(east, south + 0.41, east + 0.31, north + 0.16),
        box(center - 0.10, rail_end, center + 0.10, north + 0.23),
    )


def solid_footprints(spec):
    return [
        *[
            box(*bounds)
            for bounds in [spec["fountain"]["basin"], *spec["planters"], *spec["seats"]]
        ],
        *[
            component
            for basin in spec["drinking_basins"]["basins"]
            for component in drinking_basin_footprints(*basin["wall_face_enu_m"])
        ],
        *[
            obstacle
            for flight in spec["lower_terrace_stairs"]["flights"]
            for obstacle in stair_blockers(flight)
        ],
    ]


def paving_footprint(spec):
    paved = [box(*bounds) for bounds in spec["paving_bounds"]]
    for flight in spec["lower_terrace_stairs"]["flights"]:
        west, south, east, _ = stair_footprint(flight).bounds
        paved.append(box(west, south, east, -191.50))
    return unary_union(paved).difference(unary_union(solid_footprints(spec)))


def control_joints(ground, field, paving):
    west, south, east, north = paving.bounds
    horizontal = [box(west, n - 0.012, east, n + 0.012) for n in range(-191, -174, 3)]
    vertical = [box(x - 0.012, south, x + 0.012, north) for x in range(-577, -513, 3)]
    joints = unary_union(horizontal + vertical).intersection(paving.buffer(-0.045))
    site.drape(ground, field, joints, (158, 151, 136), 0.154, 0.75)


def ground_relative(parts, field, shape, bottom, top, color):
    mesh = site.landscape.cap(shape, bottom, top, color)
    mesh.vertices[:, 1] += [
        site.ground_height(field, east, -south) for east, _, south in mesh.vertices
    ]
    parts.append(mesh)


def terrace_recess(spec):
    terrace = spec["terrace_seating"]
    bay_edges = terrace["bay_edges_east_m"]
    bed = box(*spec["planters"][terrace["planter_index"]])
    cut = box(
        bay_edges[0] - 0.34,
        terrace["back_wall_south_m"],
        bay_edges[-1] + 0.34,
        bed.bounds[3],
    )
    assert bed.covers(cut)
    return cut


def planters(ground, details, plants, field, spec):
    terrace = spec["terrace_seating"]
    recess = terrace_recess(spec)
    for index, bounds in enumerate(spec["planters"]):
        bed = box(*bounds)
        inner = bed.buffer(-0.24, join_style="mitre")
        wall = bed.difference(inner)
        soil = green.SOIL if index < 2 else (146, 154, 108)
        west, south, east, north = inner.bounds
        hedge = box(west + 0.14, north - 0.76, east - 0.14, north - 0.09)
        if index == terrace["planter_index"]:
            wall = wall.difference(recess)
            inner = inner.difference(recess)
            middle = hedge.intersection(recess)
            hedge = hedge.difference(recess).union(
                translate(middle, yoff=-terrace["hedge_setback_m"])
            )
            assert inner.covers(hedge)
        for segment in get_parts(wall):
            ground_relative(details, field, segment, -0.12, 0.37, BRICK)
            ground_relative(details, field, segment, 0.37, 0.48, CAST_STONE)
        site.drape(ground, field, inner, soil, 0.36, 0.85)
        for segment in get_parts(hedge):
            ground_relative(plants, field, segment, 0.34, 0.79, (91, 112, 58))
        for x in range(int(west + 1), int(east), 2):
            n = south + 0.52
            z = site.ground_height(field, x, n)
            site.orb(plants, (x, n, z + 0.47), (0.47, 0.36, 0.26), (106, 126, 66))


def seating(parts, field, spec):
    for west, south, east, north in spec["seats"]:
        for x in (west + 0.23, east - 0.23):
            foot = box(x - 0.1, south + 0.06, x + 0.1, north - 0.06)
            ground_relative(parts, field, foot, 0.10, 0.50, CAST_STONE)
        seat = box(west, south, east, north)
        ground_relative(parts, field, seat, 0.50, 0.63, (185, 165, 142))


def terrace_seating(parts, field, spec):
    terrace = spec["terrace_seating"]
    west, south, east, apron = terrace_recess(spec).bounds
    front = terrace["frontage_north_m"]
    back = front - 0.56
    bay_edges = terrace["bay_edges_east_m"]
    wall = box(west, south, east, back - 0.06)
    site.drape(parts, field, box(west, back, east, apron), CONCRETE, 0.151, 0.40)
    ground_relative(parts, field, wall, -0.10, 0.77, BRICK)
    ground_relative(parts, field, wall, 0.77, 0.88, COPING)
    for left, right in zip(bay_edges[:-1], bay_edges[1:], strict=True):
        # The narrow front edge projects past the supporting stone face.
        base = box(left + 0.10, back, right - 0.10, front - 0.09)
        seat = box(left + 0.088, back, right - 0.088, front - 0.025)
        ground_relative(parts, field, base, 0.10, 0.455, CAST_STONE)
        ground_relative(parts, field, seat, 0.455, 0.575, COPING)
        ground_relative(
            parts,
            field,
            box(left + 0.09, back - 0.12, right - 0.09, back),
            0.36,
            0.771,
            CAST_STONE,
        )
    for x in bay_edges[1:-1]:
        arm = box(x - 0.106, back - 0.14, x + 0.106, front + 0.014)
        ground_relative(parts, field, arm, 0.13, 0.686, CAST_STONE)
        y = site.ground_height(field, x, front)
        site.cylinder_between(
            parts,
            (x, back + 0.005, y + 0.676),
            (x, front - 0.03, y + 0.676),
            0.084,
            COPING,
            sides=10,
        )
        # Simplify the photographed fan into a shallow cast motif on the end face.
        for delta in (-0.058, -0.029, 0.0, 0.029, 0.058):
            site.cylinder_between(
                parts,
                (x, front + 0.022, y + 0.539),
                (x + delta, front + 0.022, y + 0.642 - 0.48 * abs(delta)),
                0.005,
                (183, 157, 130),
                sides=6,
            )
    for e0, e1 in ((west, bay_edges[0] + 0.07), (bay_edges[-1] - 0.07, east)):
        pier = box(e0, south, e1, front + 0.015)
        ground_relative(parts, field, pier, -0.10, 0.83, BRICK)
        ground_relative(parts, field, pier, 0.83, 0.97, COPING)


def drinking_basins(parts, field, spec):
    for fixture in spec["drinking_basins"]["basins"]:
        e, n = fixture["wall_face_enu_m"]
        y = site.ground_height(field, e, n)
        pier, frontage = drinking_basin_footprints(e, n)
        ground_relative(parts, field, pier, -0.055, 0.99, BRICK)
        ground_relative(
            parts, field, pier.buffer(0.018, join_style="mitre"), 0.99, 1.101, COPING
        )
        site.flat_box(parts, e, n + 0.025, 0.59, 0.034, y + 0.747, y + 1.02, CAST_STONE)
        site.flat_box(
            parts, e, n + 0.041, 0.481, 0.021, y + 0.806, y + 0.976, (140, 115, 93)
        )

        # The half-round casting is rooted in the brick face and opens at the rim.
        disk = Point(e, n + 0.012)
        body = disk.buffer(0.265, quad_segs=12).intersection(frontage)
        bowl = disk.buffer(0.231, quad_segs=12).intersection(frontage)
        ring = disk.buffer(0.282, quad_segs=12).intersection(frontage)
        site.solid(parts, bowl, y + 0.681, y + 0.778, (78, 116, 103))
        site.solid(parts, body.difference(bowl), y + 0.742, y + 0.859, BRONZE)
        site.solid(parts, ring.difference(bowl), y + 0.845, y + 0.903, (106, 154, 137))
        drain = Point(e, n + 0.118).buffer(0.023, quad_segs=5)
        site.solid(parts, drain, y + 0.778, y + 0.781, (47, 64, 52))
        for bearing in range(12, 180, 12):
            theta = radians(bearing)
            cos_b, sin_b = cos(theta), sin(theta)
            site.cylinder_between(
                parts,
                (e + 0.233 * cos_b, n + 0.012 + 0.233 * sin_b, y + 0.747),
                (e + 0.27 * cos_b, n + 0.012 + 0.27 * sin_b, y + 0.846),
                0.008,
                (111, 157, 141),
                sides=6,
            )


def lower_stairs(ground, detail, field, paving, spec):
    for flight in spec["lower_terrace_stairs"]["flights"]:
        west, south, east, north = stair_footprint(flight).bounds
        pitch, rise, count = (
            flight["tread_depth_m"],
            flight["riser_m"],
            flight["treads"],
        )
        left_y = site.ground_height(field, west, north) + APRON_LIFT
        right_y = site.ground_height(field, east, north) + APRON_LIFT

        def grade(east_m):
            return left_y + (right_y - left_y) * (east_m - west) / (east - west)

        def approach_grade(east_m, north_m):
            base = site.ground_height(field, east_m, north_m) + APRON_LIFT
            foot = site.ground_height(field, east_m, north) + APRON_LIFT
            blend = 1 - (north_m - north) / STAIR_APPROACH_RUN
            return base + blend * (grade(east_m) - foot)

        # Tie the irregular apron to the same crossfall as the treads.
        site.landscape.top_surface(
            ground,
            paving.intersection(stair_approach(flight)),
            approach_grade,
            CONCRETE,
            cell=0.20,
        )
        for i in range(count):
            leading = north - i * pitch
            tread = box(west, leading - pitch, east, leading)
            mesh = site.landscape.cap(tread, -0.19, (i + 1) * rise, STAIR_COPING)
            mesh.vertices[:, 1] += [grade(e) for e in mesh.vertices[:, 0]]
            ground.append(mesh)
        landing_north = north - count * pitch
        landing = box(west, south, east, landing_north)
        mesh = site.landscape.cap(landing, -0.19, count * rise, CONCRETE)
        mesh.vertices[:, 1] += [grade(e) for e in mesh.vertices[:, 0]]
        ground.append(mesh)

        left_wall, right_wall, rail = stair_blockers(flight)
        for wall in (left_wall, right_wall):
            ground_relative(detail, field, wall, -0.08, 0.92, BRICK)
            ground_relative(detail, field, wall, 0.92, 1.02, COPING)

        rail_s, rail_n = rail.bounds[1], rail.bounds[3]
        center = (west + east) / 2
        plinth = grade(center)
        pitch_start = (center, rail_n, plinth + 0.85)
        pitch_end = (center, rail_s, plinth + count * rise + 0.85)
        site.cylinder_between(detail, pitch_start, pitch_end, 0.024, RAIL, sides=10)
        for n, floor in (
            (rail_n - 0.015, plinth),
            (north - 1.7 * pitch, plinth + 2 * rise),
            (rail_s + 0.015, plinth + count * rise),
        ):
            top = pitch_start[2] + (pitch_end[2] - pitch_start[2]) * (rail_n - n) / (
                rail_n - rail_s
            )
            site.cylinder_between(
                detail, (center, n, floor), (center, n, top), 0.023, RAIL, sides=9
            )


def fountain_pools(parts, base, info):
    west, south, east, north = info["basin"]
    section = info["pool_section"]
    lip_south, lip_north = section["lip_north_range_m"]
    lower_floor = base + section["lower_floor_offset_m"]
    upper_floor = base + section["upper_floor_offset_m"]
    rim_height = base + section["lower_rim_offset_m"]
    spill_height = base + section["spill_notch_offset_m"]
    lip_height = base + section["upper_lip_offset_m"]
    upper = box(west + 0.22, info["back_wall_north_m"], east - 0.22, lip_south)
    lower = box(west + 0.22, lip_north, east - 0.22, north - 0.18)
    divider = box(west + 0.22, lip_south, east - 0.22, lip_north)
    shell = box(west, south, east, north).difference(
        unary_union([upper, lower, divider])
    )
    site.solid(parts, upper, upper_floor - 0.08, upper_floor, (132, 132, 119))
    site.solid(parts, lower, lower_floor - 0.07, lower_floor, (119, 120, 108))
    site.solid(parts, shell, base - 0.16, rim_height - 0.06, (152, 137, 119))
    site.solid(parts, shell, rim_height - 0.06, rim_height, COPING)
    for e0, e1 in ((west, west + 0.22), (east - 0.22, east)):
        cheek = box(e0, info["back_wall_north_m"], e1, lip_north)
        site.solid(parts, cheek, rim_height, lip_height, COPING)
    spill_cuts = unary_union(
        [
            box(x - 0.082, lip_south, x + 0.082, lip_north)
            for x in info["relief_panel_centers_east_m"]
        ]
    )
    site.solid(parts, divider, base - 0.12, spill_height, CAST_STONE)
    for segment in get_parts(divider.difference(spill_cuts)):
        site.solid(parts, segment, spill_height, lip_height, COPING)


def relief_panel(parts, x, wall_north, base):
    site.flat_box(
        parts, x, wall_north + 0.013, 0.65, 0.034, base + 0.414, base + 0.634, BRONZE
    )
    dark_bronze = (49, 71, 61)
    patina = (112, 143, 120)
    site.flat_box(
        parts,
        x,
        wall_north + 0.031,
        0.586,
        0.008,
        base + 0.436,
        base + 0.61,
        dark_bronze,
    )
    root = (x, wall_north + 0.046, base + 0.47)
    for dx, rise in (
        (-0.105, 0.057),
        (-0.068, 0.093),
        (0, 0.117),
        (0.068, 0.093),
        (0.105, 0.057),
    ):
        site.cylinder_between(
            parts, root, (x + dx, root[1], base + 0.47 + rise), 0.007, patina, sides=6
        )
    for side in (-1, 1):
        fish = x + side * 0.18
        site.orb(parts, (fish, root[1], base + 0.498), (0.059, 0.013, 0.025), patina)
        for dz in (-0.019, 0.019):
            site.cylinder_between(
                parts,
                (fish + side * 0.042, root[1], base + 0.498),
                (fish + side * 0.081, root[1], base + 0.498 + dz),
                0.007,
                patina,
                sides=6,
            )
    site.cylinder_between(
        parts,
        (x, root[1], base + 0.454),
        (x, root[1] + 0.012, base + 0.454),
        0.016,
        (45, 56, 46),
        sides=10,
    )


def fountain(parts, field, spec):
    info = spec["fountain"]
    west, south, east, north = info["basin"]
    wall_north = info["back_wall_north_m"]
    center = (west + east) / 2
    base = site.ground_height(field, center, north) + 0.151
    fountain_pools(parts, base, info)
    back = box(west + 0.27, south + 0.12, east - 0.27, wall_north)
    center_wall = box(west + 1.70, south + 0.11, east - 1.70, wall_north)
    site.solid(parts, back, base - 0.05, base + 0.60, CAST_STONE)
    for shoulder in get_parts(back.difference(center_wall)):
        site.solid(parts, shoulder, base + 0.60, base + 0.67, COPING)
    site.solid(parts, center_wall, base + 0.60, base + 0.743, CAST_STONE)
    center_cap = center_wall.buffer(0.028, join_style="mitre")
    site.solid(parts, center_cap, base + 0.743, base + 0.81, COPING)
    for x in (west + 0.224, east - 0.224):
        post = box(x - 0.21, south + 0.08, x + 0.21, wall_north + 0.18)
        site.solid(parts, post, base - 0.06, base + 0.70, CAST_STONE)
        site.solid(
            parts,
            post.buffer(-0.025, join_style="mitre"),
            base + 0.70,
            base + 0.765,
            COPING,
        )
        site.cylinder_between(
            parts,
            (x, south + 0.12, base + 0.755),
            (x, wall_north + 0.13, base + 0.755),
            0.066,
            COPING,
            sides=12,
        )
    for x in info["relief_panel_centers_east_m"]:
        relief_panel(parts, x, wall_north, base)
    for x in (west + 1.7, west + 3.0, east - 3.0, east - 1.7):
        site.flat_box(
            parts,
            x,
            wall_north + 0.005,
            0.015,
            0.013,
            base + 0.26,
            base + 0.595,
            (143, 123, 106),
        )
    plaque_east = info["plaque_center_east_m"]
    plaque = box(
        plaque_east - 0.33,
        wall_north - 0.30,
        plaque_east + 0.33,
        wall_north - 0.066,
    )
    site.solid(parts, plaque, base + 0.81, base + 0.823, (127, 106, 66))
    for line, offset, width in (
        ("ROBERT CHASE BAILEY", -0.159, 0.025),
        ("CLASS OF 1939", -0.230, 0.025),
    ):
        site.text_strokes(
            parts,
            line,
            lambda e, n: (plaque_east + e, wall_north + offset + n, base + 0.827),
            width,
            0.032,
            (214, 192, 124),
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", type=Path, required=True)
    parser.add_argument("--audit", type=Path, required=True)
    args = parser.parse_args()
    spec = site.read(site.root / "data/metadata/knight-north-plaza.json")
    _, field, graph = green.east.pinned_site(site.scene, spec)
    clip = spec["pilot_tree_clip"]
    assert clip["source_legacy_sha256"] == spec["pins"]["presentation"]
    assert clip["source_refined_sha256"] == site.pin(
        site.scene / "pilot-trees-l2/trees.glb"
    )
    library = site.read(site.scene / "knight-library-review/site.json")["building"]
    paving = paving_footprint(spec)
    obstacles = unary_union(solid_footprints(spec))
    routes = spec["routes"]
    edges, lengths = green.west.check_routes(graph, routes, paving, obstacles)
    for route in routes:
        tail = [route["end_enu_m"]] if "end_enu_m" in route else []
        line = LineString([route["anchor_enu_m"], *route["points_enu_m"], *tail])
        assert line.difference(paving.buffer(0.13)).length < 0.001, line.wkt
    for entrance, route in zip(library["entrances"], routes, strict=False):
        e, _ = entrance["position_enu_m"]
        assert abs(route["points_enu_m"][-1][0] - e) < 0.20

    ground, detail, plants, terrace, basins, stairs = [], [], [], [], [], []
    flights = spec["lower_terrace_stairs"]["flights"]
    stepped = unary_union([stair_footprint(flight) for flight in flights])
    approaches = unary_union([stair_approach(flight) for flight in flights])
    flat = paving.difference(stepped.union(approaches))
    site.drape(ground, field, flat, CONCRETE, APRON_LIFT, 0.75)
    control_joints(ground, field, flat)
    planters(ground, detail, plants, field, spec)
    seating(detail, field, spec)
    fountain(detail, field, spec)
    terrace_seating(terrace, field, spec)
    drinking_basins(basins, field, spec)
    lower_stairs(ground, stairs, field, paving, spec)
    args.stage.mkdir(parents=True, exist_ok=True)
    glb, descriptor = (args.stage / name for name in ("site.glb", "site.json"))
    faces = site.export(
        glb,
        (GROUND, ground, "landscape-surface"),
        (DETAIL, detail, "landscape-detail"),
        (PLANTING, plants, "landscape-vegetation"),
        (TERRACE, terrace, "landscape-detail"),
        (DRINKING_BASINS, basins, "landscape-detail"),
        (STAIR_DETAILS, stairs, "landscape-detail"),
        surface_layer=GROUND,
    )
    pins = spec["pins"]
    site.fairmount.write_json(
        descriptor,
        {
            "source_presentation_sha256": pins["presentation"],
            "source_base_model_sha256": pins["model"],
            "source_heightfield_sha256": pins["heightfield"],
            "source_navigation_sha256": pins["navigation"],
            "prerequisite_site_sha256": pins["sites"]["knight-library-review"],
            "url": f"{PACKAGE}/site.glb",
            "sha256": site.pin(glb),
            "ground_node": GROUND,
            "walkable_ground": {"bounds_enu_m": [spec["extent"]], "paths": routes},
            "closed_site_boxes_enu_m": [
                shape.bounds for shape in solid_footprints(spec)
            ],
            "pilot_tree_clip": clip,
            "buildings": [],
        },
        compact=True,
    )
    audit = {
        "paving_m2": round(paving.area, 2),
        "planting_beds": len(spec["planters"]),
        "seats": len(spec["seats"]),
        "terrace_seats": len(spec["terrace_seating"]["bay_edges_east_m"]) - 1,
        "terrace_seating_recess_m2": round(terrace_recess(spec).area, 3),
        "drinking_basins": len(spec["drinking_basins"]["basins"]),
        "lower_stair_risers": [flight["treads"] for flight in flights],
        "lower_stair_surface_m2": round(stepped.area, 3),
        "fountain_panels": len(spec["fountain"]["relief_panel_centers_east_m"]),
        "fountain_pool_section": spec["fountain"]["pool_section"],
        "removed_inferred_trees": clip["tree_indices"],
        "route_edges": edges,
        "route_lengths_m": lengths,
        "faces": faces,
        "asset_sha256": site.pin(glb),
        "descriptor_sha256": site.pin(descriptor),
    }
    site.fairmount.write_json(args.audit, audit)
    print(audit)


if __name__ == "__main__":
    main()
