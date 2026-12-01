# SPDX-License-Identifier: Apache-2.0
"""Register Bean East's bike shelters and the west Moss Street approaches."""

import argparse
from importlib import import_module
from pathlib import Path

import numpy as np
from shapely import segmentize
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
import trimesh

commons = import_module("build-bean-south-commons")
site, prior_stair, starlin = commons.site, commons.stair, commons.starlin
src = import_module("build-east-fifteenth-hayward")
PACKAGE = "bean-moss-walk-review"
SPEC = site.root / "data/metadata/bean-moss-walk.json"
WALK = "bean-moss-walk-paving"
JOINTS = "bean-moss-walk-joints"
TACTILE = "bean-moss-corner-tactile"
CURB = "bean-moss-corner-curb"
PLANTING = "bean-moss-planting"
SOIL = "bean-moss-planting-beds"
ROOF = "bean-moss-bike-shelter-roofs"
FRAME = "bean-moss-bike-shelter-frame"
RACKS = "bean-moss-bike-racks"
FIXTURES = "bean-moss-street-fixtures"
CONCRETE = (171, 165, 148)
METAL = (70, 73, 64)


def strip(axis, width):
    return LineString(axis).buffer(width / 2, cap_style="square", join_style="mitre")


def coverage_parts(spec):
    island = Polygon(spec["island_outline"])
    diagonal = strip(spec["diagonal_axis"], spec["diagonal_width_m"])
    ramps = [box(*spec[n]) for n in ("south_ramp_bounds", "east_ramp_bounds")]
    walks = unary_union(
        [
            Polygon(spec["street_outline"]),
            strip(spec["west_shed_walk_axis"], 2.64),
            strip(spec["pad_link_axis"], 1.83),
            strip(spec["parking_edge_axis"], 1.89),
            Polygon(spec["parking_edge_end"]),
            Polygon(spec["shed_pad_enu_m"]),
            *ramps,
        ]
    ).difference(island)
    return walks, diagonal.difference(walks), island, ramps


def route_coverage(spec):
    walks, diagonal, _, _ = coverage_parts(spec)
    return walks.union(diagonal)


def grade_profiles(field, grade_tie, spec):
    def base(e, n):
        return site.ground_height(field, e, n) + 0.085

    tie = commons.profile(grade_tie["grade_east_z_m"])

    def diagonal(e, n):
        if e <= 285.55:
            return tie(e, n)
        adjusted = tie(285.55, -232.18)
        u = min(1.0, (e - 285.55) / 4.25)
        return adjusted * (1 - u) + base(e, n) * u

    _, start, _, end = spec["south_ramp_bounds"]
    left, _, right, _ = spec["east_ramp_bounds"]

    def south(e, n):
        return site.ground_height(field, e, n) + float(
            np.interp(n, [start, end], [0.059, 0.085])
        )

    def east(e, n):
        return site.ground_height(field, e, n) + float(
            np.interp(e, [left, right], [0.085, 0.059])
        )

    return base, diagonal, south, east


def roof_sheet(parts, x0, x1, south, north, mid, eave, rise):
    vertices = [
        (x, height, -n)
        for x in (x0, x1)
        for n, height in ((south, eave), (mid, eave + rise), (north, eave))
    ]
    top = [[0, 3, 1], [1, 3, 4], [1, 4, 2], [2, 4, 5]]
    vertices += [(x, y - 0.043, z) for x, y, z in vertices]
    underside = [[6 + c, 6 + b, 6 + a] for a, b, c in top]
    rim = [0, 3, 4, 5, 2, 1, 0]
    sides = []
    for a, b in zip(rim[:-1], rim[1:], strict=True):
        sides.extend(([b, a, a + 6], [b, a + 6, b + 6]))
    mesh = trimesh.Trimesh(vertices, [*top, *underside, *sides], process=False)
    assert mesh.is_watertight and np.all(mesh.face_normals[:4, 1] > 0)
    mesh.visual.vertex_colors = (211, 210, 198, 255)
    parts.append(mesh)


