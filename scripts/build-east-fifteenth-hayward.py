# SPDX-License-Identifier: Apache-2.0
"""Reconstruct the East 15th campus promenade and Hayward's Powell Plaza."""

import argparse
from importlib import import_module
from pathlib import Path

import numpy as np
import trimesh
from shapely.affinity import rotate, translate
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

midblock = import_module("build-hayward-midblock")
axis, site, west, east = midblock.axis, midblock.site, midblock.west, midblock.east
PACKAGE = "east-fifteenth-hayward-review"
GROUND = "east-fifteenth-hayward-paving"
DETAIL = "east-fifteenth-hayward-furnishings"
PLANT = "east-fifteenth-hayward-planting"
TERRAIN = "src-basalt-fountain-terrain"
FOUNTAIN = "src-basalt-fountain-stone"
WALLS = "src-basalt-fountain-walls"
WATER = "src-basalt-fountain-water"
BRICK = (132, 80, 60)
COPING = (168, 156, 130)
PAVERS = (150, 149, 140)
CONCRETE = (179, 174, 159)
ASPHALT = (131, 129, 121)
METAL = (51, 61, 58)
BENCH = (184, 153, 45)


def nearby_surfaces(metadata):
    agate = site.read(metadata / "agate-thirteenth-fifteenth.json")
    hayward = site.read(metadata / "hayward-exterior-review.json")
    fields = site.read(metadata / "hayward-midblock.json")
    existing = west.surface(agate["walk_joins"]).intersection(
        box(75.65, -292, 83.5, -221)
    )
    plaza_base = west.surface(hayward["plazas"]).intersection(box(-48, -288, 79, -247))
    south_join = west.surface(fields["src_walks"])
    junction = box(-307.15, -251.5, -300.25, -234.5)
    return unary_union([existing, plaza_base, south_join, junction])


def bed_borders(rows):
    return unary_union(
        [
            box(x0 + 0.57, y0 + 0.57, x1 - 0.57, y1 - 0.57).buffer(0.57, quad_segs=4)
            for x0, y0, x1, y1 in rows
        ]
    )


def paving(ground, field, spec, buildings, prior, pool):
    road = east.band(spec["west_road"]).difference(buildings)
    approach = west.surface(spec["west_paving"]).difference(buildings.union(pool))
    plaza = Polygon(spec["promenade"]).buffer(0).difference(buildings)
    bed_area = bed_borders(spec["bed_bounds"]).intersection(plaza)
    pavers = plaza.difference(road.union(bed_area).union(prior))
    paved = road.union(approach).union(plaza.difference(bed_area))
    # Use restrained variations on the photographed gray pavers.
    textured = pavers.intersection(box(19.7, -273.3, 75.4, -239.5))
    insets = [[], [], []]
    for row, n in enumerate(np.arange(-273.1, -239.6, 0.68)):
        for col, e in enumerate(np.arange(20.0 + (row % 3) * 0.39, 75.3, 1.49)):
            if (col + row * 3) % 5 < 3:
                tile = box(e, n, e + 1.29, n + 0.54).intersection(textured)
                if not tile.is_empty:
                    insets[(col * 7 + row) % 3].append(tile)
    accents = [unary_union(shapes) for shapes in insets]
    for shape, tint, lift, cell in (
        (road.difference(prior), ASPHALT, 0.092, 1.26),
        (approach.difference(plaza.union(road).union(prior)), CONCRETE, 0.138, 0.85),
        (pavers.difference(unary_union(accents)), PAVERS, 0.133, 1.06),
        (bed_area.difference(prior), (119, 113, 83), 0.114, 0.82),
        *(
            (shape, color, 0.133, 0.93)
            for shape, color in zip(
                accents, ((143, 143, 135), (157, 154, 144), (162, 160, 147))
            )
        ),
    ):
        if not shape.is_empty:
            site.drape(ground, field, shape, tint, lift, cell)
    markings = axis.central.buffered_lines(spec["crossings"], 0.19).intersection(road)
    site.drape(ground, field, markings, (218, 215, 200), 0.155, 0.78)
    return paved, bed_area, [round(s.area, 2) for s in (road, pavers, bed_area)]


