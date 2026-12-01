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
STAIR_FIXTURES = "src-north-stair-fixtures"
WEST_FIXTURES = "src-west-approach-fixtures"
WEST_PLANTS = "src-west-approach-planting"
BIKE_ROOFS = "src-bike-shelter-roofs"
BIKE_SUPPORTS = "src-bike-shelter-supports"
BIKE_RACKS = "src-bike-parking-racks"
EAST_GARDEN_WALLS = "src-east-garden-masonry"
EAST_GARDEN_PLANTS = "src-east-garden-planting"
EAST_ENTRANCE_TREE = "src-east-entrance-tree"
PORCH_FACADE = "src-north-porch-facade"
PORCH_CANOPY = "src-north-porch-canopy"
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


def paving(ground, field, spec, buildings, prior, local_cut, promenade_cut):
    road = east.band(spec["west_road"]).difference(buildings)
    approach = west.surface(spec["west_paving"]).difference(buildings.union(local_cut))
    source_plaza = Polygon(spec["promenade"]).buffer(0).difference(buildings)
    original_beds = bed_borders(spec["bed_bounds"]).intersection(source_plaza)
    plaza = source_plaza.difference(promenade_cut)
    bed_area = original_beds.difference(promenade_cut)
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
    return paved, original_beds, [round(s.area, 2) for s in (road, pavers, bed_area)]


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


def plantings(parts, field, beds, trees, exclusion):
    for i, tree in enumerate(trees):
        site.canopy(parts, field, tree, i)
    county = np.random.default_rng(1530)
    x0, y0, x1, y1 = beds.bounds
    count, omitted = 0, 0
    for e in np.arange(x0 + 0.23, x1, 1.17):
        for n in np.arange(y0 + 0.27, y1, 1.11):
            e2, n2 = (e, n) + county.uniform(-0.21, 0.21, 2)
            position = Point(e2, n2)
            if not beds.contains(position):
                continue
            h = float(county.uniform(0.24, 0.58))
            if exclusion.distance(position) <= h * 1.04:
                omitted += 1
            else:
                z = site.ground_height(field, e2, n2)
                site.orb(
                    parts,
                    (e2, n2, z + h * 0.68),
                    (h * 1.04, h * 0.91, h * 0.72),
                    (92 + count % 4 * 5, 106 + count % 5 * 4, 68),
                )
            # Retain the original random sequence and color index outside the cut.
            count += 1
    return count - omitted, omitted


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


def stairs_and_terrace(ground, fixtures, field, row, buildings, fountain):
    landing, terrace = (
        Polygon(row[key]) for key in ("east_landing_enu_m", "terrace_enu_m")
    )
    surfaces, blockers = [landing, terrace], []
    levels = [row["flights"][1]["high_y_m"], row["flights"][0]["high_y_m"]]
    step_tint, rail_tint = (176, 170, 155), (121, 132, 124)

    def concrete(plan, height):
        bottom = min(site.ground_height(field, *p) for p in plan.exterior.coords)
        site.solid(ground, plan, min(bottom, height) - 0.08, height, step_tint)

    for plan, level in zip(surfaces, levels, strict=True):
        concrete(plan, level)

    for flight in row["flights"]:
        start = np.asarray(flight["start_enu_m"])
        axis = np.asarray(flight["direction_enu"])
        lateral = np.array([-axis[1], axis[0]])
        run, count = flight["run_m"], flight["risers"]
        left = flight["left_m"]
        low, high = flight["low_y_m"], flight["high_y_m"]
        right0, right1 = flight["right_m"]
        edges = np.linspace(0, run, count + 1)

        def xy(along, offset):
            return start + axis * along + lateral * offset

        def outline(a, b, r0, r1):
            return Polygon([xy(a, -left), xy(a, r0), xy(b, r1), xy(b, -left)])

        for index, (along0, along1) in enumerate(
            zip(edges[:-1], edges[1:], strict=True)
        ):
            # The east lower tread noses also turn toward the open side.
            right = right1 + (right0 - right1) * (1 - index / (count - 1))
            tread = outline(along0, along1, right, right)
            concrete(tread, low + (high - low) * ((index + 1) / count))
            surfaces.append(tread)

        taper = flight["toe_taper_m"]
        if taper > 0:
            lip = outline(-taper, 0, right0, right0)

            def taper_height(e, n):
                along = np.dot(np.array([e, n]) - start, axis)
                original = site.ground_height(field, e, n) + 0.138
                # Keep the toe above the cross slope at the outside edge.
                toe = max(low, original - 0.075)
                return original + (toe - original) * np.clip(1 + along / taper, 0, 1)

            site.landscape.top_surface(ground, lip, taper_height, step_tint, cell=0.24)
            surfaces.append(lip)

        for offset in flight["rail_offsets_m"]:
            height = row["rail_height_m"]
            nose = -0.11
            end = run + 0.14
            a, b = xy(nose, offset), xy(end, offset)
            landings = (
                ((*a, low + height), (*xy(0, offset), low + height)),
                ((*xy(run, offset), high + height), (*b, high + height)),
            )
            for rail_start, rail_end in ((landings[0][1], landings[1][0]), *landings):
                site.cylinder_between(fixtures, rail_start, rail_end, 0.023, rail_tint)
            for along, base, upper in (
                (nose, low, low),
                (
                    run * 0.49,
                    (low + high) / 2 + (high - low) / count,
                    low + 0.49 * (high - low),
                ),
                (end, high, high),
            ):
                x, n = xy(along, offset)
                site.cylinder_between(
                    fixtures,
                    (x, n, base - 0.045),
                    (x, n, upper + height),
                    0.022,
                    rail_tint,
                )
            blockers.append(LineString([a, b]).buffer(0.029, cap_style="flat"))

    piers = fountain_masonry(
        fixtures,
        field,
        {
            "wall_spans_e_m": [],
            "walls_n_m": [0, 0],
            "wall_cap_y_m": 0,
            "pylons": row["pylons"],
        },
    )
    blockers.extend(piers)
    covered = unary_union(surfaces)
    assert (
        covered.is_valid and covered.disjoint(buildings) and covered.disjoint(fountain)
    )
    return (
        covered,
        blockers,
        {
            "risers": [flight["risers"] for flight in row["flights"]],
            "rises_m": [
                round(flight["high_y_m"] - flight["low_y_m"], 3)
                for flight in row["flights"]
            ],
            "landing_area_m2": round(landing.area, 3),
            "terrace_area_m2": round(terrace.area, 3),
            "rail_runs": sum(
                len(flight["rail_offsets_m"]) for flight in row["flights"]
            ),
            "lantern_piers": len(piers),
        },
    )