def shelters(spec, height, pad):
    roof, frame, racks, obstacles = [], [], [], []
    for item in spec["shed_roofs"]:
        west, south, east, north = item["limits_enu_m"]
        assert pad.covers(box(west, south, east, north))
        center = (south + north) / 2
        eave = height((west + east) / 2, center) + item["eave_m"]
        lift = item["ridge_m"]
        roof_sheet(roof, west, east, south, north, center, eave, lift)
        for n in (south, north):
            site.cylinder_between(
                frame, (west, n, eave - 0.018), (east, n, eave - 0.018), 0.039, METAL
            )
        for x in item["support_east_m"]:
            for n in (south + item["post_inset_m"], north - item["post_inset_m"]):
                site.cylinder_between(
                    frame, (x, n, height(x, n) - 0.027), (x, n, eave), 0.039, METAL
                )
                obstacles.append(box(x - 0.045, n - 0.045, x + 0.045, n + 0.045))
            for a, b in zip(
                [(x, south, eave), (x, center, eave + lift)],
                [(x, center, eave + lift), (x, north, eave)],
                strict=True,
            ):
                site.cylinder_between(frame, a, b, 0.036, METAL)
        for x in np.linspace(west + 1.18, east - 1.18, 7):
            obstacles.append(
                src.bike_hoop(racks, height, float(x), item["rack_north_m"], METAL)
            )
    return roof, frame, racks, obstacles


def tactile_mesh(spec, ramps, heights):
    parts = []
    for (e, n, width, length), ramp, height in zip(
        spec["tactile"], ramps, heights, strict=True
    ):
        outline = box(e - width / 2, n - length / 2, e + width / 2, n + length / 2)
        assert ramp.covers(outline)
        site.landscape.top_surface(
            parts,
            outline,
            lambda x, y: height(x, y) + 0.006,
            (146, 140, 126),
            cell=0.24,
        )
        for x in np.arange(e - width / 2 + 0.06, e + width / 2 - 0.035, 0.103):
            for y in np.arange(n - length / 2 + 0.056, n + length / 2 - 0.034, 0.103):
                site.orb(
                    parts,
                    (x, y, height(x, y) + 0.009),
                    (0.025, 0.025, 0.012),
                    (173, 165, 145),
                    subdivisions=0,
                )
    return parts


def landscape(spec, coverage, field, island):
    paving, plants, rim = [], [], []
    beds = unary_union([Polygon(p) for p in spec["beds"]]).difference(
        coverage.buffer(0.06)
    )
    soil = island.union(beds)

    def dirt(e, n):
        return site.ground_height(field, e, n) + 0.054

    site.landscape.top_surface(paving, soil, dirt, (118, 106, 80), cell=0.32)
    edge = island.boundary.buffer(0.069).difference(coverage.buffer(0.027))
    site.landscape.top_surface(
        rim, edge, lambda e, n: dirt(e, n) + 0.052, (174, 168, 148), cell=0.17
    )
    for i, (e, n, rad, h) in enumerate(spec["plants"]):
        assert beds.covers(Point(e, n).buffer(rad * 0.5)), (e, n)
        z = dirt(e, n)
        for k in (-1, 0, 1):
            tint = [(98, 124, 71), (111, 135, 84), (126, 146, 87)][(i + k) % 3]
            site.orb(
                plants,
                (e + rad * 0.31 * k, n, z + h * 0.40),
                (rad * 0.58, rad * 0.54, h * 0.61),
                tint,
            )
    return paving, plants, rim, soil


def verge_hydrants(spec, beds, field):
    parts, contacts = [], []
    for fixture in spec["hydrants"]["placed"]:
        e, n = fixture["position_enu_m"]
        span = fixture["height_m"]
        base = site.ground_height(field, e, n) + 0.081
        footprint = box(e - 0.19, n - 0.19, e + 0.19, n + 0.19)
        assert beds.covers(footprint), fixture["id"]
        contacts.append(footprint)
        paint = tuple(fixture["body_srgb"])
        flange = tuple(fixture["flange_srgb"])
        for radius, lower, upper, shade in (
            (0.125, -0.065, 0.095, flange),
            (0.103, 0.073, span * 0.76, paint),
            (0.132, span * 0.65, span * 0.74, flange),
            (0.029, span * 0.91, span, paint),
        ):
            site.cylinder_between(
                parts,
                (e, n, base + lower),
                (e, n, base + upper),
                radius,
                shade,
                sides=12,
            )
        site.orb(
            parts,
            (e, n, base + span * 0.75),
            (0.101, 0.101, span * 0.203),
            paint,
            2,
        )
        for relative, radius in ((0, 0.059), (90, 0.046), (-90, 0.046)):
            angle = np.deg2rad(fixture["outlet_bearing_deg"] + relative)
            de, dn = np.sin(angle), np.cos(angle)
            height = base + span * 0.45
            start = (e + de * 0.075, n + dn * 0.075, height)
            end = (e + de * 0.174, n + dn * 0.174, height)
            site.cylinder_between(parts, start, end, radius, paint, sides=10)
    return parts, contacts