def tables_and_lamps(details, field, spec):
    blockers = []
    for e, n, angle in spec["bench"]:
        base = site.ground_height(field, e, n) + 0.13
        shape = translate(
            rotate(box(-1.09, -0.36, 1.09, 0.36), angle, origin=(0, 0)), e, n
        )
        for offset in (-1.01, 1.01):
            plate = rotate(
                box(offset - 0.093, -0.34, offset + 0.093, 0.34), angle, origin=(0, 0)
            )
            site.solid(details, translate(plate, e, n), base, base + 0.79, BENCH)
        site.solid(
            details, shape.buffer(-0.065), base + 0.43, base + 0.56, (87, 87, 77)
        )
        blockers.append(shape.envelope)
    for e, n in spec["lamp"]:
        z = site.ground_height(field, e, n) + 0.13
        site.cylinder_between(
            details, (e, n, z), (e, n, z + 3.75), 0.092, METAL, sides=9
        )
        site.cylinder_between(
            details, (e, n, z + 3.75), (e, n, z + 4.07), 0.091, (207, 204, 182), sides=9
        )
        site.cylinder_between(
            details, (e, n, z + 4.07), (e, n, z + 4.20), 0.096, METAL, sides=9
        )
    for e, n in spec["short_posts"]:
        z = site.ground_height(field, e, n) + 0.13
        site.cylinder_between(details, (e, n, z), (e, n, z + 0.93), 0.1, METAL, sides=9)
    return blockers


def powell(details, field, spec):
    blockers = midblock.practice.fence_run(details, field, spec["gate"], 1.89)
    for e, n in spec["kiosk"]:
        z = site.ground_height(field, e, n) + 0.13
        site.flat_box(details, e, n, 0.86, 0.38, z - 0.24, z + 1.89, METAL)
        site.flat_box(
            details, e, n + 0.197, 0.65, 0.024, z + 0.45, z + 1.68, (113, 129, 123)
        )
        site.flat_box(
            details, e, n + 0.214, 0.49, 0.027, z + 1.46, z + 1.56, (207, 202, 177)
        )
        blockers.append(box(e - 0.43, n - 0.19, e + 0.43, n + 0.19))
    base_line = LineString(spec["seating_line"])
    floor = 0.04
    for width, lift in ((1.49, 0.225), (1.04, 0.36), (0.59, 0.49)):
        seating = base_line.buffer(width, cap_style="flat", join_style="round")
        site.drape(details, field, seating, (111, 113, 103), lift, 0.73)
        ring = list(seating.exterior.coords)
        vertices, faces = [], []
        for (e0, n0), (e1, n1) in zip(ring, ring[1:]):
            z0 = site.ground_height(field, e0, n0)
            z1 = site.ground_height(field, e1, n1)
            first = len(vertices)
            vertices.extend(
                (
                    (e0, z0 + floor, -n0),
                    (e0, z0 + lift, -n0),
                    (e1, z1 + lift, -n1),
                    (e1, z1 + floor, -n1),
                )
            )
            faces.extend(((first, first + 1, first + 2), (first, first + 2, first + 3)))
        fascia = trimesh.Trimesh(vertices=vertices, faces=faces, process=False)
        fascia.visual.vertex_colors = np.tile((91, 96, 86, 255), (len(vertices), 1))
        details.append(fascia)
        floor = lift
    for j, (e, n, h) in enumerate(spec["flags"]):
        z = site.ground_height(field, e, n) + 0.135
        tip = z + h
        site.cylinder_between(
            details, (e, n, z - 0.22), (e, n, tip), 0.061, (186, 190, 179), sides=10
        )
        site.orb(details, (e, n, tip), (0.088, 0.088, 0.103), (200, 198, 180))
        palette = ((54, 65, 104), (166, 57, 60), (230, 224, 204))
        for section in range(9):
            x = e - (section + 0.5) * 0.19
            drift = 0.19 * np.sin(section * 0.47 + j)
            z0 = tip - 1.35 - section * 0.022
            if j == 1:
                for stripe in range(7):
                    lo = z0 + stripe * 0.155
                    color = (166, 57, 60) if stripe % 2 == 0 else (224, 217, 199)
                    site.flat_box(
                        details, x, n + drift, 0.19, 0.056, lo, lo + 0.155, color
                    )
                if section < 4:
                    site.flat_box(
                        details,
                        x,
                        n + drift + 0.007,
                        0.19,
                        0.065,
                        z0 + 0.51,
                        z0 + 1.085,
                        (54, 65, 104),
                    )
            else:
                site.flat_box(
                    details, x, n + drift, 0.19, 0.056, z0, z0 + 1.085, palette[j]
                )
    return blockers


