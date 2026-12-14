# SPDX-License-Identifier: Apache-2.0
"""Register two campus memorial trees and their surrounding lawns."""

import argparse
from importlib import import_module
from pathlib import Path

import numpy as np
from shapely import constrained_delaunay_triangles, union_all
from shapely.geometry import Point, Polygon
from shapely.geometry.polygon import orient
import trimesh

site = import_module("build-pioneer-cemetery-landscape-review")
mesh_reader = import_module("build-memorial-quad-plaques")
planting = import_module("build-site-planting")
PACKAGE = "memorial-tree-lawns-review"
TURF = "memorial-tree-lawns"
LIFT = 0.009


def drape_lawn(region, sources, color):
    west, south, east, north = region.bounds
    remaining = region
    parts = []
    for name, triangles in sources.items():
        local = triangles[
            (triangles[:, :, 0].min(axis=1) < east)
            & (triangles[:, :, 0].max(axis=1) > west)
            & (triangles[:, :, 2].min(axis=1) < -south)
            & (triangles[:, :, 2].max(axis=1) > -north)
        ]
        footprints = []
        vertices = []
        for xyz in local:
            enu = xyz[:, [0, 2]] * [1, -1]
            outline = Polygon(enu)
            if outline.area < 1e-9:
                continue
            piece = remaining.intersection(outline)
            if piece.area < 1e-9:
                continue
            coefficients = np.linalg.solve(
                np.column_stack((enu, np.ones(3))), xyz[:, 1]
            )
            footprints.append(piece)
            for facet in constrained_delaunay_triangles(piece).geoms:
                if facet.area < 1e-9:
                    continue
                for e, n in list(orient(facet).exterior.coords)[:3]:
                    z = coefficients @ [e, n, 1] + LIFT
                    vertices.append([e, z, -n])
        if not vertices:
            continue
        mesh = trimesh.Trimesh(
            vertices=vertices,
            faces=np.arange(len(vertices)).reshape(-1, 3),
            process=False,
        )
        mesh.visual.vertex_colors = [*color, 255]
        parts.append((name, mesh))
        remaining = remaining.difference(union_all(footprints))
    assert remaining.area < 0.00001, remaining.area
    return parts


def tree(row, z):
    e, n = row["position_enu_m"]
    height, width, depth = row["crown_dimensions_m"]
    radius = row["stem_radius_m"]
    trunk = row["fork_height_m"]
    bark = row["bark_rgb"]
    colors = row["canopy_rgb"]
    parts = []
    center = (e, n, z + trunk)
    planting.branch(parts, (e, n, z - 0.07), center, radius, radius * 0.69, bark)
    for i in range(7):
        angle = (row["tree_id"] % 17) * 0.47 + i * 2 * np.pi / 7
        x = e + width * 0.28 * np.cos(angle)
        y = n + depth * 0.28 * np.sin(angle)
        top = z + height * (row["canopy_ring_ratio"] + 0.06 * np.sin(i * 2.41))
        joint = (x, y, top - height * 0.13)
        planting.branch(parts, center, joint, radius * 0.52, radius * 0.17, bark)
        site.orb(
            parts,
            (x, y, top),
            (width * 0.217, depth * 0.216, height * 0.185),
            colors[i % len(colors)],
        )
    planting.branch(
        parts, center, (e, n, z + height * 0.81), radius * 0.56, radius * 0.13, bark
    )
    site.orb(
        parts,
        (e, n, z + height * 0.81),
        (width * 0.25, depth * 0.24, height * 0.19),
        colors[0],
    )
    return parts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", type=Path, required=True)
    args = parser.parse_args()
    spec = site.read(site.root / "data/metadata/memorial-tree-lawns.json")
    cfg = site.read(site.scene / "presentation.json")
    manifest = site.read(site.scene / "manifest.json")
    pins = spec["pins"]
    assert cfg["asset_sha256"] == pins["presentation"]
    assert manifest["model"]["sha256"] == pins["model"]
    assert site.pin(site.scene / manifest["heightfield_url"]) == pins["heightfield"]
    sources = {}
    for row in spec["surfaces"]:
        assert site.pin(site.scene / row["url"]) == row["sha256"]
        sources[row["node"]] = mesh_reader.support_triangles(row["url"], row["node"])
    previous = "campus-tree-plaques-review/site.json"
    assert site.pin(site.scene / previous) == pins["plaques"]
    items, lawns, collision, audit = [], [], [], {}
    for row in spec["trees"]:
        region = Polygon(row["lawn_ring_enu_m"])
        e, n = row["position_enu_m"]
        stem = row["stem_radius_m"]
        assert region.is_valid and region.covers(Point(e, n).buffer(stem))
        clipped = drape_lawn(region, sources, row["lawn_rgb"])
        lawns.extend(mesh for _, mesh in clipped)
        faces = np.concatenate([mesh.triangles for _, mesh in clipped])
        z = mesh_reader.surface_height(faces, e, n)
        name = f"memorial-tree-{row['tree_id']}"
        items.append((name, tree(row, z), "landscape-vegetation"))
        collision.append(
            [round(v, 4) for v in (e - stem, n - stem, e + stem, n + stem)]
        )
        audit[name] = {
            "ground_z_m": round(z, 5),
            "lawn_m2": round(region.area, 5),
            "support_faces": {key: len(mesh.faces) for key, mesh in clipped},
        }
    args.stage.mkdir(parents=True, exist_ok=True)
    glb, json_path = (args.stage / name for name in ("site.glb", "site.json"))
    faces = site.export(glb, (TURF, lawns, "landscape-surface"), *items)
    descriptor = {
        "source_presentation_sha256": pins["presentation"],
        "source_base_model_sha256": pins["model"],
        "source_heightfield_sha256": pins["heightfield"],
        "prerequisite_site_sha256": pins["plaques"],
        "url": f"{PACKAGE}/site.glb",
        "sha256": site.pin(glb),
        "ground_node": TURF,
        "closed_site_boxes_enu_m": collision,
        "buildings": [],
    }
    site.fairmount.write_json(json_path, descriptor, compact=True)
    site.fairmount.write_json(
        args.stage / "audit.json", {"faces": faces, "sites": audit}
    )


if __name__ == "__main__":
    main()