def corner_fixtures(spec, field, island):
    parts, obstacles = [], []
    for e, n in spec["lamp_enu_m"]:
        parts.extend(commons.lamp_at(e, n, site.ground_height(field, e, n) + 0.06))
        obstacles.append(box(e - 0.13, n - 0.13, e + 0.13, n + 0.13))
    e, n = spec["hydrant_enu_m"]
    hyd, pads = verge_hydrants(
        {
            "hydrants": {
                "placed": [
                    {
                        "id": "moss-corner-hydrant",
                        "position_enu_m": [e, n],
                        "height_m": 0.79,
                        "body_srgb": [185, 161, 107],
                        "flange_srgb": [143, 127, 92],
                        "outlet_bearing_deg": 172,
                    }
                ]
            }
        },
        island,
        field,
    )
    parts.extend(hyd)
    obstacles.extend(pads)
    e, n = spec["sign_enu_m"]
    z = site.ground_height(field, e, n) + 0.05
    site.cylinder_between(
        parts, (e, n, z - 0.045), (e, n, z + 2.87), 0.032, (104, 109, 101)
    )
    mid = z + 2.64
    face = trimesh.Trimesh(
        [
            (e, mid - 0.335, -n - 0.035),
            (e + 0.335, mid, -n - 0.035),
            (e, mid + 0.335, -n - 0.035),
            (e - 0.335, mid, -n - 0.035),
        ],
        [[0, 1, 2], [0, 2, 3]],
        process=False,
    )
    face.visual.vertex_colors = (206, 162, 65, 255)
    parts.append(face)
    for word, offset in (("DEAD", 0.005), ("END", -0.125)):
        site.text_strokes(
            parts,
            word,
            lambda u, v: (e + u, n - 0.041, mid + offset + v),
            0.046,
            0.080,
            (56, 53, 41),
        )
    obstacles.append(box(e - 0.038, n - 0.038, e + 0.038, n + 0.038))
    for e, n in spec["bollards_enu_m"]:
        z = site.ground_height(field, e, n) + 0.05
        site.cylinder_between(
            parts, (e, n, z - 0.04), (e, n, z + 0.82), 0.072, (187, 162, 92)
        )
        obstacles.append(box(e - 0.074, n - 0.074, e + 0.074, n + 0.074))
    return parts, obstacles


def paths(spec, paving, all_obstacles, existing):
    tie_list = [
        ("street_axis", False),
        ("diagonal_axis", True),
        ("west_shed_walk_axis", False),
        ("pad_link_axis", False),
        ("parking_edge_axis", True),
        ("south_ramp_axis", False),
    ]
    walks = [(spec[k], end) for k, end in tie_list] + [
        (s["access_axis"], False) for s in spec["shed_roofs"]
    ]
    taken = {tuple(p) for p in existing}
    output = []
    for axis, linked in walks:
        assert tuple(axis[0]) in taken and (not linked or tuple(axis[-1]) in taken), (
            axis
        )
        line = LineString(axis)
        assert line.buffer(0.405, cap_style="flat").difference(paving).area < 1e-7, (
            axis[0],
            axis[-1],
        )
        assert min(line.distance(shape) for shape in all_obstacles) > 0.465, (
            axis[0],
            axis[-1],
        )
        samples = [list(p) for p in segmentize(line, 3.45).coords]
        row = dict(
            anchor_enu_m=samples[0],
            points_enu_m=samples[1:-1] if linked else samples[1:],
        )
        if linked:
            row["end_enu_m"] = samples[-1]
        output.append(row)
        taken.update(map(tuple, samples))
    return output


