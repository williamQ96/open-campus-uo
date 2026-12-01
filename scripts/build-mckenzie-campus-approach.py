# SPDX-License-Identifier: Apache-2.0
"""Register the McKenzie garden's paved approach to Dads' Gates Axis."""

import argparse
from importlib import import_module
import json
from pathlib import Path

import numpy as np
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

mckenzie = import_module("build-friendly-collier-mckenzie-site-review")
walk = import_module("build-university-hall-walk")
site = walk.site
planting = import_module("build-site-planting")
green = import_module("build-southwest-campus-green")
ROOT = mckenzie.geometry.ROOT
SCENE = mckenzie.SCENE
METADATA = ROOT / "data/metadata/mckenzie-campus-approach.json"
PACKAGE = "mckenzie-campus-approach-review"
GROUND = "mckenzie-campus-approach-paving"
MARKINGS = "mckenzie-axis-crosswalk-markings"
VERGE = "mckenzie-approach-planted-verge"


def read(path):
    return json.loads(path.read_bytes())


def approach_areas(spec):
    points = spec["centerline_enu_m"]
    segments = (points[:4], points[3:9], points[8:15])
    walks = unary_union(
        [
            LineString(segment).buffer(width / 2, quad_segs=4)
            for segment, width in zip(segments, spec["paved_width_m"], strict=True)
        ]
    )
    crossing = box(*spec["crossing_enu_m"])
    stair = read(mckenzie.SPEC)["models"]["030"]["garden_stair"]
    west, south, east, _ = stair["flight_enu_m"]
    landing = box(west, stair["upper_landing_south_m"], east, south)
    coverage = walks.union(crossing).union(landing)
    return walks.difference(crossing.union(landing)), crossing, landing, coverage


def source_descriptor(config, key, pin):
    descriptor = config[key]
    assert descriptor["sha256"] == pin
    path = SCENE / descriptor["url"]
    assert mckenzie.tools.digest(path) == pin
    return read(path)


def landscape(spec, field, coverage):
    soil, plants, obstacles = [], [], []
    bed = Polygon(spec["planting_bed_enu_m"]).difference(coverage.buffer(0.22))
    site.drape(soil, field, bed, (111, 94, 73), 0.074, 0.48)
    clumps = green.plantings(plants, field, [], [bed], spacing=(0.83, 0.78))
    tree_groups = []
    for tree in spec["trees"]:
        e, n = tree["position_enu_m"]
        h = tree["modeled_height_m"]
        width, depth = tree["modeled_spread_m"]
        node = f"mckenzie-approach-tree-{tree['tree_number']}"
        if tree["crown_form"] == "conifer":
            parts = []
            footprint = walk.douglas_fir(
                parts,
                parts,
                field,
                {
                    "id": tree["tree_number"],
                    "position_enu_m": [e, n],
                    "height_m": h,
                    "radius_m": (width + depth) / 4,
                    "trunk_radius_m": 0.46,
                },
            )
        else:
            parts = [planting.tree_mesh(tree, field, site.ground_height)]
            footprint = Point(e, n).buffer(min(0.23, h * 0.023)).envelope
        assert not coverage.intersects(footprint.buffer(0.20))
        obstacles.append(footprint)
        tree_groups.append((node, parts, "landscape-vegetation"))
    return (
        soil,
        plants,
        obstacles,
        tree_groups,
        {
            "planting_bed_m2": round(bed.area, 3),
            "understory_clusters": clumps,
            "tree_ids": [tree["tree_number"] for tree in spec["trees"]],
        },
    )


