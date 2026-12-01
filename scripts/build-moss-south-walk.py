# SPDX-License-Identifier: Apache-2.0
"""Rebuild the existing Moss Street frontage between East 15th and the campus cross-path."""

import argparse
from importlib import import_module
from pathlib import Path

import numpy as np
from shapely import segmentize, set_precision
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

junction = import_module("build-moss-fifteenth-junction")
site = junction.site
PACKAGE = "moss-south-walk-review"
SPEC = site.root / "data/metadata/moss-south-walk.json"
PAVING = "moss-south-paving"
PAINT = "moss-south-parking-markings"
HUMPS = "moss-south-hump-markings"
JOINTS = "moss-south-joints"
CURBS = "moss-south-curbs"
SOIL = "moss-south-planting-beds"
VEGETATION = "moss-south-planting"
FURNISHINGS = "moss-south-street-furniture"
ROAD_LIFT = 0.067
WALK_LIFT = 0.085
ASPHALT = (99, 101, 98)
CONCRETE = (164, 160, 147)
WALK = (171, 165, 148)
PARKING = (159, 155, 141)
WHITE = (209, 205, 187)
AMBER = (193, 161, 91)


def footprints(spec):
    prior, walks, road, concrete, ramps = junction.footprints(site.read(junction.SPEC))
    prior = unary_union([prior, walks, road, concrete, *ramps])
    asphalt = Polygon(spec["carriageway"]).difference(prior)
    islands = [Polygon(row["outline"]) for row in spec["beds"]]
    soil = unary_union(islands).difference(asphalt).difference(prior)
    walks = unary_union(
        [junction.moss.strip(row["points"], row["width"]) for row in spec["walks"]]
    ).difference(prior.union(asphalt).union(soil))
    concrete = unary_union(
        [Polygon(row["outline"]) for row in spec["driveways"]]
    ).difference(prior.union(asphalt).union(soil).union(walks))
    parking = unary_union([box(*row["bounds"]) for row in spec["parking"]])
    parking = parking.difference(
        prior.union(asphalt).union(soil).union(walks).union(concrete)
    )
    return prior, asphalt, walks, concrete, parking, soil


def route_coverage(spec):
    _, road, walks, concrete, _, _ = footprints(spec)
    north_south = [
        junction.moss.strip(row["points"], row["width"]) for row in spec["walks"]
    ]
    pedestrian_envelope = unary_union(north_south)
    return walks.union(road.union(concrete).intersection(pedestrian_envelope))


def road_grade(field, spec):
    def height(e, n):
        curb_lift = ROAD_LIFT
        rise = 0.0
        for hump in spec["hump_corridors"]:
            south, north = hump["crest"]
            profile = np.clip(min(n - south + 0.64, north + 0.64 - n) / 0.64, 0.0, 1.0)
            if "sidewalk_tie" in hump:
                west, east = hump["sidewalk_tie"]
                curb = np.clip((north + 0.82 - n) / 0.62, 0.0, 1.0)
                curb_lift = ROAD_LIFT + (WALK_LIFT - ROAD_LIFT) * curb
                lateral = np.clip(min(e - west, east - e) / 1.40, 0.0, 1.0)
                rise += profile * lateral * (ROAD_LIFT + 0.054 - curb_lift)
            else:
                rise += 0.054 * profile
        return site.ground_height(field, e, n) + curb_lift + rise

    return height


def road_paint(spec, road, height):
    parts = []
    for e, n, direction in spec["chevrons"]:
        arm = LineString(
            [(e - 0.79, n - 0.52 * direction), (e, n), (e + 0.79, n - 0.52 * direction)]
        )
        shape = arm.buffer(0.098, cap_style="flat", join_style="mitre")
        assert road.covers(shape), (e, n)
        site.landscape.top_surface(
            parts, shape, lambda e, n: height(e, n) + 0.009, WHITE, cell=0.28
        )
    return parts


def hatches(bounds):
    w, s, e, n = bounds
    zone = box(*bounds)
    lines = [
        LineString([(x, s), (x + 1.22, n)]).buffer(0.044, cap_style="flat")
        for x in np.arange(w - 0.57, e, 0.57)
    ]
    return zone.boundary.buffer(0.036).union(unary_union(lines).intersection(zone))


