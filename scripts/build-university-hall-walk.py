# SPDX-License-Identifier: Apache-2.0
"""Restore the University Hall Walk, concrete inscriptions and Douglas-fir allée."""

import argparse
from importlib import import_module
from math import cos, sin, tau
from pathlib import Path

import numpy as np
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

site = import_module("build-pioneer-cemetery-landscape-review")
PACKAGE = "university-hall-walk-review"
GROUND = "university-hall-walk-paving"
SPEC = site.root / "data/metadata/university-hall-walk.json"


def outlines(spec):
    width = spec["axis"]["spread_m"]
    west = [spec["axis"]["west_paving_start"], *spec["axis"]["west"][2:]]
    walks = [
        LineString(axis).buffer(width / 2, cap_style="flat")
        for axis in (west, spec["axis"]["east"])
    ]
    plaza = Polygon(spec["west_court"])
    landing = Polygon(spec["terminal_apron"])
    buildings = []
    for name in (
        "friendly-collier-mckenzie-review",
        "lillis-complex-review",
        "heritage-miller-review",
    ):
        for row in site.read(site.scene / name / "site.json")["buildings"]:
            buildings.extend(
                Polygon(ring)
                for ring in (
                    *row.get("ground_footprints_enu_m", [row["footprint_enu_m"]]),
                    *row.get("support_collision_enu_m", []),
                )
            )
    obstacles = unary_union(buildings).buffer(0.035)
    return unary_union([plaza, landing, *walks]).difference(obstacles), obstacles


def route_coverage(spec):
    paving, _ = outlines(spec)
    tree_walk, hall_walk = spec["prior_links"]
    # These strips are already paved by the two route predecessors.
    connections = [
        LineString([row[0], row[-1]]).buffer(0.91, cap_style="square")
        for row in (tree_walk, hall_walk)
    ]
    return paving.union(unary_union(connections))


def route_patches(spec):
    north, east = spec["prior_links"]
    paths = []
    for run in (north, east, spec["axis"]["west"], spec["axis"]["east"]):
        paths.append(
            dict(anchor_enu_m=run[0], points_enu_m=run[1:-1], end_enu_m=run[-1])
        )
    for run in (spec["side_link"], spec["landing_link"]):
        paths.append(dict(anchor_enu_m=run[0], points_enu_m=run[1:]))
    retired = [[north[0], north[-1]], [east[0], east[-1]]]
    return paths, retired


def slab_detail(parts, strokes, slab, mark, height):
    e, n = mark["position_enu_m"]
    width, length = mark["size_m"]
    plan = box(e - length / 2, n - width / 2, e + length / 2, n + width / 2)
    # The recorded viewing direction is along the walk. A narrow joint follows the slab.
    joint = plan.boundary.buffer(0.011, join_style="mitre")
    site.landscape.top_surface(slab, plan, height, (142, 135, 123), cell=0.24)
    site.landscape.top_surface(
        parts, joint, lambda x, y: height(x, y) + 0.008, (110, 105, 94), cell=0.12
    )
    words = ("UNIVERSITY", "DAY", mark["id"][:4])
    engraving = []
    for row, label in enumerate(words):
        pitch = 0.081 if row == 0 else 0.097
        for i, letter in enumerate(label):
            across = (i - (len(label) - 1) / 2) * pitch
            bow = 0.063 * (1 - (across / 0.38) ** 2) if row == 0 else 0.0
            for glyph in site.GLYPHS[letter]:
                engraving.append(
                    LineString(
                        [
                            (
                                e + (0.18 - row * 0.205 + y * 0.112 + bow),
                                n - across - (x - 0.5) * 0.060,
                            )
                            for x, y in glyph
                        ]
                    ).buffer(0.0068, quad_segs=2)
                )
    lettering = unary_union(engraving)
    assert plan.buffer(-0.02).covers(lettering)
    site.landscape.top_surface(
        strokes, lettering, lambda x, y: height(x, y) + 0.012, (82, 81, 73), cell=0.12
    )
    return plan


