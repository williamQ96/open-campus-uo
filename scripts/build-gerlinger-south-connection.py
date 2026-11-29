# SPDX-License-Identifier: Apache-2.0
"""Fit the west Annex walk and Lot 26 connection to the Gerlinger bike path."""

import argparse
from importlib import import_module
from pathlib import Path

import numpy as np
from scipy.interpolate import PchipInterpolator
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
import trimesh

museum = import_module("build-knight-museum-stair")
field_green = import_module("build-gerlinger-field-green-review")
site = museum.site
METADATA = site.root / "data/metadata/gerlinger-south-connection.json"
PACKAGE = "gerlinger-south-connection-review"
TERRAIN = "gerlinger-south-connection-terrain"
WALK = "gerlinger-south-connection-paving"


def field_layout():
    spec = site.read(site.root / "data/metadata/gerlinger-field-green-review.json")
    annex_site = site.read(site.scene / "gerlinger-site-review/site.json")
    blocked = unary_union(
        [Polygon(b["footprint_enu_m"]) for b in annex_site["buildings"]]
    )
    existing = unary_union(
        [
            Polygon(spec["annex_apron_enu_m"]),
            *[
                LineString(row["centerline_enu_m"]).buffer(
                    row["width_m"] / 2, cap_style="flat", join_style="round"
                )
                for row in spec["walks"]
            ],
        ]
    ).difference(blocked)
    return existing, blocked


def regions(spec):
    existing, blocked = field_layout()
    west = Polygon(spec["west_walk_enu_m"])
    lot = Polygon(spec["lot_outline_enu_m"]).difference(existing.union(blocked))
    return west, lot, existing, blocked


def route_coverage(spec):
    west, lot, existing, _ = regions(spec)
    museum_link = museum.route_coverage(site.read(museum.METADATA))
    return unary_union(
        [
            west,
            lot,
            existing,
            museum_link.intersection(box(-503, -244.1, -495.5, -242.8)),
        ]
    )