def accessible_symbol(e, n):
    wheel = Point(e - 0.145, n - 0.085)
    ring = wheel.buffer(0.237, quad_segs=10).difference(
        wheel.buffer(0.188, quad_segs=10)
    )
    ring = ring.difference(box(e - 0.12, n - 0.015, e + 0.14, n + 0.25))
    body = LineString(
        [
            (e - 0.075, n + 0.14),
            (e - 0.035, n - 0.009),
            (e + 0.14, n - 0.018),
            (e + 0.27, n - 0.23),
            (e + 0.36, n - 0.18),
        ]
    ).buffer(0.034, cap_style="round")
    return ring.union(body).union(Point(e - 0.096, n + 0.22).buffer(0.059, quad_segs=7))


def parking_paint(spec, field, surface):
    parts = []
    lines, blue, icons = [], [], []
    route_lift = ROAD_LIFT + 0.011
    for row in spec["parking"]:
        w, _, e, _ = row["bounds"]
        lines.extend(
            box(w + 0.08, at - 0.040, e - 0.08, at + 0.040) for at in row["lines"]
        )
        for south, north, kind in row["hashes"]:
            hatch = hatches([w + 0.13, south, e - 0.10, north]).intersection(surface)
            color = WHITE if kind == "white" else AMBER
            site.drape(parts, field, hatch, color, route_lift, 0.33)
        for e, n in row["access"]:
            pad = box(e - 0.45, n - 0.44, e + 0.45, n + 0.44)
            assert surface.covers(pad), (e, n)
            blue.append(pad)
            icons.append(accessible_symbol(e, n))
    site.drape(
        parts, field, unary_union(lines).intersection(surface), WHITE, route_lift, 0.40
    )
    site.drape(parts, field, unary_union(blue), (105, 134, 158), route_lift, 0.27)
    site.drape(parts, field, unary_union(icons), WHITE, route_lift + 0.004, 0.21)
    loading = hatches(spec["southern_apron_hatch"]).intersection(surface)
    site.drape(parts, field, loading, AMBER, route_lift, 0.33)
    return parts


def vegetation(spec, field, bed, paving):
    curbs, soil, plants, obstacles = [], [], [], []
    mulches = [(124, 115, 83), (109, 117, 81), (113, 108, 76)]
    foliage = [(92, 115, 63), (110, 132, 75), (127, 140, 83)]
    for i, row in enumerate(spec["beds"]):
        piece = Polygon(row["outline"]).intersection(bed)
        trim = (
            piece.boundary.intersection(paving.buffer(0.20))
            .buffer(0.114)
            .intersection(piece)
        )
        site.drape(soil, field, piece.difference(trim), mulches[i % 3], 0.076, 0.51)
        for ring in site.landscape.geometry.sections(set_precision(trim, 0.001)):
            if ring.area < 0.003:
                continue
            mesh = site.landscape.cap(ring, 0.041, 0.155, (153, 147, 132))
            mesh.vertices[:, 1] += [
                site.ground_height(field, east, -south)
                for east, _, south in mesh.vertices
            ]
            curbs.append(mesh)
        if "groundcover" in row:
            for e, n, scale in row["groundcover"]:
                assert piece.covers(Point(e, n).buffer(scale * 0.6)), (e, n)
                z = site.ground_height(field, e, n) + 0.087
                for j, offset in enumerate((-0.38, 0, 0.37)):
                    site.orb(
                        plants,
                        (
                            e + offset * scale,
                            n + (j % 2) * 0.17 * scale,
                            z + 0.19 * scale,
                        ),
                        (0.46 * scale, 0.38 * scale, 0.31 * scale),
                        foliage[(i + j) % 3],
                    )
            continue
        e, n, height, radius = row["tree"]
        assert piece.covers(Point(e, n)), row
        z = site.ground_height(field, e, n) + 0.080
        trunk = 0.072 + height * 0.013
        site.cylinder_between(
            plants,
            (e, n, z),
            (e + 0.03, n - 0.05, z + height * 0.76),
            trunk,
            (104, 91, 71),
        )
        obstacles.append(box(e - trunk, n - trunk, e + trunk, n + trunk))
        for j, (u, v) in enumerate(
            ((0.61, 0.04), (-0.53, 0.29), (0.0, -0.53), (0.02, 0.05))
        ):
            target = (e + u * radius, n + v * radius, z + height * (0.68 + 0.065 * j))
            site.cylinder_between(
                plants,
                (e, n, z + height * 0.43),
                target,
                trunk * 0.42,
                (106, 92, 67),
                sides=7,
            )
            site.orb(
                plants,
                target,
                (radius * 0.62, radius * 0.62, height * 0.245),
                foliage[(i + j) % 3],
            )
        for j, offset in enumerate((-0.67, 0.57, 1.12)):
            twig = Point(e + offset, n + 0.45 * (j % 2))
            if piece.covers(twig.buffer(0.37)):
                site.orb(
                    plants,
                    (twig.x, twig.y, z + 0.18),
                    (0.36, 0.32, 0.27),
                    foliage[(i + j + 1) % 3],
                )
    return curbs, soil, plants, obstacles