def entrance_name_sign(parts, row, soil):
    center = np.asarray(row["position_enu_m"])
    front = np.asarray(row["face_enu"], dtype=float)
    front /= np.linalg.norm(front)
    axis = np.array([-front[1], front[0]])
    w, h = row["panel_m"]
    low = soil(*center) + row["bottom_above_soil_m"]
    enamel, lettering = (42, 65, 53), (225, 222, 199)

    def plan(offset, width, depth):
        at = center + offset * axis
        return Polygon(
            [
                at + u * width * axis + v * depth * front
                for u, v in ((-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5))
            ]
        )

    outline = plan(0, w, 0.068)
    site.solid(parts, outline, low, low + h, enamel)
    for side in (-1, 1):
        site.solid(
            parts,
            plan(side * w * 0.47, 0.055, 0.105),
            low - 0.27,
            low + h + 0.025,
            enamel,
        )

    def point(dx, dz, base):
        return (*(center + axis * dx + front * 0.039), low + base + dz)

    for title, bottom, width, text_height in (
        ("STUDENT", 0.235, 0.077, 0.089),
        ("RECREATION CENTER", 0.105, 0.060, 0.082),
    ):
        site.text_strokes(
            parts,
            title,
            lambda x, y: point(x, y, bottom),
            width,
            text_height,
            lettering,
        )
    seal = center + front * 0.035
    site.cylinder_between(
        parts,
        (*seal, low + 0.432),
        (*(seal + front * 0.008), low + 0.432),
        0.041,
        (178, 175, 147),
        sides=24,
    )
    return outline


