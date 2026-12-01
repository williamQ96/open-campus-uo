# SPDX-License-Identifier: Apache-2.0
"""Register the Old Campus Quad crosswalks and the Class of 1893 stone."""

import argparse
from importlib import import_module
from math import cos, radians, sin
from pathlib import Path

import numpy as np
import trimesh
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

sundial = import_module("build-science-green-sundial")
onyx = import_module("build-onyx-green-walks")
site = sundial.site
PACKAGE = "old-campus-quad-landscape-review"
GROUND = "old-campus-quad-crosswalks"
CONDON_BOLE = "condon-oak-trunk"
CONDON_CROWN = "condon-oak-crown"
CONDON_PLAQUE = "condon-oak-class-of-1897"
METADATA = site.root / "data/metadata"


def points(row):
    return [
        row["anchor_enu_m"],
        *row["points_enu_m"],
        *([row["end_enu_m"]] if "end_enu_m" in row else []),
    ]


def layout(spec):
    fenton = site.read(METADATA / "fenton-site-review.json")["north_landscape"]
    courtyard = site.read(METADATA / "heritage-courtyard-landscape.json")
    hello_walk = LineString(fenton["hello_walk_centerline_enu_m"]).buffer(
        fenton["hello_walk_width_m"] / 2, cap_style="flat"
    )
    prior = unary_union(
        [
            hello_walk,
            Polygon(courtyard["patio_enu_m"]),
            *[
                LineString(points(row)).buffer(row["width_m"] / 2, cap_style="flat")
                for row in courtyard["route_paths"]
            ],
        ]
    )
    hosts = [
        b
        for key in spec["pins"]
        for b in site.read(site.scene / key / "site.json")["buildings"]
    ]
    buildings = unary_union(
        [
            Polygon(ring).buffer(0.035)
            for b in hosts
            for ring in (
                *b.get("ground_footprints_enu_m", [b["footprint_enu_m"]]),
                *b.get("support_collision_enu_m", []),
            )
        ]
    )
    walks = unary_union(
        [
            LineString(points(row)).buffer(row["width_m"] / 2, quad_segs=6)
            for row in spec["paths"]
        ]
    )
    return walks.difference(prior.union(buildings)), prior, buildings


def route_coverage(spec):
    paving, hello_walk, _ = layout(spec)
    return paving.union(hello_walk)


def fit_grade(spec, field, prior):
    medians = {(e, n): median for e, n, median in spec["dem_samples_enu_m"]}
    profiles = []
    for row in spec["paths"]:
        xy = points(row)
        line = LineString(xy)
        heights = [
            float(
                np.clip(
                    medians[e, n] - 0.33,
                    site.ground_height(field, e, n) + 0.085,
                    site.ground_height(field, e, n) + 0.24,
                )
            )
            for e, n in xy
        ]
        profiles.append((line, onyx.north.longitudinal_grade(np.array(xy), heights)))

    def surface(east, north):
        pivot = Point(east, north)
        _, profile = min(profiles, key=lambda row: row[0].distance(pivot))
        base = site.ground_height(field, east, north)
        share = min(1.0, prior.distance(pivot) / 2.15)
        return (1 - share) * (base + 0.097) + share * profile(east, north)

    return surface