def furniture(spec, field):
    parts, obstacles = [], []
    for e, n in spec["lamps"]:
        parts.extend(
            junction.moss.commons.lamp_at(e, n, site.ground_height(field, e, n) + 0.07)
        )
        obstacles.append(box(e - 0.129, n - 0.129, e + 0.129, n + 0.129))
    for i, (e, n) in enumerate(spec["signs"]):
        z = site.ground_height(field, e, n)
        site.cylinder_between(parts, (e, n, z), (e, n, z + 2.26), 0.039, (105, 111, 99))
        sign = box(e - 0.225, n - 0.061, e + 0.225, n - 0.010)
        tint = (43, 63, 51) if i == 0 else (161, 147, 89)
        site.solid(parts, sign, z + 1.66, z + 2.23, tint)
        if i == 0:
            site.text_strokes(
                parts,
                "PERMIT",
                lambda u, v: (e + u, n - 0.065, z + 2.026 + v),
                0.036,
                0.052,
                (220, 216, 195),
            )
        obstacles.append(box(e - 0.05, n - 0.05, e + 0.05, n + 0.05))
    return parts, obstacles


def walk_paths(spec, paving, obstacles, graph, predecessor):
    west, east, cross = [row["points"] for row in spec["walks"]]
    c = [
        (west, False),
        (east, False),
        (cross[:2], True),
        (cross[2:], True),
    ]
    taken = {tuple(node) for node in graph["nodes_enu_m"]}
    taken.update(tuple(node) for q in predecessor for node in q["points_enu_m"])
    result = []
    for points, link in c:
        line = LineString(points)
        assert tuple(points[0]) in taken and (not link or tuple(points[-1]) in taken), (
            points
        )
        assert line.buffer(0.405, cap_style="flat").difference(paving).area < 1e-7, (
            points
        )
        assert min(line.distance(shape) for shape in obstacles) > 0.465, points
        sampled = [list(q) for q in segmentize(line, 3.45).coords]
        row = dict(
            anchor_enu_m=sampled[0], points_enu_m=sampled[1:-1] if link else sampled[1:]
        )
        if link:
            row["end_enu_m"] = sampled[-1]
        result.append(row)
        taken.update(map(tuple, sampled))
    return result