def douglas_fir(wood, crown, field, tree):
    e, n = tree["position_enu_m"]
    h, r, trunk = (tree[k] for k in ("height_m", "radius_m", "trunk_radius_m"))
    z = site.ground_height(field, e, n)
    rng = np.random.default_rng(tree["id"])
    lean = rng.uniform(-0.55, 0.55, 2) * min(1, h / 22)

    def axis(f):
        return e + lean[0] * f, n + lean[1] * f, z + h * f

    bark = (83, 70, 55)
    site.cylinder_between(wood, (e, n, z - 0.09), axis(0.18), trunk, bark, sides=10)
    site.cylinder_between(wood, axis(0.18), axis(0.63), trunk * 0.69, bark, sides=9)
    site.cylinder_between(wood, axis(0.63), axis(0.96), trunk * 0.31, bark, sides=7)
    foliage = ((55, 79, 62), (65, 88, 65), (80, 99, 71), (92, 112, 79))
    for level, f in enumerate(np.linspace(0.34 if h > 15 else 0.24, 0.91, 10)):
        x, y, a = axis(f)
        span = r * np.interp(
            f, [0.24, 0.40, 0.57, 0.81, 0.94], [0.78, 1, 0.83, 0.48, 0.14]
        )
        turn = (level * 0.77 + rng.random() * 0.23) % tau
        for j in range(7):
            angle = turn + tau * j / 7 + rng.uniform(-0.10, 0.10)
            reach = span * rng.uniform(0.80, 1.11)
            tip = (
                x + cos(angle) * reach,
                y + sin(angle) * reach,
                a + h * rng.uniform(-0.025, 0.024),
            )
            bough = tuple((s + t) * 0.5 for s, t in zip((x, y, a), tip, strict=True))
            site.cylinder_between(wood, (x, y, a), bough, trunk * 0.17, bark, sides=5)
            for share, size in ((0.53, 0.46), (0.88, 0.31)):
                center = tuple(
                    s + (t - s) * share for s, t in zip((x, y, a), tip, strict=True)
                )
                site.orb(
                    crown,
                    center,
                    (reach * size, reach * size, h * 0.051),
                    foliage[(level + j) % 4],
                    subdivisions=0,
                )
    site.orb(
        crown, axis(0.94), (r * 0.26, r * 0.23, h * 0.067), foliage[2], subdivisions=1
    )
    return Point(e, n).buffer(trunk + 0.045, quad_segs=5).envelope