def carve_marker(spec, field):
    e, n = spec["position_enu_m"]
    w, d, h = spec["width_depth_height_m"]
    a = radians(spec["face_azimuth_degrees"])
    out = np.array([sin(a), cos(a)])
    right = np.array([-out[1], out[0]])
    grade = site.ground_height(field, e, n) + 0.036
    center = np.array([e, n])

    def position(x, depth, height):
        p, q = center + right * x + out * depth
        return p, grade + height, -q

    # The broad face remains nearly planar and the other three faces keep the
    # irregular outline of the field photograph.
    angles = [
        (-0.50, 0.18),
        (-0.39, 0.5),
        (0.38, 0.5),
        (0.50, 0.21),
        (0.45, -0.29),
        (0.23, -0.5),
        (-0.31, -0.46),
        (-0.50, -0.23),
    ]
    rings = [
        (-0.09, 0.84, 0.82),
        (0.08, 0.92, 0.96),
        (0.34, 0.97, 1),
        (0.65, 1, 1),
        (0.91, 0.98, 0.96),
        (1.0, 0.86, 0.89),
    ]
    rng = np.random.default_rng(1893)
    vertices = []
    for z, spread, thickness in rings:
        for index, (x, y) in enumerate(angles):
            if index not in (1, 2):
                x += rng.uniform(-0.065, 0.065)
                y += rng.uniform(-0.04, 0.04)
            lip = rng.uniform(-0.03, 0.03) if z == 1.0 else 0
            vertices.append(position(x * w * spread, y * d * thickness, z * h + lip))
    mesh = trimesh.Trimesh(
        vertices=vertices,
        faces=sundial.stone_faces(len(rings), len(angles)),
        process=False,
    )
    mesh.fix_normals()
    mesh.unmerge_vertices()
    tones = np.array(
        [
            (119, 115, 99),
            (99, 103, 88),
            (131, 127, 111),
            (111, 116, 98),
            (85, 94, 77),
            (142, 140, 120),
        ],
        dtype=np.uint8,
    )
    rgb = np.repeat(tones[rng.integers(len(tones), size=len(mesh.faces))], 3, axis=0)
    mesh.visual.vertex_colors = np.column_stack(
        [rgb, np.full(len(rgb), 255, dtype=np.uint8)]
    )
    letters, soil = [], []
    for label, low in zip(spec["inscription"], (0.72, 0.59, 0.435), strict=True):
        gap = 0.068
        width = 0.048
        glyph_h = 0.076
        for j, letter in enumerate(label):
            origin = (j - (len(label) - 1) / 2) * gap - width / 2
            for stroke in site.GLYPHS[letter]:
                for (x, y), (x2, y2) in zip(stroke, stroke[1:]):
                    path = [
                        position(
                            origin + width * u, d / 2 + 0.002, (low + v * glyph_h) * h
                        )
                        for u, v in ((x, y), (x2, y2))
                    ]
                    site.cylinder_between(
                        letters,
                        *((p, -q, z) for p, z, q in path),
                        0.0042,
                        (62, 68, 57),
                        sides=6,
                    )
    bed = Point(e, n).buffer(0.46, quad_segs=8)
    site.drape(soil, field, bed, (103, 96, 76), 0.059, 0.32)
    corners = [position(x, y, 0) for x in (-w / 2, w / 2) for y in (-d / 2, d / 2)]
    footprint = Polygon([(p, -q) for p, _, q in corners]).convex_hull
    return [mesh], letters, soil, footprint.envelope.buffer(0.022).envelope