def west_sloped_approach(ground, fixtures, plants, field, row, buildings, terrace):
    original_bed = Polygon(row["south_bed_enu_m"])
    bed = original_bed.difference(buildings.buffer(0.06))
    outline = row["outline_enu_m"]
    plan = Polygon(outline).difference(bed.union(terrace))
    assert plan.is_valid and bed.is_valid and plan.disjoint(buildings)
    assert plan.boundary.intersection(terrace.boundary).length >= 2.7
    east, level = np.asarray(row["profile_east_y_m"]).T
    exposed_edge = LineString([*outline[9:], outline[0]])

    def profile(e):
        return float(np.interp(e, east, level))

    def pavement(e, n):
        old_surface = site.ground_height(field, e, n) + 0.138
        entrance = np.clip((-251.85 - n) / 2.6, 0, 1) if e < -256.76 else 1
        shoulder = min(1, Point(e, n).distance(exposed_edge) / 1.12)
        return old_surface + min(entrance, shoulder) * (profile(e) - old_surface)

    def soil(e, n):
        return max(profile(e) + 0.09, site.ground_height(field, e, n) + 0.055)

    site.landscape.top_surface(ground, plan, pavement, CONCRETE, cell=0.42)
    site.landscape.top_surface(plants, bed, soil, (113, 100, 72), cell=0.39)
    barriers = fountain_masonry(fixtures, field, row["retaining_wall"])

    # Use low concrete edging at the sign bulb and brick at the raised inner bed.
    boundary = row["south_bed_enu_m"][:15]
    for index, (a, b) in enumerate(zip(boundary[:-1], boundary[1:], strict=True)):
        curb = LineString([a, b]).buffer(0.105, cap_style="flat")
        mid = np.mean([a, b], axis=0)
        y = soil(*mid)
        low = min(site.ground_height(field, *a), site.ground_height(field, *b)) - 0.07
        if index < 8:
            site.solid(fixtures, curb, low, y + 0.11, COPING)
        else:
            site.solid(fixtures, curb, low, y + 0.15, BRICK)
            site.solid(fixtures, curb.buffer(0.022), y + 0.15, y + 0.22, COPING)

    palette = ((78, 110, 56), (99, 121, 62), (127, 142, 68), (69, 100, 54))
    rng = np.random.default_rng(1432)
    for i, (e, n, height) in enumerate(row["plants"]):
        assert bed.covers(Point(e, n))
        z = soil(e, n)
        site.orb(
            plants,
            (e, n, z + height * 0.59),
            (height * 0.62, height * 0.53, height * 0.58),
            palette[i % 4],
        )
        for _ in range(4):
            dx, dn = rng.uniform(-0.22, 0.22, 2)
            site.orb(
                plants,
                (e + dx, n + dn, z + height * 0.70),
                (0.27, 0.22, height * 0.38),
                palette[(i + 1) % 4],
            )

    flower_count = 0
    flower_colors = ((151, 63, 119), (99, 72, 152), (225, 215, 192))
    for e in np.arange(-253.88, -250.68, 0.29):
        for n in np.arange(-259.70, -257.94, 0.22):
            x, y = np.array([e, n]) + rng.uniform(-0.075, 0.075, 2)
            if bed.boundary.distance(Point(x, y)) < 0.18 or not bed.covers(Point(x, y)):
                continue
            site.orb(
                plants,
                (x, y, soil(x, y) + 0.064),
                (0.105, 0.096, 0.080),
                flower_colors[flower_count % len(flower_colors)],
                subdivisions=0,
            )
            flower_count += 1
    posts = []
    for e, n in row["chain_posts_enu_m"]:
        base = soil(e, n)
        post = Point(e, n).buffer(0.038, quad_segs=4)
        assert bed.covers(post)
        site.solid(fixtures, post, base - 0.015, base + 0.31, COPING)
        posts.append((e, n, base + 0.247))
        barriers.append(post)
    for a, b in zip(posts[:-1], posts[1:], strict=True):
        mid = (np.asarray(a) + b) / 2
        mid[2] -= 0.092
        site.cylinder_between(fixtures, a, mid, 0.008, METAL, sides=7)
        site.cylinder_between(fixtures, mid, b, 0.008, METAL, sides=7)

    sign = entrance_name_sign(fixtures, row["name_sign"], soil)
    assert bed.covers(sign)
    barriers.append(sign)
    return (
        plan,
        bed,
        barriers,
        {
            "walk_area_m2": round(plan.area, 3),
            "bed_area_m2": round(bed.area, 3),
            "mixed_shrub_groups": len(row["plants"]),
            "flower_clusters": flower_count,
            "chain_posts": len(posts),
            "brick_wall_m": round(
                sum(b - a for a, b in row["retaining_wall"]["wall_spans_e_m"]), 3
            ),
            "lantern_piers": len(row["retaining_wall"]["pylons"]),
        },
    )


def bike_hoop(parts, height, e, n, color):
    floor = height(e, n)
    half = 0.292
    bends = [(e - half, n, floor - 0.018)]
    bends.extend(
        (e + half * np.cos(t), n, floor + 0.55 + half * np.sin(t))
        for t in np.linspace(np.pi, 0, 11)
    )
    bends.append((e + half, n, floor - 0.018))
    for a, b in zip(bends[:-1], bends[1:], strict=True):
        site.cylinder_between(parts, a, b, 0.022, color, sides=8)
    return box(e - half - 0.024, n - 0.027, e + half + 0.024, n + 0.027)