def plantings(parts, field, beds, trees):
    for i, tree in enumerate(trees):
        site.canopy(parts, field, tree, i)
    county = np.random.default_rng(1530)
    x0, y0, x1, y1 = beds.bounds
    count = 0
    for e in np.arange(x0 + 0.23, x1, 1.17):
        for n in np.arange(y0 + 0.27, y1, 1.11):
            e2, n2 = (e, n) + county.uniform(-0.21, 0.21, 2)
            if not beds.contains(Point(e2, n2)):
                continue
            z = site.ground_height(field, e2, n2)
            h = float(county.uniform(0.24, 0.58))
            site.orb(
                parts,
                (e2, n2, z + h * 0.68),
                (h * 1.04, h * 0.91, h * 0.72),
                (92 + count % 4 * 5, 106 + count % 5 * 4, 68),
            )
            count += 1
    return count


def fountain_masonry(parts, field, row):
    n0, n1 = row["walls_n_m"]
    cap = row["wall_cap_y_m"]
    walls = [box(x0, n0, x1, n1) for x0, x1 in row["wall_spans_e_m"]]
    piers = []
    for x, n, top in row["pylons"]:
        pier = box(x - 0.38, n - 0.39, x + 0.38, n + 0.39)
        piers.append(pier)
        for w, low, hi, tint in (
            (0.64, 0.00, 0.06, METAL),
            (0.54, 0.06, 0.52, (176, 190, 178)),
            (0.62, 0.52, 0.58, METAL),
            (0.56, 0.58, 0.63, (64, 69, 62)),
        ):
            site.flat_box(parts, x, n, w, w, top + low, top + hi, tint)

        posts = [(dx, dn) for dx in (-0.28, 0.28) for dn in (-0.28, 0.28)]
        posts += [(-0.278, 0), (0.278, 0), (0, -0.278), (0, 0.278)]
        for dx, dn in posts:
            site.flat_box(
                parts, x + dx, n + dn, 0.034, 0.034, top + 0.05, top + 0.54, METAL
            )
        ring = box(x - 0.286, n - 0.286, x + 0.286, n + 0.286).difference(
            box(x - 0.264, n - 0.264, x + 0.264, n + 0.264)
        )
        site.solid(parts, ring, top + 0.405, top + 0.424, METAL)

    vertices, faces, colors = [], [], []

    def joint(x0, x1, n, low, high, color):
        start = len(vertices)
        vertices.extend([(x0, low, -n), (x0, high, -n), (x1, high, -n), (x1, low, -n)])
        faces.extend([(start, start + 1, start + 2), (start, start + 2, start + 3)])
        colors.extend([(*color, 255)] * 4)

    for plan, top in zip(
        [*walls, *piers],
        [cap] * len(walls) + [p[2] for p in row["pylons"]],
        strict=True,
    ):
        x0, y0, x1, y1 = plan.bounds
        bottom = (
            min(site.ground_height(field, e, n) for e, n in plan.exterior.coords) - 0.14
        )
        site.solid(parts, plan, bottom, top - 0.095, BRICK)
        site.solid(
            parts, plan.buffer(0.034, join_style="mitre"), top - 0.095, top, COPING
        )

        for course, z in enumerate(np.arange(top - 0.18, bottom + 0.02, -0.078)):
            joint(x0, x1, y1 + 0.003, z, z + 0.006, (165, 127, 107))
            for x in np.arange(x0 + 0.125 + (course % 2) * 0.108, x1 - 0.04, 0.216):
                joint(x, x + 0.006, y1 + 0.003, z - 0.072, z, (161, 126, 107))
    mortar = trimesh.Trimesh(vertices, faces, process=False)
    mortar.visual.vertex_colors = colors
    parts.append(mortar)
    return [*walls, *piers]