def build(spec, field, config, manifest, args):
    garden = source_descriptor(
        config, "friendly_collier_mckenzie_site", spec["pins"]["garden"]
    )
    axis = source_descriptor(config, "dads_gates_landscape_site", spec["pins"]["axis"])
    view = spec["centerline_enu_m"]
    anchor = spec["landing_east_north"]
    assert view[0] == anchor
    a, b = spec["axis_edge_enu_m"]
    junction = view[-1]
    landing_tip = garden["walkable_ground"]["paths"][-1]["points_enu_m"][-1]
    assert Point(landing_tip).distance(Point(anchor)) < 0.001
    assert any(
        [a, b] == list(edge)
        for path in axis["walkable_ground"]["paths"]
        for nodes in ([path["anchor_enu_m"], *path["points_enu_m"]],)
        for edge in zip(nodes[:-1], nodes[1:])
    )
    assert LineString([a, b]).distance(Point(junction)) < 0.00001
    paths = [
        {
            "anchor_enu_m": a,
            "points_enu_m": [junction],
            "end_enu_m": b,
        },
        {
            "anchor_enu_m": anchor,
            "points_enu_m": view[1:-1],
            "end_enu_m": junction,
        },
    ]
    paved, crossing, _, coverage = approach_areas(spec)
    centerline = LineString(view)
    assert coverage.covers(centerline.buffer(0.52))
    boxes = [
        box(*bounds)
        for parent in (garden, axis)
        for bounds in parent.get("closed_site_boxes_enu_m", ())
    ]
    assert min(centerline.distance(b) for b in boxes) > 0.52

    def grade(e, n):
        value = mckenzie.geometry.sample_ground(field, e, n) + 0.118
        alpha = np.clip((Point(e, n).distance(Point(anchor)) - 1.10) / 2.25, 0, 1)
        return float(spec["landing_grade_m"] * (1 - alpha) + value * alpha)

    soil, plants, tree_boxes, tree_groups, landscape_audit = landscape(
        spec, field, coverage
    )
    assert min(centerline.distance(b) for b in tree_boxes) > 0.52
    faces, marks = [], []
    top = site.landscape.top_surface
    top(faces, paved, grade, (159, 156, 146), cell=0.45)
    top(faces, crossing, grade, (105, 106, 100), cell=0.42)
    for e in spec["stripe_easting_m"]:
        stripe = box(e - 0.25, 164.65, e + 0.25, 166.11)
        assert crossing.covers(stripe)
        top(marks, stripe, lambda x, n: grade(x, n) + 0.013, (222, 219, 202), cell=0.31)
    samples = np.asarray(
        [
            grade(*centerline.interpolate(separate).coords[0])
            for separate in np.linspace(0, centerline.length, 301)
        ]
    )
    assert abs(np.diff(samples)).max() < 0.035
    args.stage.mkdir(parents=True, exist_ok=True)
    model = args.stage / "site.glb"
    descriptor = args.stage / "site.json"
    mesh_counts = site.export(
        model,
        (GROUND, faces, "landscape-surface"),
        (MARKINGS, marks, "landscape-detail"),
        (VERGE, soil, "landscape-detail"),
        (VERGE + "-shrubs", plants, "landscape-vegetation"),
        *tree_groups,
        surface_layer=GROUND,
    )
    sha = mckenzie.tools.digest
    payload = {
        "source_presentation_sha256": config["asset_sha256"],
        "source_base_model_sha256": manifest["model"]["sha256"],
        "source_heightfield_sha256": sha(SCENE / manifest["heightfield_url"]),
        "source_navigation_sha256": sha(SCENE / "navigation.json"),
        "prerequisite_site_sha256": spec["pins"]["garden"],
        "ground_node": GROUND,
        "url": f"{PACKAGE}/site.glb",
        "sha256": sha(model),
        "buildings": [],
        "closed_site_boxes_enu_m": [list(b.bounds) for b in tree_boxes],
        "walkable_ground": {
            "paths": paths,
            "bounds_enu_m": [list(coverage.bounds)],
            "retired_path_edges_enu_m": [[a, b]],
        },
    }
    site.fairmount.write_json(descriptor, payload, compact=True)
    audit = {
        **landscape_audit,
        "paving_m2": round(paved.area, 3),
        "crossing_m2": round(crossing.area, 3),
        "centerline_m": round(centerline.length, 3),
        "striped_bars": len(spec["stripe_easting_m"]),
        "max_grade": round(
            float(abs(np.diff(samples)).max() / (centerline.length / 300)), 3
        ),
        "edges_added": len(view) + 1,
        "edges_retired": 1,
        "mesh_counts": mesh_counts,
        "model_sha256": sha(model),
        "descriptor_sha256": sha(descriptor),
    }
    site.fairmount.write_json(args.audit, audit)
    print(audit)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", type=Path, required=True)
    parser.add_argument("--audit", type=Path, required=True)
    args = parser.parse_args()
    manifest = read(SCENE / "manifest.json")
    config = read(SCENE / "presentation.json")
    build(
        read(METADATA),
        read(SCENE / manifest["heightfield_url"]),
        config,
        manifest,
        args,
    )


if __name__ == "__main__":
    main()