def bike_shelter(roof_parts, frame, height, row, supports_n):
    e, n = row["center_enu_m"]
    half = row["roof_width_m"] / 2
    depth = row["roof_length_m"] / 2
    n0, n1 = n - depth, n + depth
    eave = height(e, n) + row["eave_above_paving_m"]
    bronze, frame_tint = (103, 93, 79), (164, 158, 143)

    def roof_y(dx):
        return eave + row["barrel_rise_m"] * (1 - (dx / half) ** 2)

    offsets = np.linspace(-half, half, 17)
    vertices = [(e + dx, roof_y(dx), -edge) for dx in offsets for edge in (n0, n1)]
    facets = [
        (a, b, c)
        for i in range(len(offsets) - 1)
        for a, b, c in (
            (2 * i, 2 * i + 2, 2 * i + 1),
            (2 * i + 1, 2 * i + 2, 2 * i + 3),
        )
    ]
    upper = trimesh.Trimesh(vertices, facets, process=False)
    assert np.all(upper.face_normals[:, 1] > 0)
    upper.visual.vertex_colors = [*bronze, 255]
    soffit = upper.copy()
    soffit.invert()
    soffit.apply_translation([0, -0.052, 0])
    soffit.visual.vertex_colors = [*frame_tint, 255]
    roof_parts.extend((upper, soffit))
    for dx in offsets:
        y = roof_y(dx)
        site.cylinder_between(
            roof_parts, (e + dx, n0, y), (e + dx, n1, y), 0.019, (115, 103, 88), sides=7
        )
    for x in (e - half, e + half):
        site.cylinder_between(
            roof_parts,
            (x, n0, eave - 0.027),
            (x, n1, eave - 0.027),
            0.044,
            bronze,
            sides=8,
        )
    for north in (n0, n1, *(n + dn for dn in supports_n)):
        for a, b in zip(offsets[:-1], offsets[1:], strict=True):
            site.cylinder_between(
                frame,
                (e + a, north, roof_y(a) - 0.061),
                (e + b, north, roof_y(b) - 0.061),
                0.032,
                frame_tint,
                sides=8,
            )

    # The column heads carry a triangulated longitudinal spine.
    chord = eave - 0.22
    site.cylinder_between(
        frame, (e, n0 + 0.12, chord), (e, n1 - 0.12, chord), 0.046, frame_tint, sides=9
    )
    bays = np.linspace(n0 + 0.12, n1 - 0.12, 7)
    ridge = roof_y(0) - 0.082
    for a, b in zip(bays[:-1], bays[1:], strict=True):
        top = (e, (a + b) / 2, ridge)
        for end in (a, b):
            site.cylinder_between(
                frame, (e, end, chord), top, 0.026, frame_tint, sides=8
            )

    foot_boxes = []
    for north in (n + dn for dn in supports_n):
        foot = height(e, north)
        head = eave - 0.22
        site.cylinder_between(
            frame,
            (e, north, foot - 0.022),
            (e, north, head),
            0.147,
            (153, 145, 127),
            sides=16,
        )
        site.cylinder_between(
            frame,
            (e, north, head - 0.064),
            (e, north, head + 0.035),
            0.169,
            frame_tint,
            sides=12,
        )
        for dx in offsets[::2]:
            site.cylinder_between(
                frame,
                (e, north, head),
                (e + dx, north, roof_y(dx) - 0.087),
                0.029,
                frame_tint,
                sides=8,
            )
        foot_boxes.append(box(e - 0.151, north - 0.151, e + 0.151, north + 0.151))
    return foot_boxes


def north_bike_parking(ground, roofs, supports, racks, field, row, buildings):
    apron = Polygon(row["apron_enu_m"])
    assert apron.is_valid and apron.disjoint(buildings)

    def grade(e, n):
        return site.ground_height(field, e, n) + 0.138

    site.landscape.top_surface(ground, apron, grade, (173, 168, 154), cell=0.58)
    blockers, roof_area, covered_racks = [], 0, 0
    for shelter in row["shelters"]:
        e, n = shelter["center_enu_m"]
        roof_area += shelter["roof_width_m"] * shelter["roof_length_m"]
        blockers.extend(
            bike_shelter(roofs, supports, grade, shelter, row["column_north_offsets_m"])
        )
        for dx in row["covered_rack_east_offsets_m"]:
            for dn in row["covered_rack_north_offsets_m"]:
                blockers.append(
                    bike_hoop(racks, grade, e + dx, n + dn, (123, 128, 121))
                )
                covered_racks += 1
    for e, n in row["uncovered_racks_enu_m"]:
        blockers.append(bike_hoop(racks, grade, e, n, (63, 82, 70)))
    assert all(apron.covers(shape) for shape in blockers)
    return (
        apron,
        blockers,
        {
            "shelters": len(row["shelters"]),
            "roof_plan_area_m2": round(roof_area, 3),
            "apron_area_m2": round(apron.area, 3),
            "columns": len(row["shelters"]) * len(row["column_north_offsets_m"]),
            "covered_hoops": covered_racks,
            "uncovered_hoops": len(row["uncovered_racks_enu_m"]),
        },
    )


