# SPDX-License-Identifier: Apache-2.0
"""Register the pedestrian link from Lot 20 to Dorris Avenue."""

import argparse
from functools import cache
from importlib import import_module
from pathlib import Path

from shapely import segmentize
from shapely.affinity import translate
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import nearest_points, unary_union

drive = import_module("build-frohnmayer-east-drive")
survey = import_module("build-memorial-quad-plaques")
site, cemetery = drive.site, drive.east18.cemetery
PACKAGE = "pioneer-cemetery-west-entry-review"
ASPHALT = "pioneer-west-entry-asphalt"
GRAVEL = "pioneer-west-entry-gravel"
WALK = "pioneer-west-entry-walk"


def predecessor(spec, package):
    path = site.scene / package / "site.json"
    assert site.pin(path) == spec["source_pins"]["descriptors"][package]
    desc = site.read(path)
    assert site.pin(site.scene / desc["url"]) == desc["sha256"]
    return desc


def local_triangles(asset, node, area):
    triangles = survey.support_triangles(asset, node)
    plan = triangles[:, :, [0, 2]] * [1, -1]
    w, s, e, n = area
    return triangles[
        (plan[:, :, 0].max(1) >= w)
        & (plan[:, :, 0].min(1) <= e)
        & (plan[:, :, 1].max(1) >= s)
        & (plan[:, :, 1].min(1) <= n)
    ]


def layout(spec):
    points = spec["centerline_enu_m"]
    split = spec["surface_break_index"]
    tail, neck = LineString(points[: split + 1]), LineString(points[split:])
    asphalt = tail.buffer(spec["asphalt_width_m"] / 2, quad_segs=6)
    gravel = neck.buffer(spec["gravel_width_m"] / 2, quad_segs=6)
    return LineString(points), asphalt, gravel.difference(asphalt)


def route_coverage(spec):
    _, asphalt, gravel = layout(spec)
    return asphalt.union(gravel)


def seam(descriptor, node, expected, bounds):
    triangles = local_triangles(descriptor["url"], node, bounds)
    plans = triangles[:, :, [0, 2]] * [1, -1]
    registered = unary_union(
        [p for points in plans if (p := Polygon(points)).area > 1e-8]
    )
    return expected.intersection(registered), triangles


