# SPDX-License-Identifier: Apache-2.0
"""Build Science Walk between the Mays forecourt and Agate Green."""

import argparse
from importlib import import_module
from pathlib import Path

import numpy as np
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

sundial = import_module("build-science-green-sundial")
wayfinding = import_module("build-northeast-campus-wayfinding")
hedco = import_module("build-hedco-courtyard-landscape")
site = sundial.site
PACKAGE = "science-walk-agate-review"
GROUND = "science-walk-agate-paving"
METADATA = site.root / "data/metadata/science-walk-agate.json"
LIFT = 0.102


def layout(spec):
    polygon = Polygon(spec["pavement_enu_m"])
    assert polygon.is_valid
    obstacles = sundial.host_obstacles(box(*polygon.buffer(5).bounds))
    walk = polygon.difference(obstacles.buffer(0.035))
    return walk, obstacles


def route_coverage(spec):
    return layout(spec)[0].union(north_footprint(spec["north_fork"]))


def north_footprint(row):
    shape = Polygon(row["pavement_enu_m"])
    assert shape.is_valid
    obstacles = sundial.host_obstacles(box(*shape.buffer(2).bounds))
    return shape.difference(obstacles.buffer(0.035))


def route_line(path):
    return LineString([path["anchor_enu_m"], *path["points_enu_m"], path["end_enu_m"]])


def adjacent_surfaces(spec, metadata):
    descriptors = {}
    for package, expected in spec["pins"].items():
        path = site.scene / package / "site.json"
        assert site.pin(path) == expected, package
        descriptor = site.read(path)
        assert site.pin(site.scene / descriptor["url"]) == descriptor["sha256"]
        descriptors[package] = descriptor
    west, east = descriptors[sundial.PACKAGE], descriptors[wayfinding.PACKAGE]
    assert (
        west["walkable_ground"]["paths"][1]["points_enu_m"][-1]
        == spec["walk"]["anchor_enu_m"]
    )
    assert (
        east["walkable_ground"]["paths"][1]["points_enu_m"][-1]
        == spec["walk"]["end_enu_m"]
    )
    assert (
        east["walkable_ground"]["paths"][0]["points_enu_m"][-1]
        == spec["north_fork"]["walk"]["end_enu_m"]
    )
    western_spec = site.read(metadata / "science-green-sundial.json")
    old_west = sundial.east_forecourt_layout(
        western_spec["science_walk_east_forecourt"]
    )[0]
    eastern_spec = site.read(metadata / "northeast-campus-wayfinding.json")
    manifest, field, _ = sundial.east.pinned_site(site.scene, eastern_spec)
    old_east = wayfinding.footprints(
        eastern_spec, wayfinding.wayfinding_blockers(site.scene, eastern_spec, manifest)
    )[0]
    return west, field, old_west, old_east


def plant_beds(spec, field, obstacles, pavement):
    meshes, boxes, area = [], [], 0.0
    for row in spec["planting_beds"]:
        bed = Polygon(row["outline_enu_m"]).difference(obstacles.union(pavement))
        assert bed.is_valid
        area += bed.area
        site.drape(meshes, field, bed, (116, 103, 76), 0.063, 0.67)
        shrubs = row.get("shrubs_enu_m", [])
        if axis := row.get("hedge_axis_enu_m"):
            line = LineString(axis)
            shrubs = [
                (*line.interpolate(d).coords[0], 0.49 + 0.02 * (i % 4))
                for i, d in enumerate(np.linspace(0, line.length, 29))
            ]
        for i, (e, n, radius) in enumerate(shrubs):
            crown = Point(e, n).buffer(radius)
            assert bed.covers(crown), (e, n)
            hedco.planted_crown(
                meshes, field, e, n, radius, 0.59 + 0.07 * (i % 4), i, base=0.065
            )
            boxes.append(
                box(
                    e - radius * 0.7,
                    n - radius * 0.7,
                    e + radius * 0.7,
                    n + radius * 0.7,
                )
            )
    return meshes, boxes, area


def pave_north_fork(row, field, south, east, paved, joints):
    north = north_footprint(row)
    route = route_line(row["walk"])
    adjoining = south.union(east)
    assert north.union(adjoining).covers(route.buffer(0.62))
    slab = north.difference(adjoining.buffer(-0.12))
    assert slab.intersection(south).area > 0.1 and slab.intersection(east).area > 0.1

    def grade(e, n):
        east_blend = min(1, max(0, (e - 20.0) / 4.0))
        return site.ground_height(field, e, n) + 0.097 + 0.022 * east_blend

    site.landscape.top_surface(paved, slab, grade, (172, 166, 152), cell=0.63)
    seams = []
    for d in np.arange(2.0, route.length, 2.45):
        point = np.asarray(route.interpolate(d).coords[0])
        tangent = np.asarray(route.interpolate(d + 0.12).coords[0]) - np.asarray(
            route.interpolate(d - 0.12).coords[0]
        )
        offset = np.array([-tangent[1], tangent[0]]) / np.linalg.norm(tangent) * 3.2
        seams.append(LineString([point - offset, point + offset]))
    grooves = (
        unary_union(seams)
        .buffer(0.008)
        .intersection(slab.difference(adjoining).buffer(-0.035))
    )
    site.landscape.top_surface(
        joints, grooves, lambda e, n: grade(e, n) + 0.003, (153, 147, 134), cell=0.45
    )
    return north, route