def condon_oak(wood, leaves, plaque, field, tree, spec):
    e, n = tree["position_enu_m"]
    foot = site.ground_height(field, e, n)
    origin = np.array([e, n, foot])
    rng = np.random.default_rng(1897)
    rings = [
        (0.0, 0.0, -0.16, 0.87, 0.78),
        (0.025, 0.0, 0.32, 0.73, 0.67),
        (0.061, 0.02, 1.38, 0.61, 0.605),
        (0.108, 0.102, 2.8, 0.565, 0.526),
        (0.165, 0.350, 5.0, 0.51, 0.484),
        (0.318, 0.646, 7.05, 0.469, 0.421),
        (0.559, 1.04, 9.35, 0.412, 0.388),
        (1.065, 1.62, 12.35, 0.359, 0.320),
        (1.90, 2.66, 15.50, 0.298, 0.278),
        (2.71, 3.95, 18.33, 0.224, 0.198),
        (2.97, 5.22, 20.64, 0.157, 0.140),
        (2.85, 6.72, 22.75, 0.107, 0.099),
        (2.44, 7.43, 24.25, 0.050, 0.048),
    ]
    sides = 44
    bark = np.array([111, 105, 88])
    angles = np.linspace(0, 2 * np.pi, sides, endpoint=False)
    flutes = rng.uniform(0.94, 1.06, sides)
    tone = rng.uniform(-17, 19, sides)
    vertices, colors = [], []
    for i, (x, y, z, rx, ry) in enumerate(rings):
        for j, a in enumerate(angles):
            theta = a + 0.028 * np.sin(i * 0.9 + a * 3)
            f = flutes[j] * (1.0 + 0.036 * np.cos(theta * 8 + i * 0.5))
            if z < 0.35:
                f += 0.10 * np.cos(theta * 5 + 0.6)
            vertices.append(
                (
                    e + x + rx * np.cos(theta) * f,
                    foot + z,
                    -n - y - ry * np.sin(theta) * f,
                )
            )
            color = bark + tone[j] - 3 * np.cos(a * 11 + i) + rng.uniform(-12, 10)
            colors.append((*color.round().astype(np.uint8), 255))
    trunk = trimesh.Trimesh(
        vertices=vertices, faces=sundial.stone_faces(len(rings), sides), process=False
    )
    trunk.fix_normals()
    trunk.visual.vertex_colors = colors
    wood.append(trunk)

    branches = [
        # The higher fork retained a bare upper stub after pruning.
        [(1.7, 2.3, 14.7, 0.22), (2.95, 3.42, 16.05, 0.19), (3.69, 4.14, 17.56, 0.15)],
        [
            (0.49, 0.97, 8.85, 0.279),
            (2.73, 0.82, 10.13, 0.203),
            (4.64, 0.07, 12.85, 0.163),
            (6.1, -0.5, 15.06, 0.105),
            (7.15, -0.75, 17.50, 0.046),
        ],
        [
            (1.01, 1.58, 12.12, 0.247),
            (-0.56, 2.11, 14.64, 0.199),
            (-2.65, 4.4, 17.53, 0.135),
            (-3.18, 5.07, 19.65, 0.084),
            (-4.41, 5.83, 21.45, 0.047),
        ],
        [
            (1.83, 2.55, 15.13, 0.218),
            (4.00, 3.48, 17.82, 0.175),
            (5.97, 3.81, 19.90, 0.128),
            (7.34, 4.83, 22.70, 0.053),
        ],
        [
            (2.73, 4.12, 18.58, 0.156),
            (3.63, 5.31, 20.84, 0.124),
            (4.71, 6.42, 23.24, 0.076),
            (4.51, 7.41, 25.30, 0.043),
        ],
        [
            (2.91, 5.95, 21.66, 0.123),
            (1.45, 6.90, 23.57, 0.084),
            (0.03, 8.02, 25.15, 0.044),
        ],
        [
            (0.78, 1.27, 10.62, 0.21),
            (-0.72, 0.38, 11.62, 0.145),
            (-1.89, -0.90, 13.70, 0.102),
            (-2.60, -1.52, 15.91, 0.046),
        ],
        [
            (4.5, 0.13, 12.69, 0.163),
            (5.14, -1.66, 14.52, 0.116),
            (6.04, -2.36, 17.04, 0.074),
            (7.09, -2.91, 18.12, 0.036),
        ],
    ]
    for branch in branches:
        for a, b in zip(branch[:-1], branch[1:], strict=True):
            site.cylinder_between(
                wood,
                origin + a[:3],
                origin + b[:3],
                (a[3] + b[3]) / 2,
                (110, 105, 88),
                sides=9,
            )
            if b[3] > 0.06:
                site.orb(wood, origin + b[:3], (b[3], b[3], b[3]), (111, 105, 88), 0)

    clusters = [
        (-4.40, 5.75, 21.26, 2.13),
        (-3.10, 4.74, 19.12, 1.79),
        (-2.60, -1.55, 15.97, 1.88),
        (-1.10, 6.60, 21.03, 1.90),
        (-0.20, 8.25, 25.04, 2.07),
        (2.40, 7.22, 24.32, 2.31),
        (4.57, 7.38, 25.63, 1.89),
        (7.41, 5.01, 22.38, 2.02),
        (6.02, 3.76, 20.66, 1.77),
        (5.4, 4.9, 22.39, 1.85),
        (7.26, -0.86, 17.55, 1.94),
        (7.16, -2.70, 18.15, 1.79),
        (5.7, -1.8, 17.24, 1.8),
        (4.10, 0.33, 13.98, 1.95),
        (2.81, 3.65, 19.41, 1.45),
    ]
    palette = np.array([(69, 88, 50), (78, 98, 56), (89, 104, 63), (94, 115, 64)])
    for u, v, h, radius in clusters:
        for _ in range(6):
            angle = rng.uniform(0, 2 * np.pi)
            reach = rng.uniform(0, radius * 0.67)
            p = origin + [
                u + reach * np.cos(angle),
                v + reach * np.sin(angle),
                h + rng.uniform(-0.8, 0.75),
            ]
            scale = radius * rng.uniform(0.42, 0.78)
            base = palette[int(rng.integers(len(palette)))]
            tissue = trimesh.creation.icosphere(subdivisions=1)
            radii = rng.uniform(0.76, 1.15, len(tissue.vertices))
            tissue.vertices = tissue.vertices * radii[:, None] * [
                scale,
                0.77 * scale,
                0.86 * scale,
            ] + [p[0], p[2], -p[1]]
            tint = rng.uniform(-9, 12, len(tissue.vertices))
            rgb = (
                np.clip(base[None, :] + tint[:, None], 0, 255).round().astype(np.uint8)
            )
            tissue.visual.vertex_colors = np.c_[
                rgb, np.full(len(rgb), 255, dtype=np.uint8)
            ]
            leaves.append(tissue)

    info = spec["plaque"]
    tilt = radians(info["bearing_north_of_east_deg"])
    normal = np.array([cos(tilt), sin(tilt)])
    across = np.array([-normal[1], normal[0]])
    level = foot + info["center_height_m"]
    root_axis = np.array([e + 0.061, n + 0.020])
    width, height = info["width_m"], info["height_m"]

    def bark_depth(u, v):
        probe = root_axis + across * u + normal * 1.35
        hits, _, _ = trunk.ray.intersects_location(
            [(probe[0], level + v, -probe[1])], [(-normal[0], 0, normal[1])]
        )
        assert len(hits) > 0
        return float(max(hits[:, (0, 2)] @ [normal[0], -normal[1]]))

    plane = 0.016 + max(
        bark_depth(u, v)
        for u in np.linspace(-width / 2, width / 2, 9)
        for v in np.linspace(-height / 2, height / 2, 9)
    )
    center = root_axis + normal * (plane - root_axis @ normal)
    f = np.eye(4)
    f[:3, :3] = [[across[0], 0, normal[0]], [0, 1, 0], [-across[1], 0, -normal[1]]]
    f[:3, 3] = [center[0], level, -center[1]]
    for w, h, thickness, out, color in (
        (width, height, 0.024, 0, (84, 116, 107)),
        (width - 0.014, height - 0.014, 0.011, 0.012, (67, 88, 84)),
    ):
        back = trimesh.creation.box(extents=(w, h, thickness))
        back.apply_translation([0, 0, out])
        back.apply_transform(f)
        back.visual.vertex_colors = (*color, 255)
        plaque.append(back)

    def face(u, v, out=0.019):
        x, y = center + across * u + normal * out
        return x, y, level + v

    for label, shift, glyph, cap in zip(
        info["title_lines"],
        (0.036, -0.003, -0.069),
        (0.026, 0.015, 0.030),
        (0.037, 0.025, 0.050),
        strict=True,
    ):
        site.text_strokes(
            plaque, label, lambda u, v: face(u, v + shift), glyph, cap, (159, 164, 144)
        )
    for u in (-width / 2 + 0.012, width / 2 - 0.012):
        for v in (-height / 2 + 0.011, height / 2 - 0.011):
            site.cylinder_between(
                plaque,
                face(u, v, bark_depth(u, v) - plane - 0.004),
                face(u, v, 0.021),
                0.0041,
                (139, 139, 112),
                sides=8,
            )
    return box(e - 0.86, n - 0.76, e + 0.86, n + 0.76)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", type=Path, required=True)
    parser.add_argument("--audit", type=Path, required=True)
    args = parser.parse_args()
    spec = site.read(METADATA / "old-campus-quad-landscape.json")
    for key, digest in spec["pins"].items():
        assert site.pin(site.scene / key / "site.json") == digest, key
    fenton = site.read(site.scene / "fenton-site-review/site.json")
    original = {
        tuple(p) for path in fenton["walkable_ground"]["paths"] for p in points(path)
    }
    for path in spec["paths"]:
        assert tuple(path["anchor_enu_m"]) in original
        if "end_enu_m" in path:
            assert tuple(path["end_enu_m"]) in original
        assert not original.intersection(map(tuple, path["points_enu_m"]))
        original.update(map(tuple, path["points_enu_m"]))
    paving, prior, buildings = layout(spec)
    cover = paving.union(prior).buffer(0.13)
    traces = [LineString(points(row)) for row in spec["paths"]]
    for trace in traces:
        assert trace.difference(cover).length < 0.007
        assert trace.distance(buildings) > 0.5
    trees = site.read(METADATA / "context-trees-l2.json")["trees"]
    for row in spec["retired_context"]:
        e, _, z = trees[row["index"]]["origin_gltf_m"]
        assert np.allclose([e, -z], row["position_enu_m"], atol=0.007)
        assert paving.buffer(0.71).covers(Point(e, -z))
    _, field, _ = sundial.east.pinned_site(
        site.scene, site.read(METADATA / "east-thirteenth-east.json")
    )
    grade = fit_grade(spec, field, prior)
    ground, edges = [], []
    onyx.south.pave(ground, edges, paving, grade, field, (164, 158, 144))
    margins = paving.buffer(0.79).difference(unary_union([paving, prior, buildings]))

    def slope(e, n):
        ratio = min(1.0, paving.distance(Point(e, n)) / 0.79)
        return ratio * (site.ground_height(field, e, n) + 0.038) + (1 - ratio) * (
            grade(e, n) - 0.016
        )

    site.landscape.top_surface(ground, margins, slope, (123, 133, 100), cell=0.73)
    stone, letters, dirt, collider = carve_marker(spec["class_stone"], field)
    inventoried_trees, oak_wood, oak_leaves, oak_plaque = [], [], [], []
    trunk_bounds = []
    for index, tree in enumerate(spec["trees"]):
        if tree["id"] == spec["condon_oak"]["tree_inventory_id"]:
            stem = condon_oak(
                oak_wood, oak_leaves, oak_plaque, field, tree, spec["condon_oak"]
            )
        else:
            site.canopy(inventoried_trees, field, tree, index)
            radius = max(0.18, min(0.58, tree["crown_radius_m"] * 0.088))
            stem = Point(*tree["position_enu_m"]).buffer(radius).envelope
        assert min(line.distance(stem) for line in traces) > 0.61
        trunk_bounds.append(stem.bounds)
    args.stage.mkdir(parents=True, exist_ok=True)
    asset, descriptor = args.stage / "site.glb", args.stage / "site.json"
    counts = site.export(
        asset,
        (GROUND, ground, "landscape-surface"),
        ("old-campus-quad-paving-edges", edges, "landscape-detail"),
        ("class-of-1893-stone", stone, "landscape-detail"),
        ("class-of-1893-inscription", letters, "landscape-detail"),
        ("class-of-1893-stone-setting", dirt, "landscape-vegetation"),
        ("old-campus-quad-inventory-trees", inventoried_trees, "landscape-vegetation"),
        (CONDON_BOLE, oak_wood, "landscape-vegetation"),
        (CONDON_CROWN, oak_leaves, "landscape-vegetation"),
        (CONDON_PLAQUE, oak_plaque, "landscape-detail"),
        surface_layer=GROUND,
    )
    paths = [{k: v for k, v in row.items() if k != "width_m"} for row in spec["paths"]]
    doc = {
        **{
            key: fenton[key]
            for key in (
                "source_presentation_sha256",
                "source_base_model_sha256",
                "source_heightfield_sha256",
                "source_navigation_sha256",
            )
        },
        "prerequisite_site_sha256": spec["pins"]["fenton-site-review"],
        "ground_node": GROUND,
        "url": f"{PACKAGE}/site.glb",
        "sha256": site.pin(asset),
        "buildings": [],
        "context_trees": spec["retired_context"],
        "closed_site_boxes_enu_m": [collider.bounds, *trunk_bounds],
        "walkable_ground": {"bounds_enu_m": [paving.bounds], "paths": paths},
    }
    site.fairmount.write_json(descriptor, doc, compact=True)
    audit = dict(
        paving_m2=round(paving.area, 3),
        shoulder_m2=round(margins.area, 3),
        distances_m=[round(trace.length, 3) for trace in traces],
        navigation_edges=sum(len(points(row)) - 1 for row in paths),
        faces=counts,
        asset_sha256=site.pin(asset),
        descriptor_sha256=site.pin(descriptor),
    )
    site.fairmount.write_json(args.audit, audit)
    print(audit)


if __name__ == "__main__":
    main()
