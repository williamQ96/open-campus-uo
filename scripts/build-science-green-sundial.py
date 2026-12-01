# SPDX-License-Identifier: Apache-2.0
"""Build the Mays memorial sundial and the visible Science Green approach."""

import argparse
from importlib import import_module
from itertools import pairwise
from math import atan2, cos, pi, radians, sin, tan
from pathlib import Path

import numpy as np
import trimesh
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

east = import_module("build-east-thirteenth-east")
site = east.site
PACKAGE = "science-green-sundial-review"
GROUND = "science-green-paving"
STONE = "mays-sundial-granite"
DIAL = "mays-sundial-dial"
ENGRAVING = "mays-sundial-engraving"
EQUATION = "mays-sundial-equation-table"
MOSAIC = "science-walk-sundial-mosaic"
GUNMETAL = (86, 101, 96)
ETCH = (147, 157, 140)


def granite(parts, row, grade):
    east_m, north_m = row["position_enu_m"]
    width, depth, height = row["width_depth_height_m"]
    rng = np.random.default_rng(1912)
    rings = [
        (-0.09, 0.98, 0.99, 0, 0),
        (0.17, 1, 1, -0.02, 0.01),
        (0.39, 0.93, 0.97, 0.022, -0.01),
        (0.67, 0.88, 0.84, 0.012, 0.013),
        (0.86, 0.83, 0.86, -0.021, 0.018),
        (1, 0.78, 0.81, 0, 0),
    ]
    count = 12
    vertices = []
    for k, (z, rx, ry, dx, dy) in enumerate(rings):
        for j in range(count):
            angle = 2 * pi * j / count
            wobble = rng.uniform(0.91, 1.04)
            e = east_m + dx + width * rx * cos(angle) * wobble / 2
            n = north_m + dy + depth * ry * sin(angle) * wobble / 2
            relief = rng.uniform(-0.069, 0.066) if 0 < k < len(rings) - 1 else 0
            vertices.append((e, grade + z * height + relief, -n))
    mesh = trimesh.Trimesh(
        vertices=vertices, faces=stone_faces(len(rings), count), process=False
    )
    mesh.unmerge_vertices()
    tones = np.array(
        [
            [175, 169, 148],
            [181, 174, 152],
            [159, 153, 135],
            [168, 161, 143],
            [183, 176, 153],
        ],
        dtype=np.uint8,
    )
    rgb = np.repeat(tones[rng.integers(len(tones), size=len(mesh.faces))], 3, axis=0)
    mesh.visual.vertex_colors = np.column_stack(
        [rgb, np.full(len(rgb), 255, dtype=np.uint8)]
    )
    parts.append(mesh)
    return Polygon([(e, -z) for e, _, z in vertices]).convex_hull


def stone_faces(rings, count):
    faces = [(0, j + 1, j) for j in range(1, count - 1)]
    for ring in range(rings - 1):
        for j in range(count):
            i, k = ring * count + j, ring * count + (j + 1) % count
            faces.extend([(i, k, i + count), (k, k + count, i + count)])
    upper = (rings - 1) * count
    faces.extend((upper, upper + j, upper + j + 1) for j in range(1, count - 1))
    return faces


def engraved_strokes(parts, lines, transform, thickness, tint):
    vertices = []
    for line in lines:
        points = np.asarray(line)
        for a, b in pairwise(points):
            dx, dy = b - a
            side = np.array([-dy, dx]) * (thickness / (2 * np.hypot(dx, dy)))
            corners = (a + side, a - side, b - side, b + side)
            vertices.extend(transform(*corners[i]) for i in (0, 1, 2, 0, 2, 3))
    mesh = trimesh.Trimesh(
        vertices, np.arange(len(vertices)).reshape(-1, 3), process=False
    )
    mesh.visual.vertex_colors = (*tint, 255)
    parts.append(mesh)