def east_entrance_tree(parts, row, root):
    e, n = row["position_enu_m"]
    height = row["height_m"]
    wood = (107, 87, 62)
    root_collar = (e, n, root)
    fork = (e - 0.06, n + 0.06, root + height * 0.42)
    site.cylinder_between(parts, root_collar, fork, 0.104, wood, sides=10)
    for x, y, top in ((-0.63, -0.28, 0.73), (0.81, 0.34, 0.72), (0.04, -0.54, 0.79)):
        site.cylinder_between(
            parts, fork, (e + x, n + y, root + height * top), 0.055, wood, sides=8
        )
    for dx, dn, z, rx, rn, ry, color in (
        (-0.72, 0.36, 0.77, 1.17, 1.03, 0.92, (113, 139, 61)),
        (0.69, 0.46, 0.77, 1.20, 1.02, 0.90, (126, 145, 61)),
        (0.87, -0.59, 0.76, 1.07, 1.01, 0.95, (115, 136, 63)),
        (-0.77, -0.62, 0.74, 1.07, 1.01, 0.86, (99, 125, 65)),
        (0.03, -0.11, 0.85, 1.28, 1.04, 0.75, (139, 150, 65)),
        (0.15, 0.22, 0.68, 0.87, 0.80, 0.71, (100, 120, 58)),
    ):
        site.orb(parts, (e + dx, n + dn, root + height * z), (rx, rn, ry), color)
    return Point(e, n).buffer(0.113, quad_segs=4)


def east_stair_garden(ground, masonry, plants, tree, field, row, buildings, stairs):
    beds = [Polygon(item["outline_enu_m"]) for item in row["beds"]]
    levels = [item["soil_y_m"] for item in row["beds"]]
    planting = unary_union(beds)
    apron = Polygon(row["apron_enu_m"]).difference(planting.union(stairs))
    assert apron.is_valid and planting.disjoint(buildings) and apron.disjoint(buildings)
    assert planting.intersection(stairs).area < 0.0001

    def paving_height(e, n):
        return site.ground_height(field, e, n) + 0.138

    site.landscape.top_surface(ground, apron, paving_height, CONCRETE, cell=0.44)
    for e in (-213.05, -209.93, -205.48, -202.12):
        joint = LineString([(e, -251.92), (e + 0.06, -259.2)]).buffer(0.009)
        line = apron.intersection(joint)
        site.landscape.top_surface(
            masonry,
            line,
            lambda e, n: paving_height(e, n) + 0.003,
            (152, 148, 136),
            cell=0.64,
        )
    for shape, y in zip(beds, levels, strict=True):
        bottom = min(site.ground_height(field, *p) for p in shape.exterior.coords)
        site.solid(plants, shape, bottom - 0.10, y, (111, 102, 72))

    blockers = []
    for west, east, n, cap in row["north_walls"]:
        blockers.extend(
            fountain_masonry(
                masonry,
                field,
                {
                    "wall_spans_e_m": [[west, east]],
                    "walls_n_m": [n - 0.154, n + 0.154],
                    "wall_cap_y_m": cap,
                    "pylons": [],
                },
            )
        )
    for a, b, cap in row["returns"]:
        rim = LineString([a, b]).buffer(0.142, cap_style="flat")
        subgrade = min(site.ground_height(field, *point) for point in (a, b)) - 0.12
        site.solid(masonry, rim, subgrade, cap - 0.092, BRICK)
        site.solid(
            masonry, rim.buffer(0.026, join_style="mitre"), cap - 0.092, cap, COPING
        )
        blockers.append(rim)

    colors = [(83, 111, 64), (99, 127, 69), (114, 136, 70), (74, 102, 67)]
    for index, (bed, e, n, h) in enumerate(row["shrub_groups"]):
        assert beds[bed].contains(Point(e, n))
        z = levels[bed]
        site.orb(
            plants,
            (e, n, z + 0.55 * h),
            (0.72 * h, 0.52 * h, 0.58 * h),
            colors[index % 4],
        )
        for dx, dn in ((0.23, -0.12), (-0.19, -0.15), (0.04, 0.22)):
            site.orb(
                plants,
                (e + dx * h, n + dn * h, z + 0.72 * h),
                (0.39 * h, 0.33 * h, 0.41 * h),
                colors[(index + 1) % 4],
            )
        if index in (2, 4, 8, 12, 15, 20):
            site.orb(
                plants,
                (e + 0.13, n + 0.06, z + h),
                (0.115, 0.10, 0.084),
                (143, 106, 148),
                subdivisions=0,
            )
    cover_count = 0
    rng = np.random.default_rng(1508)
    for shape, soil in zip(beds, levels, strict=True):
        interior = shape.buffer(-0.22)
        e0, n0, e1, n1 = interior.bounds
        for e in np.arange(e0 + 0.15, e1, 0.57):
            for n in np.arange(n0 + 0.15, n1, 0.64):
                x, y = np.array([e, n]) + rng.uniform(-0.11, 0.11, 2)
                if not interior.contains(Point(x, y)):
                    continue
                size = float(rng.uniform(0.13, 0.25))
                site.orb(
                    plants,
                    (x, y, soil + 0.07),
                    (size, size * 0.78, size * 0.59),
                    colors[cover_count % len(colors)],
                    subdivisions=0,
                )
                cover_count += 1

    trunk = east_entrance_tree(tree, row["tree"], levels[2])
    assert beds[2].covers(trunk)
    sign = entrance_name_sign(masonry, row["name_sign"], lambda e, n: levels[1])
    assert beds[1].covers(sign)
    blockers.extend((trunk, sign))
    return (
        apron,
        planting,
        blockers,
        {
            "paved_apron_m2": round(apron.area, 3),
            "bed_areas_m2": [round(shape.area, 3) for shape in beds],
            "wall_length_m": round(
                sum(b - a for a, b, _, _ in row["north_walls"])
                + sum(LineString([a, b]).length for a, b, _ in row["returns"]),
                3,
            ),
            "plant_groups": len(row["shrub_groups"]),
            "groundcover_groups": cover_count,
            "tree_height_m": row["tree"]["height_m"],
            "name_sign": True,
        },
    )