def basalt_piece(parts, x, n, length, width, bottom, top, angle, i):
    rng = np.random.default_rng(i + 89)
    degrees = np.arange(6) * np.pi / 3 + 0.26
    scale = rng.uniform(0.9, 1.04, len(degrees))
    uv = (
        np.column_stack(
            (np.cos(degrees) * length * 0.58, np.sin(degrees) * width * 0.59)
        )
        * scale[:, None]
    )
    theta = np.deg2rad(angle)
    spin = np.array([[np.cos(theta), np.sin(theta)], [-np.sin(theta), np.cos(theta)]])
    ring = uv @ spin + [x, n]
    peak = top + rng.uniform(-0.040, 0.027, len(degrees))
    vertices = []
    for size, rises in (
        (0.93, np.full(6, bottom)),
        (1.0, peak - (top - bottom) * 0.12),
        (0.84, peak),
    ):
        contour = (ring - [x, n]) * size + [x, n]
        vertices.extend(
            (e, z, -north) for (e, north), z in zip(contour, rises, strict=True)
        )
    stone = trimesh.convex.convex_hull(vertices)
    lightness = np.clip(stone.face_normals[:, 1], 0, 1)
    tone = np.asarray(
        [(92, 90, 82), (108, 102, 89), (82, 84, 79), (112, 107, 94)][i % 4]
    )
    colors = np.column_stack(
        (tone + lightness[:, None] * [28, 26, 20], np.full(len(stone.faces), 255))
    )
    stone.visual.face_colors = colors.astype(np.uint8)
    # Split vertices at the visible facets so that the basalt keeps its planar sections.
    stone.unmerge_vertices()
    stone.visual.vertex_colors = np.repeat(colors.astype(np.uint8), 3, axis=0)
    parts.append(stone)
    low, high = stone.bounds
    return box(low[0], -high[2], high[0], -low[2])