def build(stage, report, commons_descriptor=None):
    spec = site.read(SPEC)
    scene = site.scene
    presentation = site.read(scene / "presentation.json")
    manifest = site.read(scene / "manifest.json")
    field_path = scene / manifest["heightfield_url"]
    dependencies = {
        "commons": commons_descriptor or scene / commons.PACKAGE / "site.json",
        "stair": scene / prior_stair.PACKAGE / "site.json",
        "starlin": scene / starlin.PACKAGE / "site.json",
        "residence": scene / "bean-unthank-review/site.json",
        "navigation": scene / "navigation.json",
        "heightfield": field_path,
    }
    assert spec["pins"] == {k: site.pin(p) for k, p in dependencies.items()}
    prior = site.read(commons.SPEC)
    old = commons.route_coverage(prior).union(
        starlin.north_sidewalk(site.read(starlin.SPEC))
    )
    field = site.read(field_path)
    from_site = site.read(dependencies["residence"])
    (bean,) = [b for b in from_site["buildings"] if b["campus_id"] == "068"]
    walks, diagonal, island, ramps = coverage_parts(spec)
    geometry = walks.union(diagonal)
    assert Polygon(bean["footprint_enu_m"]).distance(geometry) > 0.20
    raw, join, south, east = grade_profiles(field, prior["east_walk_grade_tie"], spec)
    paving, joints = [], []
    main = walks.difference(unary_union(ramps)).difference(old)
    for shape, height in [
        (main, raw),
        (diagonal.difference(old), join),
        *[
            (r.difference(island).difference(old), h)
            for r, h in zip(ramps, (south, east), strict=True)
        ],
    ]:
        site.landscape.top_surface(paving, shape, height, CONCRETE, cell=0.42)
    sidewalk = Polygon(spec["street_outline"]).intersection(main)
    for at in np.arange(284.5, 337.2, 2.12):
        line = box(at - 0.010, -239, at + 0.010, -232.9).intersection(sidewalk)
        if not line.is_empty:
            site.landscape.top_surface(
                joints, line, lambda e, n: raw(e, n) + 0.003, (156, 151, 137), cell=0.42
            )
    tactile = tactile_mesh(spec, ramps, (south, east))
    roof, frame, racks, shed_boxes = shelters(
        spec, raw, Polygon(spec["shed_pad_enu_m"])
    )
    beds, shrubs, rim, soil = landscape(spec, geometry, field, island)
    fixtures, others = corner_fixtures(spec, field, island)
    obstacles = shed_boxes + others
    earlier = site.read(dependencies["commons"])["walkable_ground"]["paths"]
    coords = [v for row in earlier for v in row["points_enu_m"]]
    branches = paths(spec, geometry.union(old), obstacles, coords)
    stage.mkdir(parents=True, exist_ok=True)
    glb, desc = stage / "site.glb", stage / "site.json"
    faces = site.export(
        glb,
        (WALK, paving, "landscape-surface"),
        (JOINTS, joints, "landscape-surface"),
        (TACTILE, tactile, "landscape-surface"),
        (CURB, rim, "landscape-surface"),
        (SOIL, beds, "landscape-surface"),
        (PLANTING, shrubs, "landscape-vegetation"),
        (ROOF, roof, "landscape-detail"),
        (FRAME, frame, "landscape-detail"),
        (RACKS, racks, "landscape-detail"),
        (FIXTURES, fixtures, "landscape-detail"),
        surface_layer=WALK,
    )
    site.fairmount.write_json(
        desc,
        dict(
            source_presentation_sha256=presentation["asset_sha256"],
            source_base_model_sha256=manifest["model"]["sha256"],
            source_heightfield_sha256=spec["pins"]["heightfield"],
            source_navigation_sha256=spec["pins"]["navigation"],
            prerequisite_site_sha256=spec["pins"]["commons"],
            url=f"{PACKAGE}/site.glb",
            sha256=site.pin(glb),
            ground_node=WALK,
            buildings=[],
            closed_site_boxes_enu_m=[list(b.bounds) for b in obstacles],
            walkable_ground=dict(bounds_enu_m=[list(geometry.bounds)], paths=branches),
        ),
        compact=True,
    )
    summary = dict(
        walk_m2=round(geometry.difference(old).area, 3),
        planting_m2=round(soil.area, 3),
        north_sidewalk_m=round(LineString(spec["street_axis"]).length, 3),
        west_moss_m=round(LineString(spec["parking_edge_axis"]).length, 3),
        route_edges=sum(
            len(r["points_enu_m"]) + int("end_enu_m" in r) for r in branches
        ),
        tactile_pads=len(spec["tactile"]),
        shelters=len(spec["shed_roofs"]),
        rack_hoops=14,
        collision_boxes=len(obstacles),
        faces=faces,
        asset_sha256=site.pin(glb),
        descriptor_sha256=site.pin(desc),
    )
    site.fairmount.write_json(report, summary)
    print(summary)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", required=True, type=Path)
    parser.add_argument("--audit", required=True, type=Path)
    parser.add_argument("--commons-stage", type=Path)
    args = parser.parse_args()
    build(args.stage, args.audit, args.commons_stage)