def terrain_cells(coverage, reserved):
    west, south, east, north = coverage.bounds
    fringe = coverage.buffer(0.85)
    return [
        (e, n)
        for e in range(5 * int(np.floor(west / 5)), 5 * int(np.ceil(east / 5)), 5)
        for n in range(5 * int(np.floor(south / 5)), 5 * int(np.ceil(north / 5)), 5)
        if (e, n) not in reserved
        and fringe.intersection(box(e, n, e + 5, n + 5)).area > 0.2
    ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", required=True, type=Path)
    parser.add_argument("--audit", required=True, type=Path)
    args = parser.parse_args()
    args.stage.mkdir(parents=True, exist_ok=True)
    spec = site.read(METADATA)
    config = site.read(site.scene / "presentation.json")
    for name, digest in spec["predecessor_sha256"].items():
        assert config[name]["sha256"] == digest
    sources = [
        config[name]
        for name in (
            "knight_museum_stair_site",
            "gerlinger_field_green_site",
        )
    ]
    descriptors = []
    for entry in sources:
        file = site.scene / entry["url"]
        assert site.pin(file) == entry["sha256"]
        data = site.read(file)
        assert site.pin(site.scene / data["url"]) == data["sha256"]
        descriptors.append(data)
    predecessor, field_site = descriptors
    foundation = site.scene / config["landcover_l2"]["url"]
    assert site.pin(foundation) == config["landcover_l2"]["sha256"]
    source = site.read(site.root / "data/metadata/knight-north-plaza.json")
    _, field, _ = museum.terrace.plaza.green.east.pinned_site(site.scene, source)

    west, lot, existing, blocked = regions(spec)
    assert west.is_valid and lot.is_valid
    assert west.distance(blocked) > 0.19
    high = PchipInterpolator(*np.array(spec["west_height_controls_north_up_m"]).T)
    lane = PchipInterpolator(*np.array(spec["lot_height_controls_east_up_m"]).T)
    transition = existing.boundary

    def west_grade(e, n):
        across = float(np.clip((-n - 244.08) / 1.6, 0, 1))
        return float(high(np.clip(n, -269.42, -244.08))) + (0.003 + across * 0.014) * (
            e + 499.5
        )

    def lot_grade(e, n):
        fitted = float(lane(np.clip(e, -493, -426))) + (n + 279.0) * 0.012
        edge = site.ground_height(field, e, n) + field_green.WALK_OFFSET
        blend = max(0, 1 - Point(e, n).distance(transition) / 1.6)
        return fitted + blend * (edge - fitted)

    def grade(e, n):
        return west_grade(e, n) if n > -273 else lot_grade(e, n)

    west_route = spec["west_route"]
    field_route = spec["field_route"]
    assert (
        west_route["anchor_enu_m"]
        == predecessor["walkable_ground"]["paths"][-1]["points_enu_m"][-1]
    )
    assert field_route["anchor_enu_m"] in field_site["walkable_ground"]["points_enu_m"]
    graph_coverage = route_coverage(spec)
    university_site = site.read(site.scene / "university-south-axis-review/site.json")
    blockers = unary_union(
        [
            blocked,
            *[
                box(*bounds)
                for payload in (field_site, university_site)
                for bounds in payload["closed_site_boxes_enu_m"]
            ],
        ]
    )
    lengths = []
    for route in (west_route, field_route):
        line = LineString([route["anchor_enu_m"], *route["points_enu_m"]])
        assert graph_coverage.buffer(0.04).covers(line), line.difference(graph_coverage)
        assert line.distance(blockers) > 0.52
        lengths.append(line.length)

    paving, terra = [], []
    museum.add_paving(paving, west, west_grade, field_green.PAVING["concrete"])
    museum.add_paving(paving, lot, lot_grade, field_green.PAVING["asphalt"])
    coverage = west.union(lot)
    reserved = {
        tuple(point) for point in predecessor["terrain_grid_cut"]["cells_enu_m"]
    }
    cells = terrain_cells(coverage, reserved)
    terrain_region = museum.grade_cells(
        terra, field, foundation, cells, coverage, grade
    )
    scene = trimesh.Scene()
    triangles = {}
    for name, parts in ((TERRAIN, terra), (WALK, paving)):
        mesh = site.landscape.ordered_mesh(trimesh.util.concatenate(parts))
        if name == WALK:
            mesh = museum.terrace.linearize(mesh)
        mesh.metadata.update(
            asset_id=name, asset_kind="landscape-surface", surface_layer=name
        )
        scene.add_geometry(mesh, node_name=name, geom_name=name)
        triangles[name] = len(mesh.faces)
    model = args.stage / "site.glb"
    model.write_bytes(trimesh.exchange.gltf.export_glb(scene, include_normals=True))
    payload = {
        **{
            key: predecessor[key]
            for key in (
                "source_presentation_sha256",
                "source_base_model_sha256",
                "source_heightfield_sha256",
                "source_navigation_sha256",
            )
        },
        "ground_node": TERRAIN,
        "url": f"{PACKAGE}/site.glb",
        "sha256": site.pin(model),
        "buildings": [],
        "walkable_ground": {
            "bounds_enu_m": [list(west.bounds), list(lot.bounds)],
            "paths": [west_route, field_route],
        },
        "terrain_grid_cut": {
            "cells_enu_m": cells,
            "source_foundation_sha256": config["landcover_l2"]["sha256"],
        },
    }
    site.fairmount.write_json(args.stage / "site.json", payload, compact=True)
    result = dict(
        west_paving_m2=west.area,
        lot_paving_m2=lot.area,
        terrain_m2=terrain_region.area,
        route_lengths_m=lengths,
        route_edges=sum(
            len(path["points_enu_m"]) for path in (west_route, field_route)
        ),
        triangles=triangles,
        model_sha256=site.pin(model),
    )
    site.fairmount.write_json(args.audit, result)
    print(result)


if __name__ == "__main__":
    main()