def basalt_fountain(parts, water, field, pool, row):
    level = row["water_y_m"]
    control = 0
    for e, n, w, d, top in row["back_stones"]:
        basalt_piece(parts, e, n, w, d, level - 0.20, top, 0, control)
        control += 1
    for e, n, w, d, bottom, top, angle in [*row["cascade_stones"], *row["capstones"]]:
        basalt_piece(parts, e, n, w, d, bottom, top, angle, control)
        control += 1
    # The three masonry ledges tie the broad capstones into the column heads.
    for e, n, w, d, bottom, _, angle in row["capstones"]:
        shelf = translate(
            rotate(box(-w * 0.52, -d * 0.48, w * 0.52, d * 0.48), angle, origin=(0, 0)),
            e,
            n + 0.13,
        )
        site.solid(parts, shelf, bottom - 0.15, bottom + 0.018, COPING)
    standing = basalt_piece(parts, *row["standing_column"], control)
    control += 1
    a, b = map(np.asarray, row["inclined_stone_enu_y_m"])
    site.cylinder_between(parts, a, b, 0.255, (76, 78, 74), sides=5)
    seats = []
    for e, n, w, depth, rise, angle in row["seats"]:
        outline = translate(
            rotate(box(-w / 2, -depth / 2, w / 2, depth / 2), angle, origin=(0, 0)),
            e,
            n,
        )
        z = min(
            site.ground_height(field, x, y) + 0.12 for x, y in outline.exterior.coords
        )
        basalt_piece(parts, e, n, w, depth, z - 0.015, z + rise, angle, control)
        control += 1
        seats.append(outline.envelope)

    for mesh in site.landscape.geometry.sections(pool):
        site.landscape.top_surface(
            water, mesh, lambda e, n: level, (52, 73, 60), cell=0.35
        )
    site.solid(parts, pool, level - 0.32, level - 0.19, (69, 73, 63))
    points = np.asarray(row["water_cascade"])
    # Narrow continuous sheets carry an estimated flow over the stepped columns.
    for offset, width, tone in (
        (-0.16, 0.055, (157, 176, 162)),
        (0.0, 0.072, (126, 151, 138)),
        (0.14, 0.042, (167, 187, 172)),
    ):
        verts = []
        for e, n, z in points:
            verts.extend(
                [
                    (e + offset - width, z, -n - 0.016),
                    (e + offset + width, z, -n - 0.016),
                ]
            )
        faces = []
        for j in range(0, len(verts) - 2, 2):
            faces.extend(((j, j + 1, j + 2), (j + 1, j + 3, j + 2)))
        ribbon = trimesh.Trimesh(verts, faces, process=False)
        ribbon.visual.vertex_colors = (*tone, 255)
        water.append(ribbon)
    return [pool.envelope, standing, *seats], control + 1