def build(spec, metadata, stage, audit):
    driveway = predecessor(spec, drive.PACKAGE)
    burial_ground = predecessor(spec, cemetery.PACKAGE)
    trees = predecessor(spec, "pioneer-cemetery-west-trees-review")
    road_spec = site.read(metadata / "frohnmayer-east-drive.json")
    manifest, _, _ = drive.green.east.pinned_site(site.scene, road_spec)
    road, *_, lot = drive.footprints(road_spec, manifest, metadata)
    cemetery_spec = site.read(metadata / "pioneer-cemetery-landscape-review.json")
    cemetery_roads, _ = cemetery.named_path_footprints(cemetery_spec)
    path, asphalt, gravel = layout(spec)
    bounds = path.buffer(12).bounds
    clip = box(*bounds)
    seams = (
        seam(driveway, drive.DRIVE, road.union(lot).intersection(clip), bounds),
        seam(burial_ground, cemetery.GROUND, cemetery_roads.intersection(clip), bounds),
    )
    existing = unary_union([plan for plan, _ in seams])
    paved = asphalt.union(gravel)
    assert all(plan.intersection(paved).area > 1.0 for plan, _ in seams)
    assert all(
        paved.union(existing).covers(translate(path, de, dn))
        for de, dn in ((0.50, 0), (-0.50, 0), (0, 0.50), (0, -0.50))
    )
    trunks = unary_union([box(*row) for row in trees["closed_site_boxes_enu_m"]])
    clearance = path.distance(trunks)
    assert clearance > 0.68 and paved.intersection(trunks).area < 1e-5, clearance
    for position, desc in (
        (path.coords[0], driveway),
        (path.coords[-1], burial_ground),
    ):
        assert list(position) in [
            point
            for row in desc["walkable_ground"]["paths"]
            for point in [
                row["anchor_enu_m"],
                *row["points_enu_m"],
                row.get("end_enu_m"),
            ]
        ]

    foundation = "landcover-l2/ground.glb"
    assert site.pin(site.scene / foundation) == spec["source_pins"]["foundation"]
    terrain = local_triangles(foundation, "Eugene terrain and land cover L2", bounds)

    @cache
    def terrain_height(e, n):
        return survey.surface_height(terrain, e, n)

    @cache
    def grade(e, n):
        natural = terrain_height(e, n) + 0.108
        point = Point(e, n)
        for paving, triangles in seams:
            distance = paving.distance(point)
            if distance >= 3.0:
                continue
            near = nearest_points(point, paving)[1]
            matched = survey.surface_height(triangles, near.x, near.y)
            adjustment = matched - terrain_height(near.x, near.y) - 0.108
            return natural + adjustment * (1 - distance / 3.0)
        return natural

    covered = existing.buffer(-0.024)
    end_e, end_n = path.coords[-1]
    # Reuse the older tread under both seams and taper the new standing height
    # onto the cemetery's original terrain-based support.
    apron = seams[1][0].intersection(
        box(end_e - 4.7, end_n - 3.75, end_e + 4.5, end_n + 3.75)
    )
    walking = paved.union(apron)

    def walking_grade(e, n):
        blend = min(1.0, max(0.0, (e - end_e + 1.15) / 5.35))
        return grade(e, n) * (1 - blend) + (terrain_height(e, n) - 0.018) * blend

    asphalt = asphalt.difference(covered)
    gravel = gravel.difference(covered)
    road_mesh, gravel_mesh, walk_mesh = [], [], []
    site.landscape.top_surface(
        road_mesh, asphalt, grade, drive.green.ASPHALT, cell=0.53
    )
    site.landscape.top_surface(gravel_mesh, gravel, grade, (149, 142, 117), cell=0.53)
    site.landscape.top_surface(
        walk_mesh, walking, walking_grade, (149, 142, 117), cell=0.53
    )
    stage.mkdir(parents=True, exist_ok=True)
    asset, descriptor = (stage / name for name in ("site.glb", "site.json"))
    faces = site.export(
        asset,
        (ASPHALT, road_mesh, "landscape-surface"),
        (GRAVEL, gravel_mesh, "landscape-surface"),
        (WALK, walk_mesh, "landscape-surface"),
        surface_layer=ASPHALT,
    )
    points = list(segmentize(path, 4).coords)
    site.fairmount.write_json(
        descriptor,
        {
            **{
                key: value
                for key, value in driveway.items()
                if key.startswith("source_")
            },
            "prerequisite_site_sha256": spec["source_pins"]["descriptors"][
                drive.PACKAGE
            ],
            "ground_node": ASPHALT,
            "url": f"{PACKAGE}/site.glb",
            "sha256": site.pin(asset),
            "buildings": [],
            "walkable_ground": {
                "bounds_enu_m": [walking.bounds],
                "paths": [
                    {
                        "anchor_enu_m": points[0],
                        "points_enu_m": points[1:-1],
                        "end_enu_m": points[-1],
                    }
                ],
            },
        },
        compact=True,
    )
    site.fairmount.write_json(
        audit,
        {
            "length_m": round(path.length, 3),
            "asphalt_m2": round(asphalt.area, 3),
            "gravel_m2": round(gravel.area, 3),
            "route_edges": len(points) - 1,
            "trunk_clearance_m": round(clearance, 3),
            "face_counts": faces,
            "sha256": site.pin(asset),
            "descriptor_sha256": site.pin(descriptor),
        },
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", type=Path, required=True)
    parser.add_argument("--audit", type=Path, required=True)
    args = parser.parse_args()
    metadata = site.root / "data/metadata"
    build(
        site.read(metadata / "pioneer-cemetery-west-entry.json"),
        metadata,
        args.stage,
        args.audit,
    )


if __name__ == "__main__":
    main()