def engraving_text(title, width, height, position):
    step = width * 1.19
    return [
        [
            position((i - (len(title) - 1) / 2) * step + (x - 0.5) * width, y * height)
            for x, y in stroke
        ]
        for i, letter in enumerate(title)
        if letter != " "
        for stroke in site.GLYPHS[letter]
    ]


def dial_face(parts, row, face):
    e, n = row["position_enu_m"]
    r = row["dial_diameter_m"] / 2

    def at(radius, theta):
        return radius * sin(theta), radius * cos(theta)

    def horizontal(u, v):
        return e + u, face + 0.0007, -n - v

    def arc(title, fraction, theta, span, height):
        radius = fraction * r
        width = min(0.0155, abs(span) * radius / (1.19 * len(title)))
        return engraving_text(
            title,
            width,
            height,
            lambda u, v: at(radius - v, theta - u / radius),
        )

    circles = [
        [at(r * ratio, a) for a in np.linspace(0, 2 * pi, 145)]
        for ratio in (
            0.972,
            0.956,
            0.846,
            0.834,
            0.657,
            0.645,
            0.505,
            0.49,
            0.114,
            0.102,
        )
    ]
    engraved_strokes(parts, circles, horizontal, 0.0012, (124, 144, 128))
    outer, east, west = row["face_mottos"]
    letters = arc(outer, 0.942, 0, radians(325), 0.019)
    letters.extend(arc(east, 0.626, pi / 2, radians(148), 0.013))
    letters.extend(arc(west, 0.626, -pi / 2, radians(148), 0.013))

    def label(text, u, v, width, height):
        letters.extend(engraving_text(text, width, height, lambda x, y: (x + u, y + v)))

    for title, elevation, width in zip(
        row["dedication"],
        (-0.158, -0.179, -0.198),
        (0.0049, 0.0071, 0.0071),
        strict=True,
    ):
        label(title, 0, elevation, width, 0.011)
    hours = (
        "IV",
        "V",
        "VI",
        "VII",
        "VIII",
        "IX",
        "X",
        "XI",
        "XII",
        "I",
        "II",
        "III",
        "IV",
        "V",
        "VI",
        "VII",
        "VIII",
    )
    latitude = radians(row["latitude_degrees"])

    def hour_angle(hour):
        h = hour * pi / 12
        return atan2(sin(latitude) * sin(h), cos(h))

    ticks = []
    for hour in range(-8, 9):
        theta = hour_angle(hour)
        letters.extend(arc(hours[hour + 8], 0.827, theta, radians(10), 0.020))
        ticks.append([at(0.687 * r, theta), at(0.745 * r, theta)])
    # Thin subdivisions on the outer edge of the hourly band.
    for i in range(-32, 33):
        theta = hour_angle(i / 4)
        ticks.append(
            [at(0.846 * r, theta), at((0.861 if i % 4 == 0 else 0.854) * r, theta)]
        )
    rose = []
    directions = ("N", "NE", "E", "SE", "S", "SW", "W", "NW")
    for i in range(16):
        theta = i * pi / 8
        radius = (0.475 if i % 2 == 0 else 0.35) * r
        tip = at(radius, theta)
        base_l = at(0.137 * r, theta - pi / 8)
        base_r = at(0.137 * r, theta + pi / 8)
        rose.extend(((base_l, tip, (0, 0)), ((0, 0), tip, base_r)))
        if i % 2 == 0:
            letters.extend(arc(directions[i // 2], 0.55, theta, radians(15), 0.009))
    for start, tint in enumerate(((120, 141, 128), (104, 121, 112))):
        vertices = [horizontal(*p) for triangle in rose[start::2] for p in triangle]
        mesh = trimesh.Trimesh(
            vertices, np.arange(len(vertices)).reshape(-1, 3), process=False
        )
        if mesh.face_normals[0, 1] < 0:
            mesh.invert()
        mesh.visual.vertex_colors = (*tint, 255)
        parts.append(mesh)
    engraved_strokes(parts, ticks, horizontal, 0.00125, ETCH)
    engraved_strokes(parts, letters, horizontal, 0.0013, ETCH)


def ornamental_gnomon(parts, row, face):
    e, n = row["position_enu_m"]
    south, north = row["gnomon_south_north_offsets_m"]
    height = (north - south) * tan(radians(row["latitude_degrees"]))
    tip = (north, height + 0.012)
    diagonal = LineString([(south, 0.010), tip]).buffer(0.010, cap_style="flat")
    curl = LineString(
        [
            (0.029, 0.132),
            (0.018, 0.115),
            (0.022, 0.094),
            (0.029, 0.071),
            (0.026, 0.047),
            (0.010, 0.029),
            (-0.012, 0.023),
            (-0.025, 0.032),
            (-0.024, 0.044),
        ]
    ).buffer(0.0056, cap_style="round")
    branch = LineString(
        [(-0.019, 0.089), (-0.001, 0.095), (0.013, 0.089), (0.023, 0.075)]
    ).buffer(0.0058)
    outline = unary_union(
        [
            diagonal,
            box(south - 0.008, 0, 0.068, 0.014),
            curl,
            branch,
            Point(0.032, 0.134).buffer(0.013, quad_segs=10),
            Point(-0.022, 0.045).buffer(0.010, quad_segs=10),
            Point(-0.021, 0.087).buffer(0.012, quad_segs=10),
            LineString([(0.007, 0.014), (0.006, 0.028)]).buffer(0.006),
        ]
    )
    assert outline.is_valid and outline.geom_type == "Polygon"
    stile = trimesh.creation.extrude_polygon(outline, 0.012)
    u, v, thickness = stile.vertices.T.copy()
    stile.vertices = np.column_stack((e - 0.006 + thickness, face + v, -n - u))
    stile.fix_normals()
    stile.visual.vertex_colors = (72, 86, 81, 255)
    parts.append(stile)
    site.cylinder_between(
        parts, (e, n, face), (e, n, face + 0.009), 0.034, (77, 92, 86), sides=40
    )
    site.cylinder_between(
        parts,
        (e, n, face + 0.009),
        (e, n, face + 0.011),
        0.028,
        (115, 135, 122),
        sides=40,
    )


def dial(parts, engraving, row, grade):
    e, n = row["position_enu_m"]
    height = row["width_depth_height_m"][2]
    radius = row["dial_diameter_m"] / 2
    level = grade + height
    site.cylinder_between(
        parts,
        (e, n, level - 0.002),
        (e, n, level + 0.028),
        radius,
        (83, 98, 92),
        sides=96,
    )
    site.cylinder_between(
        parts,
        (e, n, level + 0.028),
        (e, n, level + 0.035),
        radius * 0.99,
        GUNMETAL,
        sides=96,
    )
    face = level + 0.035
    dial_face(engraving, row, face)
    ornamental_gnomon(parts, row, face)


def equation_table(parts, row, grade):
    e, n = row["position_enu_m"]
    table = row["equation_table"]
    w, h = table["width_height_m"]
    y = grade + table["center_height_m"]
    n += table["north_offset_m"]
    front = e + table["west_offset_m"]
    back = e + table["back_offset_m"]
    mount = box(front + 0.010, n - w / 2, back, n + w / 2)
    site.solid(parts, mount, y - h / 2, y + h / 2, (102, 103, 88))
    for thickness, inset, tint in (
        (0.012, 0, (73, 85, 80)),
        (0.004, 0.0045, (115, 128, 119)),
        (0.0015, 0.009, (66, 77, 74)),
    ):
        plan = box(
            front + thickness, n - w / 2 + inset, front + 0.018, n + w / 2 - inset
        )
        site.solid(parts, plan, y - h / 2 + inset, y + h / 2 - inset, tint)
    for u in (-0.048, 0.048):
        for v in (-0.047, 0.032):
            site.cylinder_between(
                parts,
                (front + 0.002, n - u, y + v),
                (front - 0.001, n - u, y + v),
                0.0021,
                (109, 125, 113),
                sides=11,
            )
    lines = []

    def label(text, u, v, width, height):
        lines.extend(engraving_text(text, width, height, lambda x, z: (x + u, z + v)))

    label("EQUATION TABLE", 0, 0.059, 0.0098, 0.013)
    label(table["greenwich_offset_label"], 0, 0.048, 0.0055, 0.0057)
    months = (
        "JAN",
        "FEB",
        "MAR",
        "APR",
        "MAY",
        "JUN",
        "JUL",
        "AUG",
        "SEP",
        "OCT",
        "NOV",
        "DEC",
    )
    fractions = table["month_samples"]
    assert len(fractions) == len(months)
    for index, (month, values) in enumerate(zip(months, fractions, strict=True)):
        u = (index % 6 - 2.5) * 0.0303
        v = 0.035 if index < 6 else -0.021
        label(month, u, v, 0.0052, 0.0069)
        label("D   M", u, v - 0.0072, 0.0025, 0.0037)
        spacing = min(0.00315, 0.032 / max(1, len(values) - 1))
        for j, (day, minutes) in enumerate(values):
            label(
                f"{day:02d}   {minutes:02d}", u, v - 0.011 - j * spacing, 0.0020, 0.0027
            )
    label("FAST MEANS THAT THE WATCH SHOULD BE", 0, -0.073, 0.0037, 0.0037)
    label("FASTER THAN THE DIAL  SLOW SLOWER", 0, -0.078, 0.0037, 0.0037)

    def xyz(u, v):
        return front + 0.0010, y + v, -n + u

    border = [
        [(-0.091, v), (0.091, v)] for v in (0.053, 0.044, 0.032, -0.013, -0.025, -0.067)
    ]
    border += [[(u, 0.044), (u, -0.067)] for u in np.linspace(-0.091, 0.091, 7)]
    engraved_strokes(parts, border, xyz, 0.00045, (121, 133, 120))
    engraved_strokes(parts, lines, xyz, 0.00046, (164, 168, 145))


def sundial_mosaic(parts, field, row, paved):
    w, s, e, n = row["mosaic_strip_enu_m"]
    strip = box(w, s, e, n)
    assert paved.buffer(-0.03).covers(strip)
    site.drape(parts, field, strip, (80, 78, 71), 0.122, 0.34)
    materials = ((165, 94, 75), (187, 122, 88), (208, 165, 116), (157, 148, 121))
    for i, (left, right) in enumerate(pairwise(np.linspace(w + 0.039, e - 0.039, 16))):
        p, q = left + 0.045, right - 0.056
        low, high = s + 0.061, n - 0.056
        fold = s + (0.16 if i % 2 == 0 else 0.255)
        tiles = [
            Polygon([(left, low), (q, low), (right, high), (left, fold)]),
            Polygon([(q, low), (right, low), (right, high)]),
            Polygon([(left, fold), (right, high), (p, high)]),
            Polygon([(left, fold), (p, high), (left, high)]),
        ]
        for j, tile in enumerate(tiles):
            site.drape(
                parts,
                field,
                tile.buffer(-0.0028),
                materials[(i * 3 + j) % 4],
                0.124,
                0.20,
            )
    return strip.area


def place_registered_trees(parts, field, rows):
    boxes = []
    for i, tree in enumerate(rows):
        e, n = tree["position_enu_m"]
        z = site.ground_height(field, e, n)
        h, r = tree["height_m"], tree["crown_radius_m"]
        radius = 0.085 if tree["form"] == "rounded" else 0.126
        if tree["form"] == "rounded":
            site.canopy(parts, field, tree, i)
        else:
            site.cylinder_between(
                parts, (e, n, z - 0.08), (e, n, z + h * 0.80), radius, (101, 80, 66)
            )
            for x, y, level, width, tint in (
                (-0.22, 0.17, 0.55, 0.67, (98, 113, 78)),
                (0.18, -0.15, 0.72, 0.67, (108, 122, 84)),
                (0, 0, 0.84, 0.48, (114, 127, 89)),
            ):
                site.orb(
                    parts,
                    (e + x, n + y, z + level * h),
                    (r * width, r * width, h * 0.19),
                    tint,
                )
        boxes.append(
            box(
                e - radius - 0.025,
                n - radius - 0.025,
                e + radius + 0.025,
                n + radius + 0.025,
            )
        )
    return boxes


def forecourt_joints(spec, walk):
    court = Polygon(spec["forecourt_enu_m"])
    w, s, e, n = court.bounds
    lines = [LineString([(x, s), (x, n)]) for x in np.arange(-71.52, e, 1.92)]
    lines += [LineString([(w, y), (e, y)]) for y in (73.27, 75.19, 77.11)]
    return (
        unary_union(lines)
        .buffer(0.011)
        .intersection(court.intersection(walk).buffer(-0.025))
    )


def host_obstacles(extent):
    host = site.read(site.scene / "northeast-science-review/site.json")
    manifest = site.read(site.scene / "manifest.json")
    neighbors = {row["id"] for row in host["buildings"]} | set(host["absorbed_ids"])
    solids = []
    for record in [
        *[b for b in manifest["buildings"] if b["id"] not in neighbors],
        *host["buildings"],
    ]:
        for ring in [
            record["footprint_enu_m"],
            *record.get("support_collision_enu_m", []),
        ]:
            shape = Polygon(ring).buffer(0)
            if shape.intersects(extent):
                solids.append(shape)
    return unary_union(solids)


def outdoor_footprint(spec):
    blocked = host_obstacles(box(-83, 6, -36, 82))
    path = spec["approach"]
    east_side = LineString([path["anchor_enu_m"], *path["points_enu_m"][:20]])
    court = Polygon(spec["forecourt_enu_m"])
    bed = Polygon(spec["north_bed_enu_m"])
    assert court.is_valid and bed.is_valid
    walk = east_side.buffer(
        spec["approach_width_m"] / 2, cap_style="round", quad_segs=6
    )
    return court.union(walk).difference(
        unary_union([blocked.buffer(0.035), bed.buffer(0.015)])
    ), bed.difference(blocked)


def east_forecourt_layout(row):
    obstacle = host_obstacles(box(-62, 73, -27, 80))
    pavement = Polygon(row["pavement_enu_m"]).difference(obstacle.buffer(0.035))
    axis = LineString(row["wall_axis_enu_m"])
    width = row["wall_width_m"]
    walls = [
        LineString((a, b)).buffer(width / 2, cap_style="flat")
        for a, b in pairwise(axis.coords)
    ]
    assert all(wall.disjoint(obstacle) for wall in walls)
    planter = Polygon(row["bed_enu_m"]).difference(
        unary_union((obstacle, pavement, *walls))
    )
    return pavement, planter, walls


def route_coverage(spec):
    walk, _ = outdoor_footprint(spec)
    return walk.union(east_forecourt_layout(spec["science_walk_east_forecourt"])[0])


def east_forecourt_furnishings(row, field, planter, walls):
    oregon = import_module("build-oregon-hall-southeast-landscape")
    hedco = import_module("build-hedco-courtyard-landscape")
    benches, masonry, plants = [], [], []
    boxes = [oregon.slatted_bench(benches, field, bench) for bench in row["benches"]]
    height = row["wall_height_m"]
    for wall in walls:
        for lower, upper, color in (
            (-0.06, height - 0.055, (148, 141, 123)),
            (height - 0.055, height, (166, 158, 140)),
        ):
            block = []
            site.solid(block, wall, 0.0, 1.0, color)
            for mesh in block:
                for vertex in mesh.vertices:
                    e, y, z = vertex
                    vertex[1] = (
                        site.ground_height(field, e, -z)
                        + 0.112
                        + (upper if y > 0.5 else lower)
                    )
            masonry.extend(block)
    site.drape(plants, field, planter, (119, 107, 88), 0.132, 0.57)
    for i, (e, n, radius) in enumerate(row["shrubs_enu_m"]):
        assert planter.buffer(-radius * 0.68).covers(Point(e, n))
        hedco.planted_crown(
            plants, field, e, n, radius, 0.40 + 0.05 * (i % 3), i, base=0.136
        )
    return benches, masonry, plants, boxes


def build(spec, metadata, stage, audit):
    for directory, expected in spec["pins"].items():
        assert site.pin(site.scene / directory / "site.json") == expected, directory
    corridor = site.read(metadata / "east-thirteenth-east.json")
    corridor_desc = site.read(site.scene / "east-thirteenth-east-review/site.json")
    _, field, _ = east.pinned_site(site.scene, corridor)
    walk, bed = outdoor_footprint(spec)
    path = spec["approach"]
    assert any(
        path["anchor_enu_m"] in item["points_enu_m"]
        for item in corridor_desc["walkable_ground"]["paths"]
    )
    route = LineString([path["anchor_enu_m"], *path["points_enu_m"]])
    assert walk.buffer(0.11).covers(route), route.difference(walk.buffer(0.11)).wkt
    paved, rock, instrument, planting, joints, trees = [], [], [], [], [], []
    site.drape(paved, field, walk, (170, 164, 150), 0.112, 0.83)
    row = spec["sundial"]
    e, n = row["position_enu_m"]
    grade = site.ground_height(field, e, n) + 0.112
    plinth = granite(rock, row, grade)
    solid = box(*plinth.buffer(0.028).bounds)
    assert walk.covers(solid)
    tree_boxes = place_registered_trees(trees, field, spec["trees"])
    assert all(walk.intersection(box).area < 0.004 for box in tree_boxes)
    old = Point(*spec["context_retirement"]["position_enu_m"])
    assert walk.contains(old) and route.distance(old) < 0.20
    assert min(old.distance(box) for box in tree_boxes) > 1.5
    clearance = route.distance(unary_union([solid, bed, *tree_boxes]))
    assert clearance >= 0.51, clearance
    engraving, time_table, mosaic = [], [], []
    dial(instrument, engraving, row, grade)
    equation_table(time_table, row, grade)
    mosaic_area = sundial_mosaic(mosaic, field, row, walk)
    east_spec = spec["science_walk_east_forecourt"]
    apron, planter, walls = east_forecourt_layout(east_spec)
    east_path = east_spec["walk"]
    assert east_path["anchor_enu_m"] in path["points_enu_m"]
    east_route = LineString([east_path["anchor_enu_m"], *east_path["points_enu_m"]])
    connected = walk.union(apron)
    assert connected.covers(east_route.buffer(0.44))
    benches, masonry, plants, seat_boxes = east_forecourt_furnishings(
        east_spec, field, planter, walls
    )
    assert all(connected.covers(footing) for footing in seat_boxes)
    fixtures = [*seat_boxes, *(box(*wall.bounds) for wall in walls)]
    east_clearance = east_route.distance(unary_union(fixtures))
    assert east_clearance > 0.6 and route.distance(unary_union(fixtures)) > 0.6
    # Recess the narrow overlapping band to keep the independent slabs continuous.
    site.drape(
        paved, field, apron.difference(walk.buffer(-0.14)), (170, 164, 150), 0.107, 0.66
    )
    w, s, right, north = apron.bounds
    lines = [LineString(((e, s), (e, north))) for e in np.arange(-60.0, right, 1.95)]
    lines.append(LineString(((w, 75.22), (right, 75.22))))
    added_joints = (
        unary_union(lines)
        .buffer(0.009)
        .intersection(apron.difference(walk).buffer(-0.015))
    )
    east_joints = []
    site.drape(east_joints, field, added_joints, (139, 133, 121), 0.111, 0.28)
    site.drape(
        joints, field, forecourt_joints(spec, walk), (145, 137, 124), 0.116, 0.68
    )
    site.drape(planting, field, bed, (119, 105, 83), 0.093, 0.69)
    hedco = import_module("build-hedco-courtyard-landscape")
    for i, (e, n, radius) in enumerate(spec["north_shrubs"]):
        assert bed.buffer(-radius * 0.78).covers(Point(e, n))
        hedco.planted_crown(
            planting, field, e, n, radius, 0.45 + 0.07 * (i % 3), i + 0.5, base=0.097
        )

    stage.mkdir(parents=True, exist_ok=True)
    asset, descriptor = stage / "site.glb", stage / "site.json"
    faces = site.export(
        asset,
        (GROUND, paved, "landscape-surface"),
        (STONE, rock, "landscape-detail"),
        (DIAL, instrument, "landscape-detail"),
        (ENGRAVING, engraving, "landscape-detail"),
        (EQUATION, time_table, "landscape-detail"),
        (MOSAIC, mosaic, "landscape-detail"),
        ("science-walk-paving-joints", joints, "landscape-detail"),
        ("science-green-registered-trees", trees, "landscape-vegetation"),
        ("science-green-north-bed", planting, "landscape-vegetation"),
        ("science-walk-east-benches", benches, "landscape-detail"),
        ("science-walk-east-planter-wall", masonry, "landscape-detail"),
        ("science-walk-east-planter", plants, "landscape-vegetation"),
        ("science-walk-east-control-joints", east_joints, "landscape-surface"),
        surface_layer=GROUND,
    )
    site.fairmount.write_json(
        descriptor,
        {
            "source_presentation_sha256": corridor_desc["source_presentation_sha256"],
            "source_base_model_sha256": corridor_desc["source_base_model_sha256"],
            "source_heightfield_sha256": corridor_desc["source_heightfield_sha256"],
            "source_navigation_sha256": corridor_desc["source_navigation_sha256"],
            "prerequisite_site_sha256": spec["pins"]["northeast-science-review"],
            "ground_node": GROUND,
            "url": f"{PACKAGE}/site.glb",
            "sha256": site.pin(asset),
            "buildings": [],
            "context_trees": [spec["context_retirement"]],
            "closed_site_boxes_enu_m": [
                solid.bounds,
                *(b.bounds for b in [*tree_boxes, *fixtures]),
            ],
            "walkable_ground": {
                "bounds_enu_m": [(-79.3, 8.25, -38.1, 78.8), apron.bounds],
                "paths": [path, east_path],
            },
        },
        compact=True,
    )
    report = dict(
        inventory_trees=[row["id"] for row in spec["trees"]],
        retired_context_tree=spec["context_retirement"]["index"],
        paving_m2=round(walk.area, 2),
        bed_m2=round(bed.area, 2),
        path_edges=len(path["points_enu_m"]),
        path_m=round(route.length, 3),
        clearance_m=round(clearance, 3),
        sundial_grade_m=round(grade, 3),
        sundial_hour_marks=17,
        equation_table_months=len(row["equation_table"]["month_samples"]),
        equation_table_entries=sum(map(len, row["equation_table"]["month_samples"])),
        mosaic_strip_m2=round(mosaic_area, 3),
        east_paving_m2=round(apron.difference(walk).area, 3),
        east_walk_m=round(east_route.length, 3),
        east_walk_edges=len(east_path["points_enu_m"]),
        east_fixture_clearance_m=round(east_clearance, 3),
        east_planter_m2=round(planter.area, 3),
        east_wall_m=round(LineString(east_spec["wall_axis_enu_m"]).length, 3),
        east_benches=len(seat_boxes),
        faces=faces,
        asset_sha256=site.pin(asset),
        descriptor_sha256=site.pin(descriptor),
    )
    site.fairmount.write_json(audit, report)
    print(report)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", type=Path, required=True)
    parser.add_argument("--audit", type=Path, required=True)
    args = parser.parse_args()
    metadata = site.root / "data/metadata"
    build(
        site.read(metadata / "science-green-sundial.json"),
        metadata,
        args.stage,
        args.audit,
    )


if __name__ == "__main__":
    main()