def build(spec, stage, audit):
    west, field, old_west, old_east = adjacent_surfaces(spec, METADATA.parent)
    pavement, obstacles = layout(spec)
    path = spec["walk"]
    route = route_line(path)
    old = old_west.union(old_east)
    assert pavement.union(old).covers(route.buffer(0.62))
    # Keep a narrow overlap at both ends, below the existing finished surfaces.
    slab = pavement.difference(old.buffer(-0.12))
    assert slab.is_valid and slab.intersection(old_west).area > 0.1
    assert slab.intersection(old_east).area > 0.1
    paved, joints = [], []

    def finished_grade(e, n):
        east_blend = min(1, max(0, (e - 24.0) / 3.0))
        return site.ground_height(field, e, n) + LIFT + 0.017 * east_blend

    site.landscape.top_surface(paved, slab, finished_grade, (171, 164, 151), cell=0.63)
    min_e, min_n, max_e, max_n = slab.bounds
    lines = [
        LineString([(e, min_n), (e, max_n)]) for e in np.arange(-26.1, max_e, 2.03)
    ]
    # Match the lengthwise saw cut visible on the straighter part of the walk.
    lines.append(LineString([(min_e, 75.18), (26.3, 76.02)]))
    grooves = (
        unary_union(lines)
        .buffer(0.008)
        .intersection(slab.difference(old).buffer(-0.035))
    )
    site.landscape.top_surface(
        joints,
        grooves,
        lambda e, n: finished_grade(e, n) + 0.003,
        (153, 146, 134),
        cell=0.45,
    )
    planting, boxes, bed_area = plant_beds(spec, field, obstacles, pavement.union(old))
    clearance = route.distance(unary_union([obstacles, *boxes]))
    assert clearance >= 1.2
    branch = spec["north_fork"]
    assert branch["walk"]["anchor_enu_m"] in path["points_enu_m"]
    north, north_route = pave_north_fork(branch, field, slab, old_east, paved, joints)
    branch_clearance = north_route.distance(unary_union(boxes))
    assert branch_clearance >= 1.1
    assert all(north.intersection(shape).area < 0.004 for shape in boxes)

    stage.mkdir(parents=True, exist_ok=True)
    glb, descriptor = stage / "site.glb", stage / "site.json"
    faces = site.export(
        glb,
        (GROUND, paved, "landscape-surface"),
        ("science-walk-agate-joints", joints, "landscape-surface"),
        ("science-walk-agate-planting", planting, "landscape-vegetation"),
        surface_layer=GROUND,
    )
    base_keys = (
        "source_presentation_sha256",
        "source_base_model_sha256",
        "source_heightfield_sha256",
        "source_navigation_sha256",
    )
    site.fairmount.write_json(
        descriptor,
        {
            **{key: west[key] for key in base_keys},
            "prerequisite_site_sha256": spec["pins"][sundial.PACKAGE],
            "ground_node": GROUND,
            "url": f"{PACKAGE}/site.glb",
            "sha256": site.pin(glb),
            "buildings": [],
            "walkable_ground": {
                "bounds_enu_m": [pavement.bounds, north.bounds],
                "paths": [path, branch["walk"]],
            },
            "closed_site_boxes_enu_m": [shape.bounds for shape in boxes],
        },
        compact=True,
    )
    report = dict(
        registered_walk_m=round(route.length, 3),
        walk_edges=len(route.coords) - 1,
        new_paving_m2=round(pavement.difference(old).area, 3),
        planting_beds_m2=round(bed_area, 3),
        modeled_shrubs=len(boxes),
        clearance_to_modeled_obstacles_m=round(clearance, 3),
        north_fork_walk_m=round(north_route.length, 3),
        north_fork_edges=len(north_route.coords) - 1,
        north_fork_paving_m2=round(north.difference(old.union(pavement)).area, 3),
        north_fork_shrub_clearance_m=round(branch_clearance, 3),
        faces=faces,
        asset_sha256=site.pin(glb),
        descriptor_sha256=site.pin(descriptor),
    )
    site.fairmount.write_json(audit, report)
    print(report)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", type=Path, required=True)
    parser.add_argument("--audit", type=Path, required=True)
    args = parser.parse_args()
    build(site.read(METADATA), args.stage, args.audit)


if __name__ == "__main__":
    main()