def porch_route_coverage(spec):
    row = spec["src_north_porch"]
    apron = Polygon(row["apron_enu_m"])
    terrace = Polygon(spec["src_north_stairs"]["terrace_enu_m"])
    west_e, south, east_e, _ = apron.bounds
    # Free pins beyond the new apron still connect to the original network.
    # The short terrace reach keeps all three new approach nodes on paving.
    linked_terrace = terrace.intersection(
        box(west_e, south, east_e, row["attachment_limit_n_m"])
    )
    return apron.union(linked_terrace)


def north_porch(
    ground, facade, canopy, terrain, field, row, fountain, buildings, terrace
):
    plan = Polygon(row["apron_enu_m"])
    apron = plan.difference(terrace)
    west_e, east_e = row["facade_e_m"]
    north = row["front_n_m"]
    rear_west, rear_east = row["rear_n_m"]
    threshold = row["threshold_y_m"]
    tower_top = row["tower_top_y_m"]
    grade_start = row["grade_starts_n_m"]
    terrace_height = row["terrace_y_m"]
    frame = (59, 57, 53)
    glass = [(77, 96, 100), (92, 108, 109), (105, 120, 121)]
    metal = (131, 131, 117)
    assert apron.is_valid and apron.disjoint(buildings)
    assert plan.intersection(terrace.boundary).length > 6

    def height(e, n):
        fraction = np.clip((grade_start - n) / (grade_start - north), 0, 1)
        return terrace_height + fraction * (threshold - terrace_height)

    seams = unary_union(
        [box(e - 0.009, -264, e + 0.009, -261) for e in (-231.35, -229.70, -228.05)]
        + [box(-234, n - 0.009, -226, n + 0.009) for n in (-262.32, -263.21)]
    ).intersection(apron)
    sill = apron.intersection(box(west_e, north - 0.04, east_e, north + 0.075))
    for shape, tint in (
        (apron.difference(sill.union(seams)), (176, 170, 155)),
        (seams.difference(sill), (139, 132, 120)),
        (sill, (134, 133, 121)),
    ):
        site.landscape.top_surface(ground, shape, height, tint, cell=0.29)

    config = site.read(site.scene / "presentation.json")
    foundation = site.scene / config["landcover_l2"]["url"]
    assert site.pin(foundation) == fountain["source_foundation_sha256"]
    cells = row["trim_cells_enu_m"]
    cell_area = unary_union([box(e, n, e + 5, n + 5) for e, n in cells])
    assert cell_area.buffer(-0.68).covers(apron)
    assert not set(map(tuple, cells)).intersection(
        map(tuple, fountain["trim_cells_enu_m"])
    )
    under_porch = []
    midblock.museum.grade_cells(under_porch, field, foundation, cells, apron, height)
    # The foundation GLB provides linear colors. The site exporter expects sRGB.
    for mesh in under_porch:
        colors = mesh.visual.vertex_colors.copy()
        linear = colors[:, :3] / 255
        srgb = np.where(
            linear <= 0.0031308,
            12.92 * linear,
            1.055 * linear ** (1 / 2.4) - 0.055,
        )
        colors[:, :3] = np.rint(srgb * 255).astype(np.uint8)
        mesh.visual.vertex_colors = colors
    terrain.extend(under_porch)

    tower = Polygon(
        [
            (west_e, north - 0.10),
            (east_e, north - 0.10),
            (east_e, rear_east),
            (west_e, rear_west),
        ]
    )
    assert buildings.intersection(tower).area > 1.4
    site.solid(facade, tower, threshold - 0.22, tower_top - 0.18, frame)
    cap = tower.buffer(0.13, join_style=2)
    site.solid(facade, cap, tower_top - 0.42, tower_top, (70, 69, 63))

    def front(e0, e1, y0, y1, tint, offset=0, depth=0.08):
        site.solid(
            facade, box(e0, north + offset - depth, e1, north + offset), y0, y1, tint
        )

    width = east_e - west_e
    door_edges = np.linspace(west_e + 0.15, east_e - 0.15, 7)
    door_top = threshold + 2.23
    for index, (left, right) in enumerate(
        zip(door_edges[:-1], door_edges[1:], strict=True)
    ):
        front(
            left + 0.045,
            right - 0.045,
            threshold + 0.16,
            door_top - 0.09,
            glass[index % 3],
        )
        front(
            left + 0.025,
            right - 0.025,
            threshold + 0.03,
            threshold + 0.18,
            frame,
            0.025,
        )
        pull = (right - 0.12) if index % 2 == 0 else (left + 0.12)
        site.flat_box(
            facade,
            pull,
            north + 0.052,
            0.033,
            0.064,
            threshold + 0.89,
            threshold + 1.25,
            metal,
        )
        for elevation in (threshold + 0.92, threshold + 1.22):
            site.flat_box(
                facade,
                pull,
                north + 0.025,
                0.057,
                0.053,
                elevation,
                elevation + 0.025,
                metal,
            )
    for edge in door_edges:
        front(edge - 0.039, edge + 0.039, threshold, door_top + 0.07, frame, 0.027)
    front(west_e, east_e, door_top - 0.10, door_top + 0.075, frame, 0.034)
    for left, right in zip(door_edges[::2][:-1], door_edges[2::2], strict=True):
        front(left + 0.06, right - 0.06, door_top + 0.075, 11.22, glass[0], -0.012)

    upper_rows = (11.36, 12.54, 14.36, 16.37)
    upper_bays = np.linspace(west_e + 0.05, east_e - 0.05, 6)
    for j, (bottom, top) in enumerate(
        zip(upper_rows[:-1], upper_rows[1:], strict=True)
    ):
        for i, (left, right) in enumerate(
            zip(upper_bays[:-1], upper_bays[1:], strict=True)
        ):
            front(
                left + 0.07,
                right - 0.07,
                bottom + 0.064,
                top - 0.064,
                glass[(i + j) % 3],
            )
        for edge, rear, direction in ((west_e, rear_west, -1), (east_e, rear_east, 1)):
            offset = edge + direction * 0.023
            site.flat_box(
                facade,
                offset,
                (rear + north) / 2,
                0.05,
                north - rear - 0.19,
                bottom + 0.07,
                top - 0.065,
                glass[(j + 1) % 3],
            )
    for edge in upper_bays:
        front(edge - 0.051, edge + 0.051, upper_rows[0], upper_rows[-1], frame, 0.028)
    for level in upper_rows:
        front(west_e, east_e, level - 0.058, level + 0.058, frame, 0.034)

    e, n = row["actuator_enu_m"]
    low = height(e, n)
    actuator = box(e - 0.074, n - 0.065, e + 0.074, n + 0.065)
    site.solid(facade, actuator, low - 0.02, low + 1.04, (150, 146, 129))
    site.flat_box(
        facade, e, n + 0.074, 0.105, 0.026, low + 0.82, low + 0.97, (78, 95, 103)
    )

    canopy_front = row["canopy_front_n_m"]
    eave = row["canopy_eave_y_m"]
    half = width / 2 + 0.24
    middle = (west_e + east_e) / 2
    crown = row["canopy_rise_m"]
    canopy_back = north - 0.16
    offsets = np.linspace(-half, half, 19)

    def crown_at(dx):
        return eave + crown * (1 - (dx / half) ** 2)

    def roof_rings(front_n, back_n, thickness):
        return [
            [
                (middle + dx, y, -n)
                for n, y in (
                    (front_n, crown_at(dx)),
                    (back_n, crown_at(dx) + 0.04),
                    (back_n, crown_at(dx) + 0.04 - thickness),
                    (front_n, crown_at(dx) - thickness),
                )
            ]
            for dx in offsets
        ]

    site.marble_loft(canopy, roof_rings(canopy_front, canopy_back, 0.11), (63, 72, 78))
    site.marble_loft(
        canopy, roof_rings(canopy_front + 0.004, canopy_front + 0.075, 0.205), frame
    )
    for dx in offsets[::3]:
        e, y = middle + dx, crown_at(dx)
        site.cylinder_between(
            canopy,
            (e, canopy_front + 0.08, y),
            (e, canopy_back + 0.02, y + 0.04),
            0.017,
            (82, 91, 94),
            sides=7,
        )
    for e in (middle - 1.27, middle + 1.27):
        site.flat_box(
            canopy,
            e,
            (north + canopy_front) / 2,
            0.21,
            0.34,
            crown_at(e - middle) - 0.17,
            crown_at(e - middle) - 0.095,
            (167, 162, 143),
        )

    door_blocker = box(west_e, north - 0.12, east_e, north + 0.03)
    return (
        apron,
        [door_blocker, actuator],
        dict(
            apron_m2=round(apron.area, 3),
            door_pairs=3,
            door_bank_width_m=round(width, 3),
            porch_run_m=round(canopy_front - north, 3),
            terrain_cells=len(cells),
            modeled_rise_m=round(threshold - terrace_height, 3),
        ),
    )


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
    stair_fixtures = []
    stair_surfaces, stair_boxes, stair_audit = stairs_and_terrace(
        ground, stair_fixtures, field, spec["src_north_stairs"], buildings, pool
    )
    west_fixtures, west_plants = [], []
    west_walk, west_bed, west_boxes, west_audit = west_sloped_approach(
        ground,
        west_fixtures,
        west_plants,
        field,
        spec["src_west_walk"],
        buildings,
        Polygon(spec["src_north_stairs"]["terrace_enu_m"]),
    )
    bike_roofs, bike_supports, bike_racks = [], [], []
    bike_apron, bike_boxes, bike_audit = north_bike_parking(
        ground,
        bike_roofs,
        bike_supports,
        bike_racks,
        field,
        spec["src_north_bike_parking"],
        buildings,
    )
    east_masonry, east_plants, east_tree = [], [], []
    east_apron, east_beds, east_boxes, east_audit = east_stair_garden(
        ground,
        east_masonry,
        east_plants,
        east_tree,
        field,
        spec["src_east_entrance_garden"],
        buildings,
        stair_surfaces,
    )
    east_surface_cut = east_apron.union(east_beds)
    porch_facade, porch_canopy = [], []
    porch = spec["src_north_porch"]
    assert porch["terrace_y_m"] == spec["src_north_stairs"]["flights"][0]["high_y_m"]
    porch_apron, porch_boxes, porch_audit = north_porch(
        ground,
        porch_facade,
        porch_canopy,
        local_terrain,
        field,
        porch,
        fountain,
        buildings,
        Polygon(spec["src_north_stairs"]["terrace_enu_m"]),
    )
    assert porch_apron.disjoint(east_surface_cut.union(west_bed).union(prior))
    paved, beds, areas = paving(
        ground,
        field,
        spec,
        buildings,
        prior,
        unary_union(
            [
                pool,
                stair_surfaces,
                west_walk,
                west_bed,
                bike_apron,
                east_apron,
                east_beds,
                porch_apron,
            ]
        ),
        east_surface_cut.union(porch_apron),
    )
    paved = unary_union(
        [paved, stair_surfaces, west_walk, bike_apron, east_apron, porch_apron]
    )
    blockers = tables_and_lamps(detail, field, spec) + powell(detail, field, spec)
    assert len(blockers) <= 16
    wall_boxes = fountain_masonry(wall_mesh, field, fountain)
    basin_boxes, basalt_count = basalt_fountain(basin, water, field, pool, fountain)
    visible = unary_union([*wall_boxes, *basin_boxes])
    clearance = LineString(fountain["street_clearance_enu_m"]).distance(visible)
    assert clearance > 0.51 and visible.disjoint(buildings)
    blockers.extend(
        [
            *wall_boxes,
            *basin_boxes,
            *stair_boxes,
            *west_boxes,
            *bike_boxes,
            *east_boxes,
            *porch_boxes,
        ]
    )

    trees = [
        row
        for row in spec["trees"]
        if buildings.distance(Point(*row["position_enu_m"])) > 0.34
    ]
    shrubs, retired_shrubs = plantings(planting, field, beds, trees, east_surface_cut)
    east_audit["retired_legacy_shrubs"] = retired_shrubs
    straub = site.read(metadata / "central-campus-greens-review.json")["zones"][
        "straub"
    ]
    trunks = [
        Point(*row["position_enu_m"]).buffer(0.20) for row in [*trees, *straub["trees"]]
    ]
    assert len(spec["routes"]) <= 16, "The viewer accepts up to 16 walkable paths."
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
        (STAIR_FIXTURES, stair_fixtures, "landscape-detail"),
        (WEST_FIXTURES, west_fixtures, "landscape-detail"),
        (WEST_PLANTS, west_plants, "landscape-vegetation"),
        (BIKE_ROOFS, bike_roofs, "landscape-detail"),
        (BIKE_SUPPORTS, bike_supports, "landscape-detail"),
        (BIKE_RACKS, bike_racks, "landscape-detail"),
        (EAST_GARDEN_WALLS, east_masonry, "landscape-detail"),
        (EAST_GARDEN_PLANTS, east_plants, "landscape-vegetation"),
        (EAST_ENTRANCE_TREE, east_tree, "landscape-vegetation"),
        (PORCH_FACADE, porch_facade, "landscape-detail"),
        (PORCH_CANOPY, porch_canopy, "landscape-detail"),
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
                cells_enu_m=fountain["trim_cells_enu_m"] + porch["trim_cells_enu_m"],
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
        north_stairs=stair_audit,
        west_approach=west_audit,
        north_bike_parking=bike_audit,
        east_entrance_garden=east_audit,
        north_porch=porch_audit,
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