def build(stage, audit):
    spec = site.read(SPEC)
    descriptors = {}
    for name, digest in spec["pins"].items():
        f = site.scene / name / "site.json"
        assert site.pin(f) == digest, name
        descriptors[name] = site.read(f)
    fenton = descriptors["fenton-site-review"]
    dads = descriptors["dads-gates-landscape-review"]
    config = site.read(site.scene / "manifest.json")
    field_path = site.scene / config["heightfield_url"]
    graph_path = site.scene / "navigation.json"
    assert site.pin(field_path) == fenton["source_heightfield_sha256"]
    assert site.pin(graph_path) == fenton["source_navigation_sha256"]
    field = site.read(field_path)
    paving, obstacles = outlines(spec)
    links, retired = route_patches(spec)
    assert spec["axis"]["west"][0] in site.read(graph_path)["nodes_enu_m"]
    for d, edge in zip((dads, fenton), retired, strict=True):
        old = set()
        for path in d["walkable_ground"]["paths"]:
            points = [path["anchor_enu_m"], *path["points_enu_m"]]
            if "end_enu_m" in path:
                points.append(path["end_enu_m"])
            old.update(
                frozenset((tuple(a), tuple(b))) for a, b in zip(points, points[1:])
            )
        assert frozenset(map(tuple, edge)) in old

    def grade(east, north):
        return site.ground_height(field, east, north) + 0.104

    ground, planted, joints, slabs, lettering, bark, crown = ([] for _ in range(7))
    cuts = [
        slab_detail(joints, lettering, slabs, mark, grade) for mark in spec["marks"]
    ]
    assert all(paving.buffer(-0.04).covers(cut) for cut in cuts)
    terminal = Polygon(spec["terminal_apron"]).intersection(paving)
    west = Polygon(spec["west_court"]).intersection(paving)
    # Change only the paved footprint. Keep the existing north-south surfaces exposed at each crossing.
    existing = unary_union(
        [
            LineString([row[0], row[-1]]).buffer(width / 2, cap_style="flat")
            for row, width in zip(spec["prior_links"], (2.22, 2.55), strict=True)
        ]
    )
    layer = paving.difference(existing)
    visible = layer.difference(unary_union(cuts))
    for shape, color, cell in (
        (west.intersection(visible), (173, 168, 151), 0.85),
        (terminal.intersection(visible), (165, 159, 144), 0.41),
        (visible.difference(west.union(terminal)), (163, 159, 148), 0.58),
    ):
        site.landscape.top_surface(ground, shape, grade, color, cell=cell)
    ground.extend(slabs)
    for e in np.arange(-572.9, -482.8, 2.26):
        score = LineString([(e, 121.85), (e, 127.15)]).buffer(0.009, cap_style="flat")
        score = score.intersection(visible)
        if not score.is_empty:
            site.landscape.top_surface(
                joints,
                score,
                lambda x, y: grade(x, y) + 0.009,
                (124, 121, 109),
                cell=0.48,
            )
    for row in spec["rows"]:
        plan = (
            LineString(row).buffer(2.45, quad_segs=5).difference(paving.union(existing))
        )
        site.drape(planted, field, plan, (115, 103, 76), 0.057, 0.79)

    traces = [
        LineString(
            [
                path["anchor_enu_m"],
                *path["points_enu_m"],
                *([path["end_enu_m"]] if "end_enu_m" in path else []),
            ]
        )
        for path in links
    ]
    walkable = traces[2:]
    supported = paving.union(existing).buffer(0.065)
    assert walkable[0].difference(supported).length < 4.14
    assert all(line.difference(supported).length < 0.01 for line in walkable[1:])
    assert all(line.distance(obstacles) > 0.57 for line in walkable)
    trunks = [douglas_fir(bark, crown, field, tree) for tree in spec["trees"]]
    assert all(line.distance(trunk) > 1.9 for line in walkable for trunk in trunks)
    context_path = SPEC.with_name("context-trees-l2.json")
    assert site.pin(context_path) == spec["context_tree_source_sha256"]
    context = site.read(context_path)["trees"]
    omitted = []
    for index in spec["omit_context_indices"]:
        e, _, z = context[index]["origin_gltf_m"]
        omitted.append(dict(index=index, position_enu_m=[e, -z]))

    stage.mkdir(parents=True, exist_ok=True)
    model, descriptor = stage / "site.glb", stage / "site.json"
    counts = site.export(
        model,
        (GROUND, ground, "landscape-surface"),
        ("university-hall-walk-concrete-joints", joints, "landscape-detail"),
        ("university-day-inscriptions", lettering, "landscape-detail"),
        ("university-hall-walk-forest-floor", planted, "landscape-vegetation"),
        ("university-hall-walk-fir-trunks", bark, "landscape-vegetation"),
        ("university-hall-walk-fir-crowns", crown, "landscape-vegetation"),
        surface_layer=GROUND,
    )
    west, south, east, north = paving.bounds
    middle = (west + east) / 2
    site.fairmount.write_json(
        descriptor,
        {
            **{
                k: fenton[k]
                for k in (
                    "source_presentation_sha256",
                    "source_base_model_sha256",
                    "source_heightfield_sha256",
                    "source_navigation_sha256",
                )
            },
            "prerequisite_site_sha256": spec["pins"]["fenton-site-review"],
            "url": f"{PACKAGE}/site.glb",
            "sha256": site.pin(model),
            "ground_node": GROUND,
            "buildings": [],
            "closed_site_boxes_enu_m": [trunk.bounds for trunk in trunks],
            "context_trees": omitted,
            "walkable_ground": {
                "bounds_enu_m": [
                    [west, south, middle, north],
                    [middle, south, east, north],
                ],
                "paths": links,
                "retired_path_edges_enu_m": retired,
            },
        },
        compact=True,
    )
    metrics = dict(
        paving_m2=round(layer.area, 3),
        total_paving_m2=round(paving.area, 3),
        walk_m=round(sum(line.length for line in traces[2:4]), 3),
        tree_count=len(trunks),
        slabs=len(cuts),
        faces=counts,
        new_edges=sum(
            len(row["points_enu_m"]) + int("end_enu_m" in row) for row in links
        ),
        replaced_edges=len(retired),
        model_sha256=site.pin(model),
        descriptor_sha256=site.pin(descriptor),
    )
    site.fairmount.write_json(audit, metrics)
    print(metrics)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", required=True, type=Path)
    parser.add_argument("--audit", required=True, type=Path)
    args = parser.parse_args()
    build(args.stage, args.audit)