def fountain_terrain(parts, field, row, pool):
    config = site.read(site.scene / "presentation.json")
    foundation = site.scene / config["landcover_l2"]["url"]
    assert site.pin(foundation) == row["source_foundation_sha256"]
    grade = row["water_y_m"] - 0.055
    cells = row["trim_cells_enu_m"]
    region = unary_union([box(e, n, e + 5, n + 5) for e, n in cells])
    assert region.buffer(-0.80).covers(pool)
    midblock.museum.grade_cells(
        parts, field, foundation, cells, pool, lambda e, n: grade
    )
    return region


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", required=True, type=Path)
    parser.add_argument("--audit", required=True, type=Path)
    args = parser.parse_args()
    metadata = site.root / "data/metadata"
    spec = site.read(metadata / "east-fifteenth-hayward.json")
    manifest, field, graph = east.pinned_site(site.scene, spec)
    buildings, previous = east.build_blockers(
        site.scene, spec, manifest, box(*spec["extent"])
    )
    prior = nearby_surfaces(metadata)
    ground, detail, planting = [], [], []
    fountain = spec["src_basalt_fountain"]
    pool = Polygon(fountain["pool_outline_enu_m"])
    assert pool.is_valid and pool.disjoint(buildings) and pool.disjoint(prior)
    local_terrain, basin, wall_mesh, water = [], [], [], []
    region = fountain_terrain(local_terrain, field, fountain, pool)
    paved, beds, areas = paving(ground, field, spec, buildings, prior, pool)
    blockers = tables_and_lamps(detail, field, spec) + powell(detail, field, spec)
    assert len(blockers) <= 16
    wall_boxes = fountain_masonry(wall_mesh, field, fountain)
    basin_boxes, basalt_count = basalt_fountain(basin, water, field, pool, fountain)
    visible = unary_union([*wall_boxes, *basin_boxes])
    clearance = LineString(fountain["street_clearance_enu_m"]).distance(visible)
    assert clearance > 0.51 and visible.disjoint(buildings)
    blockers.extend([*wall_boxes, *basin_boxes])

    trees = [
        row
        for row in spec["trees"]
        if buildings.distance(Point(*row["position_enu_m"])) > 0.34
    ]
    shrubs = plantings(planting, field, beds, trees)
    straub = site.read(metadata / "central-campus-greens-review.json")["zones"][
        "straub"
    ]
    trunks = [
        Point(*row["position_enu_m"]).buffer(0.20) for row in [*trees, *straub["trees"]]
    ]
    edges, lengths = west.check_routes(
        graph,
        spec["routes"],
        paved.union(prior),
        buildings.union(previous).union(unary_union([*blockers, *trunks])),
    )
    padded = unary_union(
        [
            item.buffer(0.501, join_style=2)
            for item in [*blockers, *getattr(previous, "geoms", [previous])]
        ]
    )
    for branch in spec["routes"]:
        points = [branch["anchor_enu_m"], *branch["points_enu_m"]]
        if "end_enu_m" in branch:
            points.append(branch["end_enu_m"])
        line = LineString(points)
        assert not line.intersects(padded), line.intersection(padded).wkt
    args.stage.mkdir(parents=True, exist_ok=True)
    glb = args.stage / "site.glb"
    faces = site.export(
        glb,
        (GROUND, ground, "landscape-surface"),
        (DETAIL, detail, "landscape-detail"),
        (PLANT, planting, "landscape-vegetation"),
        (TERRAIN, local_terrain, "landscape-surface"),
        (FOUNTAIN, basin, "landscape-detail"),
        (WALLS, wall_mesh, "landscape-detail"),
        (WATER, water, "landscape-surface"),
        surface_layer=GROUND,
    )
    pins = spec["pins"]
    bounds = [
        [-308, -267, -220, -223],
        [-221, -268, -132, -222],
        [-133, -268, -44, -222],
        [-45, -278, 43, -220],
        [42, -288, 79, -222],
    ]
    descriptor = args.stage / "site.json"
    site.fairmount.write_json(
        descriptor,
        dict(
            source_presentation_sha256=pins["presentation"],
            source_base_model_sha256=pins["model"],
            source_heightfield_sha256=pins["heightfield"],
            source_navigation_sha256=pins["navigation"],
            ground_node=TERRAIN,
            terrain_grid_cut=dict(
                cells_enu_m=fountain["trim_cells_enu_m"],
                source_foundation_sha256=fountain["source_foundation_sha256"],
            ),
            url=f"{PACKAGE}/site.glb",
            sha256=site.pin(glb),
            buildings=[],
            context_trees=spec["clear_context_trees"],
            walkable_ground=dict(paths=spec["routes"], bounds_enu_m=bounds),
            closed_site_boxes_enu_m=[
                [round(v, 4) for v in shape.bounds] for shape in blockers
            ],
        ),
        compact=True,
    )
    audit = dict(
        road_m2=areas[0],
        fountain=dict(
            pool_m2=round(pool.area, 3),
            wall_length_m=round(
                sum(x1 - x0 for x0, x1 in fountain["wall_spans_e_m"]), 3
            ),
            water_y_m=fountain["water_y_m"],
            basalt_parts=basalt_count,
            cut_cells=len(fountain["trim_cells_enu_m"]),
            cut_area_m2=region.area,
            clearance_m=round(clearance, 3),
        ),
        plaza_pavers_m2=areas[1],
        planted_m2=areas[2],
        trees=[row["tree_id"] for row in trees],
        shrubs=shrubs,
        bench_count=len(spec["bench"]),
        lamp_count=len(spec["lamp"]),
        flag_count=len(spec["flags"]),
        fence_m=round(LineString(spec["gate"]).length, 2),
        route_edges=edges,
        route_lengths_m=lengths,
        faces=faces,
        asset_sha256=site.pin(glb),
        descriptor_sha256=site.pin(descriptor),
    )
    site.fairmount.write_json(args.audit, audit)
    print(audit)


if __name__ == "__main__":
    main()