def build(stage, audit):
    spec = site.read(SPEC)
    config = site.read(site.scene / "presentation.json")
    manifest = site.read(site.scene / "manifest.json")
    files = {
        key: site.scene / f"{key}-review/site.json"
        for key in spec["pins"]
        if key not in ("heightfield", "navigation")
    }
    files.update(
        heightfield=site.scene / manifest["heightfield_url"],
        navigation=site.scene / "navigation.json",
    )
    assert spec["pins"] == {key: site.pin(f) for key, f in files.items()}
    field = site.read(files["heightfield"])
    graph = site.read(files["navigation"])
    prior, road, walks, drives, parking, bed = footprints(spec)
    assert all(shape.is_valid for shape in (road, walks, drives, parking, bed))
    full = unary_union([prior, road, walks, drives, parking])
    hall = site.read(files["global-scholars"])["buildings"][0]
    assert full.difference(prior).distance(Polygon(hall["footprint_enu_m"])) > 0.16
    paving = []
    road_height = road_grade(field, spec)
    site.landscape.top_surface(paving, road, road_height, ASPHALT, cell=0.54)
    for shape, color, lift in (
        (walks, WALK, WALK_LIFT),
        (drives, CONCRETE, ROAD_LIFT),
        (parking, PARKING, ROAD_LIFT),
    ):
        site.drape(paving, field, shape, color, lift, 0.51)
    inherited = site.read(files["moss-fifteenth-junction"])["walkable_ground"]["paths"]
    joints = junction.sidewalk_joints(
        dict(
            sidewalks=[dict(axis=p["points"], width=p["width"]) for p in spec["walks"]]
        ),
        field,
        walks,
        road,
    )
    markings = parking_paint(spec, field, parking.union(drives))
    hump_markers = road_paint(spec, road, road_height)
    curbs, soil, trees, obstacles = vegetation(spec, field, bed, full)
    fixtures, posts = furniture(spec, field)
    obstacles.extend(posts)
    branches = walk_paths(spec, full, obstacles, graph, inherited)
    stage.mkdir(exist_ok=True, parents=True)
    glb, desc = stage / "site.glb", stage / "site.json"
    west, south, east, north = full.difference(prior).bounds
    midpoint = (south + north) / 2
    bounds = [[west, south, east, midpoint], [west, midpoint, east, north]]
    meshes = site.export(
        glb,
        (PAVING, paving, "landscape-surface"),
        (PAINT, markings, "landscape-surface"),
        (HUMPS, hump_markers, "landscape-surface"),
        (JOINTS, joints, "landscape-surface"),
        (CURBS, curbs, "landscape-surface"),
        (SOIL, soil, "landscape-surface"),
        (VEGETATION, trees, "landscape-vegetation"),
        (FURNISHINGS, fixtures, "landscape-detail"),
        surface_layer=PAVING,
    )
    site.fairmount.write_json(
        desc,
        dict(
            source_presentation_sha256=config["asset_sha256"],
            source_base_model_sha256=manifest["model"]["sha256"],
            source_heightfield_sha256=spec["pins"]["heightfield"],
            source_navigation_sha256=spec["pins"]["navigation"],
            prerequisite_site_sha256=spec["pins"]["moss-fifteenth-junction"],
            url=f"{PACKAGE}/site.glb",
            sha256=site.pin(glb),
            ground_node=PAVING,
            buildings=[],
            closed_site_boxes_enu_m=[list(piece.bounds) for piece in obstacles],
            walkable_ground=dict(bounds_enu_m=bounds, paths=branches),
        ),
        compact=True,
    )
    receipt = dict(
        asphalt_m2=round(road.area, 3),
        walk_m2=round(walks.area, 3),
        aprons_m2=round(drives.area, 3),
        parking_m2=round(parking.area, 3),
        planted_m2=round(bed.area, 3),
        tree_groups=len(spec["beds"]),
        striping_rows=sum(len(p["lines"]) for p in spec["parking"]),
        accessibility_markings=sum(len(p["access"]) for p in spec["parking"]),
        speed_humps=len(spec["hump_corridors"]),
        chevrons=len(spec["chevrons"]),
        route_edges=sum(
            len(row["points_enu_m"]) + ("end_enu_m" in row) for row in branches
        ),
        walkway_lengths_m={
            row["id"]: round(LineString(row["points"]).length, 3)
            for row in spec["walks"]
        },
        collision_boxes=len(obstacles),
        mesh_faces=meshes,
        asset_sha256=site.pin(glb),
        descriptor_sha256=site.pin(desc),
    )
    site.fairmount.write_json(audit, receipt)
    print(receipt)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", required=True, type=Path)
    parser.add_argument("--audit", required=True, type=Path)
    args = parser.parse_args()
    build(args.stage, args.audit)
